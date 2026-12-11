from __future__ import annotations

import numpy as np

from .state import AgentState


def analyze_results(state: AgentState) -> dict:
    results = state.results
    metrics: dict = {}
    warnings: list[str] = []

    if "field" in results:
        field = results["field"]
        metrics["field"] = {
            "max_field_T": field["max_field"],
            "mean_field_T": field["mean_field"],
            "min_field_T": field.get("min_field"),
            "grid_points": len(field["field_magnitude"]),
        }
    if "field_lines" in results:
        lines = results["field_lines"]["lines"]
        closure = []
        for line in lines:
            pts = np.asarray(line["points"])
            closure.append(float(np.linalg.norm(pts[-1] - pts[0])) if len(pts) > 1 else None)
        metrics["field_lines"] = {
            "line_count": len(lines),
            "steps": [line["n_steps"] for line in lines],
            "termination_statuses": [line["status"] for line in lines],
            "start_end_distance_m": closure,
        }
        if any(status != "max_length_reached" for status in metrics["field_lines"]["termination_statuses"]):
            warnings.append("部分磁力线因低场、越界或数值原因提前终止。")
    if "poincare" in results:
        poincare = results["poincare"]
        iotas = [line["iota"] for line in poincare["points"] if line.get("iota") is not None]
        metrics["poincare"] = {
            "crossing_count": poincare["crossing_count"],
            "radial_range_m": poincare["radial_range_m"],
            "vertical_range_m": poincare["vertical_range_m"],
            "rotational_transform_iota": float(np.mean(iotas)) if iotas else None,
        }
        if poincare["crossing_count"] < 40:
            warnings.append("Poincaré 交点数量较少，拓扑结论可信度有限。")
    if "flux" in results:
        counts: dict[str, int] = {}
        for line in results["flux"]["per_line"]:
            key = line["classification"]
            counts[key] = counts.get(key, 0) + 1
        metrics["flux_surfaces"] = {
            "classification_counts": counts,
            "mean_iota": results["flux"]["mean_rotational_transform"],
        }
        if "possible_magnetic_island" in counts:
            warnings.append("检测到可能的磁岛特征；当前仅为统计启发式判断。")
        if "possible_stochastic_region" in counts:
            warnings.append("检测到可能的随机场区域；需要更长积分确认。")
    if "equilibrium" in results:
        metrics["equilibrium"] = {
            "solver": results["equilibrium"]["solver"],
            "status": results["equilibrium"]["status"],
            "is_mhd_equilibrium": results["equilibrium"].get("is_mhd_equilibrium", False),
        }
    if "optimization" in results:
        opt = results["optimization"]
        metrics["optimization"] = {
            "objective_before": opt["objective_before"],
            "objective_after": opt["objective_after"],
            "improvement_percent": opt["improvement_percent"],
            "evaluation_count": opt["evaluation_count"],
        }
    if "surrogate" in results:
        metrics["surrogate"] = {
            "test_r2": results["surrogate"]["test_r2"],
            "solver_calls": results["surrogate"]["solver_calls"],
        }
    if "bayesian" in results:
        bayes = results["bayesian"]
        metrics["bayesian_design"] = {
            "initial_objective": bayes["initial_objective"],
            "best_objective": bayes["best_objective"],
            "improvement_percent": bayes["improvement_percent"],
            "posterior_std_at_best": bayes["posterior_std_at_best"],
            "solver_calls": bayes["solver_calls"],
        }
    if "rl" in results:
        rl = results["rl"]
        metrics["rl_design"] = {
            "initial_objective": rl["initial_objective"],
            "best_objective": rl["best_objective"],
            "improvement_percent": rl["improvement_percent"],
            "episodes": len(rl["episodes"]),
            "total_reward": rl["total_reward"],
            "solver_calls": rl["solver_calls"],
        }
    if "compare" in results:
        metrics["design_recommendation"] = {
            "recommended_strategy": results["compare"]["recommended_strategy"],
            "recommended_objective": results["compare"]["recommended_objective"],
            "improvement_vs_initial_percent": results["compare"]["improvement_vs_initial_percent"],
        }

    verification = "Approximate"
    if "field" in results and results["field"].get("validation") == "Verified":
        verification = "Verified (Biot-Savart analytic benchmark passed)"
    return {
        "metrics": metrics,
        "verification": verification,
        "warnings": warnings,
        "limitations": [
            "简化模块化线圈与环形背景场不构成真实仿星器磁平衡。",
            "Poincaré 拓扑分类为启发式分析，不是严格的磁岛证明。",
            "所有数值来自本项目已执行的工具；专业求解器与简化模型已通过 is_mhd_equilibrium 明确区分。",
            "贝叶斯/强化学习优化的是所定义的场均匀性指标，不代表真实聚变性能或准对称性。",
        ],
    }
