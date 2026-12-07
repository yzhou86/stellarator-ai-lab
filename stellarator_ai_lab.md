# Stellarator AI Lab
## 基于 AI Agent 的仿星器物理仿真与智能优化研究平台

**Project Name:** Stellarator AI Lab  
**Project Type:** Python + AI Agent + Scientific Computing + Web Visualization  
**Version:** 1.0  
**Primary Language:** Python  
**Interface Language:** 中文为主，专业术语保留英文  
**Project Goal:** 构建一个由自然语言驱动的仿星器物理仿真智能体平台，通过 AI Agent 自动理解仿真需求、规划计算任务、调用底层物理计算工具、执行仿真、分析数据、生成可视化结果，并解释背后的科学原理。

---

# 1. 项目背景与目标

## 1.1 项目背景

核聚变是未来能源的重要研究方向。

磁约束核聚变主要包括托卡马克（Tokamak）和仿星器（Stellarator）两种技术路线。

仿星器通过复杂的三维磁体线圈产生特殊的磁场结构，使高温等离子体能够沿磁力线被约束在特定区域内。

与托卡马克相比，仿星器具有不依赖大型等离子体环向电流、具备稳态运行潜力等特点。

本项目以仿星器为研究对象，利用 AI Agent、Python 科学计算和数值仿真技术，构建一个交互式的仿星器研究实验室。

项目不是为了实现完整的商业核聚变反应堆仿真，而是从基础磁场计算开始，逐步建立真实、可验证、可扩展的物理仿真能力。

## 1.2 核心目标

构建一个完整的 AI Physics Simulation 工作流：

```text
User Natural Language Prompt
           |
           v
     AI Agent Planner
           |
           v
     Physics Modeling
           |
           v
     Simulation Planning
           |
           v
       Tool Calling
           |
           v
   Physics Simulation Engine
           |
           v
    Numerical Computation
           |
           v
       Result Analysis
           |
           v
     Visualization Engine
           |
           v
     AI Explanation Agent
           |
           v
   Scientific Simulation Report
```

用户只需要输入自然语言需求，例如：

> 创建一个五周期仿星器模型，设置基础磁场参数，计算三维磁场分布，追踪磁力线，生成 Poincaré 截面，并分析磁通面是否存在明显的磁岛结构。

AI Agent 应自动完成：

1. 理解用户的物理研究需求。
2. 将自然语言转换成结构化仿真参数。
3. 规划需要执行的物理计算步骤。
4. 调用对应 Python Tool。
5. 执行磁场计算。
6. 追踪磁力线。
7. 生成 Poincaré 截面。
8. 计算磁场和磁力线相关指标。
9. 自动生成三维可视化。
10. 分析计算结果。
11. 使用自然语言解释物理现象。
12. 生成完整仿真报告。

必须确保所有仿真结果来自实际计算，LLM 不允许虚构物理计算结果。

---

# 2. 产品设计

## 2.1 产品定位

Stellarator AI Lab 是一个面向科学计算学习和研究的交互式实验平台。

主要包含三个部分：

### A. AI Simulation Studio

通过自然语言与 AI Agent 交互，创建、执行和管理仿真任务。

### B. Physics Visualization Lab

提供三维磁体、磁场、磁力线、磁通面和 Poincaré 截面的可视化。

### C. Scientific Knowledge Center

通过交互式教学页面解释仿星器原理、数学公式、物理模型、算法和仿真结果。

## 2.2 产品设计原则

- 科学真实性：核心物理结果必须由实际数值算法计算。
- Agent 驱动：所有主要仿真任务由 Agent 规划并通过 Tools 执行。
- 可解释性：展示每一步计算的输入、公式、算法和结果。
- 可视化：尽可能使用三维交互图形展示仿真结果。
- 可扩展性：支持后续接入专业仿星器求解器。
- 可复现性：每次仿真保存参数、代码版本、算法配置和结果。
- 教育性：让用户不仅看到结果，还能理解为什么会得到这些结果。

---

# 3. 总体技术架构

采用分层架构。

```text
+------------------------------------------------------+
|                    WEB FRONTEND                      |
|                                                      |
|  Dashboard | AI Studio | 3D Visualization | Theory   |
|                                                      |
+---------------------------+--------------------------+
                            |
                            v
+------------------------------------------------------+
|                    BACKEND API                       |
|                                                      |
|              FastAPI REST / WebSocket                |
|                                                      |
+---------------------------+--------------------------+
                            |
                            v
+------------------------------------------------------+
|                  AI AGENT LAYER                      |
|                                                      |
|  Intent Understanding                                |
|  Physics Planner                                     |
|  Simulation Planner                                  |
|  Tool Calling                                        |
|  Result Analysis                                     |
|  Explanation Agent                                   |
|                                                      |
+---------------------------+--------------------------+
                            |
                            v
+------------------------------------------------------+
|                  TOOL ORCHESTRATION                  |
|                                                      |
|  Magnetic Field Tool                                 |
|  Coil Modeling Tool                                  |
|  Field Line Tracing Tool                             |
|  Poincare Analysis Tool                              |
|  Equilibrium Solver Tool                             |
|  Optimization Tool                                   |
|  Visualization Tool                                  |
|                                                      |
+---------------------------+--------------------------+
                            |
                            v
+------------------------------------------------------+
|                PHYSICS COMPUTATION                    |
|                                                      |
|  NumPy / SciPy / JAX                                 |
|  Biot-Savart Law                                     |
|  ODE Integration                                     |
|  Magnetic Field Calculations                         |
|  SIMSOPT Adapter                                     |
|  DESC Adapter                                        |
|  VMEC++ Adapter                                      |
|                                                      |
+---------------------------+--------------------------+
                            |
                            v
+------------------------------------------------------+
|                  DATA & STORAGE                      |
|                                                      |
|  Simulation Parameters                               |
|  Simulation Results                                  |
|  HDF5 / JSON / NumPy                                 |
|  Experiment History                                  |
|  Generated Figures                                   |
|                                                      |
+------------------------------------------------------+
```

## 3.1 技术选型

| 模块 | 推荐技术 | 用途 |
|---|---|---|
| 编程语言 | Python 3.11+ | 核心开发语言 |
| Web Backend | FastAPI | API 服务 |
| Frontend | React + TypeScript | Web 页面 |
| UI | Ant Design / Tailwind CSS | 页面组件 |
| Agent Framework | LangGraph | Agent 状态机与流程管理 |
| LLM | OpenAI-compatible API | 自然语言理解和分析 |
| Scientific Computing | NumPy | 数值计算 |
| Numerical Solver | SciPy | ODE 数值求解 |
| Differentiable Computing | JAX | 自动微分和加速 |
| Physics Visualization | PyVista | 三维科学可视化 |
| Interactive Charts | Plotly | 交互式图表 |
| 3D Web Rendering | Plotly.js / vtk.js | 浏览器三维展示 |
| Data Storage | SQLite | 初期实验元数据 |
| Scientific Data | HDF5 / NumPy NPZ | 仿真数据 |
| Task Execution | Python Asyncio | 异步任务 |
| Testing | Pytest | 自动化测试 |
| Deployment | Docker Compose | 本地部署 |

注意：

初期不要引入过多复杂基础设施。

不需要 Kubernetes、Kafka、Redis 等大型分布式系统。

先建立一个能够完整运行的单机科研仿真实验平台。

---

# 4. AI Agent 系统设计

这是项目的核心。

Agent 不应该只是一个能够回答核聚变知识的聊天机器人，而应该是一个真正可以执行科学计算任务的智能体。

## 4.1 Agent 角色设计

采用一个主控 Agent + 多个专业 Agent 的架构。

### 1. Master Agent

负责整体任务管理。

主要职责：

- 理解用户自然语言需求。
- 判断仿真任务类型。
- 制定执行计划。
- 调用专业 Agent。
- 管理执行状态。
- 收集仿真结果。
- 生成最终报告。

### 2. Physics Agent

负责物理问题理解。

主要职责：

- 识别用户研究的物理对象。
- 解释相关物理概念。
- 选择合适的物理模型。
- 检查参数的物理意义。
- 解释计算结果。

### 3. Simulation Agent

负责仿真任务规划和执行。

主要职责：

- 将研究目标转换成计算步骤。
- 选择对应 Physics Tools。
- 设置计算参数。
- 调用数值计算程序。
- 检查计算是否成功。
- 处理数值异常。

### 4. Analysis Agent

负责仿真数据分析。

主要职责：

- 计算物理指标。
- 分析磁场分布。
- 分析磁力线。
- 检查 Poincaré 截面。
- 识别磁岛和随机磁场区域。
- 比较不同仿真结果。

### 5. Explanation Agent

负责生成科学解释。

主要职责：

- 解释每个计算步骤。
- 解释所使用的数学公式。
- 解释物理现象。
- 生成图表说明。
- 生成实验报告。

## 4.2 Agent 工作流程

采用 LangGraph 实现状态管理和工作流编排。

```text
START
  |
  v
Master Agent
  |
  v
Understand User Intent
  |
  v
Physics Agent
  |
  v
Validate Physics Parameters
  |
  v
Simulation Planner
  |
  v
Execute Physics Tools
  |
  +------> Magnetic Field Calculation
  |
  +------> Field Line Tracing
  |
  +------> Poincare Analysis
  |
  +------> Equilibrium Calculation
  |
  v
Result Validation
  |
  v
Analysis Agent
  |
  v
Explanation Agent
  |
  v
Generate Report
  |
  v
END
```

要求：

- 每个节点具有独立输入和输出。
- Agent 状态必须能够持久化。
- 每次 Tool 调用需要记录参数和执行结果。
- 支持任务执行进度展示。
- 支持异常处理和重试。
- 对长时间仿真任务支持中断。
- 对高成本计算增加用户确认机制。
- 仿真结果必须保留原始数据。

Agent 不得直接通过自然语言修改底层任意 Python 代码并执行。

所有 Tool 调用必须经过明确的参数 Schema 校验。

---

# 5. Physics Tools 设计

底层 Physics Tools 是整个系统最重要的部分。

所有 Tool 都应当设计成独立 Python 函数，具有明确的输入参数、输出数据结构、单位说明和异常处理。

建议使用 Pydantic 定义输入输出 Schema。

## 5.1 Tool 1：Stellarator Model Generator

工具名称：

`create_stellarator_model`

功能：

创建一个简化仿星器三维几何模型。

输入：

```json
{
  "major_radius": 1.0,
  "minor_radius": 0.2,
  "field_periods": 5,
  "coil_count": 10,
  "geometry_type": "simplified"
}
```

参数说明：

- major_radius：环向大半径。
- minor_radius：模型特征小半径。
- field_periods：场周期数。
- coil_count：线圈数量。
- geometry_type：几何模型类型。

输出：

- 模型几何参数。
- 线圈中心线坐标。
- 三维线圈数据。
- 模型可视化数据。

第一版采用参数化简化几何模型。

必须区分示意性线圈几何和真实工程线圈设计。

## 5.2 Tool 2：Magnetic Coil Generator

工具名称：

`generate_magnetic_coils`

功能：

创建仿星器磁体线圈。

支持：

- Circular Coil。
- Toroidal Coil。
- Modular Coil。
- 简化三维周期性线圈。

输入：

- 线圈数量。
- 场周期数。
- 电流大小。
- 线圈几何参数。
- 线圈位置。

输出：

- 线圈三维坐标。
- 线圈电流。
- 线圈几何信息。
- 三维可视化对象。

第一版不要求实现真实 HTS 磁体结构。

## 5.3 Tool 3：Magnetic Field Calculator

工具名称：

`calculate_magnetic_field`

功能：

使用毕奥-萨伐尔定律计算三维磁场。

基本公式：

\[
\mathbf B(\mathbf r)=
\frac{\mu_0 I}{4\pi}
\oint
\frac{d\mathbf l \times (\mathbf r-\mathbf r')}
{|\mathbf r-\mathbf r'|^3}
\]

其中：

- I：线圈电流。
- dl：线圈微元。
- r：计算位置。
- r'：线圈微元的位置。
- μ0：真空磁导率。

要求：

- 支持单个线圈。
- 支持多个线圈叠加。
- 支持三维空间网格计算。
- 支持指定坐标计算磁场。
- 支持批量计算。
- 支持磁场矢量可视化。
- 支持磁场强度等值面。

输出：

```json
{
  "field_components": {
    "Bx": [],
    "By": [],
    "Bz": []
  },
  "field_magnitude": [],
  "max_field": 0.0,
  "mean_field": 0.0,
  "unit": "Tesla"
}
```

要求实现两种计算模式：

1. Direct Biot-Savart：直接积分，用于基础教学和验证。
2. Optimized Calculation：采用 NumPy 向量化或专业软件加速。

必须检查磁场计算的单位、数值精度和积分收敛性。

## 5.4 Tool 4：Magnetic Field Line Tracer

工具名称：

`trace_magnetic_field_lines`

功能：

追踪磁力线。

使用：

\[
\frac{d\mathbf r}{ds}
=
\frac{\mathbf B(\mathbf r)}
{|\mathbf B(\mathbf r)|}
\]

数值积分使用：

`scipy.integrate.solve_ivp`

优先使用 RK45，支持后续切换 DOP853。

输入：

- 初始位置。
- 积分步长控制。
- 最大积分长度。
- 磁场模型。
- 积分容差。

输出：

- 磁力线三维坐标。
- 积分步数。
- 数值误差估计。
- 终止原因。
- 磁场强度沿轨迹变化。

必须处理：

- 磁场为零或过小的区域。
- 积分超出计算区域。
- 数值发散。
- 积分步长异常。

## 5.5 Tool 5：Poincare Section Analyzer

工具名称：

`generate_poincare_section`

功能：

生成磁力线的 Poincaré 截面。

原理：

让磁力线每次经过指定环向截面时，记录其极向位置。

对于柱坐标：

\[
R=\sqrt{x^2+y^2}
\]

\[
\phi=\operatorname{atan2}(y,x)
\]

选择固定环向角度：

\[
\phi=\phi_0+2\pi k/N
\]

其中 N 是场周期数。

输出：

- Poincaré 点集。
- 截面位置。
- 磁力线编号。
- 迭代次数。
- 磁通面结构的可视化数据。

注意：

不能简单地将任意磁力线上的离散点误判为磁岛。

应结合旋转变换、磁通面结构和足够的积分长度进行分析。

## 5.6 Tool 6：Magnetic Flux Surface Analyzer

工具名称：

`analyze_magnetic_flux_surfaces`

功能：

分析磁通面结构。

研究内容：

- 磁轴。
- 嵌套磁通面。
- 磁面闭合情况。
- 磁岛结构。
- 随机磁场区域。

第一版使用 Poincaré 截面和磁力线数据进行基础分析。

后续接入 DESC 和 VMEC++，使用专业平衡求解器计算真正的等离子体磁通面。

## 5.7 Tool 7：Equilibrium Solver

工具名称：

`solve_mhd_equilibrium`

功能：

计算等离子体 MHD 平衡。

优先通过 Adapter 接入 DESC。

输入：

- 等离子体边界。
- 压力剖面。
- 电流剖面或相应平衡参数。
- 磁场配置。
- 数值求解参数。

输出：

- 平衡求解状态。
- 磁通面数据。
- 磁轴位置。
- 压力分布。
- 磁场分布。
- 数值收敛信息。

第一版可以暂时提供 Mock Adapter，但必须明确标注为模拟数据，不能伪装成真实 DESC 计算结果。

## 5.8 Tool 8：Stellarator Optimization

工具名称：

`optimize_stellarator_configuration`

功能：

对线圈参数或磁场配置进行优化。

第一版使用：

- SciPy Optimize。
- Differential Evolution。
- Bayesian Optimization（可选）。

优化目标可以包括：

- 磁场均匀性。
- 磁场误差。
- 磁力线闭合程度。
- 线圈几何复杂度。
- 预定义的磁场目标函数。

后续接入 SIMSOPT 和 DESC 的专业优化目标。

必须明确：

简化模型中的优化目标仅代表数学演示指标，不代表真实核聚变性能。

## 5.9 Tool 9：Visualization Generator

工具名称：

`generate_simulation_visualization`

功能：

生成：

- 三维磁体线圈。
- 三维磁力线。
- 磁场矢量。
- 磁场强度云图。
- Poincaré 截面。
- 磁通面。
- 参数变化曲线。
- 优化过程曲线。

输出支持 Plotly JSON 和适合 Web 前端的数据格式。

---

# 6. 仿真物理模型设计

项目必须从简到难，采用分阶段物理模型。

## Level 1：基础磁场模型

使用简化的环形背景磁场与离散三维线圈模型。

目的：

- 理解磁场矢量。
- 学习线圈几何。
- 实现磁场叠加。
- 观察三维磁场结构。

注意：

简单的环形背景磁场只是教学近似，不等于真实仿星器磁场。

## Level 2：三维线圈磁场模型

使用 Biot-Savart 定律计算线圈产生的三维磁场。

目的：

- 研究线圈结构。
- 观察不同线圈参数的影响。
- 实现磁力线追踪。
- 绘制 Poincaré 截面。

## Level 3：磁场拓扑分析

研究：

- Magnetic Axis。
- Magnetic Flux Surfaces。
- Rotational Transform。
- Magnetic Islands。
- Stochastic Magnetic Fields。

## Level 4：MHD Equilibrium

接入 DESC 或 VMEC++。

研究：

- 理想 MHD 平衡。
- 等离子体压力。
- 磁场约束。
- 磁通面。
- 磁平衡优化。

## Level 5：Stellarator Optimization

研究：

- Quasisymmetry。
- Quasi-Isodynamic Configuration。
- Coil Optimization。
- Magnetic Field Optimization。

---

# 7. AI for Physics 模块

在基础物理计算能够正确运行后，增加 AI 科学计算能力。

## 7.1 PINN

Physics-Informed Neural Networks。

研究如何利用神经网络和物理方程约束进行物理场近似建模。

技术：

- PyTorch。
- Automatic Differentiation。
- PDE Residual。
- Boundary Conditions。
- Physics Loss。

初期实现一个独立的简化 PDE 教学案例，不要直接把 PINN 用作仿星器完整平衡求解器。

## 7.2 Neural Operator

研究 Fourier Neural Operator 和 DeepONet。

目标：

利用传统物理求解器生成训练数据，训练快速代理模型。

工作流：

```text
Generate Simulation Parameters
           |
           v
Run Physics Solver
           |
           v
Collect Simulation Results
           |
           v
Build Training Dataset
           |
           v
Train Neural Operator
           |
           v
Predict New Configurations
           |
           v
Validate Against Physics Solver
```

## 7.3 AI-Assisted Optimization

研究：

- Bayesian Optimization。
- Surrogate Model。
- Gradient-based Optimization。
- Multi-objective Optimization。

AI 可以帮助选择下一组值得计算的参数，但最终评价必须由可信物理求解器完成。

---

# 8. Web 页面设计

这是一个重要的产品要求。

必须建设完整的 Web 页面，不允许只提供 API 或命令行程序。

Web 页面应具有专业的科学实验室风格。

整体设计：

- 深色科技风。
- 深蓝和黑色背景。
- 科学数据可视化。
- 清晰的参数面板。
- 三维交互式模型。
- 实时任务进度。
- 专业科研仪表盘。
- 公式和物理原理说明。

页面不能只是一个普通聊天界面。

## 8.1 页面导航

设计以下主要页面：

```text
Stellarator AI Lab
|
+-- Dashboard
|
+-- AI Simulation Studio
|
+-- 3D Stellarator Lab
|
+-- Magnetic Field Explorer
|
+-- Poincare Analysis
|
+-- MHD Equilibrium
|
+-- Optimization Lab
|
+-- AI Scientific Computing
|
+-- Physics Knowledge Center
|
+-- Experiment History
|
+-- System Architecture
```

## 8.2 Dashboard

首页展示：

- 项目介绍。
- 仿星器三维模型。
- 当前仿真任务。
- 已完成实验数量。
- 可用物理计算工具。
- 典型仿真结果。
- 快速开始按钮。
- 学习路线入口。

首页需要有一个精致的仿星器三维示意图。

## 8.3 AI Simulation Studio

这是核心交互页面。

采用左右布局。

左侧：

自然语言输入区域。

提供内置 Prompt 模板：

1. 创建仿星器模型。
2. 计算三维磁场。
3. 追踪磁力线。
4. 生成 Poincaré 截面。
5. 分析磁岛。
6. 运行 MHD 平衡。
7. 优化线圈结构。
8. 比较不同仿星器配置。

中间：

Agent 执行过程。

展示：

- Intent Recognition。
- Physics Planning。
- Tool Calling。
- Simulation Running。
- Result Analysis。
- Report Generation。

右侧：

仿真参数和结果。

展示：

- 当前模型。
- 计算参数。
- 执行状态。
- 物理指标。
- 计算结果摘要。

页面下方：

仿真过程日志。

日志需要显示真实 Tool 调用记录，包括：

```text
[10:00:01] User Request Received

[10:00:02] Master Agent: Intent recognized

[10:00:03] Physics Agent: Stellarator magnetic field simulation

[10:00:04] Simulation Planner: 5 computational steps generated

[10:00:05] Tool: create_stellarator_model

[10:00:06] Tool: generate_magnetic_coils

[10:00:07] Tool: calculate_magnetic_field

[10:00:08] Tool: trace_magnetic_field_lines

[10:00:10] Tool: generate_poincare_section

[10:00:12] Analysis Agent: Analysis completed

[10:00:13] Explanation Agent: Report generated
```

日志中的时间、状态和结果必须来自实际任务执行，不能使用伪造的固定日志。

## 8.4 3D Stellarator Lab

展示仿星器三维模型。

至少包含：

- Toroidal Structure。
- Magnetic Coils。
- Magnetic Field Lines。
- Magnetic Axis。
- Magnetic Flux Surfaces。

支持：

- 鼠标旋转。
- 缩放。
- 平移。
- 单独显示或隐藏线圈。
- 显示或隐藏磁力线。
- 调整颜色。
- 显示不同场周期。
- 查看指定位置的磁场数值。

采用 Plotly 或 vtk.js 实现。

三维模型应具有真实空间几何关系，不能只是静态图片。

## 8.5 Magnetic Field Explorer

展示磁场计算结果。

包含：

1. Bx、By、Bz 分量。
2. Magnetic Field Magnitude。
3. 三维磁场矢量。
4. 二维截面磁场分布。
5. 磁场强度等值线。
6. 不同位置的磁场剖面。

提供交互式坐标选择功能。

用户选择某个空间位置时，显示对应磁场参数。

## 8.6 Poincare Analysis

这是重点页面。

展示：

- Poincaré 截面。
- 多条磁力线的交点。
- 磁通面结构。
- 磁岛区域。
- 随机磁场区域。

同时显示物理解释：

- 为什么磁力线会形成闭合曲线？
- 什么是旋转变换？
- 为什么会出现磁岛？
- 什么是磁通面破坏？
- 磁场结构对粒子约束有什么影响？

提供不同参数配置下的 Poincaré 截面对比。

## 8.7 MHD Equilibrium

展示 MHD 平衡相关内容。

包括：

- 等离子体边界。
- 磁通面。
- 磁轴。
- 压力分布。
- 磁场强度。
- 平衡求解收敛过程。

页面需要明确显示当前使用的求解器：

- Simplified Model。
- DESC。
- VMEC++。

不能将简化模型结果伪装成真实 MHD 平衡结果。

## 8.8 Optimization Lab

展示优化过程。

包含：

- 优化参数。
- Objective Function。
- 优化算法。
- 每轮计算结果。
- Loss 曲线。
- 参数变化曲线。
- 最优配置。
- 优化前后对比。

支持用户手动调整参数和启动优化任务。

## 8.9 Physics Knowledge Center

这是项目的学习功能。

每个重要物理概念都应有独立介绍。

建议章节：

### Chapter 1：Magnetic Confinement Fusion

- 核聚变基本原理。
- 磁约束。
- 托卡马克。
- 仿星器。

### Chapter 2：Magnetic Field

- 磁场。
- 磁通量。
- 毕奥-萨伐尔定律。
- 洛伦兹力。

### Chapter 3：Stellarator Geometry

- 三维线圈。
- 场周期。
- 磁轴。
- 磁通面。

### Chapter 4：Field Line Tracing

- 磁力线微分方程。
- Runge-Kutta。
- 数值积分。
- Poincaré 截面。

### Chapter 5：Magnetohydrodynamics

- MHD。
- 力平衡。
- 压力分布。
- 磁场稳定性。

### Chapter 6：Stellarator Optimization

- Quasisymmetry。
- QI。
- 线圈优化。
- 数值优化。

### Chapter 7：AI for Physics

- PINN。
- Neural Operator。
- Surrogate Model。
- AI-assisted Optimization。

每个知识章节需要：

1. 中文解释。
2. 英文专业术语。
3. 数学公式。
4. 公式中每个参数的解释。
5. 物理意义。
6. 与仿星器的关系。
7. 对应 Python 代码。
8. 对应仿真实验入口。

---

# 9. 内置自然语言 Prompt 模板

系统必须预置一组可直接执行的自然语言 Prompt。

这些 Prompt 应当真实调用对应的物理计算工具。

## Prompt 1：创建仿星器

```text
创建一个简化的五周期仿星器模型。

设置：
Major Radius = 1.0 m
Minor Radius = 0.2 m
Field Periods = 5
Coil Count = 10

生成三维线圈结构，并展示模型。

解释仿星器的三维几何结构，
以及为什么需要多个场周期。
```

## Prompt 2：磁场计算

```text
使用当前仿星器模型计算三维磁场。

使用 Biot-Savart Law。

计算整个空间网格中的磁场分布。

展示：
Bx、By、Bz
Magnetic Field Magnitude
3D Magnetic Field Visualization

分析磁场强度在不同位置的变化。
```

## Prompt 3：磁力线追踪

```text
从当前仿星器模型中选择多个初始位置。

追踪磁力线。

使用 Runge-Kutta 数值积分方法。

展示三维磁力线结构。

分析磁力线是否能够保持在预期的约束区域内。
```

## Prompt 4：Poincare 截面

```text
对当前磁场模型生成 Poincare Section。

选择固定环向截面。

追踪多条磁力线，并记录它们每次经过截面的位置。

分析是否形成嵌套闭合磁通面。

观察是否存在磁岛或者随机磁场区域。

解释这些现象背后的物理意义。
```

## Prompt 5：改变线圈参数

```text
调整当前仿星器的线圈参数。

改变部分线圈的几何形状和电流。

重新计算磁场。

对比修改前后的磁力线和 Poincare 截面。

分析参数变化对磁场拓扑的影响。
```

## Prompt 6：优化磁场

```text
尝试优化当前仿星器的线圈参数。

目标：
改善预定义的磁场结构指标。

使用 SciPy 优化算法。

记录每一轮优化参数和目标函数。

展示优化前后的磁场结构和 Poincare 截面对比。

解释优化算法如何工作。
```

## Prompt 7：MHD 平衡

```text
尝试对当前仿星器模型运行 MHD Equilibrium。

优先调用 DESC。

设置合理的等离子体压力参数。

展示平衡求解结果。

解释：
什么是 MHD Equilibrium？
为什么磁场和等离子体压力需要达到平衡？
```

如果没有安装 DESC，必须清晰显示求解器不可用，并提供明确的简化模型替代方案。不得伪造 DESC 求解结果。

## Prompt 8：AI 科学计算

```text
分析当前仿真数据。

建立一个简单的物理代理模型。

使用仿真参数作为输入，
磁场特征指标作为输出。

训练一个机器学习模型。

使用测试集验证预测准确性。

比较代理模型和真实物理求解器的结果。
```

---

# 10. 数据结构设计

所有实验需要可追溯。

建议使用以下数据结构：

```text
Simulation
|
+-- simulation_id
+-- created_at
+-- user_prompt
+-- physics_model
+-- solver
+-- input_parameters
+-- execution_plan
+-- tool_calls
+-- execution_status
+-- results
+-- analysis
+-- visualizations
+-- report
+-- software_versions
```

每次 Tool 执行需要记录：

```json
{
  "tool_name": "calculate_magnetic_field",
  "input_parameters": {},
  "execution_status": "success",
  "execution_time": 1.25,
  "output_summary": {},
  "error": null
}
```

大型数值数组不要直接存储在 SQLite 中。

使用 NPZ 或 HDF5 存储数值结果，SQLite 保存索引和实验元数据。

---

# 11. Python 项目目录

采用清晰的模块化目录。

```text
stellarator-ai-lab/
|
+-- backend/
|   |
|   +-- main.py
|   +-- config.py
|   |
|   +-- api/
|   |   +-- simulation.py
|   |   +-- agents.py
|   |   +-- experiments.py
|   |
|   +-- agents/
|   |   +-- master_agent.py
|   |   +-- physics_agent.py
|   |   +-- simulation_agent.py
|   |   +-- analysis_agent.py
|   |   +-- explanation_agent.py
|   |   +-- workflow.py
|   |   +-- state.py
|   |
|   +-- tools/
|   |   +-- model_generator.py
|   |   +-- coil_generator.py
|   |   +-- magnetic_field.py
|   |   +-- field_line_tracer.py
|   |   +-- poincare_analyzer.py
|   |   +-- flux_surface_analyzer.py
|   |   +-- equilibrium_solver.py
|   |   +-- optimization.py
|   |   +-- visualization.py
|   |
|   +-- physics/
|   |   +-- constants.py
|   |   +-- coordinates.py
|   |   +-- biot_savart.py
|   |   +-- magnetic_field_models.py
|   |   +-- numerical_methods.py
|   |   +-- validation.py
|   |
|   +-- solvers/
|   |   +-- base_solver.py
|   |   +-- simsopt_adapter.py
|   |   +-- desc_adapter.py
|   |   +-- vmec_adapter.py
|   |
|   +-- ml/
|   |   +-- pinn/
|   |   +-- neural_operator/
|   |   +-- surrogate/
|   |
|   +-- storage/
|   |   +-- database.py
|   |   +-- models.py
|   |   +-- experiment_repository.py
|   |   +-- scientific_data.py
|   |
|   +-- schemas/
|   |   +-- simulation.py
|   |   +-- physics.py
|   |   +-- tool.py
|   |
|   +-- prompts/
|   |   +-- master_agent.md
|   |   +-- physics_agent.md
|   |   +-- simulation_agent.md
|   |   +-- analysis_agent.md
|   |   +-- explanation_agent.md
|   |   +-- simulation_templates.md
|   |
|   +-- tests/
|       +-- test_biot_savart.py
|       +-- test_field_line.py
|       +-- test_poincare.py
|       +-- test_tools.py
|       +-- test_agent_workflow.py
|
+-- frontend/
|   +-- src/
|   |   +-- components/
|   |   +-- pages/
|   |   +-- services/
|   |   +-- hooks/
|   |   +-- types/
|   |   +-- App.tsx
|   |
|   +-- package.json
|
+-- data/
|   +-- experiments/
|   +-- results/
|   +-- models/
|
+-- docs/
|   +-- architecture.md
|   +-- physics_fundamentals.md
|   +-- numerical_methods.md
|   +-- agent_design.md
|   +-- tool_reference.md
|
+-- scripts/
|   +-- initialize.py
|   +-- run_demo.py
|
+-- docker-compose.yml
+-- Dockerfile
+-- pyproject.toml
+-- README.md
+-- .env.example
```

---

# 12. Demo 场景设计

项目必须内置一个完整的端到端 Demo。

用户首次打开页面时，可以直接点击：

**Run Stellarator Demo**

系统自动运行一套完整实验。

## Demo：Five-Period Stellarator Magnetic Field Simulation

### Step 1：Model Generation

创建一个五周期简化仿星器模型。

展示：

- 三维线圈。
- 环形结构。
- 场周期。
- 主要几何参数。

### Step 2：Magnetic Field Calculation

调用 Biot-Savart Tool。

展示：

- 三维磁场。
- 磁场强度。
- 不同空间位置的磁场参数。

### Step 3：Field Line Tracing

从不同初始位置释放磁力线。

展示：

- 多条磁力线。
- 三维轨迹。
- 积分过程。

### Step 4：Poincare Analysis

生成 Poincaré 截面。

展示：

- 磁力线交点。
- 嵌套曲线。
- 磁场结构。

### Step 5：Result Analysis

Analysis Agent 自动分析：

- 磁场分布。
- 磁力线结构。
- 截面点分布。
- 数值积分误差。
- 计算局限性。

### Step 6：Scientific Report

Explanation Agent 生成完整报告：

- 仿真目标。
- 模型参数。
- 使用的物理方程。
- 数值算法。
- Tool 执行记录。
- 仿真图形。
- 结果分析。
- 科学解释。
- 模型局限性。
- 下一步研究建议。

注意：

Demo 必须实际执行所有物理计算，不允许预先准备静态图片伪装为实时仿真。

可以缓存计算结果以加快重复演示，但必须明确标注结果来自缓存。

---

# 13. 数值计算质量与科学真实性要求

这是项目的强制要求。

## 13.1 物理计算真实性

禁止：

- 使用随机数据冒充真实物理计算。
- 让 LLM 自己编造磁场数值。
- 使用静态图片冒充动态仿真。
- 将简化磁场模型称为真实仿星器平衡。
- 将 Mock DESC 结果称为真实 DESC 输出。

所有计算结果必须带有：

- Solver Name。
- Model Type。
- Parameters。
- Units。
- Numerical Method。
- Tolerance。
- Convergence Status。
- Model Limitations。

## 13.2 单元测试

至少实现以下验证：

1. Biot-Savart 对称性测试。
2. 圆形线圈轴线上磁场解析解对比。
3. 磁场叠加原理测试。
4. 磁力线积分收敛测试。
5. 磁场无效区域处理测试。
6. Poincaré 截面周期性测试。
7. Tool 参数 Schema 测试。
8. Agent Workflow 测试。

对于圆形线圈中心轴线磁场：

\[
B_z(z)=
\frac{\mu_0 I R^2}
{2(R^2+z^2)^{3/2}}
\]

将数值积分结果与解析解进行比较。

## 13.3 数值验证

每次仿真应检查：

- 计算精度。
- 积分误差。
- 步长敏感性。
- 网格分辨率。
- 结果收敛性。
- 单位一致性。

仿真结果应区分：

- Verified：通过已定义的数值验证。
- Unverified：尚未完成验证。
- Failed：验证失败。
- Approximate：近似模型结果。
- Mock：模拟数据。

---

# 14. 安全与运行控制

由于 Agent 会调用 Python 科学计算程序，必须建立安全边界。

要求：

- 禁止 LLM 任意执行 Shell 命令。
- 禁止动态执行未经审核的 Python 代码。
- Tool 只能调用注册过的函数。
- 输入参数必须经过 Pydantic 校验。
- 限制最大网格规模。
- 限制最大积分长度。
- 限制最大执行时间。
- 对大规模仿真提供取消机制。
- 限制文件访问目录。
- 记录所有 Agent 和 Tool 操作。

对于需要安装 DESC、SIMSOPT 等专业软件的情况，应通过环境检测显示其安装状态。

---

# 15. 开发阶段规划

采用分阶段交付。

不要试图一次性实现全部复杂物理功能。

## Phase 1：基础仿真平台

优先级：最高。

必须完成：

- Python 项目初始化。
- FastAPI。
- React Web 页面。
- 仿星器简化几何模型。
- 线圈生成。
- Biot-Savart 磁场计算。
- 磁力线追踪。
- Poincaré 截面。
- Plotly 三维展示。
- 内置 Demo。

验收标准：

点击 Run Demo 后，能够真实运行完整计算并展示结果。

## Phase 2：AI Agent

必须完成：

- LLM 接入。
- Master Agent。
- Physics Agent。
- Simulation Agent。
- Analysis Agent。
- Explanation Agent。
- LangGraph 工作流。
- Tool Calling。
- 自然语言 Prompt 模板。
- 实时任务日志。

验收标准：

用户输入自然语言需求，Agent 能够生成结构化仿真计划并执行实际 Tool。

如果没有配置 LLM API Key，系统仍然能够通过预置 Demo 和确定性模板执行仿真。

## Phase 3：专业物理求解器

必须完成：

- SIMSOPT Adapter。
- DESC Adapter。
- VMEC++ Adapter。
- 软件依赖检测。
- 专业模型和简化模型区分。
- 专业求解结果展示。

验收标准：

能够在软件依赖安装成功的环境中运行真实求解器。

## Phase 4：AI for Physics

实现：

- PINN 基础案例。
- FNO 或 DeepONet 基础案例。
- 仿真数据生成。
- Surrogate Model。
- AI 辅助参数优化。

验收标准：

能够训练一个模型，并通过独立测试数据与原始求解器对比误差。

## Phase 5：科研实验平台

实现：

- 实验历史。
- 不同参数方案对比。
- 优化实验。
- 实验报告导出。
- 仿真结果复现。
- 系统性能监控。

---

# 16. 最终交付要求

完成项目后，必须提供：

1. 完整 Python Backend 源代码。
2. 完整 React Frontend 源代码。
3. 可运行的 Docker Compose 配置。
4. README.md。
5. 环境安装说明。
6. LLM 配置说明。
7. Agent 架构说明。
8. Physics Tools 技术说明。
9. 数学公式和物理原理文档。
10. Demo 使用说明。
11. 自动化测试。
12. 至少一个完整端到端仿真实验。
13. 仿真结果样例。
14. 系统架构图。

项目启动方式应尽量简单：

```bash
# Backend
cd backend
pip install -e .
uvicorn main:app --reload --port 8000

# Frontend
cd frontend
npm install
npm run dev
```

也应提供：

```bash
docker compose up --build
```

启动后通过浏览器访问 Web 页面。

---

# 17. 最终产品效果

最终交付的产品应该是一个真正可以使用的仿星器 AI 仿真实验室。

打开首页，看到一个三维仿星器模型。

点击 AI Simulation Studio。

输入：

"Build a five-period stellarator, calculate its magnetic field, trace field lines, generate Poincare sections, and explain the magnetic confinement structure."

AI Agent 开始执行任务。

页面实时展示：

- Agent 的思考计划（仅展示结构化任务计划，不暴露内部私有推理）。
- Physics Model。
- Simulation Parameters。
- Tool Calls。
- Numerical Computation。
- 3D Magnetic Field。
- Field Line Tracing。
- Poincaré Section。
- Scientific Analysis。
- Final Report。

用户不仅能看到仿真结果，还能随时点击某一个计算步骤，查看：

- 使用的数学公式。
- 物理原理。
- Python 实现。
- 数值算法。
- 输入参数。
- 输出结果。
- 误差和局限性。

**最终愿景：**

让一个没有深厚核聚变专业背景、但具备编程和 AI 使用能力的人，可以通过自然语言驱动专业的科学计算工具，逐步理解和研究复杂的仿星器磁场结构。

这不仅是一个仿星器仿真项目，也是一个可以持续扩展到其他物理领域的 Scientific AI Agent 原型平台。

**项目核心理念：AI 负责理解和编排，物理求解器负责计算，数值验证负责保证可信，Web 可视化负责解释。**