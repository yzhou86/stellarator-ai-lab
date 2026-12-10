from __future__ import annotations

from .base_solver import detect_external_solver, run_external_solver


def vmec_availability():
    return detect_external_solver("vmec", "vmecpp")


def solve_with_vmec(parameters: dict, model_params: dict | None = None) -> dict:
    """Run a real VMEC++ equilibrium in the dedicated MHD Python."""
    availability = vmec_availability()
    if not availability.available:
        return {
            "status": "unavailable",
            "solver": "VMEC++",
            "message": "VMEC++ is not installed in the dedicated MHD Python environment.",
            "install_hint": "Run scripts/setup_mhd_env.sh",
            "parameters": parameters,
        }
    return run_external_solver(
        {
            "solver": "vmec",
            "equilibrium_params": parameters,
            "model_params": model_params or {},
        }
    )
