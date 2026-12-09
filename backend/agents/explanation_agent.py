from __future__ import annotations

import json

from . import llm
from .state import AgentState


def generate_report(state: AgentState) -> str:
    physics = state.physics_model
    params = physics["parameters"]
    metrics = state.analysis["metrics"]
    lines = [
        "# 仿星器仿真科学报告",
        "",
        f"**Simulation ID**: `{state.simulation_id}`  ",
        f"**生成时间**: {state.created_at.isoformat(timespec='seconds')}  ",
        f"**求解器**: {physics['solver_name']}  ",
        f"**模型类型**: {physics['model_type']}  ",
        f"**验证状态**: {state.analysis['verification']}",
        "",
        "## 1. 仿真目标",
        "",
        state.request.prompt or "执行默认五周期仿星器磁场仿真演示。",
        "",
        "## 2. 模型参数",
        "",
        "| 参数 | 数值 | 单位 |",
        "|---|---:|---|",
        f"| Major radius | {params['major_radius']} | m |",
        f"| Minor radius | {params['minor_radius']} | m |",
        f"| Field periods | {params['field_periods']} | - |",
        f"| Coil count | {params['coil_count']} | - |",
        f"| Coil current | {params['coil_current']:.0f} | A |",
        f"| Tilt amplitude | {params['tilt_amplitude']:.3f} | rad |",
        "",
        "## 3. 使用的物理方程与数值方法",
        "",
        "- Biot-Savart 定律：`B(r) = mu0 I/(4pi) * Σ dl × (r-r')/|r-r'|^3`，采用离散线段矢量积分。",
        "- 环形背景场：`B_phi = B0 * R0 / R`，仅为教学近似。",
        "- 磁力线方程：`dr/ds = B/|B|`，使用 `scipy.integrate.solve_ivp` 的 RK45 自适应积分。",
        "- Poincaré 截面：利用 `sin(N(phi-phi0)/2)` 事件函数记录对称面交点。",
        "",
        "## 4. Tool 执行记录",
        "",
        "| 步骤 | Tool | 状态 | 耗时 (s) |",
        "|---:|---|---|---:|",
    ]
    for index, call in enumerate(state.tool_calls, 1):
        lines.append(
            f"| {index} | `{call.tool_name}` | {call.execution_status} | {call.execution_time:.3f} |"
        )
    lines.extend(["", "## 5. 计算结果", ""])

    if "field" in metrics:
        m = metrics["field"]
        lines.extend(
            [
                f"- 磁场强度：max = {m['max_field_T']:.4f} T，mean = {m['mean_field_T']:.4f} T，min = {m['min_field_T']:.4f} T。",
                f"- 网格点数：{m['grid_points']}。",
            ]
        )
    if "field_lines" in metrics:
        m = metrics["field_lines"]
        lines.append(f"- 追踪磁力线 {m['line_count']} 条，终止状态：{', '.join(m['termination_statuses'])}。")
    if "poincare" in metrics:
        m = metrics["poincare"]
        iota_text = f"{m['rotational_transform_iota']:.4f}" if m["rotational_transform_iota"] is not None else "不足数据"
        lines.extend(
            [
                f"- Poincaré 交点数：{m['crossing_count']}；旋转变换 iota ≈ {iota_text}。",
                f"- 交点范围：R ∈ [{m['radial_range_m'][0]:.3f}, {m['radial_range_m'][1]:.3f}] m，Z ∈ [{m['vertical_range_m'][0]:.3f}, {m['vertical_range_m'][1]:.3f}] m。",
            ]
        )
    if "flux_surfaces" in metrics:
        lines.append(f"- 磁通面启发式分类：{json.dumps(metrics['flux_surfaces']['classification_counts'], ensure_ascii=False)}。")
    if "equilibrium" in metrics:
        m = metrics["equilibrium"]
        lines.append(f"- 平衡模块：{m['solver']}（状态：{m['status']}；是否为真实 MHD 平衡：{'是' if m['is_mhd_equilibrium'] else '否'}）。")
    if "optimization" in metrics:
        m = metrics["optimization"]
        lines.append(
            f"- 优化目标从 {m['objective_before']:.5f} 降至 {m['objective_after']:.5f}，改善 {m['improvement_percent']:.1f}%，共 {m['evaluation_count']} 次真实场计算。"
        )
    if "surrogate" in metrics:
        lines.append(f"- 代理模型测试集 R² = {metrics['surrogate']['test_r2']:.4f}，训练数据来自 {metrics['surrogate']['solver_calls']} 次求解器调用。")

    if "bayesian_design" in metrics or "rl_design" in metrics:
        lines.extend(
            [
                "",
                "## 6. AI 驱动自动设计（贝叶斯分析 + 强化学习）",
                "",
                "- 设计变量：`tilt_amplitude_rad`、`coil_current_A`、`coil_radius_scale`。",
                "- 目标函数：`std(|B|)/mean(|B|)`，在等离子体区域真实采样点上由 Biot-Savart 求解器计算，数值越小表示场均匀性越好。",
                "- 贝叶斯部分使用 RBF 高斯过程建模目标函数，并通过 Expected Improvement 采集函数选择下一次真实求解器调用。",
                "- 强化学习部分使用表格型 Q-learning，在离散化设计空间中以 ε-greedy 探索，奖励来自真实目标函数的相对改善。",
            ]
        )
        if "bayesian_design" in metrics:
            m = metrics["bayesian_design"]
            lines.append(
                f"- 贝叶斯优化：初始目标 {m['initial_objective']:.5f} → 最优 {m['best_objective']:.5f}，改善 {m['improvement_percent']:.1f}%；最优处后验标准差 {m['posterior_std_at_best']:.5f}，共 {m['solver_calls']} 次真实场计算。"
            )
        if "rl_design" in metrics:
            m = metrics["rl_design"]
            lines.append(
                f"- 强化学习：初始目标 {m['initial_objective']:.5f} → 最优 {m['best_objective']:.5f}，改善 {m['improvement_percent']:.1f}%；{m['episodes']} 个 episode，累计奖励 {m['total_reward']:.3f}。"
            )
        if "design_recommendation" in metrics:
            m = metrics["design_recommendation"]
            lines.append(
                f"- 推荐方案：`{m['recommended_strategy']}`，目标 {m['recommended_objective']:.5f}，相对初始改善 {m['improvement_vs_initial_percent']:.1f}%。"
            )

    lines.extend(["", "## 7. 物理解释", ""])
    lines.append(
        "仿星器依靠三维线圈产生具有旋转变换的磁场，使磁力线在环向前进的同时绕磁轴极向转动，"
        "从而形成嵌套磁通面并约束带电粒子。Poincaré 截面上的闭合曲线对应较好的磁通面；"
        "若交点扩散成带状或团簇，可能意味着磁岛或随机场区域。旋转变换 iota 描述每绕环一周磁力线"
        "在极向转过的圈数，是影响约束的重要参数。"
    )
    if state.analysis["warnings"]:
        lines.extend(["", "### 注意事项", ""] + [f"- {w}" for w in state.analysis["warnings"]])
    lines.extend(
        [
            "",
            "## 8. 模型局限与下一步建议",
            "",
        ]
        + [f"- {item}" for item in state.analysis["limitations"]]
        + [
            "- 下一步可接入 DESC / VMEC++ 获取真实 MHD 平衡，并使用 SIMSOPT 进行工程线圈优化。",
            "- 可增加积分长度与起始点数量，以更可靠地识别磁岛与随机磁场区域。",
            "",
            "> 本报告中的数值全部来自本项目实际执行的 Physics Tools；LLM 仅用于语言润色，不参与数值计算。",
        ]
    )
    report = "\n".join(lines)

    if llm.available():
        facts = {
            "metrics": metrics,
            "parameters": params,
            "verification": state.analysis["verification"],
            "warnings": state.analysis["warnings"],
        }
        polished = llm.polish_explanation(
            facts,
            "你是科学报告润色助手。只能使用给定 JSON 中的数字，禁止新增或改动任何数值、单位、求解器名称。用中文输出简洁段落。",
            state.request.prompt,
        )
        if polished:
            report += "\n\n## 8. LLM 语言润色（仅基于上述计算事实）\n\n" + polished
    return report
