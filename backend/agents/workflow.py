from __future__ import annotations

import platform
import time
from datetime import datetime

import fastapi
import numpy as np
import pydantic
import scipy

from ..physics.magnetic_field_models import MagneticFieldModel
from ..schemas.physics import StellaratorModelParams
from ..schemas.simulation import SimulationResult
from ..schemas.tool import ToolCallRecord
from ..storage import experiment_repository
from ..storage.result_store import save_full_result
from ..storage.scientific_data import save_arrays
from ..tools.bayesian_design import (
    bayesian_optimize_design,
    compare_design_strategies,
    reinforce_design_tuning,
)
from ..tools.coil_generator import generate_magnetic_coils
from ..tools.equilibrium_solver import solve_mhd_equilibrium
from ..tools.field_line_tracer import trace_magnetic_field_lines
from ..tools.flux_surface_analyzer import analyze_magnetic_flux_surfaces
from ..tools.magnetic_field import calculate_magnetic_field
from ..tools.model_generator import create_stellarator_model
from ..tools.optimization import optimize_stellarator_configuration
from ..tools.poincare_analyzer import generate_poincare_section
from ..tools.visualization import generate_simulation_visualization
from ..ml.surrogate import train_surrogate_model
from . import analysis_agent, explanation_agent, physics_agent, simulation_agent
from .state import AgentState


def _summary(name: str, output: dict) -> dict:
    keys = {
        "create_stellarator_model": ["geometry"],
        "generate_magnetic_coils": ["coil_count", "coil_type"],
        "calculate_magnetic_field": ["max_field", "mean_field", "min_field", "unit"],
        "trace_magnetic_field_lines": ["line_count", "integrator"],
        "generate_poincare_section": ["crossing_count", "field_periods"],
        "analyze_magnetic_flux_surfaces": ["mean_rotational_transform", "verification"],
        "solve_mhd_equilibrium": ["solver", "status", "is_mhd_equilibrium"],
        "optimize_stellarator_configuration": ["objective_before", "objective_after", "evaluation_count"],
        "train_surrogate_model": ["test_r2", "training_samples", "test_samples"],
        "bayesian_optimize_design": ["best_objective", "improvement_percent", "solver_calls"],
        "reinforce_design_tuning": ["best_objective", "improvement_percent", "total_reward"],
        "compare_design_strategies": ["recommended_strategy", "recommended_objective"],
    }.get(name, [])
    return {key: output[key] for key in keys if key in output}


def run_workflow(state: AgentState) -> SimulationResult:
    try:
        state.status = "running"
        state.log("Master Agent", "用户请求已接收，开始解析仿真意图。")
        state.intent = physics_agent.understand_intent(state)
        state.log(
            "Master Agent",
            f"意图识别完成：{', '.join(state.intent['tasks'])}；置信度 {state.intent['confidence']:.2f}"
            + (f"；{state.intent['planner']}" if state.intent.get("llm_used") else ""),
        )

        state.physics_model = physics_agent.validate_physics(state)
        state.log("Physics Agent", f"物理模型选定：{state.physics_model['model_type']}")
        state.plan = simulation_agent.plan_simulation(state)
        state.log("Simulation Planner", f"生成 {len(state.plan)} 个计算步骤：" + " -> ".join(step["tool"] for step in state.plan))

        coil_set = None
        model_params = StellaratorModelParams(**state.intent["parameters"])
        for step in state.plan:
            name = step["tool"]
            params = step["parameters"]
            state.log("Tool Calling", f"调用 {name}", "tool")
            started = time.perf_counter()
            try:
                if name == "create_stellarator_model":
                    output = create_stellarator_model(params)
                    coil_set = output["coil_set"]
                    state.results["model"] = output["geometry"]
                    state.results["model"]["limitations"] = output["limitations"]
                elif name == "generate_magnetic_coils":
                    output = generate_magnetic_coils(coil_set)
                elif name == "calculate_magnetic_field":
                    output = calculate_magnetic_field(state.magnetic_model, params)
                elif name == "trace_magnetic_field_lines":
                    output = trace_magnetic_field_lines(state.magnetic_model, params)
                elif name == "generate_poincare_section":
                    output = generate_poincare_section(state.magnetic_model, params)
                elif name == "analyze_magnetic_flux_surfaces":
                    output = analyze_magnetic_flux_surfaces(state.results["poincare"], model_params)
                elif name == "solve_mhd_equilibrium":
                    output = solve_mhd_equilibrium(params, model_params, state.results.get("poincare"))
                elif name == "optimize_stellarator_configuration":
                    output = optimize_stellarator_configuration(params, state.magnetic_model, model_params)
                elif name == "train_surrogate_model":
                    output = train_surrogate_model(model_params)
                elif name == "bayesian_optimize_design":
                    output = bayesian_optimize_design(params, model_params)
                elif name == "reinforce_design_tuning":
                    output = reinforce_design_tuning(params, model_params)
                elif name == "compare_design_strategies":
                    output = compare_design_strategies(
                        state.results["bayesian"], state.results["rl"]
                    )
                else:
                    raise ValueError(f"未注册的 Tool: {name}")

                elapsed = time.perf_counter() - started
                state.tool_calls.append(
                    ToolCallRecord(
                        tool_name=name,
                        input_parameters=params,
                        execution_status="success",
                        execution_time=elapsed,
                        output_summary=_summary(name, output),
                    )
                )
                if name != "create_stellarator_model":
                    result_key = {
                        "generate_magnetic_coils": "coils",
                        "trace_magnetic_field_lines": "field_lines",
                        "optimize_stellarator_configuration": "optimization",
                    }.get(name, step["task"])
                    state.results[result_key] = output
                state.log("Tool Result", f"{name} 执行成功，耗时 {elapsed:.3f} s", "success")
            except Exception as exc:  # noqa: BLE001 - tool failures are recorded, not hidden
                elapsed = time.perf_counter() - started
                state.tool_calls.append(
                    ToolCallRecord(
                        tool_name=name,
                        input_parameters=params,
                        execution_status="failure",
                        execution_time=elapsed,
                        output_summary={},
                        error=str(exc),
                    )
                )
                state.log("Tool Error", f"{name} 执行失败：{exc}", "error")
                raise

            if name == "create_stellarator_model":
                state.magnetic_model = MagneticFieldModel(
                    coil_set=coil_set, background_field=1.0, solver_name=state.physics_model["solver_name"]
                )

        state.log("Analysis Agent", "开始分析磁场、磁力线与截面指标。")
        state.analysis = analysis_agent.analyze_results(state)
        state.log("Analysis Agent", f"分析完成，验证状态：{state.analysis['verification']}")

        state.log("Explanation Agent", "生成科学报告。")
        state.report = explanation_agent.generate_report(state)
        state.visualizations = generate_simulation_visualization(state.results)
        state.status = "completed"
        state.log("Master Agent", "仿真工作流完成。", "success")
    except Exception as exc:  # noqa: BLE001
        state.status = "failed"
        state.error = str(exc)
        state.log("Master Agent", f"工作流失败：{exc}", "error")

    result = SimulationResult(
        simulation_id=state.simulation_id,
        status=state.status,
        created_at=state.created_at,
        prompt=state.request.prompt,
        intent=state.intent,
        physics_model=state.physics_model,
        execution_plan=state.plan,
        tool_calls=state.tool_calls,
        logs=state.logs,
        results=state.results,
        visualizations=state.visualizations,
        analysis=state.analysis,
        report=state.report,
        software_versions={
            "python": platform.python_version(),
            "numpy": np.__version__,
            "scipy": scipy.__version__,
            "fastapi": fastapi.__version__,
            "pydantic": pydantic.__version__,
        },
        error=state.error,
    )
    arrays: dict[str, np.ndarray] = {}
    if "field" in state.results and state.results["field"].get("mode") == "grid":
        arrays["field_magnitude"] = np.asarray(state.results["field"]["field_magnitude"])
    if "poincare" in state.results:
        for line in state.results["poincare"]["points"]:
            arrays[f"poincare_R_{line['line_id']}"] = np.asarray(line["R"])
            arrays[f"poincare_Z_{line['line_id']}"] = np.asarray(line["Z"])
    if state.magnetic_model:
        arrays["coil_points"] = np.concatenate([c.points for c in state.magnetic_model.coil_set.coils])
    save_arrays(state.simulation_id, arrays)
    save_full_result(result)
    experiment_repository.save_experiment(result)
    if state.request.cache_key:
        experiment_repository.save_demo_cache(state.request.cache_key, result)
    return result
