"""Coordinate conversions: Cartesian <-> cylindrical torus coordinates."""

from __future__ import annotations

import numpy as np


def cartesian_to_toroidal(points: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    points = np.asarray(points, dtype=float)
    r = np.hypot(points[..., 0], points[..., 1])
    phi = np.arctan2(points[..., 1], points[..., 0])
    return r, phi, points[..., 2]


def toroidal_to_cartesian(r: np.ndarray, phi: np.ndarray, z: np.ndarray) -> np.ndarray:
    return np.stack((r * np.cos(phi), r * np.sin(phi), z), axis=-1)


def wrap_angle(phi: np.ndarray | float) -> np.ndarray | float:
    return (np.asarray(phi) + np.pi) % (2.0 * np.pi) - np.pi


def unwrap_angle(phi: np.ndarray) -> np.ndarray:
    return np.unwrap(np.asarray(phi, dtype=float))
