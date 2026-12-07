from __future__ import annotations

import importlib.util
from dataclasses import dataclass


@dataclass
class SolverAvailability:
    name: str
    available: bool
    import_name: str | None
    note: str


def detect_module(name: str) -> SolverAvailability:
    try:
        available = importlib.util.find_spec(name) is not None
    except (ImportError, ValueError):
        available = False
    return SolverAvailability(
        name=name,
        available=available,
        import_name=name,
        note="Detected via Python module import spec" if available else "Python module not installed",
    )


def detect_all() -> list[SolverAvailability]:
    return [
        detect_module("desc"),
        detect_module("simsopt"),
        detect_module("vmec"),
    ]
