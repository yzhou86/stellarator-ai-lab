"""Numerical verification helpers and result status labels."""

from __future__ import annotations

from enum import Enum

import numpy as np

from .biot_savart import biot_savart_field, circular_coil_axis_field


class VerificationStatus(str, Enum):
    VERIFIED = "Verified"
    UNVERIFIED = "Unverified"
    FAILED = "Failed"
    APPROXIMATE = "Approximate"
    MOCK = "Mock"


def circular_coil_analytic_check(
    radius: float = 0.35,
    current: float = 100_000.0,
    segments: int = 500,
    z_values: np.ndarray | None = None,
) -> dict:
    """Compare discretized Biot-Savart with the analytic on-axis solution."""
    z_values = np.arange(-0.6, 0.61, 0.1) if z_values is None else np.asarray(z_values)
    angles = np.linspace(0, 2 * np.pi, segments, endpoint=False)
    coil = np.stack((radius * np.cos(angles), radius * np.sin(angles), np.zeros(segments)), axis=-1)
    points = np.stack((np.zeros(len(z_values)), np.zeros(len(z_values)), z_values), axis=-1)
    numeric = biot_savart_field(coil, current, points)[:, 2]
    analytic = circular_coil_axis_field(current, radius, z_values)
    relative = float(np.max(np.abs(numeric - analytic) / np.maximum(np.abs(analytic), 1e-30)))
    return {
        "status": VerificationStatus.VERIFIED.value if relative < 0.02 else VerificationStatus.FAILED.value,
        "max_relative_error": relative,
        "analytic_reference": "mu0*I*R^2/(2*(R^2+z^2)^(3/2))",
        "method": f"Biot-Savart with {segments} filament segments",
        "z_values_m": z_values.tolist(),
        "numeric_bz_T": numeric.tolist(),
        "analytic_bz_T": analytic.tolist(),
    }
