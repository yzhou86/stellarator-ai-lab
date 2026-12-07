from __future__ import annotations

import numpy as np
from scipy.optimize import differential_evolution, minimize

from ..physics.magnetic_field_models import MagneticFieldModel, build_stellarator_coils
from ..schemas.physics import OptimizationParams, StellaratorModelParams


def optimize_stellarator_configuration(
    optimization: dict,
    model: MagneticFieldModel,
    model_params: StellaratorModelParams,
) -> dict:
    """Optimize coil shape/current parameters against a real Biot-Savart objective."""
    params = OptimizationParams(**optimization)
    rng = np.random.default_rng(42)
    theta = np.linspace(0, 2 * np.pi, 8, endpoint=False)
    phi = rng.uniform(0, 2 * np.pi, params.sample_points)
    points = np.array(
        [
            [
                model_params.major_radius + 0.5 * model_params.minor_radius * np.cos(t),
                0.5 * model_params.minor_radius * np.sin(t),
                0.0,
            ]
            for t in theta
        ]
    )
    # Rotate the test ring around the torus to sample different toroidal locations.
    sample_points = np.array(
        [
            [p[0] * np.cos(a) - p[1] * np.sin(a), p[0] * np.sin(a) + p[1] * np.cos(a), p[2]]
            for a in phi
            for p in points
        ]
    )

    evaluations: list[float] = []
    best_x: list[float] = []

    def make_model(x: np.ndarray) -> MagneticFieldModel:
        coil_set = build_stellarator_coils(
            major_radius=model_params.major_radius,
            minor_radius=model_params.minor_radius,
            field_periods=model_params.field_periods,
            coil_count=model_params.coil_count,
            coil_current=float(x[1]),
            tilt_amplitude=float(x[0]),
            segments_per_coil=96,
        )
        return MagneticFieldModel(
            coil_set=coil_set,
            background_field=model.background_field,
            regularization=model.regularization,
        )

    def objective(x: np.ndarray) -> float:
        trial = make_model(x)
        magnitude = np.linalg.norm(trial.field_at(sample_points), axis=1)
        if params.objective == "field_uniformity":
            value = float(np.std(magnitude) / max(np.mean(magnitude), 1e-12))
        else:
            value = float(np.mean((magnitude - model.background_field) ** 2))
        evaluations.append(value)
        if not best_x or value < min(evaluations[:-1], default=value):
            best_x[:] = [float(x[0]), float(x[1])]
        return value

    bounds = [(0.05, 1.1), (model_params.coil_current * 0.4, model_params.coil_current * 1.8)]
    x0 = np.array([model.coil_set.parameters["tilt_amplitude_rad"], model_params.coil_current])
    before = objective(x0)
    if params.algorithm == "differential_evolution":
        result = differential_evolution(
            objective,
            bounds,
            maxiter=params.max_iterations,
            popsize=5,
            seed=7,
            polish=False,
            tol=1e-3,
        )
        optimum = result.x
        converged = bool(result.success)
    else:
        result = minimize(objective, x0, method="Nelder-Mead", options={"maxiter": params.max_iterations})
        optimum = np.clip(result.x, [b[0] for b in bounds], [b[1] for b in bounds])
        converged = bool(result.success)
    after = objective(optimum)

    return {
        "status": "completed",
        "solver_name": "SciPy " + ("differential_evolution" if params.algorithm == "differential_evolution" else "Nelder-Mead"),
        "objective": params.objective,
        "objective_definition": (
            "std(|B|)/mean(|B|) on plasma-region sample points"
            if params.objective == "field_uniformity"
            else "mean((|B| - B_background)^2) on plasma-region sample points"
        ),
        "parameters_optimized": ["tilt_amplitude_rad", "coil_current_A"],
        "bounds": bounds,
        "initial_parameters": x0.tolist(),
        "optimal_parameters": [float(optimum[0]), float(optimum[1])],
        "objective_before": before,
        "objective_after": after,
        "improvement_percent": float(100.0 * (before - after) / max(before, 1e-12)),
        "evaluation_count": len(evaluations),
        "converged": converged,
        "objective_history": evaluations,
        "sample_point_count": len(sample_points),
        "limitations": (
            "This mathematical objective is a demonstration metric only. It does not "
            "represent fusion performance, quasisymmetry or real stellarator optimization."
        ),
        "validation": "Approximate",
    }
