from __future__ import annotations

import importlib.util
import json
import os
import subprocess
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path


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


REPO_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_MHD_PYTHON = REPO_ROOT / ".venv-mhd" / "bin" / "python"
RUNNER_PATH = Path(__file__).with_name("mhd_runner.py")


def mhd_python() -> str:
    """Return the dedicated interpreter used for professional MHD solvers."""
    return os.environ.get("STELLARATOR_MHD_PYTHON") or str(DEFAULT_MHD_PYTHON)


@lru_cache(maxsize=8)
def detect_external_solver(solver_name: str, module_name: str) -> SolverAvailability:
    """Detect a solver module inside the dedicated MHD Python environment."""
    python = mhd_python()
    if not Path(python).exists():
        return SolverAvailability(
            name=solver_name,
            available=False,
            import_name=None,
            note=f"Dedicated MHD Python not found: {python}",
        )
    try:
        proc = subprocess.run(
            [python, "-c", f"import {module_name}"],
            capture_output=True,
            text=True,
            timeout=15,
            check=False,
        )
    except (OSError, subprocess.SubprocessError) as exc:
        return SolverAvailability(
            name=solver_name,
            available=False,
            import_name=None,
            note=f"Failed to inspect {python}: {exc}",
        )
    available = proc.returncode == 0
    detail = proc.stderr.strip().splitlines()[-1] if proc.stderr.strip() else ""
    return SolverAvailability(
        name=solver_name,
        available=available,
        import_name=module_name if available else None,
        note=(
            f"Detected {module_name} in dedicated MHD Python: {python}"
            if available
            else f"Module {module_name} is not importable in {python}"
            + (f" ({detail})" if detail else "")
        ),
    )


def run_external_solver(payload: dict, timeout: int = 300) -> dict:
    """Execute the professional solver runner and return its JSON result."""
    solver = payload.get("solver", "unknown")
    python = mhd_python()
    if not Path(python).exists():
        return {
            "status": "solver_unavailable",
            "solver": solver,
            "message": f"Dedicated MHD Python not found: {python}",
        }
    try:
        proc = subprocess.run(
            [python, str(RUNNER_PATH)],
            input=json.dumps(payload),
            capture_output=True,
            text=True,
            timeout=timeout,
            check=False,
        )
    except subprocess.TimeoutExpired:
        return {
            "status": "solver_timeout",
            "solver": solver,
            "message": f"{solver} exceeded the {timeout}s time limit.",
        }
    except (OSError, subprocess.SubprocessError) as exc:
        return {
            "status": "solver_error",
            "solver": solver,
            "message": f"Failed to launch {solver}: {exc}",
        }
    if proc.returncode != 0:
        return {
            "status": "solver_error",
            "solver": solver,
            "message": f"{solver} runner exited with code {proc.returncode}.",
            "stderr": proc.stderr[-2000:],
        }
    try:
        return json.loads(proc.stdout)
    except json.JSONDecodeError as exc:
        return {
            "status": "solver_error",
            "solver": solver,
            "message": f"Invalid JSON from {solver} runner: {exc}",
            "stdout": proc.stdout[-1000:],
            "stderr": proc.stderr[-1000:],
        }


def detect_all() -> list[SolverAvailability]:
    return [
        detect_external_solver("desc", "desc"),
        detect_external_solver("simsopt", "simsopt"),
        detect_external_solver("vmec", "vmecpp"),
    ]
