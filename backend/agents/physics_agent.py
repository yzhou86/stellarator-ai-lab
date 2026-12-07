from __future__ import annotations

import re

from ..schemas.physics import StellaratorModelParams
from .state import AgentState

TASK_PATTERNS = {
    "model": r"模型|model|创建|create|几何|geometry",
    "field": r"磁场|magnetic field|biot|field calculation|计算",
    "trace": r"磁力线|field line|trace|追踪|积分",
    "poincare": r"poincar|截面|section",
    "equilibrium": r"mhd|平衡|equilibrium|desc|vmec",
    "optimize": r"优化|optimiz",
    "surrogate": r"代理模型|surrogate|机器学习|machine learning|ai\s*科学计算",
}


def understand_intent(state: AgentState) -> dict:
    prompt = state.request.prompt.lower()
    detected = [name for name, pattern in TASK_PATTERNS.items() if re.search(pattern, prompt)]
    if not detected:
        detected = ["model", "field", "trace", "poincare"]

    if state.request.tasks:
        detected = list(dict.fromkeys(state.request.tasks + detected))

    def find_number(label: str, default: float) -> float:
        patterns = [
            rf"{label}\s*[=:：]\s*([0-9]+(?:\.[0-9]+)?)",
            rf"([0-9]+(?:\.[0-9]+)?)\s*(?:m|米)?\s*{label}",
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
    parameters = StellaratorModelParams(**(base.model_dump() | overrides)).model_dump()
    return {
        "tasks": detected,
        "confidence": 0.93 if state.request.prompt else 1.0,
        "parameters": parameters,
        "physics_object": "stellarator magnetic field configuration",
        "planner": "deterministic keyword intent parser (LLM optional for explanation only)",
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
