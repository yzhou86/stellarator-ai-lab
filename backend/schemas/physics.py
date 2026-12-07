from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field


class StrictModel(BaseModel):
    model_config = ConfigDict(extra="forbid", validate_assignment=True)


class StellaratorModelParams(StrictModel):
    major_radius: float = Field(1.0, gt=0.1, le=10.0, description="Toroidal major radius [m]")
    minor_radius: float = Field(0.2, gt=0.01, le=3.0, description="Characteristic minor radius [m]")
    field_periods: int = Field(5, ge=2, le=12)
    coil_count: int = Field(10, ge=2, le=32)
    coil_current: float = Field(50_000.0, gt=0, le=1_000_000.0)
    tilt_amplitude: float = Field(0.42, ge=0.0, le=1.2)
    segments_per_coil: int = Field(160, ge=32, le=1200)
    geometry_type: str = Field("helical_winding", pattern="^[a-z_]+$")


class FieldGridParams(StrictModel):
    x_range: tuple[float, float] = (-1.5, 1.5)
    y_range: tuple[float, float] = (-1.5, 1.5)
    z_range: tuple[float, float] = (-0.8, 0.8)
    resolution: int = Field(16, ge=3, le=40)


class FieldPointParams(StrictModel):
    points: list[tuple[float, float, float]] = Field(default_factory=list, max_length=500)


class TraceParams(StrictModel):
    start_points: list[list[float]] = Field(default_factory=list, max_length=24)
    max_length: float = Field(100.0, gt=0.1, le=2000.0)
    max_step: float = Field(0.12, gt=0.001, le=1.0)
    rtol: float = Field(1e-7, gt=1e-12, le=1e-2)
    atol: float = Field(1e-9, gt=1e-15, le=1e-3)
    method: str = Field("RK45", pattern="^(RK45|DOP853)$")


class PoincareParams(StrictModel):
    start_radius: float = Field(0.09, gt=0.005, le=1.0)
    start_angles_deg: list[float] = Field(default_factory=lambda: [0, 45, 90, 135, 180, 225])
    toroidal_plane_deg: float = Field(0.0, ge=0.0, lt=360.0)
    max_length: float = Field(240.0, gt=10.0, le=2000.0)
    max_step: float = Field(0.15, gt=0.001, le=1.0)
    direction: int = Field(1, ge=-1, le=1)


class EquilibriumParams(StrictModel):
    pressure_profile: float = Field(0.0, ge=0.0, le=100_000.0)
    solver: str = Field("auto", pattern="^(auto|desc|vmec|simplified)$")
    n_flux_surfaces: int = Field(5, ge=2, le=20)


class OptimizationParams(StrictModel):
    objective: str = Field("field_uniformity", pattern="^(field_uniformity|field_error)$")
    algorithm: str = Field("differential_evolution", pattern="^(differential_evolution|nelder_mead)$")
    max_iterations: int = Field(12, ge=3, le=80)
    sample_points: int = Field(28, ge=8, le=120)
