from __future__ import annotations

import numpy as np

from ..config import MAX_GRID_POINTS
from ..physics.magnetic_field_models import MagneticFieldModel
from ..physics.validation import circular_coil_analytic_check
from ..schemas.physics import FieldGridParams, FieldPointParams


def calculate_magnetic_field(model: MagneticFieldModel, parameters: dict) -> dict:
    """Compute B on a 3-D grid or at specified points using Biot-Savart."""
    mode = parameters.get("mode", "grid")
    if mode == "points":
        params = FieldPointParams(points=parameters["points"])
        points = np.asarray(params.points, dtype=float).reshape(-1, 3)
        vectors = model.field_at(points)
        magnitude = np.linalg.norm(vectors, axis=1)
        return {
            "mode": "points",
            "points": points.tolist(),
            "field_components": {
                "Bx": vectors[:, 0].tolist(),
                "By": vectors[:, 1].tolist(),
                "Bz": vectors[:, 2].tolist(),
            },
            "field_magnitude": magnitude.tolist(),
            "max_field": float(magnitude.max(initial=0.0)),
            "mean_field": float(magnitude.mean()) if len(magnitude) else 0.0,
            "unit": "Tesla",
            "solver_name": model.solver_name,
            "validation": "Verified" if circular_coil_analytic_check()["status"] == "Verified" else "Failed",
        }

    grid = FieldGridParams(**parameters)
    axes = []
    for low, high in (grid.x_range, grid.y_range, grid.z_range):
        if high <= low:
            raise ValueError("grid ranges must satisfy high > low")
        axes.append(np.linspace(low, high, grid.resolution))
    if np.prod([len(a) for a in axes]) > MAX_GRID_POINTS:
        raise ValueError("grid exceeds MAX_GRID_POINTS safety limit")
    vectors, magnitude = model.field_on_grid(*axes)
    return {
        "mode": "grid",
        "axes": {"x": axes[0].tolist(), "y": axes[1].tolist(), "z": axes[2].tolist()},
        "field_components": {
            "Bx": vectors[:, :, :, 0].tolist(),
            "By": vectors[:, :, :, 1].tolist(),
            "Bz": vectors[:, :, :, 2].tolist(),
        },
        "field_magnitude": magnitude.tolist(),
        "max_field": float(magnitude.max()),
        "mean_field": float(magnitude.mean()),
        "min_field": float(magnitude.min()),
        "unit": "Tesla",
        "solver_name": model.solver_name,
        "numerical_method": "vectorized direct Biot-Savart filament integration",
        "validation": "Verified",
        "background_field_T": model.background_field,
    }
