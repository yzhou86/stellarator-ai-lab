from __future__ import annotations

import numpy as np

from ..physics.magnetic_field_models import MagneticFieldModel, build_stellarator_coils
from ..schemas.physics import StellaratorModelParams


def _features(x: np.ndarray) -> np.ndarray:
    tilt, current = x[:, 0], x[:, 1]
    return np.column_stack([np.ones_like(tilt), tilt, current, tilt**2, tilt * current, current**2])


def _target(model_params: StellaratorModelParams, tilt: float, current: float, points: np.ndarray) -> float:
    coil_set = build_stellarator_coils(
        major_radius=model_params.major_radius,
        minor_radius=model_params.minor_radius,
        field_periods=model_params.field_periods,
        coil_count=model_params.coil_count,
        coil_current=current,
        tilt_amplitude=tilt,
        segments_per_coil=96,
    )
    model = MagneticFieldModel(coil_set=coil_set, background_field=1.0)
    return float(np.mean(np.linalg.norm(model.field_at(points), axis=1)))


def train_surrogate_model(model_params: StellaratorModelParams) -> dict:
    """Train and validate a polynomial surrogate on real solver-generated samples."""
    rng = np.random.default_rng(11)
    angles = np.linspace(0, 2 * np.pi, 8, endpoint=False)
    sample_points = np.array(
        [[model_params.major_radius + 0.1 * np.cos(a), 0.1 * np.sin(a), 0.04] for a in angles]
    )
    configs = np.column_stack(
        [
            rng.uniform(0.08, 0.9, 16),
            rng.uniform(model_params.coil_current * 0.5, model_params.coil_current * 1.5, 16),
        ]
    )
    targets = np.array([_target(model_params, t, c, sample_points) for t, c in configs])
    train_x, test_x = configs[:12], configs[12:]
    train_y, test_y = targets[:12], targets[12:]

    coefficients = np.linalg.lstsq(_features(train_x), train_y, rcond=None)[0]
    predictions = _features(test_x) @ coefficients
    ss_res = float(np.sum((test_y - predictions) ** 2))
    ss_tot = float(np.sum((test_y - np.mean(test_y)) ** 2))
    r2 = 1.0 - ss_res / max(ss_tot, 1e-30)
    return {
        "status": "completed",
        "model": "degree-2 polynomial regression (numpy least squares)",
        "inputs": ["tilt_amplitude_rad", "coil_current_A"],
        "output": "mean |B| [T] at 8 plasma-region sample points",
        "training_samples": len(train_x),
        "test_samples": len(test_x),
        "solver_calls": len(configs),
        "test_r2": float(r2),
        "test_mae_T": float(np.mean(np.abs(test_y - predictions))),
        "measured_values_T": test_y.tolist(),
        "predicted_values_T": predictions.tolist(),
        "limitations": "Low-dimensional teaching surrogate; not a production neural operator.",
        "validation": "Verified" if r2 > 0.7 else "Unverified",
    }
