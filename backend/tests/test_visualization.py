from __future__ import annotations

import json

import numpy as np

from backend.tools.visualization import generate_simulation_visualization


def _sample_results() -> dict:
    grid = np.zeros((2, 2, 2))
    grid[0, 0, 0] = 1.0
    return {
        "model": {"major_radius_m": 1.0, "minor_radius_m": 0.2},
        "coils": {"centerlines": [np.array([[1, 0, 0], [0, 1, 0.1]]).tolist()]},
        "field": {
            "mode": "grid",
            "axes": {"x": [0.8, 1.2], "y": [-0.2, 0.2], "z": [-0.2, 0.2]},
            "field_components": {"Bx": grid.tolist(), "By": grid.tolist(), "Bz": grid.tolist()},
            "field_magnitude": (grid + 1).tolist(),
        },
        "field_lines": {"lines": [{"line_id": 0, "points": [[1, 0, 0], [1.1, 0.1, 0.05]]}]},
        "poincare": {"points": [{"line_id": 0, "R": [1.0, 1.1, 1.05], "Z": [0.0, 0.05, 0.1], "iota": 0.42}]},
        "equilibrium": {
            "solver": "VMEC++",
            "status": "mhd_equilibrium_completed",
            "convergence": {"converged": True, "force_residual": 1e-5},
            "equilibrium": {"major_radius_m": 1.0, "minor_radius_m": 0.2},
            "radial_profiles": {"s": [0.0, 0.5, 1.0], "iota": [1.0, 1.1, 1.2], "beta": [0.0, 0.001, 0.002]},
        },
        "surrogate": {"measured_values_T": [1.0, 1.1], "predicted_values_T": [1.02, 1.08], "test_r2": 0.9},
        "optimization": {"objective": "field_uniformity", "objective_history": [0.2, 0.15, 0.12]},
        "bayesian": {
            "history": [
                {
                    "iteration": 1,
                    "objective": 0.2,
                    "best_so_far": 0.2,
                    "gp_mean": None,
                    "gp_std": None,
                    "expected_improvement": None,
                },
                {
                    "iteration": 2,
                    "objective": 0.15,
                    "best_so_far": 0.15,
                    "gp_mean": 0.16,
                    "gp_std": 0.02,
                    "expected_improvement": 0.01,
                },
            ]
        },
        "rl": {
            "learning_curve": [0.2, 0.16],
            "cumulative_rewards": [0.1, 0.3],
            "episodes": [{"episode": 1, "epsilon": 0.9}, {"episode": 2, "epsilon": 0.81}],
        },
        "compare": {
            "recommended_strategy": "bayesian",
            "candidates": [
                {"strategy": "initial", "objective": 0.2, "physical": [0.4, 50000, 1.8]},
                {"strategy": "bayesian", "objective": 0.15, "physical": [0.5, 52000, 1.7]},
            ],
        },
    }


def test_generates_all_expected_figures():
    figures = generate_simulation_visualization(_sample_results())
    expected = {
        "coils", "field_lines", "poincare", "field_slice", "equilibrium",
        "surrogate", "optimization", "bayesian", "rl", "design_comparison",
    }
    assert expected.issubset(figures)


def test_every_figure_has_valid_plotly_payload():
    figures = generate_simulation_visualization(_sample_results())
    for name, figure in figures.items():
        assert isinstance(figure["data"], list), name
        assert isinstance(figure["layout"], dict), name
        assert figure["data"], name
    json.dumps(figures, allow_nan=False)


def test_field_slice_has_component_toggle():
    figure = generate_simulation_visualization(_sample_results())["field_slice"]
    assert len(figure["data"]) == 4
    assert figure["layout"]["updatemenus"][0]["buttons"][3]["label"] == "Bz"


def test_equilibrium_figure_uses_radial_profiles():
    figure = generate_simulation_visualization(_sample_results())["equilibrium"]
    assert any(trace["name"] == "Rotational transform ι" for trace in figure["data"])
    assert any(trace["name"] == "β(s)" for trace in figure["data"])
