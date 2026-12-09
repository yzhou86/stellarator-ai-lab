"""Bayesian optimization and tabular reinforcement learning for stellarator design.

Both algorithms interact with the SAME real Biot-Savart field evaluator.
No synthetic objective values are used.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Callable

import numpy as np
from scipy.stats import norm

from ..physics.magnetic_field_models import MagneticFieldModel, build_stellarator_coils
from ..schemas.physics import BayesianDesignParams, RLDesignParams, StellaratorModelParams

PARAM_NAMES = ("tilt_amplitude_rad", "coil_current_A", "coil_radius_scale")


@dataclass
class DesignBounds:
    tilt: tuple[float, float]
    current: tuple[float, float]
    radius_scale: tuple[float, float]

    @classmethod
    def from_params(cls, params: StellaratorModelParams) -> "DesignBounds":
        return cls(
            tilt=(0.05, 1.0),
            current=(params.coil_current * 0.4, params.coil_current * 1.8),
            radius_scale=(1.4, 2.4),
        )

    def denormalize(self, x: np.ndarray) -> np.ndarray:
        x = np.asarray(x, dtype=float)
        return np.array(
            [
                self.tilt[0] + x[0] * (self.tilt[1] - self.tilt[0]),
                self.current[0] + x[1] * (self.current[1] - self.current[0]),
                self.radius_scale[0] + x[2] * (self.radius_scale[1] - self.radius_scale[0]),
            ]
        )

    def normalize(self, physical: np.ndarray) -> np.ndarray:
        physical = np.asarray(physical, dtype=float)
        return np.array(
            [
                (physical[0] - self.tilt[0]) / (self.tilt[1] - self.tilt[0]),
                (physical[1] - self.current[0]) / (self.current[1] - self.current[0]),
                (physical[2] - self.radius_scale[0]) / (self.radius_scale[1] - self.radius_scale[0]),
            ]
        )


@dataclass
class DesignEvaluator:
    """Objective J = std(|B|)/mean(|B|) on plasma-region samples (lower is better)."""

    base_params: StellaratorModelParams
    bounds: DesignBounds
    sample_points: int = 24
    background_field: float = 1.0
    segments: int = 96
    cache: dict[tuple[float, ...], float] = field(default_factory=dict)
    call_count: int = 0

    def __post_init__(self) -> None:
        rng = np.random.default_rng(23)
        rho = 0.5 * self.base_params.minor_radius
        phi = rng.uniform(0.0, 2.0 * np.pi, self.sample_points)
        theta = rng.uniform(0.0, 2.0 * np.pi, self.sample_points)
        self.points = np.stack(
            (
                (self.base_params.major_radius + rho * np.cos(theta)) * np.cos(phi),
                (self.base_params.major_radius + rho * np.cos(theta)) * np.sin(phi),
                rho * np.sin(theta),
            ),
            axis=-1,
        )

    def evaluate(self, x_norm: np.ndarray) -> float:
        key = tuple(np.round(np.asarray(x_norm, dtype=float), 5))
        if key in self.cache:
            return self.cache[key]
        tilt, current, radius_scale = self.bounds.denormalize(x_norm)
        coil_set = build_stellarator_coils(
            major_radius=self.base_params.major_radius,
            minor_radius=self.base_params.minor_radius,
            field_periods=self.base_params.field_periods,
            coil_count=self.base_params.coil_count,
            coil_current=float(current),
            coil_radius_scale=float(radius_scale),
            tilt_amplitude=float(tilt),
            segments_per_coil=self.segments,
        )
        model = MagneticFieldModel(coil_set=coil_set, background_field=self.background_field)
        magnitude = np.linalg.norm(model.field_at(self.points), axis=1)
        value = float(np.std(magnitude) / max(np.mean(magnitude), 1e-12))
        self.cache[key] = value
        self.call_count += 1
        return value


def _rbf_kernel(a: np.ndarray, b: np.ndarray, length_scale: float) -> np.ndarray:
    distance = np.sum((a[:, None, :] - b[None, :, :]) ** 2, axis=2)
    return np.exp(-distance / (2.0 * length_scale**2))


def _gp_predict(
    train_x: np.ndarray,
    train_y: np.ndarray,
    query_x: np.ndarray,
    length_scale: float,
    noise: float,
) -> tuple[np.ndarray, np.ndarray]:
    mean_y = float(np.mean(train_y))
    centered = train_y - mean_y
    k_train = _rbf_kernel(train_x, train_x, length_scale)
    k_train[np.diag_indices_from(k_train)] += max(noise, 1e-8)
    cho = np.linalg.cholesky(k_train)
    alpha = np.linalg.solve(cho.T, np.linalg.solve(cho, centered))
    k_query = _rbf_kernel(query_x, train_x, length_scale)
    mu = mean_y + k_query @ alpha
    v = np.linalg.solve(cho, k_query.T)
    variance = 1.0 - np.sum(v**2, axis=0)
    return mu, np.sqrt(np.maximum(variance, 1e-12))


def bayesian_optimize(
    evaluator: DesignEvaluator,
    params: BayesianDesignParams,
    initial_x: np.ndarray,
) -> dict:
    """Gaussian-process Bayesian optimization with Expected Improvement."""
    rng = np.random.default_rng(31)
    n_initial = min(params.n_initial, max(4, params.n_candidates // 8))

    # Deterministic Latin hypercube initial design.
    lhs = np.empty((n_initial, 3))
    for dim in range(3):
        lhs[:, dim] = (np.arange(n_initial) + rng.permutation(n_initial)) / n_initial
    train_x = lhs
    train_y = np.array([evaluator.evaluate(x) for x in train_x], dtype=float)

    history = []
    for i, (x, y) in enumerate(zip(train_x, train_y), start=1):
        history.append(
            {
                "iteration": i,
                "phase": "initial_design",
                "x_normalized": x.tolist(),
                "x_physical": evaluator.bounds.denormalize(x).tolist(),
                "objective": float(y),
                "best_so_far": float(np.min(train_y[:i])),
                "gp_mean": None,
                "gp_std": None,
                "expected_improvement": None,
            }
        )

    best_index = int(np.argmin(train_y))
    for step in range(1, params.n_iterations + 1):
        mu, sigma = _gp_predict(train_x, train_y, train_x, params.length_scale, params.noise)
        best = float(np.min(train_y))
        improvement = best - mu - 1e-6
        z = improvement / np.maximum(sigma, 1e-12)
        ei = improvement * norm.cdf(z) + sigma * norm.pdf(z)

        candidates = rng.uniform(0.0, 1.0, size=(params.n_candidates, 3))
        cand_mu, cand_sigma = _gp_predict(
            train_x, train_y, candidates, params.length_scale, params.noise
        )
        cand_improvement = best - cand_mu - 1e-6
        cand_z = cand_improvement / np.maximum(cand_sigma, 1e-12)
        cand_ei = cand_improvement * norm.cdf(cand_z) + cand_sigma * norm.pdf(cand_z)
        next_x = candidates[int(np.argmax(cand_ei))]
        next_y = evaluator.evaluate(next_x)

        train_x = np.vstack((train_x, next_x))
        train_y = np.append(train_y, next_y)
        if next_y < train_y[best_index]:
            best_index = len(train_y) - 1

        history.append(
            {
                "iteration": n_initial + step,
                "phase": "bayesian_update",
                "x_normalized": next_x.tolist(),
                "x_physical": evaluator.bounds.denormalize(next_x).tolist(),
                "objective": float(next_y),
                "best_so_far": float(np.min(train_y)),
                "gp_mean": float(float(cand_mu[int(np.argmax(cand_ei))])),
                "gp_std": float(float(cand_sigma[int(np.argmax(cand_ei))])),
                "expected_improvement": float(float(np.max(cand_ei))),
            }
        )

    best_x = train_x[best_index]
    best_y = float(train_y[best_index])
    posterior_mean, posterior_std = _gp_predict(
        train_x, train_y, best_x[None, :], params.length_scale, params.noise
    )
    initial_value = evaluator.evaluate(initial_x)
    return {
        "status": "completed",
        "solver_name": "GaussianProcess BayesianOptimization (RBF + Expected Improvement)",
        "model_type": "simplified_helical_winding_with_toroidal_background",
        "objective": "std(|B|)/mean(|B|) on plasma-region samples (lower is better)",
        "parameter_names": list(PARAM_NAMES),
        "bounds_normalized": [[0.0, 1.0]] * 3,
        "bounds_physical": [
            list(evaluator.bounds.tilt),
            list(evaluator.bounds.current),
            list(evaluator.bounds.radius_scale),
        ],
        "initial_physical": evaluator.bounds.denormalize(initial_x).tolist(),
        "initial_objective": float(initial_value),
        "best_normalized": best_x.tolist(),
        "best_physical": evaluator.bounds.denormalize(best_x).tolist(),
        "best_objective": best_y,
        "improvement_percent": float(100.0 * (initial_value - best_y) / max(initial_value, 1e-12)),
        "posterior_mean_at_best": float(posterior_mean[0]),
        "posterior_std_at_best": float(posterior_std[0]),
        "kernel": "RBF",
        "length_scale": params.length_scale,
        "observation_noise": params.noise,
        "acquisition": "Expected Improvement",
        "n_initial_design": n_initial,
        "n_bayesian_iterations": params.n_iterations,
        "solver_calls": evaluator.call_count,
        "sample_points": evaluator.sample_points,
        "history": history,
        "validation": "Approximate",
        "limitations": (
            "Bayesian posterior and improvement are mathematical indicators for this simplified "
            "field-uniformity objective, not fusion performance or quasisymmetry."
        ),
    }


def _state_index(x: np.ndarray, bins: int) -> int:
    discrete = np.clip(np.floor(x * bins).astype(int), 0, bins - 1)
    return int(discrete[0] * bins**2 + discrete[1] * bins + discrete[2])


def reinforcement_tune(
    evaluator: DesignEvaluator,
    params: RLDesignParams,
    initial_x: np.ndarray,
) -> dict:
    """Tabular Q-learning with epsilon-greedy exploration over design perturbations."""
    deltas = np.array(
        [[a, b, c] for a in (-1, 0, 1) for b in (-1, 0, 1) for c in (-1, 0, 1)],
        dtype=float,
    )
    step_size = 0.12
    n_states = params.state_bins**3
    q_table = np.zeros((n_states, len(deltas)), dtype=float)

    rng = np.random.default_rng(37)
    initial_value = evaluator.evaluate(initial_x)
    best_x = np.asarray(initial_x, dtype=float).copy()
    best_y = float(initial_value)
    episodes = []
    epsilon = params.epsilon_start
    total_reward = 0.0

    for episode in range(1, params.episodes + 1):
        x = np.asarray(initial_x, dtype=float).copy()
        episode_reward = 0.0
        steps = []
        for t in range(1, params.horizon + 1):
            state = _state_index(x, params.state_bins)
            if rng.random() < epsilon:
                action = int(rng.integers(0, len(deltas)))
            else:
                action = int(np.argmax(q_table[state]))
            next_x = np.clip(x + deltas[action] * step_size, 0.0, 1.0)
            next_y = evaluator.evaluate(next_x)
            reward = float(
                np.clip((initial_value - next_y) / max(initial_value, 1e-12), -1.0, 1.0)
            )
            next_state = _state_index(next_x, params.state_bins)
            td_target = reward + params.gamma * float(np.max(q_table[next_state]))
            q_table[state, action] += params.alpha * (td_target - q_table[state, action])
            episode_reward += reward
            if next_y < best_y:
                best_y = float(next_y)
                best_x = next_x.copy()
            steps.append(
                {
                    "step": t,
                    "state": state,
                    "action": deltas[action].astype(int).tolist(),
                    "x_normalized": next_x.tolist(),
                    "objective": float(next_y),
                    "reward": reward,
                    "epsilon": float(epsilon),
                }
            )
            x = next_x
        episodes.append(
            {
                "episode": episode,
                "cumulative_reward": float(episode_reward),
                "best_objective_so_far": float(best_y),
                "epsilon": float(epsilon),
                "steps": steps,
            }
        )
        total_reward += episode_reward
        epsilon = max(params.epsilon_min, epsilon * params.epsilon_decay)

    return {
        "status": "completed",
        "solver_name": "Tabular Q-learning (epsilon-greedy, TD update)",
        "model_type": "simplified_helical_winding_with_toroidal_background",
        "objective": "std(|B|)/mean(|B|) on plasma-region samples (lower is better)",
        "parameter_names": list(PARAM_NAMES),
        "algorithm": {
            "type": "Q-learning",
            "alpha": params.alpha,
            "gamma": params.gamma,
            "epsilon_start": params.epsilon_start,
            "epsilon_min": params.epsilon_min,
            "epsilon_decay": params.epsilon_decay,
            "state_bins": params.state_bins,
            "n_states": n_states,
            "n_actions": len(deltas),
            "action_step_normalized": step_size,
        },
        "initial_physical": evaluator.bounds.denormalize(initial_x).tolist(),
        "initial_objective": float(initial_value),
        "best_normalized": best_x.tolist(),
        "best_physical": evaluator.bounds.denormalize(best_x).tolist(),
        "best_objective": float(best_y),
        "improvement_percent": float(100.0 * (initial_value - best_y) / max(initial_value, 1e-12)),
        "episodes": episodes,
        "learning_curve": [e["best_objective_so_far"] for e in episodes],
        "cumulative_rewards": [e["cumulative_reward"] for e in episodes],
        "q_table_nonzero_entries": int(np.count_nonzero(q_table)),
        "q_table_max": float(np.max(q_table)),
        "solver_calls": evaluator.call_count,
        "total_reward": float(total_reward),
        "sample_points": evaluator.sample_points,
        "validation": "Approximate",
        "limitations": (
            "Tabular Q-learning on a discretized design space is a demonstration of "
            "agent-driven design search, not a production plasma controller."
        ),
    }
