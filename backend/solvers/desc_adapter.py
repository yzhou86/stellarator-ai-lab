from __future__ import annotations

from .base_solver import detect_external_solver, run_external_solver


def desc_availability():
    return detect_external_solver("desc", "desc")


def solve_with_desc(parameters: dict, model_params: dict | None = None) -> dict:
    """Run a real DESC fixed-boundary equilibrium in the dedicated MHD Python."""
    availability = desc_availability()
    if not availability.available:
        return {
            "status": "unavailable",
            "solver": "DESC",
            "message": "DESC is not installed in the dedicated MHD Python environment.",
            "install_hint": "Run scripts/setup_mhd_env.sh",
            "parameters": parameters,
        }
    return run_external_solver(
        {
            "solver": "desc",
            "equilibrium_params": parameters,
            "model_params": model_params or {},
        }
    )
