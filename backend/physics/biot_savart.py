"""Vectorized Biot-Savart integration for discrete filamentary coils.

B(r) = mu0 * I / (4*pi) * sum_i ( dl_i x (r - r_i) ) / |r - r_i|^3
"""

from __future__ import annotations

import numpy as np

from .constants import VACUUM_PERMEABILITY

CHUNK_POINTS = 192
CHUNK_SEGMENTS = 512


def biot_savart_field(
    coil_points: np.ndarray,
    current: float,
    field_points: np.ndarray,
    regularization: float = 0.0,
) -> np.ndarray:
    """Compute magnetic field [T] produced by one closed coil at given points [m].

    Parameters
    ----------
    coil_points : (N, 3) ordered points on a closed filament.
    current : coil current in amperes.
    field_points : (M, 3) evaluation points.
    regularization : small softening length [m] to avoid singularities, 0 by default.
    """
    coil = np.asarray(coil_points, dtype=float)
    points = np.atleast_2d(np.asarray(field_points, dtype=float))
    if coil.ndim != 2 or coil.shape[1] != 3 or len(coil) < 4:
        raise ValueError("coil_points must have shape (N>=4, 3)")
    if points.shape[1] != 3:
        raise ValueError("field_points must have shape (M, 3)")

    dl = np.roll(coil, -1, axis=0) - coil
    prefactor = VACUUM_PERMEABILITY * float(current) / (4.0 * np.pi)
    reg2 = float(regularization) ** 2
    result = np.zeros_like(points)

    for point_start in range(0, len(points), CHUNK_POINTS):
        p = points[point_start : point_start + CHUNK_POINTS]
        acc = np.zeros_like(p)
        for seg_start in range(0, len(coil), CHUNK_SEGMENTS):
            seg = dl[seg_start : seg_start + CHUNK_SEGMENTS]
            src = coil[seg_start : seg_start + CHUNK_SEGMENTS]
            d = p[:, None, :] - src[None, :, :]
            r2 = np.einsum("mnk,mnk->mn", d, d) + reg2
            inv_r3 = r2 ** (-1.5)
            cross = np.cross(seg[None, :, :], d)
            acc += prefactor * np.einsum("mn,mnk->mk", inv_r3, cross)
        result[point_start : point_start + CHUNK_POINTS] = acc
    return result


def biot_savart_from_segments(
    source_points: np.ndarray,
    segments: np.ndarray,
    currents: np.ndarray,
    field_points: np.ndarray,
    regularization: float = 0.0,
) -> np.ndarray:
    """Sum Biot-Savart contributions from many independently current-carrying segments."""
    src = np.asarray(source_points, dtype=float)
    dl = np.asarray(segments, dtype=float)
    currents = np.asarray(currents, dtype=float)
    points = np.atleast_2d(np.asarray(field_points, dtype=float))
    prefactor = VACUUM_PERMEABILITY / (4.0 * np.pi)
    weighted = prefactor * currents
    reg2 = float(regularization) ** 2
    result = np.zeros_like(points)

    for point_start in range(0, len(points), CHUNK_POINTS):
        p = points[point_start : point_start + CHUNK_POINTS]
        acc = np.zeros_like(p)
        for seg_start in range(0, len(src), CHUNK_SEGMENTS):
            seg = dl[seg_start : seg_start + CHUNK_SEGMENTS]
            d = p[:, None, :] - src[None, seg_start : seg_start + CHUNK_SEGMENTS, :]
            r2 = np.einsum("mnk,mnk->mn", d, d) + reg2
            inv_r3 = r2 ** (-1.5)
            cross = np.cross(seg[None, :, :], d)
            acc += np.einsum("mn,n,mnk->mk", inv_r3, weighted[seg_start : seg_start + CHUNK_SEGMENTS], cross)
        result[point_start : point_start + CHUNK_POINTS] = acc
    return result


def circular_coil_axis_field(current: float, radius: float, z: np.ndarray | float) -> np.ndarray:
    """Analytic on-axis field of a circular loop: Bz = mu0 I R^2 / (2 (R^2+z^2)^(3/2))."""
    z = np.asarray(z, dtype=float)
    return VACUUM_PERMEABILITY * current * radius**2 / (2.0 * (radius**2 + z**2) ** 1.5)
