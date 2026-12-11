# Agent 设计

## 角色
- Master Agent：意图识别、编排、汇总报告。
- Physics Agent：选择物理模型、校验参数。
- Memory Agent：从 SQLite 历史实验检索相似构型与经验教训。
- Hypothesis Agent：生成可检验假设、判据与对应工具。
- Simulation Agent：生成结构化计算计划。
- Reflection Agent：工具失败后提出有界参数修正与重试。
- Analysis Agent：从 Tool 输出计算指标、给出 warnings。
- Verifier Agent：数值、物理与证据链独立验证。
- Explanation Agent：生成中文报告，可选 LLM 语言润色。
- Reviewer Agent：审查报告与证据链是否一致。

## Agentic 科学闭环

工作流在 Physics Agent 之后先检索历史实验并生成假设，再规划工具链。每次成功工具调用都会生成 `evidence_id` 与 `EvidenceRecord`，分析指标和报告均引用该证据链。工具失败时 Reflection Agent 最多提出两次有界修正；Verifier Agent 对 MHD 声明、力残差、真实评估次数和证据完整性做独立裁决；Reviewer Agent 在报告生成后检查措辞是否与证据一致。

请求可设置 `checkpoints=["plan"]`。此时 Planner 完成后工作流进入 `awaiting_approval`，前端通过 `/api/simulations/{id}/checkpoint` 展示假设与计划，用户调用 `/api/simulations/{id}/approve` 后才继续执行工具。

## 状态机
`pending -> running -> completed | failed`，每个节点有独立输入/输出，日志带真实时间戳。

## 安全边界
- Tool 只能调用注册函数；参数经 Pydantic `extra="forbid"` 校验。
- 禁止 Shell 执行与动态 Python 执行。
- 限制网格规模、积分长度、线圈数量、采样点数。
- LLM 只能润色文字，输入为已计算事实 JSON，不能生成数值。

## AI 自动设计扩展

Physics Agent 的意图识别新增任务类型：`bayesian`、`rl`、`auto_design`。当检测到“自动设计/最佳磁场设计/贝叶斯/强化学习”等关键词时，Simulation Agent 会规划：

```text
model -> coils -> bayesian_optimize_design -> reinforce_design_tuning -> compare_design_strategies
```

两个算法共享同一个真实 Biot-Savart 评估器。设计变量为 `tilt_amplitude`、`coil_current`、`coil_radius_scale`；目标函数为场均匀性指标。Analysis Agent 会从真实历史中计算改善率、后验不确定性与 RL 累计奖励，Explanation Agent 生成专门章节。

## 无 API Key 行为
系统使用确定性关键词意图解析器与模板报告，所有物理计算照常执行。
