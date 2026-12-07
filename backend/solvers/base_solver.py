from __future__ import annotations

import importlib.util
from dataclasses import dataclass


@dataclass
class SolverAvailability:
    name: str
    available: bool
    import_name: str | None
    note: str


def detect_module(*names: str) -> SolverAvailability:
    """Detect the first importable module among the given candidate names."""
    found: str | None = None
    for name in names:
        try:
            if importlib.util.find_spec(name) is not None:
                found = name
                break
        except (ImportError, ValueError):
            continue
    candidates = ", ".join(names)
    return SolverAvailability(
        name=names[0],
        available=found is not None,
        import_name=found,
        note=(
            f"Detected via Python module import spec: {found}"
            if found
            else f"Python module not installed (checked: {candidates})"
        ),
    )


def detect_all() -> list[SolverAvailability]:
    return [
        detect_module("desc"),
        detect_module("simsopt"),
        detect_module("vmec", "vmecpp"),
    ]
