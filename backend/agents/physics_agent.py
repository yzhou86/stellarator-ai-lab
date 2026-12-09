from __future__ import annotations

import re

from pydantic import ValidationError

from ..schemas.physics import StellaratorModelParams
from . import llm
from .state import AgentState

TASK_PATTERNS = {
    "model": r"模型|model|创建|create|几何|geometry",
    "field": r"磁场|magnetic field|biot|field calculation|计算",
    "trace": r"磁力线|field line|trace|追踪|积分",
    "poincare": r"poincar|截面|section",
    "equilibrium": r"mhd|平衡|equilibrium|desc|vmec",
    "optimize": r"优化|optimiz",
    "surrogate": r"代理模型|surrogate|机器学习|machine learning|ai\s*科学计算",
    "bayesian": r"贝叶斯|bayesian|高斯过程|\bgp\b",
    "rl": r"强化学习|reinforcement|q.learning|bandit|\brl\b",
    "auto_design": r"自动.{0,4}(设计|调参|寻优)|最佳磁场|智能设计|auto.?design",
}


def understand_intent(state: AgentState) -> dict:
    prompt = state.request.prompt.lower()
    detected = [name for name, pattern in TASK_PATTERNS.items() if re.search(pattern, prompt)]
    if not detected:
        detected = ["model", "field", "trace", "poincare"]

    if "auto_design" in detected:
        detected = list(dict.fromkeys(detected + ["bayesian", "rl"]))
        detected = [task for task in detected if task != "auto_design"]

    if state.request.tasks:
        detected = list(dict.fromkeys(state.request.tasks + detected))

    def find_number(label: str, default: float) -> float:
        patterns = [
            rf"(?:{label})\s*[=:：]\s*([0-9]+(?:\.[0-9]+)?)",
            rf"([0-9]+(?:\.[0-9]+)?)\s*(?:m|米)?\s*(?:{label})",
        ]
        for pattern in patterns:
            match = re.search(pattern, prompt, flags=re.IGNORECASE)
            if match:
                return float(match.group(1))
        return default

    base = state.request.model_params
    overrides = {
        "major_radius": find_number("major[ _-]?radius|大半径", base.major_radius),
        "minor_radius": find_number("minor[ _-]?radius|小半径", base.minor_radius),
        "field_periods": int(find_number("field[ _-]?periods?|场周期", base.field_periods)),
        "coil_count": int(find_number("coil[ _-]?count|线圈数", base.coil_count)),
    }
    llm_used = False
    if llm.available() and state.request.prompt.strip():
        suggestion = llm.structured_intent(state.request.prompt, list(TASK_PATTERNS))
        if suggestion:
            valid_tasks = [t for t in suggestion.get("tasks", []) if t in TASK_PATTERNS]
            if not state.request.tasks and valid_tasks:
                detected = list(dict.fromkeys(valid_tasks))
            for key in ("major_radius", "minor_radius", "field_periods", "coil_count"):
                value = suggestion.get(key)
                if isinstance(value, (int, float)) and not isinstance(value, bool):
                    candidate = dict(overrides)
                    candidate[key] = value
                    try:
                        StellaratorModelParams(**(base.model_dump() | candidate))
                        overrides[key] = value
                        llm_used = True
                    except ValidationError:
                        continue
            if valid_tasks:
                llm_used = True

    parameters = StellaratorModelParams(**(base.model_dump() | overrides)).model_dump()
    return {
        "tasks": detected,
        "confidence": 0.98 if llm_used else (0.93 if state.request.prompt else 1.0),
        "parameters": parameters,
        "physics_object": "stellarator magnetic field configuration",
        "planner": (
            f"LLM-assisted intent parsing ({llm.model_name()}) + Pydantic validation"
            if llm_used
            else "deterministic keyword intent parser"
        ),
        "llm_used": llm_used,
    }


def validate_physics(state: AgentState) -> dict:
    params = state.intent["parameters"]
    coil_set_valid = params["coil_count"] >= params["field_periods"]
    return {
        "model_type": "simplified_helical_winding_with_toroidal_background",
        "solver_name": "DirectBiotSavart+ToroidalBackground",
        "parameters": params,
        "units": {"length": "m", "current": "A", "magnetic_field": "T"},
        "equations": [
            "B(r) = mu0*I/(4*pi) * sum_i dl_i x (r - r_i) / |r - r_i|^3",
            "dr/ds = B(r) / |B(r)|",
        ],
        "checks": {
            "coil_count_compatible_with_field_periods": coil_set_valid,
            "positive_lengths": params["major_radius"] > 0 and params["minor_radius"] > 0,
            "within_safety_limits": params["coil_count"] <= 32 and params["segments_per_coil"] <= 1200,
        },
        "limitations": (
            "The toroidal background field and modular coil geometry are teaching-level "
            "approximations, not a self-consistent stellarator equilibrium."
        ),
        "validation": "Approximate",
    }
