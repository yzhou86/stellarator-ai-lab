from __future__ import annotations

import asyncio
import threading
import uuid
from datetime import datetime

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from ..agents.state import AgentState
from ..agents.workflow import run_workflow
from ..physics.magnetic_field_models import MagneticFieldModel, build_stellarator_coils
from ..schemas.simulation import SimulationRequest, SimulationResult
from ..schemas.tool import ToolDefinition
from ..storage import experiment_repository
from ..tools.coil_generator import generate_magnetic_coils
from ..tools.magnetic_field import calculate_magnetic_field
from ..tools.visualization import coil_figure

router = APIRouter(prefix="/api", tags=["simulation"])

_JOBS: dict[str, dict] = {}
_STATES: dict[str, AgentState] = {}
_LOCK = threading.Lock()

DEMO_PROMPT = (
    "Build a five-period stellarator, calculate its magnetic field, trace field lines, "
    "generate Poincare sections, solve a real MHD equilibrium with the installed "
    "professional solver, then use Bayesian analysis and reinforcement learning to "
    "automatically tune coil parameters, compare the designs and recommend the best "
    "magnetic field configuration."
)

DESIGN_DEMO_PROMPT = (
    "基于当前五周期仿星器初始构型，使用贝叶斯分析和强化学习自动调整线圈参数，"
    "寻找场均匀性目标下的最佳磁场设计方案，并对比两种方法的优化过程。"
)


def _mark_cached(entry: dict, cache_key: str) -> dict:
    """Copy a stored result and label it explicitly as a cache hit."""
    result = dict(entry["result"])
    result["logs"] = list(result.get("logs", [])) + [
        {
            "timestamp": datetime.now().isoformat(),
            "stage": "Cache",
            "message": (
                f"结果来自本地 SQLite 缓存（{cache_key}，生成于 {entry['updated_at']}），"
                "未重新执行物理计算。"
            ),
            "level": "info",
        }
    ]
    result["analysis"] = {
        **result.get("analysis", {}),
        "from_cache": True,
        "cache_key": cache_key,
    }
    return result


class FieldQueryRequest(BaseModel):
    points: list[list[float]]
    major_radius: float = 1.0
    minor_radius: float = 0.2
    field_periods: int = 5
    coil_count: int = 10
    coil_current: float = 50_000.0
    tilt_amplitude: float = 0.42


def _start_job(request: SimulationRequest) -> str:
    job_id = uuid.uuid4().hex[:16]
    with _LOCK:
        _JOBS[job_id] = {
            "status": "queued",
            "result": None,
            "logs": [],
            "created_at": datetime.now().isoformat(),
            "checkpoint": None,
        }

    def on_log(entry) -> None:
        with _LOCK:
            if job_id in _JOBS:
                _JOBS[job_id]["logs"].append(entry.model_dump(mode="json"))

    approval_event = threading.Event()
    state = AgentState(request=request, on_log=on_log, approval_event=approval_event)

    def on_checkpoint(name: str) -> None:
        with _LOCK:
            if job_id in _JOBS:
                _JOBS[job_id]["status"] = "awaiting_approval"
                _JOBS[job_id]["checkpoint"] = name

    state.on_checkpoint = on_checkpoint
    with _LOCK:
        _STATES[job_id] = state

    def worker() -> None:
        with _LOCK:
            if _JOBS[job_id]["status"] != "awaiting_approval":
                _JOBS[job_id]["status"] = "running"
        result = run_workflow(state)
        with _LOCK:
            _JOBS[job_id]["status"] = result.status
            _JOBS[job_id]["result"] = result.model_dump(mode="json")
            _JOBS[job_id]["logs"] = [log.model_dump(mode="json") for log in result.logs]
            _JOBS[job_id]["checkpoint"] = None
            _STATES.pop(job_id, None)

    asyncio.get_running_loop().run_in_executor(None, worker)
    return job_id


@router.post("/simulations")
async def create_simulation(request: SimulationRequest) -> dict:
    job_id = _start_job(request)
    return {"simulation_id": job_id, "status": "queued", "poll_url": f"/api/simulations/{job_id}"}


@router.get("/simulations/{simulation_id}")
async def get_simulation(simulation_id: str) -> dict:
    with _LOCK:
        job = _JOBS.get(simulation_id)
    if job is None:
        full = experiment_repository.get_experiment_result(simulation_id)
        if full:
            return {
                "simulation_id": simulation_id,
                "status": full.get("status", "completed"),
                "cached": True,
                "result": full,
            }
        stored = experiment_repository.get_experiment(simulation_id)
        if stored:
            return {"simulation_id": simulation_id, "status": stored["status"], "stored": stored}
        raise HTTPException(status_code=404, detail="Simulation not found")
    return job


@router.get("/simulations/{simulation_id}/checkpoint")
async def get_checkpoint(simulation_id: str) -> dict:
    with _LOCK:
        job = _JOBS.get(simulation_id)
        state = _STATES.get(simulation_id)
    if job is None or state is None:
        raise HTTPException(status_code=404, detail="Checkpoint not found or already resolved")
    return {
        "simulation_id": simulation_id,
        "status": job["status"],
        "checkpoint": job.get("checkpoint"),
        "plan": state.plan,
        "hypotheses": [item.model_dump(mode="json") for item in state.hypotheses],
        "experiment_memory": state.experiment_memory,
    }


@router.post("/simulations/{simulation_id}/approve")
async def approve_checkpoint(simulation_id: str, approve: bool = True) -> dict:
    with _LOCK:
        job = _JOBS.get(simulation_id)
        state = _STATES.get(simulation_id)
        if job is None or state is None:
            raise HTTPException(status_code=404, detail="Checkpoint not found or already resolved")
        if job.get("status") != "awaiting_approval":
            raise HTTPException(status_code=409, detail="Job is not awaiting approval")
        state.approval_decisions["plan"] = approve
        job["status"] = "running" if approve else "failed"
        job["checkpoint"] = None
        event = state.approval_event
    if event is not None:
        event.set()
    return {"simulation_id": simulation_id, "approved": approve}


async def _run_cached_demo(cache_key: str, prompt: str, tasks: list[str]) -> dict:
    cached = experiment_repository.get_demo_cache(cache_key)
    if cached and cached["result"].get("status") == "completed":
        result = _mark_cached(cached, cache_key)
        return {
            "simulation_id": result["simulation_id"],
            "status": "completed",
            "cached": True,
            "cached_at": cached["updated_at"],
            "result": result,
            "poll_url": f"/api/simulations/{result['simulation_id']}",
        }
    return await create_simulation(
        SimulationRequest(prompt=prompt, tasks=tasks, cache_key=cache_key)
    )


@router.post("/demo/run")
async def run_demo() -> dict:
    return await _run_cached_demo(
        "demo_v3",
        DEMO_PROMPT,
        ["model", "field", "trace", "poincare", "equilibrium", "bayesian", "rl"],
    )


@router.post("/design-demo/run")
async def run_design_demo() -> dict:
    return await _run_cached_demo(
        "design_demo", DESIGN_DEMO_PROMPT, ["model", "bayesian", "rl"]
    )


@router.delete("/demo/cache")
async def clear_demo_cache() -> dict:
    return {"cleared": experiment_repository.clear_demo_caches("demo")}


@router.delete("/design-demo/cache")
async def clear_design_demo_cache() -> dict:
    return {"cleared": experiment_repository.clear_demo_cache("design_demo")}


@router.get("/visualization/overview")
async def visualization_overview() -> dict:
    model = MagneticFieldModel(coil_set=build_stellarator_coils(), background_field=1.0)
    coils = generate_magnetic_coils(model.coil_set)
    return {
        "figure": coil_figure(coils),
        "geometry": {
            "major_radius_m": 1.0,
            "minor_radius_m": 0.2,
            "field_periods": 5,
            "coil_count": len(coils["centerlines"]),
        },
        "is_real_geometry": True,
        "note": "Computed from the simplified modular coil generator; illustrative, not engineering design.",
    }


@router.post("/field/query")
async def field_query(request: FieldQueryRequest) -> dict:
    if len(request.points) > 500:
        raise HTTPException(status_code=400, detail="At most 500 points per query")
    model = MagneticFieldModel(
        coil_set=build_stellarator_coils(
            major_radius=request.major_radius,
            minor_radius=request.minor_radius,
            field_periods=request.field_periods,
            coil_count=request.coil_count,
            coil_current=request.coil_current,
            tilt_amplitude=request.tilt_amplitude,
            segments_per_coil=160,
        ),
        background_field=1.0,
    )
    output = calculate_magnetic_field(model, {"mode": "points", "points": request.points})
    return output


@router.get("/tools", response_model=list[ToolDefinition])
async def list_tools() -> list[ToolDefinition]:
    return [
        ToolDefinition(
            name="create_stellarator_model",
            description="Create a simplified parameterized stellarator geometry",
            input_schema={"major_radius": "float", "minor_radius": "float", "field_periods": "int", "coil_count": "int"},
            units={"length": "m"},
            limitations="Illustrative geometry, not an engineering coil design.",
        ),
        ToolDefinition(
            name="generate_magnetic_coils",
            description="Generate 3D coil centerlines and currents",
            input_schema={"coil_set": "object"},
            units={"coordinates": "m", "current": "A"},
        ),
        ToolDefinition(
            name="calculate_magnetic_field",
            description="Compute magnetic field via vectorized Biot-Savart integration",
            input_schema={"mode": "grid|points", "resolution": "int"},
            units={"B": "T"},
            limitations="Filamentary coils; no finite-cross-section or material effects.",
        ),
        ToolDefinition(
            name="trace_magnetic_field_lines",
            description="Integrate dr/ds = B/|B| with adaptive RK45",
            input_schema={"start_points": "array", "max_length": "float", "rtol": "float"},
            units={"coordinates": "m", "s": "m"},
        ),
        ToolDefinition(
            name="generate_poincare_section",
            description="Record field-line crossings of symmetry-equivalent toroidal planes",
            input_schema={"start_radius": "float", "field_periods": "int", "max_length": "float"},
            units={"R": "m", "Z": "m", "phi": "rad"},
        ),
        ToolDefinition(
            name="analyze_magnetic_flux_surfaces",
            description="Heuristic flux-surface topology analysis from Poincare data",
            input_schema={"poincare": "object"},
            limitations="Statistical heuristic, not a rigorous island proof.",
        ),
        ToolDefinition(
            name="solve_mhd_equilibrium",
            description="Professional solver adapter with honest simplified fallback",
            input_schema={"solver": "auto|desc|vmec|simsopt|simplified"},
            limitations="Simplified fallback is not an MHD equilibrium.",
        ),
        ToolDefinition(
            name="optimize_stellarator_configuration",
            description="Optimize coil parameters with SciPy against a real field objective",
            input_schema={"objective": "str", "algorithm": "str", "max_iterations": "int"},
            limitations="Mathematical demo metric, not fusion performance.",
        ),
        ToolDefinition(
            name="generate_simulation_visualization",
            description="Build interactive Plotly JSON from computed results",
            input_schema={"results": "object"},
        ),
        ToolDefinition(
            name="train_surrogate_model",
            description="Train a polynomial surrogate on solver-generated samples",
            input_schema={},
        ),
        ToolDefinition(
            name="bayesian_optimize_design",
            description="Gaussian-process Bayesian optimization with Expected Improvement on real field evaluations",
            input_schema={"n_initial": "int", "n_iterations": "int", "sample_points": "int"},
            units={"objective": "dimensionless"},
            limitations="Mathematical field-uniformity metric, not fusion performance.",
        ),
        ToolDefinition(
            name="reinforce_design_tuning",
            description="Tabular Q-learning agent that tunes coil parameters with real solver rewards",
            input_schema={"episodes": "int", "horizon": "int", "alpha": "float", "gamma": "float"},
            units={"reward": "dimensionless"},
            limitations="Demonstration RL on a discretized design space.",
        ),
        ToolDefinition(
            name="compare_design_strategies",
            description="Compare Bayesian, RL and initial designs using computed objectives",
            input_schema={"bayesian": "object", "rl": "object"},
        ),
    ]
