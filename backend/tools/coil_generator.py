from __future__ import annotations

import numpy as np

from ..physics.magnetic_field_models import CoilSet


def generate_magnetic_coils(coil_set: CoilSet) -> dict:
    """Export coil centerlines, currents and geometric metadata."""
    centerlines = [c.points.tolist() for c in coil_set.coils]
    centers = np.array([c.points.mean(axis=0) for c in coil_set.coils])
    return {
        "coil_count": len(coil_set.coils),
        "coil_type": coil_set.geometry_type,
        "centerlines": centerlines,
        "centers": centers.tolist(),
        "currents_A": [c.current for c in coil_set.coils],
        "tilts_rad": [float(c.metadata.get("tilt", 0.0)) for c in coil_set.coils],
        "units": {"coordinates": "m", "current": "A", "tilt": "rad"},
        "is_engineering_design": False,
    }
