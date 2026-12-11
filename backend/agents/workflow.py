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
from ..schemas.simulation import EvidenceRecord, HypothesisRecord, SimulationResult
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
from . import (
    analysis_agent,
    explanation_agent,
    hypothesis_agent,
    memory_agent,
    physics_agent,
    reflection_agent,
    simulation_agent,
    verifier_agent,
)
from .state import AgentState

MAX_RETRIES = 2
CHECKPOINT_TIMEOUT = 300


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


def _call_tool(name: str, params: dict, state: AgentState, coil_set, model_params):
    if name == "create_stellarator_model":
        output = create_stellarator_model(params)
        return output, output["coil_set"]
    if name == "generate_magnetic_coils":
        return generate_magnetic_coils(coil_set), coil_set
    if name == "calculate_magnetic_field":
        return calculate_magnetic_field(state.magnetic_model, params), coil_set
    if name == "trace_magnetic_field_lines":
        return trace_magnetic_field_lines(state.magnetic_model, params), coil_set
    if name == "generate_poincare_section":
        return generate_poincare_section(state.magnetic_model, params), coil_set
    if name == "analyze_magnetic_flux_surfaces":
        return analyze_magnetic_flux_surfaces(state.results["poincare"], model_params), coil_set
    if name == "solve_mhd_equilibrium":
        return solve_mhd_equilibrium(params, model_params, state.results.get("poincare")), coil_set
    if name == "optimize_stellarator_configuration":
        return optimize_stellarator_configuration(params, state.magnetic_model, model_params), coil_set
    if name == "train_surrogate_model":
        return train_surrogate_model(model_params), coil_set
    if name == "bayesian_optimize_design":
        return bayesian_optimize_design(params, model_params), coil_set
    if name == "reinforce_design_tuning":
        return reinforce_design_tuning(params, model_params), coil_set
    if name == "compare_design_strategies":
        return compare_design_strategies(state.results["bayesian"], state.results["rl"]), coil_set
    raise ValueError(f"未注册的 Tool: {name}")


def _wait_for_approval(state: AgentState) -> None:
    if "plan" not in state.request.checkpoints:
        return
    state.pending_checkpoint = "plan"
    state.status = "awaiting_approval"
    state.log("Human-in-the-loop", "执行计划等待用户确认。", "warning")
    if state.on_checkpoint:
        state.on_checkpoint("plan")
    approved = False
    if state.approval_event is not None:
        approved = state.approval_event.wait(timeout=CHECKPOINT_TIMEOUT)
        state.approval_event.clear()
    state.pending_checkpoint = None
    state.status = "running"
    if not approved or not state.approval_decisions.get("plan"):
        raise RuntimeError("执行计划未获用户确认，工作流已中止。")
    state.log("Human-in-the-loop", "用户已确认执行计划。", "success")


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

        state.experiment_memory = memory_agent.recall_experiments(state)
        state.log(
            "Memory Agent",
            f"检索到 {len(state.experiment_memory)} 条相似历史实验用于规划。",
        )
        state.hypotheses = [
            HypothesisRecord(**item) for item in hypothesis_agent.generate_hypotheses(state)
        ]
        state.log("Hypothesis Agent", f"生成 {len(state.hypotheses)} 条可检验假设。")

        state.plan = simulation_agent.plan_simulation(state)
        state.log("Simulation Planner", f"生成 {len(state.plan)} 个计算步骤：" + " -> ".join(step["tool"] for step in state.plan))
        _wait_for_approval(state)

        coil_set = None
        model_params = StellaratorModelParams(**state.intent["parameters"])
        for step in state.plan:
            name = step["tool"]
            params = step["parameters"]
            state.log("Tool Calling", f"调用 {name}", "tool")
            attempt = 0
            while attempt <= MAX_RETRIES:
                started = time.perf_counter()
                try:
                    output, coil_set = _call_tool(name, params, state, coil_set, model_params)
                    elapsed = time.perf_counter() - started
                    evidence_id = f"ev-{state.simulation_id[:6]}-{len(state.tool_calls) + 1:02d}"
                    summary = _summary(name, output)
                    state.tool_calls.append(
                        ToolCallRecord(
                            tool_name=name,
                            input_parameters=params,
                            execution_status="success",
                            execution_time=elapsed,
                            output_summary=summary,
                            evidence_id=evidence_id,
                            retry_count=attempt,
                        )
                    )
                    state.evidence.append(
                        EvidenceRecord(
                            evidence_id=evidence_id,
                            tool_name=name,
                            simulation_id=state.simulation_id,
                            summary=summary,
                            execution_status="success",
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
                    break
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
                            retry_count=attempt,
                        )
                    )
                    state.log("Tool Error", f"{name} 执行失败：{exc}", "error")
                    proposal = reflection_agent.propose_retry(name, params, str(exc), attempt + 1)
                    state.reflections.append({"tool": name, **proposal})
                    if proposal.get("retry") and attempt < MAX_RETRIES:
                        attempt += 1
                        params = proposal["adjusted_params"]
                        state.log(
                            "Reflection Agent",
                            f"针对 {name} 反思后重试（第 {attempt} 次）：{proposal['reason']}",
                            "warning",
                        )
                        continue
                    raise

            if name == "create_stellarator_model":
                state.magnetic_model = MagneticFieldModel(
                    coil_set=coil_set, background_field=1.0, solver_name=state.physics_model["solver_name"]
                )

        state.log("Analysis Agent", "开始分析磁场、磁力线与截面指标。")
        state.analysis = analysis_agent.analyze_results(state)
        state.log("Analysis Agent", f"分析完成，验证状态：{state.analysis['verification']}")

        state.log("Verifier Agent", "开始独立验证数值、物理与证据一致性。")
        state.verification = verifier_agent.verify_results(state)
        state.log("Verifier Agent", state.verification.verdict, "success" if state.verification.status == "Passed" else "warning")
        state.analysis["verification"] = state.verification.status
        state.analysis["verifier_verdict"] = state.verification.verdict

        state.log("Explanation Agent", "生成科学报告。")
        state.report = explanation_agent.generate_report(state)
        state.review = verifier_agent.review_report(state)
        state.log("Reviewer Agent", f"报告评审：{state.review.status}")
        if state.review.issues:
            state.report += "\n\n## 9. Reviewer Agent 审查意见\n\n" + "\n".join(
                f"- {issue}" for issue in state.review.issues
            )
            state.report += "\n\n> 报告已标记审查问题，请结合证据链复核。"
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
        evidence=state.evidence,
        hypotheses=state.hypotheses,
        experiment_memory=state.experiment_memory,
        reflections=state.reflections,
        verification=state.verification,
        review=state.review,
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
