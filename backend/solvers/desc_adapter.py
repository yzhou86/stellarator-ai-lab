from __future__ import annotations

from .base_solver import SolverAvailability, detect_module


def desc_availability() -> SolverAvailability:
    return detect_module("desc")


def solve_with_desc(parameters: dict) -> dict:
    """Placeholder for a real DESC run. Never returns fabricated equilibrium data."""
    availability = desc_availability()
    if not availability.available:
        return {
            "status": "unavailable",
            "solver": "DESC",
            "message": "DESC is not installed. No equilibrium data was generated.",
            "install_hint": "pip install desc-opt",
            "parameters": parameters,
        }
    return {
        "status": "adapter_not_implemented",
        "solver": "DESC",
        "message": "DESC is installed but this adapter is not yet implemented; no data generated.",
        "parameters": parameters,
    }
