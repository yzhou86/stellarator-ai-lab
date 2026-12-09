from __future__ import annotations

import numpy as np

from ..physics.magnetic_field_models import CoilSet, build_stellarator_coils
from ..schemas.physics import StellaratorModelParams


def create_stellarator_model(parameters: dict) -> dict:
    """Create a simplified parameterized stellarator geometry."""
    params = StellaratorModelParams(**parameters)
    coil_set = build_stellarator_coils(
        major_radius=params.major_radius,
        minor_radius=params.minor_radius,
        field_periods=params.field_periods,
        coil_count=params.coil_count,
        coil_current=params.coil_current,
        coil_radius_scale=params.coil_radius_scale,
        tilt_amplitude=params.tilt_amplitude,
        segments_per_coil=params.segments_per_coil,
        geometry_type=params.geometry_type,
    )
    return {
        "coil_set": coil_set,
        "geometry": {
            "major_radius_m": params.major_radius,
            "minor_radius_m": params.minor_radius,
            "field_periods": params.field_periods,
            "coil_count": params.coil_count,
            "coil_radius_scale": params.coil_radius_scale,
            "geometry_type": params.geometry_type,
            "coil_circumference_m": float(
                np.linalg.norm(np.diff(coil_set.coils[0].points, axis=0), axis=1).sum()
                + np.linalg.norm(coil_set.coils[0].points[0] - coil_set.coils[0].points[-1])
            ),
        },
        "limitations": (
            "Illustrative simplified coil geometry (helical winding or modular coils). "
            "Not an engineering coil design and not a real stellarator equilibrium."
        ),
        "validation": "Approximate",
    }


__all__ = ["create_stellarator_model", "CoilSet"]
