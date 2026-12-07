# Agent 设计

## 角色
- Master Agent：意图识别、编排、汇总报告。
- Physics Agent：选择物理模型、校验参数。
- Simulation Agent：生成结构化计算计划。
- Analysis Agent：从 Tool 输出计算指标、给出 warnings。
- Explanation Agent：生成中文报告，可选 LLM 语言润色。

## 状态机
`pending -> running -> completed | failed`，每个节点有独立输入/输出，日志带真实时间戳。

## 安全边界
- Tool 只能调用注册函数；参数经 Pydantic `extra="forbid"` 校验。
- 禁止 Shell 执行与动态 Python 执行。
- 限制网格规模、积分长度、线圈数量、采样点数。
- LLM 只能润色文字，输入为已计算事实 JSON，不能生成数值。

## 无 API Key 行为
系统使用确定性关键词意图解析器与模板报告，所有物理计算照常执行。
