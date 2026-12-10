from __future__ import annotations

from .base_solver import detect_external_solver, run_external_solver


def simsopt_availability():
    return detect_external_solver("simsopt", "simsopt")


def solve_with_simsopt(parameters: dict, model_params: dict | None = None) -> dict:
    """Run a real SIMSOPT Biot-Savart field calculation in the dedicated MHD Python."""
    availability = simsopt_availability()
    if not availability.available:
        return {
            "status": "unavailable",
            "solver": "SIMSOPT",
            "message": "SIMSOPT is not installed in the dedicated MHD Python environment.",
            "install_hint": "Run scripts/setup_mhd_env.sh",
            "parameters": parameters,
        }
    return run_external_solver(
        {
            "solver": "simsopt",
            "equilibrium_params": parameters,
            "model_params": model_params or {},
        }
    )
