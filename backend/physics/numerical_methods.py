"""Numerical integration helpers for magnetic field lines."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from scipy.integrate import solve_ivp

from ..config import MAX_FIELD_LINE_LENGTH
from .magnetic_field_models import MagneticFieldModel


@dataclass
class IntegrationResult:
    points: np.ndarray
    b_magnitude: np.ndarray
    success: bool
    status: str
    n_steps: int
    message: str


def trace_field_line(
    start: np.ndarray | list[float],
    model: MagneticFieldModel,
    max_length: float = 160.0,
    max_step: float = 0.08,
    rtol: float = 1e-7,
    atol: float = 1e-9,
    method: str = "RK45",
    min_field: float = 1e-8,
    domain_radius: float | None = None,
) -> IntegrationResult:
    """Integrate dr/ds = B/|B| with adaptive Runge-Kutta.

    ``s`` is arc length [m]. Integration stops at max length, in a near-zero
    field region, outside the computational domain, or on solver failure.
    """
    start = np.asarray(start, dtype=float).ravel()
    if start.shape != (3,):
        raise ValueError("start position must contain exactly 3 coordinates")
    max_length = float(min(max(1e-3, max_length), MAX_FIELD_LINE_LENGTH))

    domain = domain_radius or (model.coil_set.major_radius + 3.5 * model.coil_set.minor_radius)
    low_field_triggered = False
    outside_triggered = False

    def rhs(_s: float, y: np.ndarray) -> np.ndarray:
        nonlocal low_field_triggered, outside_triggered
        b = model.field_at(y[None, :])[0]
        magnitude = np.linalg.norm(b)
        if magnitude < min_field:
            low_field_triggered = True
            return np.zeros(3)
        if np.hypot(y[0], y[1]) > domain or abs(y[2]) > domain:
            outside_triggered = True
        return b / magnitude

    solution = solve_ivp(
        rhs,
        (0.0, max_length),
        start,
        method=method,
        rtol=rtol,
        atol=atol,
        max_step=max_step,
        dense_output=False,
    )
    points = solution.y.T
    b_magnitude = np.linalg.norm(model.field_at(points), axis=1)
    if not solution.success:
        status = "integration_failure"
    elif low_field_triggered:
        status = "low_field"
    elif outside_triggered:
        status = "out_of_domain"
    else:
        status = "max_length_reached"
    return IntegrationResult(
        points=points,
        b_magnitude=b_magnitude,
        success=bool(solution.success),
        status=status,
        n_steps=int(len(solution.t) - 1),
        message=solution.message or status,
    )
