"""Simplified stellarator magnetic field model.

The coil geometry is an illustrative modular-coil approximation, NOT an
engineering coil design. Physical results are computed from the Biot-Savart
law plus an optional analytic toroidal background field.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

import numpy as np

from ..config import MAX_COIL_SEGMENTS
from .biot_savart import biot_savart_from_segments
from .coordinates import cartesian_to_toroidal


@dataclass
class Coil:
    name: str
    points: np.ndarray
    current: float
    geometry: str = "simplified_modular"
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass
class CoilSet:
    coils: list[Coil]
    major_radius: float
    minor_radius: float
    field_periods: int
    geometry_type: str
    parameters: dict[str, Any]

    @property
    def total_current(self) -> float:
        return float(sum(abs(c.current) for c in self.coils))


@dataclass
class MagneticFieldModel:
    coil_set: CoilSet
    background_field: float = 0.5
    regularization: float = 0.0
    solver_name: str = "DirectBiotSavart+ToroidalBackground"
    model_type: str = "simplified_helical_winding_stellarator"
    _segments: tuple[np.ndarray, np.ndarray, np.ndarray] | None = field(
        default=None, init=False, repr=False
    )

    def _build_segments(self) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        sources, differences, currents = [], [], []
        for coil in self.coil_set.coils:
            sources.append(coil.points)
            differences.append(np.roll(coil.points, -1, axis=0) - coil.points)
            currents.append(np.full(len(coil.points), coil.current))
        if not sources:
            empty = np.empty((0, 3))
            return empty, empty, np.empty(0)
        return (
            np.concatenate(sources),
            np.concatenate(differences),
            np.concatenate(currents),
        )

    def field_at(self, points: np.ndarray) -> np.ndarray:
        points = np.atleast_2d(np.asarray(points, dtype=float))
        if self._segments is None:
            self._segments = self._build_segments()
        sources, differences, currents = self._segments
        total = np.zeros_like(points)
        if len(sources):
            total = biot_savart_from_segments(
                sources, differences, currents, points, regularization=self.regularization
            )
        if self.background_field:
            r, phi, _ = cartesian_to_toroidal(points)
            safe_r = np.maximum(r, 1e-6)
            b_phi = self.background_field * self.coil_set.major_radius / safe_r
            total += np.stack((-b_phi * np.sin(phi), b_phi * np.cos(phi), np.zeros_like(r)), axis=-1)
        return total

    def field_on_grid(
        self,
        x: np.ndarray,
        y: np.ndarray,
        z: np.ndarray,
    ) -> tuple[np.ndarray, np.ndarray]:
        xx, yy, zz = np.meshgrid(x, y, z, indexing="ij")
        points = np.stack((xx.ravel(), yy.ravel(), zz.ravel()), axis=-1)
        vectors = self.field_at(points)
        return vectors.reshape(xx.shape + (3,)), np.linalg.norm(vectors, axis=1).reshape(xx.shape)


def build_stellarator_coils(
    major_radius: float = 1.0,
    minor_radius: float = 0.2,
    field_periods: int = 5,
    coil_count: int = 10,
    coil_current: float = 50_000.0,
    coil_radius_scale: float = 1.8,
    tilt_amplitude: float = 0.42,
    segments_per_coil: int = 160,
    geometry_type: str = "helical_winding",
) -> CoilSet:
    """Generate simplified stellarator coils.

    Default ``helical_winding``: continuous helical filaments winding N times
    poloidally per toroidal turn. This torsatron-like approximation produces a
    measurable rotational transform. ``simplified_modular`` is kept as an
    alternative set of tilted circular coils.

    Both geometries are illustrative models, not engineering coil designs.
    """
    if major_radius <= 0 or minor_radius <= 0:
        raise ValueError("major_radius and minor_radius must be positive")
    if field_periods < 1 or coil_count < field_periods:
        raise ValueError("coil_count must be >= field_periods")
    if coil_count > 32:
        raise ValueError("coil_count exceeds safety limit of 32")
    if segments_per_coil > MAX_COIL_SEGMENTS:
        raise ValueError("segments_per_coil exceeds safety limit")

    coils: list[Coil] = []
    coil_radius = minor_radius * coil_radius_scale
    if geometry_type == "helical_winding":
        winding_radius = minor_radius * (1.2 + tilt_amplitude)
        phi_path = np.linspace(0.0, 2.0 * np.pi, segments_per_coil, endpoint=False)
        for k in range(coil_count):
            theta = field_periods * phi_path + 2.0 * np.pi * k / coil_count
            radius = major_radius + winding_radius * np.cos(theta)
            points = np.stack(
                (
                    radius * np.cos(phi_path),
                    radius * np.sin(phi_path),
                    winding_radius * np.sin(theta),
                ),
                axis=-1,
            )
            coils.append(
                Coil(
                    name=f"helical_winding_{k + 1:02d}",
                    points=points,
                    current=coil_current,
                    geometry="helical_winding",
                    metadata={"phase": 2.0 * np.pi * k / coil_count, "winding_radius": winding_radius},
                )
            )
    else:
        center_offset = minor_radius * 1.45
        angles = np.linspace(0.0, 2.0 * np.pi, segments_per_coil, endpoint=False)
        for k in range(coil_count):
            phi = 2.0 * np.pi * k / coil_count
            theta = field_periods * phi
            e_r = np.array([np.cos(phi), np.sin(phi), 0.0])
            e_phi = np.array([-np.sin(phi), np.cos(phi), 0.0])
            e_theta = -np.sin(theta) * e_r + np.cos(theta) * np.array([0.0, 0.0, 1.0])
            tilt = tilt_amplitude * np.cos(theta)
            normal = np.cos(tilt) * e_phi + np.sin(tilt) * e_theta
            normal /= np.linalg.norm(normal)
            u = e_r - np.dot(e_r, normal) * normal
            u /= np.linalg.norm(u)
            v = np.cross(normal, u)
            center = (major_radius + center_offset * np.cos(theta)) * e_r + center_offset * np.sin(
                theta
            ) * np.array([0.0, 0.0, 1.0])
            points = center + coil_radius * (
                np.cos(angles)[:, None] * u + np.sin(angles)[:, None] * v
            )
            coils.append(
                Coil(
                    name=f"modular_coil_{k + 1:02d}",
                    points=points,
                    current=coil_current,
                    geometry="simplified_modular",
                    metadata={"phi": phi, "theta": theta, "tilt": tilt, "radius": coil_radius},
                )
            )

    return CoilSet(
        coils=coils,
        major_radius=major_radius,
        minor_radius=minor_radius,
        field_periods=field_periods,
        geometry_type=geometry_type,
        parameters={
            "coil_current_A": coil_current,
            "coil_radius_m": coil_radius,
            "tilt_amplitude_rad": tilt_amplitude,
            "segments_per_coil": segments_per_coil,
            "geometry_type": geometry_type,
        },
    )
