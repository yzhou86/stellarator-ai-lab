from __future__ import annotations

from .base_solver import SolverAvailability, detect_module


def simsopt_availability() -> SolverAvailability:
    return detect_module("simsopt")


def solve_with_simsopt(parameters: dict) -> dict:
    availability = simsopt_availability()
    if not availability.available:
        return {
            "status": "unavailable",
            "solver": "SIMSOPT",
            "message": "SIMSOPT is not installed. No optimization result was generated.",
            "install_hint": "pip install simsopt",
            "parameters": parameters,
        }
    return {
        "status": "adapter_not_implemented",
        "solver": "SIMSOPT",
        "message": "SIMSOPT is installed but this adapter is not yet implemented; no data generated.",
        "parameters": parameters,
    }
