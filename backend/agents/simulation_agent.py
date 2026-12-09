from __future__ import annotations

from .state import AgentState

TOOL_ORDER = [
    ("model", "create_stellarator_model"),
    ("coils", "generate_magnetic_coils"),
    ("field", "calculate_magnetic_field"),
    ("trace", "trace_magnetic_field_lines"),
    ("poincare", "generate_poincare_section"),
    ("flux", "analyze_magnetic_flux_surfaces"),
    ("equilibrium", "solve_mhd_equilibrium"),
    ("optimize", "optimize_stellarator_configuration"),
    ("surrogate", "train_surrogate_model"),
    ("bayesian", "bayesian_optimize_design"),
    ("rl", "reinforce_design_tuning"),
    ("compare", "compare_design_strategies"),
]


def plan_simulation(state: AgentState) -> list[dict]:
    tasks = set(state.intent["tasks"])
    if "field" in tasks or "trace" in tasks or "poincare" in tasks:
        tasks.update({"model", "coils", "field"})
    if "poincare" in tasks:
        tasks.add("trace")
    if "flux" in tasks or "equilibrium" in tasks:
        tasks.add("poincare")
    if "bayesian" in tasks or "rl" in tasks:
        tasks.update({"model", "coils"})
    if "bayesian" in tasks and "rl" in tasks:
        tasks.add("compare")

    body = state.request
    trace_default = {
        "start_points": [],
        "max_length": 100.0,
        "max_step": 0.12,
        "rtol": 1e-7,
        "atol": 1e-9,
        "method": "RK45",
    }
    poincare_default = {
        "start_radius": 0.09,
        "start_angles_deg": [0, 45, 90, 135, 180, 225],
        "toroidal_plane_deg": 0.0,
        "max_length": 240.0,
        "max_step": 0.15,
    }
    parameter_map = {
        "model": state.intent["parameters"],
        "coils": {},
        "field": body.grid_params.model_dump(),
        "trace": (body.trace_params.model_dump() if body.trace_params else trace_default),
        "poincare": (body.poincare_params.model_dump() if body.poincare_params else poincare_default),
        "flux": {},
        "equilibrium": (body.equilibrium_params.model_dump() if body.equilibrium_params else {"solver": "auto", "pressure_profile": 0.0, "n_flux_surfaces": 5}),
        "optimize": (body.optimization_params.model_dump() if body.optimization_params else {"objective": "field_uniformity", "algorithm": "differential_evolution", "max_iterations": 10, "sample_points": 20}),
        "surrogate": {},
        "bayesian": (body.bayesian_params.model_dump() if body.bayesian_params else {}),
        "rl": (body.rl_params.model_dump() if body.rl_params else {}),
        "compare": {},
    }
    plan = []
    for task, tool_name in TOOL_ORDER:
        if task in tasks:
            plan.append({"step": len(plan) + 1, "task": task, "tool": tool_name, "parameters": parameter_map[task]})
    return plan
