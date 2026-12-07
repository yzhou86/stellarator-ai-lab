from __future__ import annotations

import numpy as np

from ..physics.validation import VerificationStatus
from ..schemas.physics import StellaratorModelParams


def analyze_magnetic_flux_surfaces(poincare: dict, model_params: StellaratorModelParams) -> dict:
    """Heuristic analysis of nested surfaces / islands using Poincare data."""
    minor = model_params.minor_radius
    lines = []
    for line in poincare["points"]:
        radii = np.asarray(line["R"], dtype=float)
        z_values = np.asarray(line["Z"], dtype=float)
        if len(radii) < 12:
            lines.append({"line_id": line["line_id"], "classification": "insufficient_data", "n_crossings": len(radii)})
            continue
        radial_spread = float(np.std(radii))
        mid_radius = float(np.mean(radii))
        sorted_r = np.sort(radii)
        gaps = np.diff(sorted_r)
        largest_gap = float(gaps.max(initial=0.0))
        split = int(np.argmax(gaps)) + 1
        has_two_populations = (
            largest_gap > 0.12 * minor and split >= 0.15 * len(radii) and len(radii) - split >= 0.15 * len(radii)
        )
        if radial_spread > 0.4 * minor:
            classification = "possible_stochastic_region"
        elif has_two_populations:
            classification = "possible_magnetic_island"
        elif radial_spread < 0.12 * minor:
            classification = "nested_flux_surface_candidate"
        else:
            classification = "weakly_nested_or_deformed_surface"
        lines.append(
            {
                "line_id": line["line_id"],
                "classification": classification,
                "mean_radius_m": mid_radius,
                "radial_std_m": radial_spread,
                "largest_radial_gap_m": largest_gap,
                "z_std_m": float(np.std(z_values)),
                "n_crossings": len(radii),
                "iota": line.get("iota"),
            }
        )

    iotas = [line["iota"] for line in lines if line.get("iota") is not None]
    return {
        "per_line": lines,
        "mean_rotational_transform": float(np.mean(iotas)) if iotas else None,
        "magnetic_axis_estimate": {
            "R_m": model_params.major_radius,
            "Z_m": 0.0,
            "basis": "geometric center of simplified coil set; not a computed MHD magnetic axis",
        },
        "verification": VerificationStatus.APPROXIMATE.value,
        "method": "Poincare crossing statistics + radial gap heuristic",
        "limitations": (
            "This is a first-order topology indicator, not a proof of magnetic islands or "
            "flux-surface destruction. Confirm with long field-line integration and a "
            "professional equilibrium solver."
        ),
    }
