from __future__ import annotations

import numpy as np

LAYOUT = {
    "paper_bgcolor": "#070d1c",
    "plot_bgcolor": "#0b1428",
    "font": {"color": "#d7e3f4", "family": "Inter, system-ui, sans-serif", "size": 12},
    "margin": {"l": 52, "r": 28, "t": 56, "b": 48},
    "hoverlabel": {"bgcolor": "#122642", "bordercolor": "#2c4570"},
    "legend": {"orientation": "h", "y": -0.18, "x": 0, "font": {"size": 10}},
    "hovermode": "closest",
}
SCENE = {
    "xaxis": {"title": "x [m]", "color": "#7e96b8", "gridcolor": "#1a2c4a", "zerolinecolor": "#294067"},
    "yaxis": {"title": "y [m]", "color": "#7e96b8", "gridcolor": "#1a2c4a", "zerolinecolor": "#294067"},
    "zaxis": {"title": "z [m]", "color": "#7e96b8", "gridcolor": "#1a2c4a", "zerolinecolor": "#294067"},
    "aspectmode": "data",
}
PALETTE = ["#4cc9f0", "#f72585", "#06d6a0", "#ffd166", "#c77dff", "#ff9f1c", "#4361ee"]


def _layout(**kwargs):
    result = dict(LAYOUT)
    result.update(kwargs)
    return result


def _axis(title: str, **kwargs) -> dict:
    result = {"title": title, "gridcolor": "#1a2c4a", "zerolinecolor": "#294067"}
    result.update(kwargs)
    return result


def _number(value, default=0.0) -> float:
    try:
        number = float(value)
        return number if np.isfinite(number) else default
    except (TypeError, ValueError):
        return default


def coil_figure(coils: dict, model: dict | None = None) -> dict:
    traces = []
    model = model or {}
    r0 = _number(model.get("major_radius_m"), 1.0)
    a = _number(model.get("minor_radius_m"), 0.2)
    u = np.linspace(0.0, 2.0 * np.pi, 72)
    v = np.linspace(0.0, 2.0 * np.pi, 24)
    uu, vv = np.meshgrid(u, v)
    radius = r0 + a * np.cos(vv)
    traces.append(
        {
            "type": "surface",
            "name": "Plasma boundary (approx.)",
            "x": (radius * np.cos(uu)).tolist(),
            "y": (radius * np.sin(uu)).tolist(),
            "z": (a * np.sin(vv)).tolist(),
            "colorscale": [[0, "#1b3a5c"], [1, "#1b3a5c"]],
            "showscale": False,
            "opacity": 0.18,
            "hoverinfo": "skip",
            "showlegend": True,
        }
    )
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
                "line": {"color": PALETTE[index % len(PALETTE)], "width": 4},
                "hovertemplate": f"Coil {index + 1}<br>x=%{{x:.3f}} m<br>y=%{{y:.3f}} m<br>z=%{{z:.3f}} m<extra></extra>",
            }
        )
    return {
        "data": traces,
        "layout": _layout(
            title="Simplified Modular Coils + Plasma Boundary",
            scene=SCENE,
            legend={"itemsizing": "constant", "orientation": "h", "y": -0.12},
        ),
    }


def field_line_figure(traced: dict, axis_radius: float | None = None) -> dict:
    traces = []
    start_points = []
    for line in traced["lines"]:
        pts = np.asarray(line["points"])
        if len(pts) == 0:
            continue
        name = f"Field line {line['line_id'] + 1}"
        color = PALETTE[line["line_id"] % len(PALETTE)]
        traces.append(
            {
                "type": "scatter3d",
                "mode": "lines",
                "name": name,
                "x": pts[:, 0].tolist(),
                "y": pts[:, 1].tolist(),
                "z": pts[:, 2].tolist(),
                "line": {"color": color, "width": 3},
                "hovertemplate": f"{name}<br>x=%{{x:.3f}} m<br>y=%{{y:.3f}} m<br>z=%{{z:.3f}} m<extra></extra>",
            }
        )
        start_points.append(pts[0])
    if start_points:
        starts = np.asarray(start_points)
        traces.append(
            {
                "type": "scatter3d",
                "mode": "markers",
                "name": "Integration start",
                "x": starts[:, 0].tolist(),
                "y": starts[:, 1].tolist(),
                "z": starts[:, 2].tolist(),
                "marker": {"color": "#ffffff", "size": 5, "symbol": "diamond"},
                "hovertemplate": "Start x=%{x:.3f}<br>y=%{y:.3f}<br>z=%{z:.3f}<extra></extra>",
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
                "hoverinfo": "skip",
            }
        )
    return {
        "data": traces,
        "layout": _layout(title="Magnetic Field Lines", scene=SCENE),
    }


def poincare_figure(poincare: dict) -> dict:
    traces = []
    angles = np.linspace(0.0, 2.0 * np.pi, 180)
    for line in poincare["points"]:
        line_id = line["line_id"]
        color = PALETTE[line_id % len(PALETTE)]
        iota = line.get("iota")
        name = f"Line {line_id + 1}" + (f" (ι={iota:.3f})" if iota else "")
        r = np.asarray(line["R"], dtype=float)
        z = np.asarray(line["Z"], dtype=float)
        if r.size:
            mean_r = float(np.mean(r))
            traces.append(
                {
                    "type": "scattergl",
                    "mode": "lines",
                    "name": f"Mean radius {mean_r:.3f} m",
                    "x": (mean_r * np.cos(angles)).tolist(),
                    "y": (mean_r * np.sin(angles)).tolist(),
                    "line": {"color": color, "width": 1, "dash": "dot"},
                    "opacity": 0.35,
                    "hoverinfo": "skip",
                    "showlegend": False,
                }
            )
        traces.append(
            {
                "type": "scattergl",
                "mode": "markers",
                "name": name,
                "x": r.tolist(),
                "y": z.tolist(),
                "marker": {"size": 3.5, "color": color, "opacity": 0.78},
                "hovertemplate": (
                    f"{name}<br>R=%{{x:.3f}} m<br>Z=%{{y:.3f}} m"
                    + (f"<br>ι={iota:.4f}" if iota else "")
                    + "<extra></extra>"
                ),
            }
        )
    return {
        "data": traces,
        "layout": _layout(
            title="Poincaré Section (R, Z)",
            xaxis=_axis("R [m]", scaleanchor="y", scaleratio=1),
            yaxis=_axis("Z [m]"),
            hovermode="closest",
        ),
    }


def field_slice_figure(field: dict) -> dict:
    if field.get("mode") != "grid":
        return {"data": [], "layout": _layout(title="Field slice unavailable")}
    axes = field["axes"]
    z_mid = len(axes["z"]) // 2
    components = {
        "|B|": (np.asarray(field["field_magnitude"]), "Turbo", "|B| [T]"),
        "Bx": (np.asarray(field["field_components"]["Bx"]), "RdBu", "Bx [T]"),
        "By": (np.asarray(field["field_components"]["By"]), "RdBu", "By [T]"),
        "Bz": (np.asarray(field["field_components"]["Bz"]), "RdBu", "Bz [T]"),
    }
    traces = []
    for index, (label, (array, colorscale, colorbar_title)) in enumerate(components.items()):
        values = array[:, :, z_mid].T
        traces.append(
            {
                "type": "heatmap",
                "name": label,
                "visible": index == 0,
                "x": axes["x"],
                "y": axes["y"],
                "z": values.tolist(),
                "colorscale": colorscale,
                "colorbar": {"title": colorbar_title},
                "contours": {"showlines": True, "color": "#0b1428", "width": 1},
                "hovertemplate": (
                    f"x=%{{x:.2f}} m<br>y=%{{y:.2f}} m<br>{label}=%{{z:.4f}} T<extra></extra>"
                ),
            }
        )
    buttons = []
    for index, label in enumerate(components):
        visible = [i == index for i in range(len(components))]
        buttons.append(
            {
                "label": label,
                "method": "update",
                "args": [{"visible": visible}, {"title.text": f"{label} on z = {axes['z'][z_mid]:.3f} m"}],
            }
        )
    return {
        "data": traces,
        "layout": _layout(
            title=f"|B| on z = {axes['z'][z_mid]:.3f} m",
            xaxis=_axis("x [m]", scaleanchor="y", scaleratio=1),
            yaxis=_axis("y [m]"),
            updatemenus=[
                {
                    "type": "buttons",
                    "direction": "right",
                    "x": 0.0,
                    "y": 1.12,
                    "showactive": True,
                    "buttons": buttons,
                }
            ],
        ),
    }


def optimization_figure(optimization: dict) -> dict:
    history = [float(v) for v in optimization.get("objective_history", [])]
    evaluations = list(range(1, len(history) + 1))
    best = []
    current = float("inf")
    for value in history:
        current = min(current, value)
        best.append(current)
    return {
        "data": [
            {
                "type": "scatter",
                "mode": "lines+markers",
                "x": evaluations,
                "y": history,
                "line": {"color": "#7e96b8", "width": 1},
                "marker": {"size": 4},
                "name": "Evaluated objective",
                "hovertemplate": "Evaluation %{x}<br>Objective %{y:.6f}<extra></extra>",
            },
            {
                "type": "scatter",
                "mode": "lines",
                "x": evaluations,
                "y": best,
                "line": {"color": "#06d6a0", "width": 3},
                "name": "Best so far",
                "hovertemplate": "Evaluation %{x}<br>Best %{y:.6f}<extra></extra>",
            },
        ],
        "layout": _layout(
            title=f"Optimization history: {optimization.get('objective', '')}",
            xaxis=_axis("Evaluation"),
            yaxis=_axis("Objective", type="log" if history and min(history) > 0 else "linear"),
        ),
    }


def bayesian_figure(bayesian: dict) -> dict:
    history = bayesian["history"]
    iterations = [h["iteration"] for h in history]
    objectives = [h["objective"] for h in history]
    best = [h["best_so_far"] for h in history]
    def optional(value):
        if value is None:
            return None
        number = float(value)
        return number if np.isfinite(number) else None

    means = [optional(h.get("gp_mean")) for h in history]
    stds = [optional(h.get("gp_std")) for h in history]
    lower = [m - s if m is not None and s is not None else None for m, s in zip(means, stds)]
    upper = [m + s if m is not None and s is not None else None for m, s in zip(means, stds)]
    ei = [optional(h.get("expected_improvement")) for h in history]
    traces = [
        {
            "type": "scatter",
            "mode": "markers",
            "name": "Evaluated objective",
            "x": iterations,
            "y": objectives,
            "marker": {"color": "#7e96b8", "size": 7},
            "hovertemplate": "Evaluation %{x}<br>Objective %{y:.6f}<extra></extra>",
        },
        {
            "type": "scatter",
            "mode": "lines+markers",
            "name": "Best so far",
            "x": iterations,
            "y": best,
            "line": {"color": "#4cc9f0", "width": 3},
            "marker": {"size": 5},
            "hovertemplate": "Evaluation %{x}<br>Best %{y:.6f}<extra></extra>",
        },
    ]
    if any(v is not None for v in means):
        traces.extend(
            [
                {
                    "type": "scatter",
                    "mode": "lines",
                    "name": "GP lower μ−σ",
                    "x": iterations,
                    "y": lower,
                    "line": {"color": "rgba(76,201,240,0)", "width": 0},
                    "hoverinfo": "skip",
                    "showlegend": False,
                },
                {
                    "type": "scatter",
                    "mode": "lines",
                    "name": "GP posterior μ±σ",
                    "x": iterations,
                    "y": upper,
                    "fill": "tonexty",
                    "fillcolor": "rgba(76,201,240,0.16)",
                    "line": {"color": "rgba(76,201,240,0)", "width": 0},
                    "hovertemplate": "GP μ+σ=%{y:.6f}<extra></extra>",
                },
            ]
        )
    if any(v is not None for v in ei):
        traces.append(
            {
                "type": "scatter",
                "mode": "lines+markers",
                "name": "Expected improvement",
                "x": iterations,
                "y": ei,
                "yaxis": "y2",
                "line": {"color": "#ffd166", "width": 2, "dash": "dot"},
                "marker": {"size": 4},
                "hovertemplate": "EI %{y:.6f}<extra></extra>",
            }
        )
    return {
        "data": traces,
        "layout": _layout(
            title="Bayesian Optimization: GP + Expected Improvement",
            xaxis=_axis("Real solver evaluation"),
            yaxis=_axis("Objective (lower is better)"),
            yaxis2=_axis("Expected improvement", overlaying="y", side="right", showgrid=False),
        ),
    }


def reinforcement_figure(rl: dict) -> dict:
    episodes_data = rl.get("episodes") or []
    episodes = [e["episode"] for e in episodes_data] or list(range(1, len(rl["learning_curve"]) + 1))
    epsilon = [e.get("epsilon") for e in episodes_data]
    traces = [
        {
            "type": "scatter",
            "mode": "lines+markers",
            "name": "Best objective so far",
            "x": episodes,
            "y": rl["learning_curve"],
            "line": {"color": "#f72585", "width": 3},
            "hovertemplate": "Episode %{x}<br>Best objective %{y:.6f}<extra></extra>",
        },
        {
            "type": "bar",
            "name": "Episode reward",
            "x": episodes,
            "y": rl["cumulative_rewards"],
            "marker": {"color": "rgba(6,214,160,0.45)"},
            "yaxis": "y2",
            "hovertemplate": "Episode %{x}<br>Reward %{y:.4f}<extra></extra>",
        },
    ]
    if any(v is not None for v in epsilon):
        traces.append(
            {
                "type": "scatter",
                "mode": "lines",
                "name": "ε (exploration)",
                "x": episodes,
                "y": epsilon,
                "yaxis": "y3",
                "line": {"color": "#ffd166", "width": 2, "dash": "dot"},
                "hovertemplate": "ε %{y:.4f}<extra></extra>",
            }
        )
    return {
        "data": traces,
        "layout": _layout(
            title="Reinforcement Learning: Tabular Q-learning",
            xaxis=_axis("Episode"),
            yaxis=_axis("Objective (lower is better)"),
            yaxis2=_axis("Cumulative reward", overlaying="y", side="right", showgrid=False),
            yaxis3=_axis(
                "ε",
                overlaying="y",
                side="right",
                position=0.88,
                showgrid=False,
                range=[0, 1],
            ),
        ),
    }


def design_comparison_figure(comparison: dict) -> dict:
    candidates = comparison["candidates"]
    names = [c["strategy"] for c in candidates]
    objectives = [c["objective"] for c in candidates]
    initial = objectives[0] if objectives else 0.0
    improvements = [100.0 * (initial - value) / max(initial, 1e-12) for value in objectives]
    hover = []
    for c in candidates:
        physical = c.get("physical") or []
        detail = f"tilt={physical[0]:.3f}" if len(physical) > 0 else ""
        detail += f"<br>current={physical[1]:.0f} A" if len(physical) > 1 else ""
        detail += f"<br>radius scale={physical[2]:.3f}" if len(physical) > 2 else ""
        hover.append(f"{c['strategy']}<br>Objective {c['objective']:.6f}<br>{detail}<extra></extra>")
    return {
        "data": [
            {
                "type": "bar",
                "name": "Objective",
                "x": names,
                "y": objectives,
                "marker": {"color": ["#7e96b8", "#4cc9f0", "#f72585"][: len(candidates)]},
                "text": [f"{value:.5f}" for value in objectives],
                "textposition": "outside",
                "customdata": hover,
                "hovertemplate": "%{customdata}",
            },
            {
                "type": "scatter",
                "mode": "lines+markers",
                "name": "Improvement vs initial",
                "x": names,
                "y": improvements,
                "yaxis": "y2",
                "line": {"color": "#06d6a0", "width": 2, "dash": "dot"},
                "marker": {"size": 7},
                "hovertemplate": "Improvement %{y:.2f}%<extra></extra>",
            },
        ],
        "layout": _layout(
            title=f"Recommended design: {comparison['recommended_strategy']}",
            xaxis=_axis("Design strategy"),
            yaxis=_axis("Objective (lower is better)"),
            yaxis2=_axis("Improvement [%]", overlaying="y", side="right", showgrid=False),
        ),
    }


def equilibrium_figure(equilibrium: dict) -> dict:
    solver = equilibrium.get("solver", "Unknown")
    profiles = equilibrium.get("radial_profiles") or {}
    metrics = equilibrium.get("equilibrium") or {}
    convergence = equilibrium.get("convergence") or {}
    field = equilibrium.get("magnetic_field") or {}
    traces = []

    if field:
        labels = ["mean |B|", "std |B|", "max |B|"]
        values = [
            _number(field.get("mean_abs_B_T")),
            _number(field.get("std_abs_B_T")),
            _number(field.get("max_abs_B_T")),
        ]
        traces.append(
            {
                "type": "bar",
                "name": "Vacuum field",
                "x": labels,
                "y": values,
                "marker": {"color": ["#4cc9f0", "#ffd166", "#f72585"]},
                "text": [f"{v:.4f} T" for v in values],
                "textposition": "outside",
                "hovertemplate": "%{x}=%{y:.5f} T<extra></extra>",
            }
        )
        title = "SIMSOPT Vacuum Field Metrics"
    elif profiles.get("s"):
        s = np.asarray(profiles["s"], dtype=float)
        iota = np.asarray(profiles["iota"], dtype=float)
        beta = np.asarray(profiles.get("beta", iota * 0.0), dtype=float)
        traces.append(
            {
                "type": "scatter",
                "mode": "lines+markers",
                "name": "Rotational transform ι",
                "x": s.tolist(),
                "y": iota.tolist(),
                "line": {"color": "#4cc9f0", "width": 3},
                "hovertemplate": "s=%{x:.3f}<br>ι=%{y:.5f}<extra></extra>",
            }
        )
        traces.append(
            {
                "type": "scatter",
                "mode": "lines",
                "name": "β(s)",
                "x": s.tolist(),
                "y": beta.tolist(),
                "yaxis": "y2",
                "line": {"color": "#f72585", "width": 2, "dash": "dot"},
                "hovertemplate": "s=%{x:.3f}<br>β=%{y:.6f}<extra></extra>",
            }
        )
        title = f"{solver} Radial Equilibrium Profiles"
    else:
        residual = convergence.get("force_residual_samples") or []
        if residual:
            traces.append(
                {
                    "type": "scatter",
                    "mode": "lines+markers",
                    "name": "Force residual samples",
                    "x": list(range(1, len(residual) + 1)),
                    "y": [float(v) for v in residual],
                    "line": {"color": "#4cc9f0", "width": 1},
                    "marker": {"size": 3},
                    "hovertemplate": "Mode sample %{x}<br>Residual %{y:.6f}<extra></extra>",
                }
            )
        else:
            traces.append(
                {
                    "type": "bar",
                    "name": "Convergence",
                    "x": ["Residual", "RMS"],
                    "y": [
                        _number(convergence.get("force_residual")),
                        _number(convergence.get("force_residual_rms")),
                    ],
                    "marker": {"color": ["#4cc9f0", "#06d6a0"]},
                }
            )
        title = f"{solver} Force Balance Residuals"

    annotation = (
        f"{solver} · status={equilibrium.get('status', '—')} · "
        f"converged={convergence.get('converged', '—')}"
    )
    if metrics:
        annotation += (
            f" · R₀={_number(metrics.get('major_radius_m')):.3f} m"
            f" · a={_number(metrics.get('minor_radius_m')):.3f} m"
        )
    return {
        "data": traces,
        "layout": _layout(
            title=title,
            xaxis=_axis("Normalized radius s" if profiles.get("s") else "Metric"),
            yaxis=_axis("ι" if profiles.get("s") else "Value"),
            yaxis2=_axis("β", overlaying="y", side="right", showgrid=False)
            if profiles.get("s")
            else {"showticklabels": False},
            annotations=[
                {
                    "text": annotation,
                    "x": 0.5,
                    "y": 1.08,
                    "xref": "paper",
                    "yref": "paper",
                    "showarrow": False,
                    "font": {"size": 10, "color": "#8ba4c8"},
                }
            ],
        ),
    }


def surrogate_figure(surrogate: dict) -> dict:
    measured = [float(v) for v in surrogate.get("measured_values_T", [])]
    predicted = [float(v) for v in surrogate.get("predicted_values_T", [])]
    samples = list(range(1, len(measured) + 1))
    residuals = [p - m for m, p in zip(measured, predicted)]
    return {
        "data": [
            {
                "type": "scatter",
                "mode": "markers",
                "name": "Solver measured",
                "x": samples,
                "y": measured,
                "marker": {"color": "#4cc9f0", "size": 9},
                "hovertemplate": "Sample %{x}<br>Measured %{y:.6f} T<extra></extra>",
            },
            {
                "type": "scatter",
                "mode": "lines+markers",
                "name": "Surrogate predicted",
                "x": samples,
                "y": predicted,
                "line": {"color": "#f72585", "width": 2},
                "marker": {"size": 6},
                "hovertemplate": "Sample %{x}<br>Predicted %{y:.6f} T<extra></extra>",
            },
            {
                "type": "bar",
                "name": "Prediction error",
                "x": samples,
                "y": residuals,
                "yaxis": "y2",
                "marker": {"color": "rgba(255,209,102,0.5)"},
                "hovertemplate": "Error %{y:.6f} T<extra></extra>",
            },
        ],
        "layout": _layout(
            title=f"Surrogate Validation · Test R²={_number(surrogate.get('test_r2')):.4f}",
            xaxis=_axis("Test sample"),
            yaxis=_axis("Mean |B| [T]"),
            yaxis2=_axis("Prediction error [T]", overlaying="y", side="right", showgrid=False),
        ),
    }


def generate_simulation_visualization(results: dict) -> dict:
    figures: dict[str, dict] = {}
    if "model" in results and "coils" in results:
        figures["coils"] = coil_figure(results["coils"], results.get("model"))
    if "field_lines" in results:
        figures["field_lines"] = field_line_figure(
            results["field_lines"],
            axis_radius=results.get("model", {}).get("major_radius_m"),
        )
    if "poincare" in results:
        figures["poincare"] = poincare_figure(results["poincare"])
    if "field" in results:
        figures["field_slice"] = field_slice_figure(results["field"])
    if "equilibrium" in results:
        figures["equilibrium"] = equilibrium_figure(results["equilibrium"])
    if "surrogate" in results:
        figures["surrogate"] = surrogate_figure(results["surrogate"])
    if "optimization" in results:
        figures["optimization"] = optimization_figure(results["optimization"])
    if "bayesian" in results:
        figures["bayesian"] = bayesian_figure(results["bayesian"])
    if "rl" in results:
        figures["rl"] = reinforcement_figure(results["rl"])
    if "compare" in results:
        figures["design_comparison"] = design_comparison_figure(results["compare"])
    return figures
