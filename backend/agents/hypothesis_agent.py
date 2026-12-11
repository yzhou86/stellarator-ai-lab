from __future__ import annotations

from .state import AgentState


def generate_hypotheses(state: AgentState) -> list[dict]:
    """Produce bounded, testable hypotheses from tasks, geometry and experiment memory."""
    tasks = set(state.intent.get("tasks", []))
    params = state.intent.get("parameters", {})
    hypotheses = []

    if tasks & {"field", "optimize", "bayesian", "auto_design"}:
        hypotheses.append(
            {
                "hypothesis_id": "H-FIELD-UNIFORMITY",
                "statement": "在当前线圈数约束下，调整 tilt 与 coil_radius_scale 可降低等离子体区域 |B| 的相对标准差。",
                "rationale": "场均匀性目标 std(|B|)/mean(|B|) 对线圈几何敏感；贝叶斯与 Q-learning 可搜索该折中。",
                "test_tool": "bayesian_optimize_design / reinforce_design_tuning",
                "criterion": "最优目标低于初始目标，且所有目标值来自真实 Biot-Savart 评估。",
                "status": "proposed",
                "evidence_ids": [],
            }
        )

    if "equilibrium" in tasks:
        hypotheses.append(
            {
                "hypothesis_id": "H-MHD-EQUILIBRIUM",
                "statement": "当前初始构型可由 DESC 或 VMEC++ 求得固定边界 MHD 平衡，且力残差低于 1e-3。",
                "rationale": "专业求解器已在隔离 Python 环境中安装；若残差过大则假设被证伪。",
                "test_tool": "solve_mhd_equilibrium",
                "criterion": "result.is_mhd_equilibrium=true 且 convergence.converged=true。",
                "status": "proposed",
                "evidence_ids": [],
            }
        )

    if tasks & {"trace", "poincare", "flux"}:
        hypotheses.append(
            {
                "hypothesis_id": "H-NESTED-SURFACES",
                "statement": "多条磁力线在对称面的交点将呈现近似嵌套曲线，旋转变换 ι 在有限采样下稳定。",
                "rationale": "有限长度 RK45 积分与 Poincaré 事件检测提供可检验的交点分布。",
                "test_tool": "trace_magnetic_field_lines / generate_poincare_section",
                "criterion": "交点数不少于 40，且 ι 估计非空；否则标记为证据不足。",
                "status": "proposed",
                "evidence_ids": [],
            }
        )

    if state.experiment_memory:
        best = max(state.experiment_memory, key=lambda item: item.get("similarity", 0))
        hypotheses.append(
            {
                "hypothesis_id": "H-MEMORY-REUSE",
                "statement": f"参考历史实验 {best['simulation_id']} 的相似构型可减少重复试错。",
                "rationale": best.get("lesson", "历史记忆提供参数与验证参考。"),
                "test_tool": "memory_agent.recall_experiments",
                "criterion": "本次规划已检索历史实验并记录相似度。",
                "status": "supported",
                "evidence_ids": [],
            }
        )

    if not hypotheses:
        hypotheses.append(
            {
                "hypothesis_id": "H-BASELINE",
                "statement": "当前几何可以生成可计算的三维磁场与磁力线基线。",
                "rationale": f"几何参数：R0={params.get('major_radius')} m，a={params.get('minor_radius')} m，NFP={params.get('field_periods')}。",
                "test_tool": "calculate_magnetic_field",
                "criterion": "Biot-Savart 解析基准验证通过。",
                "status": "proposed",
                "evidence_ids": [],
            }
        )
    return hypotheses
