from __future__ import annotations

import numpy as np

LAYOUT = {
    "paper_bgcolor": "#070d1c",
    "plot_bgcolor": "#0b1428",
    "font": {"color": "#d7e3f4", "family": "Inter, system-ui, sans-serif", "size": 12},
    "margin": {"l": 40, "r": 20, "t": 40, "b": 40},
    "hoverlabel": {"bgcolor": "#122642"},
}
SCENE = {
    "xaxis": {"title": "x [m]", "color": "#7e96b8", "gridcolor": "#1a2c4a"},
    "yaxis": {"title": "y [m]", "color": "#7e96b8", "gridcolor": "#1a2c4a"},
    "zaxis": {"title": "z [m]", "color": "#7e96b8", "gridcolor": "#1a2c4a"},
    "aspectmode": "data",
}


def _layout(**kwargs):
    result = dict(LAYOUT)
    result.update(kwargs)
    return result


def coil_figure(coils: dict) -> dict:
    traces = []
    palette = ["#4cc9f0", "#f72585", "#b5179e", "#7209b7", "#4361ee", "#4ea8de", "#48cae4"]
    for index, line in enumerate(coils["centerlines"]):
        pts = np.asarray(line)
        traces.append(
            {
                "type": "scatter3d",
                "mode": "lines",
                "name": f"Coil {index + 1}",
                "x": pts[:, 0].tolist(),
                "y": pts[:, 1].tolist(),
                "z": pts[:, 2].tolist(),
                "line": {"color": palette[index % len(palette)], "width": 4},
                "hoverinfo": "name",
            }
        )
    return {
        "data": traces,
        "layout": _layout(
            title="Simplified Modular Coils",
            scene=SCENE,
            legend={"itemsizing": "constant"},
        ),
    }


def field_line_figure(traced: dict, axis_radius: float | None = None) -> dict:
    traces = []
    palette = ["#ffd166", "#06d6a0", "#ef476f", "#118ab2", "#c77dff", "#8ac926"]
    for line in traced["lines"]:
        pts = np.asarray(line["points"])
        if len(pts) == 0:
            continue
        traces.append(
            {
                "type": "scatter3d",
                "mode": "lines",
                "name": f"Field line {line['line_id'] + 1}",
                "x": pts[:, 0].tolist(),
                "y": pts[:, 1].tolist(),
                "z": pts[:, 2].tolist(),
                "line": {"color": palette[line["line_id"] % len(palette)], "width": 3},
                "hoverinfo": "name",
            }
        )
    if axis_radius is not None:
        angles = np.linspace(0, 2 * np.pi, 160)
        traces.append(
            {
                "type": "scatter3d",
                "mode": "lines",
                "name": "Approx. magnetic axis",
                "x": (axis_radius * np.cos(angles)).tolist(),
                "y": (axis_radius * np.sin(angles)).tolist(),
                "z": np.zeros_like(angles).tolist(),
                "line": {"color": "#ffffff", "width": 2, "dash": "dash"},
            }
        )
    return {
        "data": traces,
        "layout": _layout(title="Magnetic Field Lines", scene=SCENE),
    }


def poincare_figure(poincare: dict) -> dict:
    palette = ["#4cc9f0", "#f72585", "#ffd166", "#06d6a0", "#c77dff", "#ff9f1c"]
    traces = []
    for line in poincare["points"]:
        traces.append(
            {
                "type": "scattergl",
                "mode": "markers",
                "name": f"Line {line['line_id'] + 1}" + (f" (iota={line['iota']:.3f})" if line.get("iota") else ""),
                "x": line["R"],
                "y": line["Z"],
                "marker": {"size": 3.5, "color": palette[line["line_id"] % len(palette)], "opacity": 0.75},
                "hovertemplate": "R=%{x:.3f} m<br>Z=%{y:.3f} m<extra></extra>",
            }
        )
    return {
        "data": traces,
        "layout": _layout(
            title="Poincaré Section (R, Z)",
            xaxis={"title": "R [m]", "gridcolor": "#1a2c4a", "zerolinecolor": "#294067"},
            yaxis={"title": "Z [m]", "gridcolor": "#1a2c4a", "zerolinecolor": "#294067"},
            hovermode="closest",
        ),
    }


def field_slice_figure(field: dict) -> dict:
    if field.get("mode") != "grid":
        return {"data": [], "layout": _layout(title="Field slice unavailable")}
    axes = field["axes"]
    magnitude = np.asarray(field["field_magnitude"])
    z_mid = len(axes["z"]) // 2
    values = magnitude[:, :, z_mid]
    return {
        "data": [
            {
                "type": "heatmap",
                "x": axes["x"],
                "y": axes["y"],
                "z": values.T.tolist(),
                "colorscale": "Turbo",
                "colorbar": {"title": "|B| [T]"},
                "hovertemplate": "x=%{x:.2f} m<br>y=%{y:.2f} m<br>|B|=%{z:.3f} T<extra></extra>",
            }
        ],
        "layout": _layout(
            title=f"|B| on z = {axes['z'][z_mid]:.3f} m",
            xaxis={"title": "x [m]"},
            yaxis={"title": "y [m]"},
        ),
    }


def optimization_figure(optimization: dict) -> dict:
    history = optimization.get("objective_history", [])
    return {
        "data": [
            {
                "type": "scatter",
                "mode": "lines+markers",
                "x": list(range(1, len(history) + 1)),
                "y": history,
                "line": {"color": "#4cc9f0"},
                "marker": {"size": 4},
                "name": "objective",
            }
        ],
        "layout": _layout(
            title=f"Optimization history: {optimization.get('objective', '')}",
            xaxis={"title": "Evaluation"},
            yaxis={"title": "Objective", "type": "log" if min(history, default=1) > 0 else "linear"},
        ),
    }


def bayesian_figure(bayesian: dict) -> dict:
    history = bayesian["history"]
    iterations = [h["iteration"] for h in history]
    return {
        "data": [
            {
                "type": "scatter",
                "mode": "markers",
                "name": "Evaluated objective",
                "x": iterations,
                "y": [h["objective"] for h in history],
                "marker": {"color": "#7e96b8", "size": 6},
            },
            {
                "type": "scatter",
                "mode": "lines+markers",
                "name": "Best so far",
                "x": iterations,
                "y": [h["best_so_far"] for h in history],
                "line": {"color": "#4cc9f0", "width": 3},
                "marker": {"size": 5},
            },
        ],
        "layout": _layout(
            title="Bayesian Optimization: GP + Expected Improvement",
            xaxis={"title": "Real solver evaluation"},
            yaxis={"title": "Objective (lower is better)"},
        ),
    }


def reinforcement_figure(rl: dict) -> dict:
    episodes = list(range(1, len(rl["learning_curve"]) + 1))
    return {
        "data": [
            {
                "type": "scatter",
                "mode": "lines+markers",
                "name": "Best objective",
                "x": episodes,
                "y": rl["learning_curve"],
                "line": {"color": "#f72585", "width": 3},
            },
            {
                "type": "bar",
                "name": "Episode reward",
                "x": episodes,
                "y": rl["cumulative_rewards"],
                "marker": {"color": "rgba(6,214,160,0.45)"},
                "yaxis": "y2",
            },
        ],
        "layout": _layout(
            title="Reinforcement Learning: Tabular Q-learning",
            xaxis={"title": "Episode"},
            yaxis={"title": "Objective (lower is better)"},
            yaxis2={"title": "Cumulative reward", "overlaying": "y", "side": "right", "showgrid": False},
        ),
    }


def design_comparison_figure(comparison: dict) -> dict:
    candidates = comparison["candidates"]
    return {
        "data": [
            {
                "type": "bar",
                "x": [c["strategy"] for c in candidates],
                "y": [c["objective"] for c in candidates],
                "marker": {"color": ["#7e96b8", "#4cc9f0", "#f72585"]},
                "text": [f"{c['objective']:.5f}" for c in candidates],
                "textposition": "outside",
            }
        ],
        "layout": _layout(
            title=f"Recommended design: {comparison['recommended_strategy']}",
            yaxis={"title": "Objective (lower is better)"},
        ),
    }


def generate_simulation_visualization(results: dict) -> dict:
    figures: dict[str, dict] = {}
    if "model" in results and "coils" in results:
        figures["coils"] = coil_figure(results["coils"])
    if "field_lines" in results:
        figures["field_lines"] = field_line_figure(
            results["field_lines"],
            axis_radius=results.get("model", {}).get("major_radius_m"),
        )
    if "poincare" in results:
        figures["poincare"] = poincare_figure(results["poincare"])
    if "field" in results:
        figures["field_slice"] = field_slice_figure(results["field"])
    if "optimization" in results:
        figures["optimization"] = optimization_figure(results["optimization"])
    if "bayesian" in results:
        figures["bayesian"] = bayesian_figure(results["bayesian"])
    if "rl" in results:
        figures["rl"] = reinforcement_figure(results["rl"])
    if "compare" in results:
        figures["design_comparison"] = design_comparison_figure(results["compare"])
    return figures
