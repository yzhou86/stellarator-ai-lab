"""AI-driven design tools: Bayesian optimization and reinforcement learning."""

from __future__ import annotations

import numpy as np

from ..ml.design_search import (
    DesignBounds,
    DesignEvaluator,
    bayesian_optimize,
    reinforcement_tune,
)
from ..schemas.physics import (
    BayesianDesignParams,
    RLDesignParams,
    StellaratorModelParams,
)


def _initial_normalized(model_params: StellaratorModelParams) -> tuple[np.ndarray, DesignBounds]:
    bounds = DesignBounds.from_params(model_params)
    x = bounds.normalize(
        np.array(
            [
                model_params.tilt_amplitude,
                model_params.coil_current,
                model_params.coil_radius_scale,
            ]
        )
    )
    return np.clip(x, 0.0, 1.0), bounds


def bayesian_optimize_design(parameters: dict, model_params: StellaratorModelParams) -> dict:
    """Gaussian-process Bayesian optimization driven by the Simulation Agent."""
    params = BayesianDesignParams(**parameters)
    initial_x, bounds = _initial_normalized(model_params)
    evaluator = DesignEvaluator(
        base_params=model_params,
        bounds=bounds,
        sample_points=params.sample_points,
    )
    return bayesian_optimize(evaluator, params, initial_x)


def reinforce_design_tuning(parameters: dict, model_params: StellaratorModelParams) -> dict:
    """Tabular reinforcement learning driven by the Simulation Agent."""
    params = RLDesignParams(**parameters)
    initial_x, bounds = _initial_normalized(model_params)
    evaluator = DesignEvaluator(
        base_params=model_params,
        bounds=bounds,
        sample_points=params.sample_points,
    )
    return reinforcement_tune(evaluator, params, initial_x)


def compare_design_strategies(bayesian: dict, rl: dict) -> dict:
    """Compare Bayesian and RL recommendations using only computed objectives."""
    candidates = [
        {"strategy": "initial", "objective": bayesian["initial_objective"], "physical": bayesian["initial_physical"]},
        {"strategy": "bayesian", "objective": bayesian["best_objective"], "physical": bayesian["best_physical"]},
        {"strategy": "reinforcement_learning", "objective": rl["best_objective"], "physical": rl["best_physical"]},
    ]
    winner = min(candidates, key=lambda item: item["objective"])
    return {
        "status": "completed",
        "candidates": candidates,
        "recommended_strategy": winner["strategy"],
        "recommended_parameters": winner["physical"],
        "recommended_objective": winner["objective"],
        "improvement_vs_initial_percent": float(
            100.0
            * (bayesian["initial_objective"] - winner["objective"])
            / max(bayesian["initial_objective"], 1e-12)
        ),
        "note": (
            "Objective values come from real Biot-Savart evaluations. Recommendation is for "
            "this simplified field-uniformity metric only."
        ),
    }
