from __future__ import annotations

import numpy as np

from ..physics.magnetic_field_models import MagneticFieldModel
from ..physics.numerical_methods import trace_field_line
from ..schemas.physics import TraceParams


def trace_magnetic_field_lines(model: MagneticFieldModel, parameters: dict) -> dict:
    """Trace field lines by adaptive RK integration of dr/ds = B/|B|."""
    params = TraceParams(**parameters)
    r0 = model.coil_set.major_radius
    starts = np.asarray(params.start_points, dtype=float)
    if starts.size == 0:
        offsets = [(0.06, 0.0), (0.12, 0.0), (0.0, 0.06), (0.0, 0.12)]
        starts = np.array([[r0 + dr, 0.0, dz] for dr, dz in offsets])

    lines = []
    for index, start in enumerate(starts):
        result = trace_field_line(
            start,
            model,
            max_length=params.max_length,
            max_step=params.max_step,
            rtol=params.rtol,
            atol=params.atol,
            method=params.method,
        )
        stride = max(1, len(result.points) // 1200)
        lines.append(
            {
                "line_id": index,
                "start_point": start.tolist(),
                "points": result.points[::stride].tolist(),
                "b_magnitude_T": result.b_magnitude[::stride].tolist(),
                "n_steps": result.n_steps,
                "status": result.status,
                "success": result.success,
                "message": result.message,
            }
        )
    return {
        "lines": lines,
        "line_count": len(lines),
        "equation": "dr/ds = B(r)/|B(r)|",
        "integrator": params.method,
        "max_length_m": params.max_length,
        "rtol": params.rtol,
        "atol": params.atol,
        "units": {"coordinates": "m", "b_magnitude": "T", "s": "m"},
        "solver_name": model.solver_name,
    }
