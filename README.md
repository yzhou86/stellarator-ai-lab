# Stellarator AI Lab

**基于 AI Agent 的仿星器物理仿真与智能优化研究平台**

> 核心理念：**AI 负责理解和编排，物理求解器负责计算，数值验证负责保证可信，Web 可视化负责解释。**

> 公式说明：本 README 的块级公式使用 GitHub 原生支持的 `math` 代码围栏，以保证在 GitHub 页面稳定渲染；行内变量仍使用 `$...$`。若某些 Markdown 客户端不渲染，可查看 `docs/` 中的纯文本版本。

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
16. [知识中心详解](#16-知识中心详解)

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
     Memory Agent                # 检索相似历史实验
           |
           v
    Hypothesis Agent             # 生成可检验假设与判据
           |
           v
    Simulation Planner           # 生成结构化计算步骤（可选人工检查点）
           |
           v
   Tool Orchestration            # Pydantic 校验、真实工具、有界反思重试
           |
           v
   Physics Computation           # NumPy / SciPy / DESC / VMEC++ / SIMSOPT
           |
           v
     Verifier Agent              # 数值、物理、证据链独立验证
           |
           v
     Analysis Agent              # 磁场、磁力线、截面指标分析
           |
           v
    Explanation Agent            # 科学解释与报告（LLM 可选润色）
           |
           v
     Reviewer Agent              # 报告与证据一致性审查
           |
           v
   Web Visualization & Report    # 图表、证据链、反思与记忆写回
```

请求可指定 `checkpoints=["plan"]`：Planner 生成假设与计划后暂停，前端展示供用户确认，审批通过后才执行工具。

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

```math
\mathbf{F} = q(\mathbf{E} + \mathbf{v} \times \mathbf{B})
```

在只有磁场的情况下，粒子会绕磁力线做回旋运动，同时沿磁力线自由运动。因此，**磁场结构决定了粒子能否被约束在有限空间内**。

在环形装置中，仅靠环向场是不够的：磁场强度和曲率会导致粒子漂移。必须让磁力线在环向前进的同时绕磁轴极向转动，形成**旋转变换（rotational transform）**，使粒子在不同极向位置采样磁场，抵消漂移。

- 托卡马克的旋转变换主要来自等离子体电流产生的极向场。
- 仿星器的旋转变换来自外部三维线圈产生的空间磁场，因此不需要大等离子体电流。

### 3.2 坐标系与几何约定

项目采用右手笛卡尔坐标 $(x,y,z)$，其中 $z$ 为竖直方向。环向坐标定义为：

```math
R = \sqrt{x^2 + y^2}
```

```math
\phi = \mathrm{atan2}(y, x)
```

磁轴附近常用局部极坐标：

```math
\rho = \sqrt{(R-R_0)^2 + z^2}
```

```math
\theta = \mathrm{atan2}(z, R-R_0)
```

其中 $R_0$ 是大半径（Major Radius），$a$ 是特征小半径（Minor Radius）。

### 3.3 毕奥-萨伐尔定律：从线圈计算磁场

电流元 $I\,d\mathbf{l}$ 在空间点 $\mathbf{r}$ 产生的磁场由毕奥-萨伐尔定律给出：

```math
\mathbf{B}(\mathbf{r}) =
\frac{\mu_0 I}{4\pi}
\oint
\frac{d\mathbf{l} \times (\mathbf{r} - \mathbf{r}')}
{|\mathbf{r} - \mathbf{r}'|^3}
```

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

```math
B_z(z) = \frac{\mu_0 I R^2}{2(R^2 + z^2)^{3/2}}
```

单元测试会把数值积分结果与该公式对比，相对误差超过 2% 即判为失败。这保证磁场计算不是“看起来合理”的随机数。

### 3.4 背景场与默认线圈模型

当前默认模型包含两部分：

**1. 环形背景场（教学近似）**

```math
B_\phi = B_0 \frac{R_0}{R}
```

其中默认 $B_0 = 1.0\ \mathrm{T}$。它模拟托卡马克式环向场随半径衰减的行为，但**不是自洽的仿星器平衡场**。

**2. 螺旋绕组（helical winding / torsatron-like）**

默认几何是 $N=5$ 个场周期。每条导线沿环向绕行一周，同时在极向绕行 $N$ 圈：

```math
\phi = t,\quad
\theta = N t + \frac{2\pi j}{M}
```

```math
R(t) = R_0 + a_{\mathrm{coil}}\cos\theta(t),\quad
z(t) = a_{\mathrm{coil}}\sin\theta(t)
```

其中 $j$ 是绕组编号，$M$ 是导线数量。电流沿导线流动，由 Biot-Savart 产生三维磁场。

这种结构能产生显著的旋转变换，使磁力线形成较好约束。但必须强调：**它是教学级简化绕组，不是工程线圈设计。**

### 3.5 磁力线追踪

磁力线定义为处处与磁场矢量相切的曲线：

```math
\frac{d\mathbf{r}}{ds} = \frac{\mathbf{B}(\mathbf{r})}{|\mathbf{B}(\mathbf{r})|}
```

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

```math
\phi = \phi_0 + \frac{2\pi k}{N}
```

实现中使用事件函数：

```math
g(s) = \sin\left(\frac{N(\phi-\phi_0)}{2}\right)
```

当 $g(s)=0$ 时，求解器记录交点。这比简单“取轨迹上靠近某个平面的点”更准确。

**交点结构的物理含义：**

- **嵌套闭合曲线**：对应良好磁通面，粒子约束较好。
- **点链或空腔**：可能存在磁岛（magnetic island），由共振扰动破坏局部磁通面形成。
- **弥散点云**：可能是随机磁场区域（stochastic field），磁岛重叠导致约束变差。

**旋转变换**定义为磁力线每绕环一周在极向转过的圈数：

```math
\iota = \frac{\Delta\theta}{2\pi}
```

项目中用交点处极角对环向角做线性回归估计 $\iota$。它是衡量仿星器约束能力的重要参数。

**注意**：当前磁岛/随机场分类基于径向统计与最大间隙的启发式方法，只能作为初步指标，不能作为严格证明。

### 3.7 MHD 平衡

理想 MHD 平衡满足力平衡条件：

```math
\mathbf{J} \times \mathbf{B} = \nabla p
```

```math
\nabla \cdot \mathbf{B} = 0
```

其中 $\mathbf{J}$ 是电流密度，$p$ 是等离子体压力。专业求解器（DESC、VMEC++）会求解真实的磁通面、磁轴与压力分布。

专业求解器运行在**独立的 Python 3.12 虚拟环境**（默认 `.venv-mhd`）中，避免与主 API 环境（Python 3.14）的 NumPy/JAX 依赖相互干扰：

```bash
./scripts/setup_mhd_env.sh
```

Adapter 通过该环境的 Python 执行 `backend/solvers/mhd_runner.py`，并返回真实计算出的 JSON 结果：

- **DESC**：固定边界理想 MHD 力平衡求解，返回力残差、迭代次数与谱分辨率。
- **VMEC++**：小分辨率固定边界平衡求解，返回边缘旋转变换、β、纵横比与力残差。
- **SIMSOPT**：用 `BiotSavart` 计算线圈真空磁场，明确标注 `is_mhd_equilibrium=false`。
- 若专用环境缺少对应模块：返回 `solver_unavailable` 并提示运行安装脚本。
- 用户显式选择 `simplified` 时，仍使用真实磁力线交点统计，并明确标注 `is_mhd_equilibrium=false`。

### 3.8 优化与 AI for Physics

**优化**：使用 SciPy 的 `differential_evolution` 或 `Nelder-Mead`，对线圈倾角与电流进行真实场计算下的目标函数优化。目标函数例如：

```math
J_{\mathrm{uniformity}} = \frac{\mathrm{std}(|\mathbf B|)}{\mathrm{mean}(|\mathbf B|)}
```

该指标是数学演示指标，不代表真实聚变性能或准对称性。

**代理模型（Surrogate）**：用求解器生成多组参数-指标样本，训练二阶多项式回归模型，并用独立测试集计算 $R^2$ 与 MAE。验证数据全部来自真实求解器调用。

**PINN / Neural Operator** 在文档中给出原理与路线，当前代码保留模块入口，不作为生产求解器。

### 3.9 贝叶斯分析与强化学习自动设计

AI Agent 可以在给定初始构型下，自动调整三个设计变量：线圈倾角 `tilt_amplitude`、线圈电流 `coil_current`、线圈半径缩放 `coil_radius_scale`，以最小化真实 Biot-Savart 场计算得到的目标函数：

```math
J = \frac{\mathrm{std}(|\mathbf B|)}{\mathrm{mean}(|\mathbf B|)}
```

采样点位于等离子体区域，目标值越小表示场均匀性越好。**每个候选设计都会真正重建线圈并计算磁场，不使用合成目标函数。**

**贝叶斯优化（Gaussian Process + Expected Improvement）**

用高斯过程作为目标函数的概率代理模型，采用 RBF 核：

```math
k(\mathbf x, \mathbf x') = \exp\left(-\frac{\|\mathbf x - \mathbf x'\|^2}{2l^2}\right)
```

给定观测集 $(\mathbf X, \mathbf y)$，后验均值与方差为：

```math
\mu(\mathbf x_*) = \bar y + \mathbf k_*^\top (K + \sigma^2 I)^{-1}(\mathbf y - \bar y)
```

```math
\sigma^2(\mathbf x_*) = k(\mathbf x_*,\mathbf x_*) - \mathbf v^\top \mathbf v,\quad \mathbf v = L^{-1}\mathbf k_*
```

其中 $K = LL^\top$ 为 Cholesky 分解。采集函数使用 Expected Improvement：

```math
\mathrm{EI}(\mathbf x) = (\eta - \mu(\mathbf x) - \xi)\Phi(z) + \sigma(\mathbf x)\phi(z)
```

```math
z = \frac{\eta - \mu(\mathbf x) - \xi}{\sigma(\mathbf x)}
```

其中 $\eta$ 是当前最优观测值。Agent 用 EI 选择下一个真实求解器评估点，逐步更新后验。

**强化学习（Tabular Q-learning）**

把归一化设计空间离散为 $B^3$ 个状态，每个状态有 27 个动作（三个参数分别取 −1/0/+1  perturbations）。使用 ε-greedy 探索与时序差分更新：

```math
Q(s,a) \leftarrow Q(s,a) + \alpha\left[r + \gamma \max_{a'}Q(s',a') - Q(s,a)\right]
```

奖励来自真实目标函数的相对改善：

```math
r = \mathrm{clip}\left(\frac{J_{\mathrm{initial}} - J_{\mathrm{next}}}{J_{\mathrm{initial}}}, -1, 1\right)
```

记录每个 episode 的累计奖励、最优目标值与 Q 表统计。最后 Agent 对比初始构型、贝叶斯最优、RL 最优，给出推荐方案。

**重要边界**：该目标与奖励是简化场均匀性的数学指标，不代表真实聚变性能、准对称性或 MHD 稳定性。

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
| Bayesian Design | 贝叶斯自动寻优 | 初始构型、GP 参数 | 收敛曲线、后验 σ、最优参数 | — |
| RL Design | 强化学习自动调参 | 初始构型、Q-learning 超参 | episode 奖励、Q 表、最优参数 | — |
| Design Comparison | 方案推荐 | 贝叶斯/RL 结果 | 推荐策略与目标改善 | — |
| Visualization | 交互可视化 | 计算结果 | Plotly JSON | — |

### 4.2 默认仿真参数

| 参数 | 默认值 | 说明 |
|---|---:|---|
| `major_radius` | 1.0 m | 环向大半径 $R_0$ |
| `minor_radius` | 0.2 m | 特征小半径 |
| `field_periods` | 5 | 场周期数 $N$ |
| `coil_count` | 10 | 导线/线圈数量 |
| `coil_current` | 50000 A | 每根导线电流 |
| `tilt_amplitude` | 0.42 rad | 线圈倾角幅度 |
| `coil_radius_scale` | 1.8 | 线圈半径相对小半径的缩放 |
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

- **目标**：调用专业求解器，或在不可用时明确降级。
- **输入**：`solver=auto|desc|vmec|simsopt|simplified`，压力参数。
- **输出**：求解器名称、状态、收敛残差、平衡/磁场指标、`is_mhd_equilibrium` 标志。
- **重要**：SIMSOPT 与简化模型结果明确标注，不伪装为 DESC/VMEC 平衡输出。

#### `optimize_stellarator_configuration`

- **目标**：调用真实场计算优化线圈参数。
- **输入**：目标函数、算法、迭代次数、采样点数。
- **输出**：目标函数历史、最优参数、改善百分比、求解器调用次数。

#### `generate_simulation_visualization`

- **目标**：把数值结果转换为统一主题的 Plotly JSON。
- **输出**：线圈三维图、磁力线三维图、可切换分量的磁场截面、Poincaré 散点、MHD 平衡诊断、贝叶斯/RL/方案对比、代理模型验证。
- **交互**：坐标轴提示、等值线、GP 后验带、ε 衰减、平均半径参考圆、高清 PNG 导出。

#### `train_surrogate_model`

- **目标**：用真实求解器数据训练并验证代理模型。
- **输出**：$R^2$、MAE、测试集真值与预测值。

#### `bayesian_optimize_design`

- **目标**：在初始构型约束下用贝叶斯分析自动寻找场均匀性最优设计。
- **输入**：`n_initial`, `n_iterations`, `n_candidates`, `sample_points`, `length_scale`, `noise`
- **输出**：GP 收敛历史、每次真实求解器评估的目标值、最优设计参数、后验均值/标准差、EI、改善百分比。
- **方法**：RBF 高斯过程 + Expected Improvement。
- **验证状态**：`Approximate`。

#### `reinforce_design_tuning`

- **目标**：用强化学习 Agent 在设计空间中试错学习最优参数。
- **输入**：`episodes`, `horizon`, `alpha`, `gamma`, `epsilon_start/min/decay`, `state_bins`, `sample_points`
- **输出**：每个 episode 的累计奖励、学习曲线、Q 表统计、最优设计与改善百分比。
- **方法**：表格型 Q-learning + ε-greedy。
- **验证状态**：`Approximate`。

#### `compare_design_strategies`

- **目标**：比较初始构型、贝叶斯最优与 RL 最优，并推荐目标值最低的方案。
- **输出**：候选列表、推荐策略、推荐参数、相对初始改善百分比。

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
| Memory Agent | 从 SQLite 历史实验检索相似构型与经验教训 |
| Hypothesis Agent | 生成可检验假设、判据与对应工具 |
| Simulation Agent | 将研究目标转换为结构化计算步骤 |
| Reflection Agent | 工具失败后提出有界参数修正与重试 |
| Analysis Agent | 计算物理指标、识别异常、给出 warnings |
| Verifier Agent | 数值、物理、证据链独立验证，拥有一票否决权 |
| Explanation Agent | 生成中文科学报告，可选 LLM 润色 |
| Reviewer Agent | 审查报告与证据链是否一致，输出修改意见 |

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

**Demo 缓存**：首次完整 Demo 会把结果写入 `demo_cache`。重启后再次点击 `Run Full Demo（含 AI 设计）` 会秒级返回缓存结果，并在页面、日志和响应中明确标注“来自 SQLite 缓存，未重新计算”。缓存键为 `demo_v3`（v3 加入真实专业 MHD 平衡求解；旧版 `demo`/`demo_v2` 缓存仍可通过清缓存接口移除）；调用 `DELETE /api/demo/cache` 或前端“清缓存重算 Demo”会清除全部 demo 缓存。

---

## 8. 快速开始

### 8.1 本地开发

```bash
# 后端
python3 -m venv .venv
source .venv/bin/activate
pip install -e .
./scripts/setup_mhd_env.sh   # 可选：安装 DESC / SIMSOPT / VMEC++ 真实求解器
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

打开首页或 AI Simulation Studio，点击 **Run Full Demo（含 AI 设计）**。

系统真实执行：

0. `Memory Agent → Hypothesis Agent` — 检索历史实验并生成可检验假设
1. `create_stellarator_model` — 五周期螺旋绕组几何
2. `generate_magnetic_coils` — 三维导线中心线
3. `calculate_magnetic_field` — Biot-Savart 磁场网格
4. `trace_magnetic_field_lines` — RK45 磁力线
5. `generate_poincare_section` — 对称面交点与旋转变换
6. `solve_mhd_equilibrium` — 调用专用环境里的 DESC / VMEC++ 真实平衡求解器
7. `bayesian_optimize_design` — GP 贝叶斯优化，逐次调用真实求解器
8. `reinforce_design_tuning` — Q-learning Agent 自动调参
9. `compare_design_strategies` — 初始 / 贝叶斯 / RL 方案对比与推荐
10. `Verifier Agent` — 数值、物理与证据链验证
11. `Analysis Agent` — 指标、warnings、局限
12. `Explanation Agent` — 科学报告（LLM 可选润色，含 AI 自动设计章节）
13. `Reviewer Agent` — 报告与证据一致性审查
14. 结果写入 SQLite 与 NPZ/JSON

命令行运行：

```bash
PYTHONPATH=. python scripts/run_demo.py
```

默认 Demo 完整计算约 40 秒（含一次真实 DESC 平衡求解）；命中缓存时约 0.03 秒。

### AI Design Demo

在 AI Simulation Studio 点击 **Run AI Design Demo**（或在 Optimization Lab 点击“贝叶斯 + RL 联合设计”），系统会真实执行：

1. `create_stellarator_model` — 初始五周期构型
2. `bayesian_optimize_design` — GP 贝叶斯优化，逐次调用真实 Biot-Savart 求解器
3. `reinforce_design_tuning` — Q-learning Agent 在离散设计空间中试错学习
4. `compare_design_strategies` — 对比初始/贝叶斯/RL 三种设计并推荐
5. 可视化：贝叶斯收敛曲线、RL 学习曲线、方案对比柱状图
6. 报告中新增“AI 驱动自动设计”章节

该 Demo 同样支持 SQLite 缓存（`design_demo` 键），可通过 `DELETE /api/design-demo/cache` 强制重算。

---

## 10. Web 页面

| 页面 | 功能 |
|---|---|
| Dashboard | 项目介绍、三维示意、实验统计、快速入口 |
| AI Simulation Studio | 自然语言输入、Prompt 模板、Agent 过程、实时日志、结果与报告 |
| 3D Stellarator Lab | 线圈/磁力线/磁轴交互显示与隐藏 |
| Visualization Lab | 按类别浏览全部图表，支持 PNG 导出与全屏查看 |
| Magnetic Field Explorer | 任意坐标磁场查询、可切换 \|B\|/Bx/By/Bz 热图、网格统计 |
| Poincare Analysis | 截面散点、平均半径参考圆、ι、磁通面分类、物理解释 |
| MHD Equilibrium | 求解器安装状态、真实求解器诊断图、简化模型对照 |
| Optimization Lab | 目标函数、Loss 曲线、最优参数对比 |
| AI Scientific Computing | 代理模型训练与测试集对比 |
| Physics Knowledge Center | 10 章结构化知识库（含贝叶斯/强化学习）、公式、代码与实验入口 |
| Experiment History | 实验列表与完整报告 |
| System Architecture | 架构层、Tool 列表、运行环境 |

所有图表由 Plotly.js 渲染，支持旋转、缩放、平移、滚轮缩放、高清 PNG 导出；图表面板支持全屏查看与来源说明。可视化中心按“几何 / 磁场与拓扑 / MHD 平衡 / AI 自动设计 / 代理模型”分类汇总全部图表。

---

## 11. API 速查

| Endpoint | 用途 |
|---|---|
| `POST /api/demo/run` | 启动完整 Demo（命中缓存则秒级返回） |
| `DELETE /api/demo/cache` | 清除 Demo 缓存并强制重算 |
| `POST /api/design-demo/run` | 启动贝叶斯 + RL 自动设计 Demo |
| `DELETE /api/design-demo/cache` | 清除自动设计 Demo 缓存 |
| `POST /api/simulations` | 启动自定义仿真 |
| `GET /api/simulations/{id}` | 查询任务状态与实时日志 |
| `GET /api/simulations/{id}/checkpoint` | 查询待审批的假设、历史记忆与执行计划 |
| `POST /api/simulations/{id}/approve?approve=true` | 人工确认或拒绝执行计划 |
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
- 贝叶斯优化真实评估与后验统计测试
- 强化学习学习曲线单调性与 Q 表更新测试
- Agent 编排贝叶斯 + RL 工具端到端测试
- 证据链、Verifier、Reviewer、反思重试与人在环检查点测试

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
- Plotly 三维/二维可视化与统一可视化中心
- Agent 工作流、Tool Calling、实时日志
- 内置 Demo、SQLite/NPZ/JSON 持久化、Demo 缓存
- 大模型意图解析与报告润色
- 贝叶斯分析（GP + EI）与强化学习（Q-learning）驱动的自动设计寻优
- AI Design Demo：收敛曲线、学习曲线、方案对比与推荐
- 独立 Python 3.12 环境中的 DESC / SIMSOPT / VMEC++ 真实 Adapter 调用

### 已提供入口但未完成真实调用（Phase 3 / 4）

- PINN / Neural Operator 完整训练流程
- 多目标优化与准对称目标
- 自由边界 VMEC++ + 实际线圈边界耦合

### 后续方向

1. 增加更长时间磁力线积分与更可靠的磁岛识别算法。
2. 接入准对称（quasisymmetry）与 QI 优化目标。
3. 用求解器批量生成数据，训练 FNO/DeepONet 代理模型。
4. 增加参数扫描、实验对比与报告导出。

---

## 14. 目录结构

```text
stellarator-ai-lab/
|
+-- backend/
|   +-- main.py                  FastAPI 入口
|   +-- config.py                配置、安全上限、.env 加载
|   +-- agents/                  Master/Physics/Memory/Hypothesis/Planner/Reflection/Analysis/Verifier/Reviewer + workflow
|   +-- api/                     simulation / experiments / agents routers
|   +-- tools/                   13 个注册 Physics Tool（含贝叶斯/RL/对比）
|   +-- physics/                 常数、坐标、Biot-Savart、场模型、ODE、验证
|   +-- solvers/                 DESC / SIMSOPT / VMEC++ 外部调用 Adapter + mhd_runner
|   +-- ml/                      真实场评估器、贝叶斯优化、Q-learning、代理模型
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

当前结果：`15 passed`。

覆盖：

- Biot-Savart 对称性与解析解
- 磁场叠加
- 磁力线积分收敛
- 低场/越界处理
- Poincaré 周期性
- Pydantic Schema 校验
- Agent Workflow 端到端
- SQLite 完整结果入库
- 贝叶斯优化真实评估与后验统计
- 强化学习学习曲线单调性与 Q 表更新
- Agent 编排贝叶斯 + RL 工具端到端
- 证据链、Verifier、Reviewer、反思重试与人在环检查点

---

## 16. 知识中心详解

Web 前端的 **Physics Knowledge Center** 已升级为结构化知识库：`frontend/src/data/knowledge.ts` 定义 10 个章节、28 个知识点。每个知识点都包含中文解释、英文术语、数学公式、符号说明、物理意义、与仿星器的关系、Python 代码示意与对应仿真实验入口。页面支持搜索、章节筛选与一键展开全部。

下面给出 README 版提要，便于离线阅读。

### 16.1 Chapter 1 · 磁约束核聚变（Magnetic Confinement Fusion）

- **核聚变与能量增益 Q**：`D + T → He4 (3.5 MeV) + n (14.1 MeV)`。Q 是聚变功率与外部加热功率之比；劳森判据 `nτT` 衡量温度、密度与约束时间的综合要求。α 粒子自加热，中子在包层中沉积能量并增殖氚。
- **洛伦兹力与回旋运动**：`F = q(E + v×B)`，`ω_c = |q|B/m`，`r_L = v⊥/ω_c`。磁场不做功，只改变方向；粒子沿磁力线自由运动、垂直方向回旋。仿星器通过改变磁力线走向来抑制漂移。
- **托卡马克 vs 仿星器**：托卡马克用等离子体电流 `I_p` 产生极向场，`ι = 1/q`；仿星器用外部三维线圈直接产生旋转变换，无需大电流，因此更适合稳态运行。

### 16.2 Chapter 2 · 磁场基础（Magnetic Field Fundamentals）

- **磁场与磁通量**：`Φ = ∫ B·dA`，且 `∇·B = 0` 表明不存在磁单极子。磁通面是 `ψ = const` 的曲面，粒子被限制在其上时径向输运很弱。
- **毕奥-萨伐尔定律**：`B(r) = μ0I/4π · ∮ dl×(r−r′)/|r−r′|³`。线圈离散成有限线段后线性叠加。`μ0=4π×10⁻⁷ T·m/A`。解析基准：圆形线圈轴线 `Bz = μ0IR²/(2(R²+z²)^{3/2})`，见 `backend/physics/validation.py`。
- **环形背景场**：`Bφ = B0R0/R`，是满足无散条件的最简单环向场近似，但不能单独产生旋转变换。代码见 `backend/physics/magnetic_field_models.py::MagneticFieldModel.field_at`。

### 16.3 Chapter 3 · 仿星器几何（Stellarator Geometry）

- **场周期 N**：`φ_k = φ0 + 2πk/N`。五周期意味着磁场绕环重复五次，Poincaré 截面可在 N 个对称面上记录等价交点。周期数决定共振位置与线圈复杂度。
- **磁轴与磁通面**：磁轴是磁通面的中心闭合曲线，`∇ψ=0`。本项目用几何中心 `(R0, 0)` 近似磁轴，明确标注这不是平衡求解器结果。
- **螺旋绕组**：`θ = Nφ + 2πj/M`。导线绕环一周同时极向绕 N 圈，产生直接旋转变换。默认 `N=5, M=10`；代码见 `backend/physics/magnetic_field_models.py::build_stellarator_coils`。

### 16.4 Chapter 4 · 磁力线追踪（Field Line Tracing）

- **磁力线方程**：`dr/ds = B/|B|`，`s` 为弧长 [m]。归一化使步长直接对应空间长度。
- **RK45 自适应积分**：`y_{n+1}=y_n+hΣc_i k_i`，通过局部误差估计调整步长。默认 `rtol=1e-7`、`atol=1e-9`、`max_step=0.12 m`。代码见 `backend/physics/numerical_methods.py::trace_field_line`。
- **异常终止**：`|B|<1e-8 T` → `low_field`；`R>R_domain` → `out_of_domain`；求解器失败 → `integration_failure`。这些状态会出现在 Tool 输出和报告 warnings 中。

### 16.5 Chapter 5 · Poincaré 截面与拓扑

- **截面定义**：`R=√(x²+y²)`，`φ=atan2(y,x)`，事件函数 `g=sin(N(φ−φ0)/2)=0`。求解器在事件零点记录 `(R,Z)`，比邻近采样更准确。
- **旋转变换 ι**：`ι ≈ dθ/dφ`。对交点极角做 unwrap 后与环向角线性回归得到 ι。ι 越合理，磁力线越能充分采样极向位置。
- **磁岛与随机场**：有理面 `ι=m/n` 可能发生共振形成磁岛；多个磁岛重叠导致随机场。本项目用径向标准差 `σ_R` 与最大间隙做启发式分类，状态为 `Approximate`。

### 16.6 Chapter 6 · MHD 平衡（Magnetohydrodynamics）

- **力平衡**：`J×B=∇p`，`∇·B=0`。压力梯度必须由磁场力平衡。
- **压力剖面**：`p(ψ)=p0(1−ψ)^α`。剖面越陡，自由能越大，越容易驱动不稳定性。
- **专业求解器边界**：DESC / VMEC++ 在专用环境中真实求解；SIMSOPT 仅计算真空场并标注 `is_mhd_equilibrium=false`。模块缺失时返回 `solver_unavailable`，绝不用磁力线统计伪装成 MHD 平衡。

### 16.7 Chapter 7 · 数值优化（Numerical Optimization）

- **目标函数**：`J=std(|B|)/mean(|B|)`，在等离子体区域真实采样点上计算。它只是场均匀性代理指标，不代表聚变性能。
- **Differential Evolution**：`x_new=x_best+F(x_r1−x_r2)`，无需梯度的全局种群算法。作为经典基线，与贝叶斯 / RL 对照。
- **参数边界**：倾角、电流、半径缩放均限制在安全范围内；所有候选都必须通过 Pydantic Schema 与几何约束。

### 16.8 Chapter 8 · 贝叶斯分析（Bayesian Analysis）

- **高斯过程**：`f(x) ~ GP(m(x), k(x,x′))`。GP 给出预测均值与不确定性，适合昂贵仿真。
- **RBF 核**：`k(x,x′)=exp(−||x−x′||²/(2l²))`。`l` 越大函数越平滑；太小会过拟合噪声。
- **后验推断**：`μ(x*)=ȳ+k*ᵀ(K+σ²I)⁻¹(y−ȳ)`，`σ²(x*)=k(x*,x*)−vᵀv`，其中 `K=LLᵀ`，`v=L⁻¹k*`。Cholesky 分解保证数值稳定。
- **Expected Improvement**：`EI=(η−μ−ξ)Φ(z)+σφ(z)`，`z=(η−μ−ξ)/σ`。Agent 选择 EI 最大的点调用真实求解器，形成“采集→计算→更新后验”闭环。代码见 `backend/ml/design_search.py`。

### 16.9 Chapter 9 · 强化学习（Reinforcement Learning）

- **MDP 建模**：状态 `S` 是离散化归一化设计，动作 `A` 是三个参数分别 −1/0/+1 的扰动，奖励 `R` 来自真实目标改善，折扣因子 `γ` 平衡即时与长期收益。
- **Q-learning**：`Q(s,a) ← Q(s,a)+α[r+γ·maxQ(s′,a′)−Q(s,a)]`。TD 误差驱动更新，每次更新都对应一次真实 Biot-Savart 计算。
- **ε-greedy**：以 ε 概率随机探索，否则选择 `argmax Q`；ε 从 0.9 衰减到 0.05，使 Agent 先充分探索、再逐步转向利用。学习曲线、累计奖励与 Q 表非零项均可在 Optimization Lab 查看。

### 16.10 Chapter 10 · AI for Physics

- **PINN**：`L=L_data+λL_PDE+μL_BC`，用自动微分把 PDE 残差加入损失。当前仅作为教学入口，不替代磁场求解器。
- **Neural Operator**：学习 `Gθ: a(x)→u(x)` 的参数到场映射，可大幅加速重复预测，但必须由传统求解器生成训练数据。
- **Surrogate Model**：本项目实际运行二阶多项式回归，用真实求解器生成 16 组样本、12 组训练、4 组测试，输出 R² 与 MAE。见 `backend/ml/surrogate.py`。

### 16.11 知识点与实验入口映射

| 章节 | 关键知识点 | Web 实验入口 | 后端实现 |
|---|---|---|---|
| 1 磁约束 | Q 值、Lorentz、Tokamak/Stellarator | Studio / 3D Lab | `physics/magnetic_field_models.py` |
| 2 磁场 | 磁通量、Biot-Savart、Bφ=B0R0/R | Field Explorer | `physics/biot_savart.py` |
| 3 几何 | 场周期、磁轴、螺旋绕组 | 3D Lab | `physics/magnetic_field_models.py` |
| 4 磁力线 | ODE、RK45、异常终止 | 3D Lab / Studio | `physics/numerical_methods.py` |
| 5 拓扑 | Poincaré、ι、磁岛 | Poincare Analysis | `tools/poincare_analyzer.py` |
| 6 MHD | J×B=∇p、压力剖面 | MHD Equilibrium | `tools/equilibrium_solver.py` |
| 7 优化 | 目标函数、Differential Evolution | Optimization Lab | `tools/optimization.py` |
| 8 贝叶斯 | GP、RBF、EI | Optimization Lab / AI Design Demo | `ml/design_search.py` |
| 9 强化学习 | MDP、Q-learning、ε-greedy | Optimization Lab / AI Design Demo | `ml/design_search.py` |
| 10 AI4Physics | PINN、Operator、Surrogate | AI Scientific Computing | `ml/surrogate.py` |
