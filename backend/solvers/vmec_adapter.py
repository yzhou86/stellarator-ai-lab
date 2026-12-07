from __future__ import annotations

from .base_solver import SolverAvailability, detect_module


def vmec_availability() -> SolverAvailability:
    return detect_module("vmec", "vmecpp")


def solve_with_vmec(parameters: dict) -> dict:
    availability = vmec_availability()
    if not availability.available:
        return {
            "status": "unavailable",
            "solver": "VMEC++",
            "message": "VMEC++ Python module is not installed. No equilibrium data was generated.",
            "install_hint": "Install VMEC++ and its Python bindings",
            "parameters": parameters,
        }
    return {
        "status": "adapter_not_implemented",
        "solver": "VMEC++",
        "message": "VMEC++ is installed but this adapter is not yet implemented; no data generated.",
        "parameters": parameters,
    }
