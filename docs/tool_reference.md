# Physics Tools 参考

| Tool | 输入 | 输出 | 单位/限制 |
|---|---|---|---|
| `create_stellarator_model` | major/minor radius, field periods, coil count | 几何参数、线圈对象 | m；简化几何 |
| `generate_magnetic_coils` | CoilSet | 中心线、电流、倾角 | m/A |
| `calculate_magnetic_field` | grid 或 points | Bx/By/Bz、|B|、统计 | Tesla；离散细丝 |
| `trace_magnetic_field_lines` | 起点、步长、容差 | 轨迹、|B| 序列、终止状态 | m |
| `generate_poincare_section` | 起点半径、角度、积分长度 | (R,Z,φ) 交点、ι | m/rad |
| `analyze_magnetic_flux_surfaces` | Poincare 数据 | 嵌套/磁岛/随机场启发式分类 | Approximate |
| `solve_mhd_equilibrium` | solver、压力 | 求解器状态、收敛残差、平衡/磁场指标 | 未安装不伪造 |
| `optimize_stellarator_configuration` | 目标函数、迭代数 | 历史曲线、最优参数 | 数学演示指标 |
| `generate_simulation_visualization` | 计算结果 | Plotly JSON | Web 前端格式 |
| `train_surrogate_model` | 模型参数 | R²、MAE、真值/预测 | numpy 最小二乘 |
| `bayesian_optimize_design` | 初始构型、GP/Iter 参数 | EI 收敛历史、后验 σ、最优参数 | 真实 Biot-Savart 评估 |
| `reinforce_design_tuning` | 初始构型、RL 超参 | episode 奖励、Q 表统计、最优参数 | 真实 Biot-Savart 奖励 |
| `compare_design_strategies` | 贝叶斯/RL 结果 | 推荐策略与目标改善 | 仅比较真实目标值 |

完整 Schema 见 `backend/schemas/physics.py`，运行时可访问 `/api/tools`。
