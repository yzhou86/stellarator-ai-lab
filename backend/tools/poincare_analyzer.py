from __future__ import annotations

import numpy as np
from scipy.integrate import solve_ivp

from ..physics.coordinates import cartesian_to_toroidal
from ..physics.magnetic_field_models import MagneticFieldModel
from ..schemas.physics import PoincareParams


def generate_poincare_section(model: MagneticFieldModel, parameters: dict) -> dict:
    """Record field-line intersections with symmetry-equivalent toroidal planes."""
    params = PoincareParams(**parameters)
    n_periods = model.coil_set.field_periods
    phi0 = np.deg2rad(params.toroidal_plane_deg)
    r0 = model.coil_set.major_radius

    def rhs(_s: float, y: np.ndarray) -> np.ndarray:
        b = model.field_at(y[None, :])[0]
        magnitude = np.linalg.norm(b)
        if magnitude < 1e-8:
            return np.zeros(3)
        return b / magnitude

    def plane_event(_s: float, y: np.ndarray) -> float:
        phi = np.arctan2(y[1], y[0])
        return float(np.sin(n_periods * (phi - phi0) / 2.0))

    def radial_event(_s: float, y: np.ndarray) -> float:
        return float(np.hypot(y[0], y[1]) - (r0 + 4.0 * model.coil_set.minor_radius))

    radial_event.terminal = True
    radial_event.direction = 1.0

    per_line: list[dict] = []
    for line_index, angle_deg in enumerate(params.start_angles_deg):
        angle = np.deg2rad(angle_deg)
        start = np.array(
            [r0 + params.start_radius * np.cos(angle), 0.0, params.start_radius * np.sin(angle)]
        )
        solution = solve_ivp(
            rhs,
            (0.0, params.max_length),
            start,
            method="RK45",
            rtol=2e-7,
            atol=1e-9,
            max_step=params.max_step,
            events=(plane_event, radial_event),
        )
        crossings = solution.y_events[0]
        if len(crossings) < 2:
            per_line.append(
                {"line_id": line_index, "R": [], "Z": [], "phi": [], "arc_length": [], "iota": None}
            )
            continue
        # Drop an event occurring exactly at the initial point.
        crossings = crossings[1:] if len(solution.t_events[0]) and solution.t_events[0][0] < 1e-6 else crossings
        if len(crossings) < 2:
            per_line.append(
                {"line_id": line_index, "R": [], "Z": [], "phi": [], "arc_length": [], "iota": None}
            )
            continue

        radii, phi_values, z_values = cartesian_to_toroidal(crossings)
        phis = np.mod(phi_values, 2 * np.pi)
        toroidal_direction = 1.0 if np.sin(phi_values[1] - phi_values[0]) >= 0 else -1.0
        # Each detected plane is separated by one field period in toroidal angle.
        phi_unwrapped = phi0 + toroidal_direction * (2.0 * np.pi / n_periods) * np.arange(len(radii))
        theta = np.unwrap(np.arctan2(z_values, radii - r0))
        iota = None
        if len(theta) >= 12:
            slope = np.polyfit(phi_unwrapped, theta, 1)[0]
            iota = float(abs(slope))
        per_line.append(
            {
                "line_id": line_index,
                "start_angle_deg": angle_deg,
                "R": radii.tolist(),
                "Z": z_values.tolist(),
                "phi": phis.tolist(),
                "phi_unwrapped": phi_unwrapped.tolist(),
                "arc_length": solution.t_events[0][: len(radii)].tolist(),
                "iota": iota,
                "n_crossings": len(radii),
            }
        )

    all_r = [v for line in per_line for v in line["R"]]
    all_z = [v for line in per_line for v in line["Z"]]
    return {
        "points": per_line,
        "plane_angle_deg": params.toroidal_plane_deg,
        "field_periods": n_periods,
        "crossing_count": len(all_r),
        "radial_range_m": [float(min(all_r, default=0.0)), float(max(all_r, default=0.0))],
        "vertical_range_m": [float(min(all_z, default=0.0)), float(max(all_z, default=0.0))],
        "units": {"R": "m", "Z": "m", "phi": "rad", "arc_length": "m"},
        "method": "adaptive RK45 integration with symmetry-plane event detection",
        "solver_name": model.solver_name,
        "limitations": (
            "Crossing points are recorded on N symmetry-equivalent planes; island/stochastic "
            "classification is heuristic and requires long integration for confirmation."
        ),
    }
