# Stellarator AI Lab

基于 AI Agent 的仿星器物理仿真与智能优化研究平台。

**核心理念：AI 负责理解和编排，物理求解器负责计算，数值验证负责保证可信，Web 可视化负责解释。**

当前实现覆盖 MD 文档的 Phase 1（基础仿真平台）与 Phase 2（Agent 工作流），并提供 Phase 3/4 的 Adapter 与 AI 模块入口。

---

## 1. 快速启动

### 本地开发

```bash
# 后端
python3 -m venv .venv
source .venv/bin/activate
pip install -e .
uvicorn backend.main:app --reload --port 8000

# 前端（另开终端）
cd frontend
npm install
npm run dev
```

浏览器访问 <http://localhost:5173>。后端 API 文档：<http://localhost:8000/docs>。

### Docker Compose

```bash
docker compose up --build
```

前端 `http://localhost:5173`，后端 `http://localhost:8000`。

---

## 2. 一键 Demo

打开首页或 AI Simulation Studio，点击 **Run Stellarator Demo**。

系统真实执行：

1. `create_stellarator_model` — 五周期螺旋绕组几何
2. `generate_magnetic_coils` — 三维线圈中心线
3. `calculate_magnetic_field` — Biot-Savart 磁场网格
4. `trace_magnetic_field_lines` — RK45 磁力线
5. `generate_poincare_section` — 对称面交点与旋转变换
6. Analysis / Explanation Agent — 指标分析与科学报告

也可命令行运行：

```bash
PYTHONPATH=. python scripts/run_demo.py
```

每次实验保存：

- `data/experiments.db`：实验元数据
- `data/results/{id}.npz`：大型数值数组
- `data/results/{id}.json`：完整 Tool 记录、分析与报告（仿真结果样例）

---

## 3. LLM 配置（可选）

不配置 API Key 时，系统使用**确定性离线规划器**，所有仿真照常运行。

当前项目已配置阿里云千问 OpenAI 兼容接口（DashScope），模型 `qwen3.8-flash`。配置位于 `.env`（已被 `.gitignore` 忽略）：

```bash
STELLARATOR_LLM_BASE_URL=https://dashscope.aliyuncs.com/compatible-mode/v1
STELLARATOR_LLM_MODEL=qwen3.8-flash
```

LLM 现在参与：
- 自然语言意图解析（严格 JSON 输出 + Pydantic 参数校验，不合法值自动回退到确定性解析）
- 科学报告语言润色

安全约束：LLM 只接收已计算事实 JSON，系统提示禁止新增或改动任何数值、单位与求解器名称；LLM 不参与物理计算。无 API Key 时自动回退到确定性离线规划器。

---

## 4. 目录结构

```text
backend/
  main.py                 FastAPI 入口
  config.py               运行配置与安全上限
  agents/                 Master/Physics/Simulation/Analysis/Explanation + workflow
  tools/                  10 个注册 Physics Tool
  physics/                常数、坐标、Biot-Savart、场模型、ODE、验证
  solvers/                DESC / SIMSOPT / VMEC++ 可用性检测 Adapter
  ml/                     代理模型
  storage/                SQLite / NPZ / JSON
  schemas/                Pydantic 参数 Schema
  prompts/                Agent 提示词模板
  tests/                  单元测试
frontend/
  src/pages/              11 个页面
  src/components/         Layout / Plot / UI
  src/services/           API 客户端
docs/                     架构、物理、数值、Agent、Tool 文档
scripts/                  初始化与 Demo
```

---

## 5. 科学真实性说明

- 磁场来自离散细丝 Biot-Savart 积分，并通过圆形线圈轴线解析解基准验证。
- 磁力线来自 `scipy.integrate.solve_ivp` 的 RK45 积分。
- 默认几何是**简化螺旋绕组（torsatron-like）**，不是工程线圈设计，也不是真实 MHD 平衡。
- Poincaré 磁岛/随机场分类是统计启发式判断，不能作为严格证明。
- DESC / VMEC++ 未安装时，系统明确显示 `solver_unavailable` 或 `SimplifiedFieldLineModel`，绝不伪装专业求解结果。
- 优化目标是数学演示指标，不代表真实核聚变性能。

---

## 6. 测试

```bash
.venv/bin/python -m pytest backend/tests -q
```

覆盖：Biot-Savart 对称性与解析解对比、磁场叠加、磁力线收敛与低场处理、Poincaré 周期性、Schema 校验、Agent Workflow 端到端。

---

## 7. API 速查

| Endpoint | 用途 |
|---|---|
| `POST /api/demo/run` | 启动完整 Demo |
| `POST /api/simulations` | 启动自定义仿真 |
| `GET /api/simulations/{id}` | 查询任务状态与实时日志 |
| `GET /api/results/{id}` | 获取完整结果 JSON |
| `GET /api/experiments` | 实验历史 |
| `POST /api/field/query` | 指定坐标磁场查询 |
| `GET /api/tools` | 已注册工具列表 |
| `GET /api/system/status` | LLM / 求解器 / Agent 状态 |
