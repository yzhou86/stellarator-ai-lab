# 数值方法与验证

## 磁场积分
- 线圈离散为 `segments_per_coil` 段，默认 160，安全上限 1200。
- 所有线圈线段合并后按块向量化计算，避免 Python 逐线圈循环开销。
- 网格点数上限 32768；网格分辨率上限 40。
- 提供 regularization 参数处理源点奇异性，默认 0。

## ODE 积分
- `solve_ivp` + RK45（可选 DOP853），默认 rtol=1e-7、atol=1e-9。
- 处理低场、越界、积分失败三类终止状态。
- 最大积分长度上限 2000 m，默认磁力线 100 m、Poincaré 240 m（Web 交互友好）。

## 验证状态
- `Verified`：解析基准通过。
- `Approximate`：简化模型/启发式分析。
- `Unverified` / `Failed` / `Mock`：按实际状态标注，Mock 不用于物理结果。

## 结果可追溯性
- SQLite：`data/experiments.db` 保存实验元数据。
- NPZ：`data/results/{id}.npz` 保存大型数值数组。
- JSON：`data/results/{id}.json` 保存完整 Tool 记录与报告。
