from __future__ import annotations

from datetime import datetime

from ..storage import experiment_repository
from .state import AgentState

PARAM_KEYS = (
    "major_radius",
    "minor_radius",
    "field_periods",
    "coil_count",
    "coil_current",
    "tilt_amplitude",
    "coil_radius_scale",
)
PARAM_SCALE = {
    "major_radius": 1.0,
    "minor_radius": 0.2,
    "field_periods": 5.0,
    "coil_count": 10.0,
    "coil_current": 50_000.0,
    "tilt_amplitude": 0.5,
    "coil_radius_scale": 1.0,
}


def _similarity(requested: dict, candidate: dict, task_overlap: float) -> float:
    distances = []
    for key in PARAM_KEYS:
        if key not in requested or key not in candidate:
            continue
        scale = PARAM_SCALE.get(key, 1.0)
        distances.append(abs(float(requested[key]) - float(candidate[key])) / max(scale, 1e-9))
    geometry = 1.0 / (1.0 + (sum(distances) / max(len(distances), 1)))
    return round(0.75 * geometry + 0.25 * task_overlap, 4)


def _lesson(summary: dict, status: str) -> str:
    if status != "completed":
        return "历史任务失败，避免重复相同参数组合。"
    verification = summary.get("verification", "")
    metrics = summary.get("metrics", {})
    eq = metrics.get("equilibrium", {})
    if eq.get("is_mhd_equilibrium"):
        return f"历史任务使用 {eq.get('solver')} 得到真实 MHD 平衡，可作为求解器选择参考。"
    design = metrics.get("design_recommendation", {})
    if design.get("recommended_strategy"):
        return (
            f"历史最优策略为 {design['recommended_strategy']}，"
            f"目标 {design.get('recommended_objective')}。"
        )
    return f"历史验证状态：{verification or '未知'}。"


def recall_experiments(state: AgentState, limit: int = 3) -> list[dict]:
    """Retrieve similar past experiments as planning memory."""
    requested = state.intent.get("parameters", {})
    tasks = set(state.intent.get("tasks", []))
    rows = experiment_repository.list_experiments(limit=50)
    candidates = []
    for row in rows:
        if row.simulation_id == state.simulation_id:
            continue
        full = experiment_repository.get_experiment_result(row.simulation_id)
        if not full:
            continue
        params = (full.get("physics_model") or {}).get("parameters") or row.summary.get("parameters") or {}
        prior_tasks = set((full.get("intent") or {}).get("tasks", []))
        overlap = len(tasks & prior_tasks) / max(len(tasks | prior_tasks), 1)
        candidates.append(
            {
                "simulation_id": row.simulation_id,
                "created_at": row.created_at.isoformat() if isinstance(row.created_at, datetime) else str(row.created_at),
                "prompt": row.prompt,
                "similarity": _similarity(requested, params, overlap),
                "parameters": {key: params.get(key) for key in PARAM_KEYS if key in params},
                "verification": (full.get("analysis") or {}).get("verification", ""),
                "lesson": _lesson(row.summary, row.status),
            }
        )
    candidates.sort(key=lambda item: item["similarity"], reverse=True)
    return candidates[:limit]
