# 系统架构

```text
Web Frontend (React + TS + Plotly.js)
  Dashboard | AI Studio | 3D Lab | Field Explorer | Poincare | Equilibrium
  Optimization | AI Computing | Knowledge | History | Architecture
        |
        v
Backend API (FastAPI REST)
  /api/simulations  /api/demo/run  /api/results/{id}  /api/field/query
        |
        v
Agent Layer (deterministic LangGraph-style state machine; optional LLM)
  Master -> Physics -> Planner -> Tools -> Analysis -> Explanation
        |
        v
Tool Orchestration (Pydantic validated)
  model / coils / field / field lines / poincare / flux / equilibrium
  / optimization / visualization / surrogate
        |
        v
Physics Computation (NumPy + SciPy)
  Biot-Savart filament integration, ODE integration, event detection
        |
        v
Storage
  SQLite metadata, NPZ arrays, JSON full results and reports
```

## 设计原则

- AI 负责理解与编排，物理求解器负责计算。
- 所有 Tool 参数经 Pydantic Schema 校验，禁止动态执行任意代码。
- 每次 Tool 调用记录输入、耗时、状态与输出摘要。
- 专业求解器（DESC/SIMSOPT/VMEC++）在专用 Python 3.12 环境中真实执行，并通过依赖检测明确标注可用性。
