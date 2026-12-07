# Stellarator AI Lab

**基于 AI Agent 的仿星器物理仿真与智能优化研究平台**

> 核心理念：**AI 负责理解和编排，物理求解器负责计算，数值验证负责保证可信，Web 可视化负责解释。**

Stellarator AI Lab 是一个面向科学计算学习与研究的交互式实验平台。用户用自然语言描述研究需求，系统自动完成「意图理解 → 物理建模 → 仿真规划 → Tool 调用 → 数值计算 → 数据分析 → 科学解释 → 可视化报告」的完整链路。

本平台**不是**商业聚变堆设计工具，而是一个从基础磁场计算开始、逐步建立真实可验证仿真能力的科研原型。当前实现覆盖原始需求文档的 **Phase 1（基础仿真平台）** 与 **Phase 2（AI Agent）**，并提供 Phase 3/4 的适配器与 AI 模块入口。

---

## 目录

1. [项目目标与边界](#1-项目目标与边界)
2. [端到端工作流](#2-端到端工作流)
3. [物理原理](#3-物理原理)
4. [仿真目标、输入与输出](#4-仿真目标输入与输出)
5. [系统架构](#5-系统架构)
6. [AI Agent 与大模型](#6-ai-agent-与大模型)
7. [数据存储与可复现性](#7-数据存储与可复现性)
8. [快速开始](#8-快速开始)
9. [一键 Demo](#9-一键-demo)
10. [Web 页面](#10-web-页面)
11. [API 速查](#11-api-速查)
12. [科学真实性与数值验证](#12-科学真实性与数值验证)
13. [当前局限与路线图](#13-当前局限与路线图)
14. [目录结构](#14-目录结构)
15. [测试](#15-测试)

---

## 1. 项目目标与边界

### 1.1 为什么做仿星器仿真

核聚变是未来能源的重要方向，磁约束核聚变主要有两条技术路线：

- **托卡马克（Tokamak）**：依靠强等离子体环向电流产生极向磁场，与环向场共同形成螺旋磁场。存在电流驱动不稳定性，稳态运行需要非感应电流驱动。
- **仿星器（Stellarator）**：依靠复杂的三维外部线圈直接产生具有旋转变换的三维磁场，**不依赖大型等离子体环向电流**，具备天然稳态运行潜力。

仿星器的核心科学问题是：**三维磁场结构是否能在等离子体中形成良好的嵌套磁通面，从而限制带电粒子的径向输运。** 这直接依赖于线圈几何、磁场拓扑与 MHD 平衡。

### 1.2 本项目要解决的具体问题

1. 用自然语言驱动仿真，而不是让用户手工编写计算脚本。
2. 把物理计算封装成**参数明确、可校验、可追溯**的 Python Tool。
3. 用真实数值算法计算磁场、磁力线与 Poincaré 截面，而不是展示静态图片或编造数值。
4. 把每一步计算的公式、参数、输入输出、误差与局限都展示出来，具备教学价值。
5. 用 Web 三维可视化让抽象的磁场拓扑变得可观察、可交互。

### 1.3 明确不做的事

- 不实现商业级反应堆设计。
- 不把简化几何称为真实工程线圈设计。
- 不把基于磁力线的模型称为真实 MHD 平衡。
- 不在 DESC/VMEC++ 未安装时伪造专业求解器结果。
- 不让 LLM 生成或篡改任何物理数值。

---

## 2. 端到端工作流

```text
User Natural Language Prompt
           |
           v
     Master Agent                # 意图识别、任务编排
           |
           v
     Physics Agent               # 物理模型选择、参数校验
           |
           v
    Simulation Planner           # 生成结构化计算步骤
           |
           v
   Tool Orchestration            # Pydantic Schema 校验后调用注册工具
           |
           v
   Physics Computation           # NumPy / SciPy 真实数值计算
           |
           v
     Result Validation           # 解析解基准 / 状态检查
           |
           v
     Analysis Agent              # 磁场、磁力线、截面指标分析
           |
           v
    Explanation Agent            # 科学解释与报告（LLM 可选润色）
           |
           v
   Web Visualization & Report
```

一次典型请求：

> 创建一个五周期仿星器模型，设置基础磁场参数，计算三维磁场分布，追踪磁力线，生成 Poincaré 截面，并分析磁通面是否存在明显的磁岛结构。

系统会自动生成执行计划：

```text
1. create_stellarator_model
2. generate_magnetic_coils
3. calculate_magnetic_field
4. trace_magnetic_field_lines
5. generate_poincare_section
6. analyze_magnetic_flux_surfaces
7. Analysis Agent
8. Explanation Agent
```

每一步都记录真实时间戳、输入参数、耗时、状态和结果摘要。

---

## 3. 物理原理

### 3.1 磁约束的基本思想

带电粒子在磁场中受到洛伦兹力：

$$
\mathbf{F} = q(\mathbf{E} + \mathbf{v} \times \mathbf{B})
$$

在只有磁场的情况下，粒子会绕磁力线做回旋运动，同时沿磁力线自由运动。因此，**磁场结构决定了粒子能否被约束在有限空间内**。

在环形装置中，仅靠环向场是不够的：磁场强度和曲率会导致粒子漂移。必须让磁力线在环向前进的同时绕磁轴极向转动，形成**旋转变换（rotational transform）**，使粒子在不同极向位置采样磁场，抵消漂移。

- 托卡马克的旋转变换主要来自等离子体电流产生的极向场。
- 仿星器的旋转变换来自外部三维线圈产生的空间磁场，因此不需要大等离子体电流。

### 3.2 坐标系与几何约定

项目采用右手笛卡尔坐标 $(x,y,z)$，其中 $z$ 为竖直方向。环向坐标定义为：

$$
R = \sqrt{x^2 + y^2}
$$

$$
\phi = \operatorname{atan2}(y, x)
$$

磁轴附近常用局部极坐标：

$$
\rho = \sqrt{(R-R_0)^2 + z^2}
$$

$$
\theta = \operatorname{atan2}(z, R-R_0)
$$

其中 $R_0$ 是大半径（Major Radius），$a$ 是特征小半径（Minor Radius）。

### 3.3 毕奥-萨伐尔定律：从线圈计算磁场

电流元 $I\,d\mathbf{l}$ 在空间点 $\mathbf{r}$ 产生的磁场由毕奥-萨伐尔定律给出：

$$
\mathbf{B}(\mathbf{r}) =
\frac{\mu_0 I}{4\pi}
\oint
\frac{d\mathbf{l} \times (\mathbf{r} - \mathbf{r}')}
{|\mathbf{r} - \mathbf{r}'|^3}
$$

其中：

- $\mu_0 = 4\pi \times 10^{-7}\ \mathrm{T\cdot m/A}$ 是真空磁导率
- $I$ 是线圈电流，单位 A
- $d\mathbf{l}$ 是线圈微元，单位 m
- $\mathbf{r}'$ 是线圈微元位置
- $\mathbf{r}$ 是场点
- $\mathbf{B}$ 单位 T

实现上，线圈被离散为有限线段：

```python
dl = np.roll(coil_points, -1, axis=0) - coil_points
d = field_points[:, None, :] - coil_points[None, :, :]
B += mu0 * I / (4*pi) * np.sum(np.cross(dl, d) / |d|**3, axis=1)
```

所有线圈的线段被合并后按块向量化计算，避免 Python 逐线圈循环。项目提供两种相关模式：

- **Direct Biot-Savart**：离散线段直接求和，用于教学与验证。
- **Optimized Calculation**：合并线段 + NumPy 分块向量化，用于网格与积分计算。

**解析基准**：圆形线圈中心轴线上有精确解：

$$
B_z(z) = \frac{\mu_0 I R^2}{2(R^2 + z^2)^{3/2}}
$$

单元测试会把数值积分结果与该公式对比，相对误差超过 2% 即判为失败。这保证磁场计算不是“看起来合理”的随机数。

### 3.4 背景场与默认线圈模型

当前默认模型包含两部分：

**1. 环形背景场（教学近似）**

$$
B_\phi = B_0 \frac{R_0}{R}
$$

其中默认 $B_0 = 1.0\ \mathrm{T}$。它模拟托卡马克式环向场随半径衰减的行为，但**不是自洽的仿星器平衡场**。

**2. 螺旋绕组（helical winding / torsatron-like）**

默认几何是 $N=5$ 个场周期。每条导线沿环向绕行一周，同时在极向绕行 $N$ 圈：

$$
\phi = t,\quad
\theta = N t + \frac{2\pi j}{M}
$$

$$
R(t) = R_0 + a_{\mathrm{coil}}\cos\theta(t),\quad
z(t) = a_{\mathrm{coil}}\sin\theta(t)
$$

其中 $j$ 是绕组编号，$M$ 是导线数量。电流沿导线流动，由 Biot-Savart 产生三维磁场。

这种结构能产生显著的旋转变换，使磁力线形成较好约束。但必须强调：**它是教学级简化绕组，不是工程线圈设计。**

### 3.5 磁力线追踪

磁力线定义为处处与磁场矢量相切的曲线：

$$
\frac{d\mathbf{r}}{ds} = \frac{\mathbf{B}(\mathbf{r})}{|\mathbf{B}(\mathbf{r})|}
$$

其中 $s$ 是弧长参数（m）。右端把磁场归一化，因此积分步长直接对应空间长度。

数值求解使用 `scipy.integrate.solve_ivp` 的 **RK45 自适应Runge-Kutta** 方法：

- 默认相对容差 `rtol=1e-7`
- 默认绝对容差 `atol=1e-9`
- 默认最大步长 `max_step=0.12 m`
- 可选切换 DOP853

系统必须处理以下异常：

| 情况 | 处理方式 |
|---|---|
| 磁场接近零 | 终止积分，状态 `low_field` |
| 轨迹超出计算区域 | 终止积分，状态 `out_of_domain` |
| 数值发散或求解器失败 | 状态 `integration_failure` |
| 达到设定长度 | 状态 `max_length_reached` |

每一步都会输出磁场强度沿轨迹的变化，便于检查磁场是否剧烈波动。

### 3.6 Poincaré 截面与磁场拓扑

Poincaré 截面是分析磁场拓扑的经典方法：让磁力线反复穿过固定环向截面，记录交点 $(R,Z)$。

对于具有 $N$ 个场周期的仿星器，对称面为：

$$
\phi = \phi_0 + \frac{2\pi k}{N}
$$

实现中使用事件函数：

$$
g(s) = \sin\left(\frac{N(\phi-\phi_0)}{2}\right)
$$

当 $g(s)=0$ 时，求解器记录交点。这比简单“取轨迹上靠近某个平面的点”更准确。

**交点结构的物理含义：**

- **嵌套闭合曲线**：对应良好磁通面，粒子约束较好。
- **点链或空腔**：可能存在磁岛（magnetic island），由共振扰动破坏局部磁通面形成。
- **弥散点云**：可能是随机磁场区域（stochastic field），磁岛重叠导致约束变差。

**旋转变换**定义为磁力线每绕环一周在极向转过的圈数：

$$
\iota = \frac{\Delta\theta}{2\pi}
$$

项目中用交点处极角对环向角做线性回归估计 $\iota$。它是衡量仿星器约束能力的重要参数。

**注意**：当前磁岛/随机场分类基于径向统计与最大间隙的启发式方法，只能作为初步指标，不能作为严格证明。

### 3.7 MHD 平衡

理想 MHD 平衡满足力平衡条件：

$$
\mathbf{J} \times \mathbf{B} = \nabla p
$$

$$
\nabla \cdot \mathbf{B} = 0
$$

其中 $\mathbf{J}$ 是电流密度，$p$ 是等离子体压力。专业求解器（DESC、VMEC++）会求解真实的磁通面、磁轴与压力分布。

本项目当前实现的是**依赖检测 + 明确标注的简化替代模型**：

- 若 DESC 已安装：调用 Adapter；目前 Adapter 返回 `adapter_not_implemented`，不会伪造结果。
- 若未安装：返回 `solver_unavailable`，并提示可切换到 `SimplifiedFieldLineModel`。
- 简化模型只使用真实磁力线交点统计，页面明确标注 `is_mhd_equilibrium=false`。

### 3.8 优化与 AI for Physics

**优化**：使用 SciPy 的 `differential_evolution` 或 `Nelder-Mead`，对线圈倾角与电流进行真实场计算下的目标函数优化。目标函数例如：

$$
J_{\mathrm{uniformity}} = \frac{\mathrm{std}(|\mathbf B|)}{\mathrm{mean}(|\mathbf B|)}
$$

该指标是数学演示指标，不代表真实聚变性能或准对称性。

**代理模型（Surrogate）**：用求解器生成多组参数-指标样本，训练二阶多项式回归模型，并用独立测试集计算 $R^2$ 与 MAE。验证数据全部来自真实求解器调用。

**PINN / Neural Operator** 在文档中给出原理与路线，当前代码保留模块入口，不作为生产求解器。

---

## 4. 仿真目标、输入与输出

### 4.1 总览表

| 阶段 | 目标 | 主要输入 | 主要输出 | 关键单位 |
|---|---|---|---|---|
| Model Generator | 建立参数化仿星器几何 | 大/小半径、场周期、线圈数、电流 | 线圈中心线、几何摘要 | m, A |
| Coil Generator | 导出三维线圈数据 | CoilSet | 线圈坐标、电流、倾角 | m, A, rad |
| Magnetic Field | 计算空间磁场 | 网格范围/分辨率或坐标点 | Bx/By/Bz、\|B\|、统计 | T |
| Field Line Tracer | 追踪磁力线 | 起点、积分长度、步长、容差 | 三维轨迹、终止状态 | m |
| Poincaré Analyzer | 生成截面 | 起始半径、角度、积分长度 | (R,Z) 交点、ι | m, rad |
| Flux Surface Analyzer | 拓扑分析 | Poincaré 数据 | 嵌套/磁岛/随机场启发式分类 | — |
| Equilibrium Solver | 平衡求解 | solver、压力参数 | 求解器状态、通量面 | Pa |
| Optimization | 参数优化 | 目标函数、算法、迭代数 | Loss 曲线、最优参数 | — |
| Surrogate | 代理模型 | 模型参数 | R²、MAE、真值/预测 | T |
| Visualization | 交互可视化 | 计算结果 | Plotly JSON | — |

### 4.2 默认仿真参数

| 参数 | 默认值 | 说明 |
|---|---:|---|
| `major_radius` | 1.0 m | 环向大半径 $R_0$ |
| `minor_radius` | 0.2 m | 特征小半径 |
| `field_periods` | 5 | 场周期数 $N$ |
| `coil_count` | 10 | 导线/线圈数量 |
| `coil_current` | 50000 A | 每根导线电流 |
| `segments_per_coil` | 160 | 每根导线离散段数 |
| `background_field` | 1.0 T | 环形背景场 $B_0$ |
| trace `max_length` | 100 m | 磁力线最大积分弧长 |
| Poincaré `max_length` | 240 m | 截面分析最大积分弧长 |
| grid `resolution` | 16 | 磁场网格分辨率 |

### 4.3 每个 Tool 的详细契约

所有 Tool 都使用 Pydantic 进行参数校验，`extra="forbid"` 表示未知参数会被拒绝，防止 Agent 传入任意代码或误拼参数。

#### `create_stellarator_model`

- **目标**：生成参数化三维几何与线圈中心线。
- **输入**：`major_radius`, `minor_radius`, `field_periods`, `coil_count`, `coil_current`, `tilt_amplitude`, `segments_per_coil`, `geometry_type`
- **输出**：几何摘要（半径、周期数、线圈周长）、线圈中心线坐标、模型局限说明。
- **验证状态**：`Approximate`。

#### `calculate_magnetic_field`

- **目标**：计算磁场矢量与强度。
- **输入**：`mode=grid|points`，网格范围与分辨率，或指定坐标点。
- **输出**：

```json
{
  "field_components": {"Bx": [], "By": [], "Bz": []},
  "field_magnitude": [],
  "max_field": 0.0,
  "mean_field": 0.0,
  "unit": "Tesla",
  "solver_name": "DirectBiotSavart+ToroidalBackground",
  "validation": "Verified"
}
```

- **单位**：Tesla。
- **方法**：向量化 Biot-Savart + 环形背景场。

#### `trace_magnetic_field_lines`

- **目标**：数值积分磁力线。
- **输入**：起点列表、最大长度、最大步长、RK 容差、积分方法。
- **输出**：每条线的三维点列、沿轨迹磁场强度、积分步数、终止原因、数值状态。
- **方法**：`solve_ivp` RK45。

#### `generate_poincare_section`

- **目标**：记录磁力线穿过对称面的交点，分析磁通面结构。
- **输入**：起始半径、极向角度列表、截面角、积分长度、步长。
- **输出**：每条线的 $(R,Z,\phi)$ 交点、旋转变换 ι、交点数量、范围。
- **方法**：事件检测 + RK45。

#### `analyze_magnetic_flux_surfaces`

- **目标**：基于交点统计判断嵌套面/磁岛/随机场可能性。
- **输出**：逐线分类、径向标准差、最大径向间隙、平均 ι。
- **局限**：启发式，不是严格拓扑证明。

#### `solve_mhd_equilibrium`

- **目标**：接入专业 MHD 求解器或明确降级。
- **输入**：`solver=auto|desc|vmec|simplified`，压力参数。
- **输出**：求解器名称、状态、通量面统计、`is_mhd_equilibrium` 标志。
- **重要**：简化模型结果明确标注，不伪装为 DESC/VMEC 输出。

#### `optimize_stellarator_configuration`

- **目标**：调用真实场计算优化线圈参数。
- **输入**：目标函数、算法、迭代次数、采样点数。
- **输出**：目标函数历史、最优参数、改善百分比、求解器调用次数。

#### `generate_simulation_visualization`

- **目标**：把数值结果转换为 Plotly JSON。
- **输出**：线圈三维图、磁力线三维图、磁场热图、Poincaré 散点、优化曲线。

#### `train_surrogate_model`

- **目标**：用真实求解器数据训练并验证代理模型。
- **输出**：$R^2$、MAE、测试集真值与预测值。

---

## 5. 系统架构

```text
+------------------------------------------------------+
|                    WEB FRONTEND                      |
|  Dashboard | Studio | 3D Lab | Field Explorer | ...  |
+---------------------------+--------------------------+
                            |
                            v
+------------------------------------------------------+
|                    BACKEND API                       |
|              FastAPI REST / JSON                     |
+---------------------------+--------------------------+
                            |
                            v
+------------------------------------------------------+
|                  AI AGENT LAYER                      |
|  Master / Physics / Planner / Analysis / Explanation |
+---------------------------+--------------------------+
                            |
                            v
+------------------------------------------------------+
|                  TOOL ORCHESTRATION                  |
|  Pydantic Schema + Registered Tools + Logging        |
+---------------------------+--------------------------+
                            |
                            v
+------------------------------------------------------+
|                PHYSICS COMPUTATION                   |
|  NumPy / SciPy / Biot-Savart / ODE / Solvers         |
+---------------------------+--------------------------+
                            |
                            v
+------------------------------------------------------+
|                  DATA & STORAGE                      |
|  SQLite | NPZ | JSON | Figures | Reports             |
+------------------------------------------------------+
```

### 5.1 Agent 角色

| Agent | 职责 |
|---|---|
| Master Agent | 意图识别、任务编排、状态管理、报告汇总 |
| Physics Agent | 选择物理模型、校验参数合理性、解释公式 |
| Simulation Agent | 将研究目标转换为结构化计算步骤 |
| Analysis Agent | 计算物理指标、识别异常、给出 warnings |
| Explanation Agent | 生成中文科学报告，可选 LLM 润色 |

### 5.2 安全边界

- 禁止 LLM 任意执行 Shell 命令。
- 禁止动态执行未经审核的 Python 代码。
- Tool 只能调用注册函数。
- 所有参数经 Pydantic `extra="forbid"` 校验。
- 限制最大网格点数、积分长度、线圈数量、采样点数。
- 记录所有 Agent 与 Tool 操作。
- 专业求解器通过环境检测显示安装状态。

---

## 6. AI Agent 与大模型

### 6.1 无 API Key 模式

不配置 LLM 时，系统使用确定性关键词解析器：

- 从中文/英文关键词判断任务类型（模型、磁场、磁力线、截面、平衡、优化等）。
- 用正则提取显式数值参数。
- 所有物理计算照常执行。

这保证平台在没有外部服务时仍可完整运行。

### 6.2 接入大模型模式

当前项目已配置阿里云千问 OpenAI 兼容接口，模型 `qwen3.8-flash`，配置位于 `.env`（已被 Git 忽略）。

LLM 参与两个环节：

1. **意图解析**：输出严格 JSON，包含任务列表与显式数值参数；系统用 Pydantic 校验，非法值自动回退到确定性解析。
2. **报告润色**：只接收已计算事实 JSON，系统提示禁止新增或改动数值、单位与求解器名称。

**LLM 不参与物理计算。** 所有结果来自 NumPy/SciPy 工具。

如本机 CA 证书导致 HTTPS 校验失败，项目使用 `certifi` 提供证书链。

---

## 7. 数据存储与可复现性

每次仿真都会保存：

| 存储 | 内容 |
|---|---|
| `data/experiments.db` → `experiments` | 元数据、摘要、报告、完整结果 JSON |
| `data/experiments.db` → `demo_cache` | 完整 Demo 结果缓存 |
| `data/results/{id}.npz` | 磁场数组、Poincaré 点集、线圈坐标等大型数组 |
| `data/results/{id}.json` | 完整 Tool 记录、日志、分析与报告 |

完整结果包含：

```text
simulation_id / created_at / user_prompt
physics_model / solver / input_parameters
execution_plan / tool_calls / logs
results / analysis / visualizations / report
software_versions
```

**Demo 缓存**：首次完整 Demo 会把结果写入 `demo_cache`。重启后再次点击 `Run Stellarator Demo` 会秒级返回缓存结果，并在页面、日志和响应中明确标注“来自 SQLite 缓存，未重新计算”。调用 `DELETE /api/demo/cache` 或前端“清缓存重算 Demo”可强制重算。

---

## 8. 快速开始

### 8.1 本地开发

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

- 前端：<http://localhost:5173>
- 后端 API 文档：<http://localhost:8000/docs>

### 8.2 Docker Compose

```bash
docker compose up --build
```

前端 `http://localhost:5173`，后端 `http://localhost:8000`。

---

## 9. 一键 Demo

打开首页或 AI Simulation Studio，点击 **Run Stellarator Demo**。

系统真实执行：

1. `create_stellarator_model` — 五周期螺旋绕组几何
2. `generate_magnetic_coils` — 三维导线中心线
3. `calculate_magnetic_field` — Biot-Savart 磁场网格
4. `trace_magnetic_field_lines` — RK45 磁力线
5. `generate_poincare_section` — 对称面交点与旋转变换
6. `Analysis Agent` — 指标、warnings、局限
7. `Explanation Agent` — 科学报告（LLM 可选润色）
8. 结果写入 SQLite 与 NPZ/JSON

命令行运行：

```bash
PYTHONPATH=. python scripts/run_demo.py
```

默认 Demo 完整计算约 30 秒；命中缓存时约 0.03 秒。

---

## 10. Web 页面

| 页面 | 功能 |
|---|---|
| Dashboard | 项目介绍、三维示意、实验统计、快速入口 |
| AI Simulation Studio | 自然语言输入、Prompt 模板、Agent 过程、实时日志、结果与报告 |
| 3D Stellarator Lab | 线圈/磁力线/磁轴交互显示与隐藏 |
| Magnetic Field Explorer | 任意坐标磁场查询、\|B\| 热图、网格统计 |
| Poincare Analysis | 截面散点、ι、磁通面分类、物理解释 |
| MHD Equilibrium | 求解器安装状态、简化模型结果、明确区分 |
| Optimization Lab | 目标函数、Loss 曲线、最优参数对比 |
| AI Scientific Computing | 代理模型训练与测试集对比 |
| Physics Knowledge Center | 7 章物理教程、公式与实验入口 |
| Experiment History | 实验列表与完整报告 |
| System Architecture | 架构层、Tool 列表、运行环境 |

所有三维图使用 Plotly.js，支持旋转、缩放、平移、图层控制。

---

## 11. API 速查

| Endpoint | 用途 |
|---|---|
| `POST /api/demo/run` | 启动完整 Demo（命中缓存则秒级返回） |
| `DELETE /api/demo/cache` | 清除 Demo 缓存并强制重算 |
| `POST /api/simulations` | 启动自定义仿真 |
| `GET /api/simulations/{id}` | 查询任务状态与实时日志 |
| `GET /api/results/{id}` | 获取完整结果 JSON |
| `GET /api/experiments` | 实验历史 |
| `GET /api/experiments/{id}` | 实验元数据与报告 |
| `POST /api/field/query` | 指定坐标磁场查询 |
| `GET /api/tools` | 已注册工具列表 |
| `GET /api/system/status` | LLM / 求解器 / Agent 状态 |
| `GET /api/prompt-templates` | 内置自然语言模板 |
| `GET /api/visualization/overview` | 首页三维几何预览 |

---

## 12. 科学真实性与数值验证

### 12.1 强制原则

所有结果必须带有：

- Solver Name
- Model Type
- Parameters
- Units
- Numerical Method
- Tolerance
- Convergence Status
- Model Limitations

结果状态分为：

- `Verified`：通过解析基准验证
- `Approximate`：简化模型或启发式分析
- `Unverified` / `Failed` / `Mock`：按真实状态标注

### 12.2 已实现验证

- `Biot-Savart` 对称性测试
- 圆形线圈轴线磁场解析解对比
- 磁场叠加原理测试
- 磁力线积分收敛测试
- 低场区域终止处理测试
- Poincaré 截面周期性测试（纯环向场 ι≈0）
- Tool 参数 Schema 校验
- Agent Workflow 端到端测试
- SQLite 完整结果入库测试

### 12.3 结果解释边界

- 简化螺旋绕组不是工程线圈设计。
- 环形背景场是教学近似，不等于自洽仿星器平衡。
- 磁岛/随机场分类是启发式指标，需要更长积分与专业求解器确认。
- 优化目标仅为数学演示，不代表真实聚变性能。

---

## 13. 当前局限与路线图

### 已完成（Phase 1 / 2）

- Python 项目初始化、FastAPI、React Web 页面
- 简化三维几何与线圈生成
- Biot-Savart 磁场计算与解析基准
- RK45 磁力线追踪
- Poincaré 截面与基础拓扑指标
- Plotly 三维可视化
- Agent 工作流、Tool Calling、实时日志
- 内置 Demo、SQLite/NPZ/JSON 持久化、Demo 缓存
- 大模型意图解析与报告润色

### 已提供入口但未完成真实调用（Phase 3 / 4）

- DESC / VMEC++ 专业平衡求解 Adapter（当前仅检测依赖）
- SIMSOPT 专业线圈优化 Adapter
- PINN / Neural Operator 完整训练流程
- 多目标优化与准对称目标

### 后续方向

1. 在合适的 Python 环境中安装 DESC / SIMSOPT / VMEC++，实现真实 Adapter 调用。
2. 增加更长时间磁力线积分与更可靠的磁岛识别算法。
3. 接入准对称（quasisymmetry）与 QI 优化目标。
4. 用求解器批量生成数据，训练 FNO/DeepONet 代理模型。
5. 增加参数扫描、实验对比与报告导出。

---

## 14. 目录结构

```text
stellarator-ai-lab/
|
+-- backend/
|   +-- main.py                  FastAPI 入口
|   +-- config.py                配置、安全上限、.env 加载
|   +-- agents/                  Master/Physics/Planner/Analysis/Explanation + workflow
|   +-- api/                     simulation / experiments / agents routers
|   +-- tools/                   10 个注册 Physics Tool
|   +-- physics/                 常数、坐标、Biot-Savart、场模型、ODE、验证
|   +-- solvers/                 DESC / SIMSOPT / VMEC++ 检测 Adapter
|   +-- ml/                      代理模型
|   +-- storage/                 SQLite / NPZ / JSON / Demo 缓存
|   +-- schemas/                 Pydantic 参数与结果 Schema
|   +-- prompts/                 Agent 提示词模板
|   +-- tests/                   单元测试
|
+-- frontend/
|   +-- src/pages/               11 个页面
|   +-- src/components/          Layout / Plot / UI
|   +-- src/services/            API 客户端
|
+-- docs/                        架构、物理、数值、Agent、Tool 文档
+-- scripts/                     初始化与 Demo
+-- data/                        实验数据库与数值结果（Git 忽略）
+-- docker-compose.yml
+-- Dockerfile
+-- pyproject.toml
+-- .env.example
+-- README.md
```

详细技术文档见：

- `docs/architecture.md`
- `docs/physics_fundamentals.md`
- `docs/numerical_methods.md`
- `docs/agent_design.md`
- `docs/tool_reference.md`

---

## 15. 测试

```bash
.venv/bin/python -m pytest backend/tests -q
```

当前结果：`11 passed`。

覆盖：

- Biot-Savart 对称性与解析解
- 磁场叠加
- 磁力线积分收敛
- 低场/越界处理
- Poincaré 周期性
- Pydantic Schema 校验
- Agent Workflow 端到端
- SQLite 完整结果入库
