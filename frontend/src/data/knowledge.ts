export interface KnowledgeParam {
  symbol: string
  meaning: string
  unit?: string
}

export interface KnowledgeEntry {
  term: string
  english: string
  intro: string
  formula?: string
  params?: KnowledgeParam[]
  physics: string
  stellarator: string
  code: string
  experiment: { label: string; page: string }
}

export interface KnowledgeChapter {
  id: string
  title: string
  subtitle: string
  entries: KnowledgeEntry[]
}

export const KNOWLEDGE_CHAPTERS: KnowledgeChapter[] = [
  {
    id: 'fusion',
    title: 'Chapter 1 · 磁约束核聚变',
    subtitle: 'Magnetic Confinement Fusion',
    entries: [
      {
        term: '核聚变与能量增益',
        english: 'Nuclear Fusion & Q-value',
        intro: '轻核聚变释放结合能。氘-氚反应在约 10⁸ K 量级具有最大反应截面，产物为 3.5 MeV α 粒子和 14.1 MeV 中子。',
        formula: 'D + T → He4 (3.5 MeV) + n (14.1 MeV)',
        params: [
          { symbol: 'Q', meaning: '聚变功率与外部加热功率之比', unit: '—' },
          { symbol: 'nτT', meaning: '劳森判据：密度 × 能量约束时间 × 温度', unit: 'keV·s/m³' },
        ],
        physics: '要实现自持燃烧，等离子体必须同时满足足够高的温度、密度和能量约束时间。带电粒子产物 α 需要把能量沉积回等离子体，中子则把能量带到包层用于发电与氚增殖。',
        stellarator: '仿星器通过外部三维线圈提供约束，不依赖大等离子体电流，因此天然适合稳态运行，有望长时间维持聚变条件。',
        code: '# 能量增益的工程定义（教学示例）\nQ = P_fusion / P_external_heating\n# 本项目不进行燃烧等离子体计算，只研究磁场约束基础',
        experiment: { label: '查看磁场约束实验', page: 'studio' },
      },
      {
        term: '洛伦兹力与回旋运动',
        english: 'Lorentz Force & Gyromotion',
        intro: '带电粒子在磁场中受到垂直于速度的洛伦兹力，导致回旋运动；沿磁力线方向则几乎不受力。',
        formula: 'F = q(E + v × B)   ;   ω_c = |q|B/m',
        params: [
          { symbol: 'q', meaning: '粒子电荷', unit: 'C' },
          { symbol: 'B', meaning: '磁感应强度', unit: 'T' },
          { symbol: 'ω_c', meaning: '回旋角频率', unit: 'rad/s' },
          { symbol: 'r_L', meaning: '拉莫尔半径 v⊥/ω_c', unit: 'm' },
        ],
        physics: '磁力不做功，只改变粒子运动方向。粒子在垂直磁场平面内做回旋，在平行方向自由运动，因此磁场结构直接决定输运与约束。',
        stellarator: '仿星器设计的核心是让磁力线在环向前进时不断改变极向位置，使粒子采样不同磁场区域，从而减少漂移造成的损失。',
        code: 'import numpy as np\nq, m = 1.602e-19, 1.673e-27  # proton\nB = 1.0\nomega_c = q * B / m\nprint("回旋角频率 [rad/s]:", omega_c)',
        experiment: { label: '追踪磁力线', page: 'lab3d' },
      },
      {
        term: '托卡马克与仿星器',
        english: 'Tokamak vs Stellarator',
        intro: '托卡马克靠等离子体电流产生极向场；仿星器靠复杂三维外部线圈直接产生旋转变换。',
        formula: 'ι = 1/q （托卡马克安全因子 q 的倒数）',
        params: [
          { symbol: 'ι', meaning: '旋转变换：每绕环一周的极向转数', unit: '—' },
          { symbol: 'q', meaning: '托卡马克安全因子', unit: '—' },
          { symbol: 'I_p', meaning: '等离子体电流', unit: 'A' },
        ],
        physics: '托卡马克需要大环向电流，存在电流驱动不稳定性与稳态挑战；仿星器用外部线圈产生三维磁场，无需大电流，但线圈几何和磁场优化更复杂。',
        stellarator: '本项目采用 helical winding 近似，展示外部线圈如何产生旋转变换与三维磁场拓扑。',
        code: '# 两者的本质差异：旋转变换来源不同\n# Tokamak: B_poloidal from I_p\n# Stellarator: B_poloidal from 3D external coils\ncoil_set = build_stellarator_coils(field_periods=5)',
        experiment: { label: '查看三维线圈模型', page: 'lab3d' },
      },
    ],
  },
  {
    id: 'field',
    title: 'Chapter 2 · 磁场基础',
    subtitle: 'Magnetic Field Fundamentals',
    entries: [
      {
        term: '磁场与磁通量',
        english: 'Magnetic Field & Magnetic Flux',
        intro: '磁感应强度 B 描述磁场的方向和强弱；磁通量 Φ 是穿过某一曲面的磁场总量。',
        formula: 'Φ = ∫ B · dA   ;   ∇ · B = 0',
        params: [
          { symbol: 'B', meaning: '磁感应强度', unit: 'T' },
          { symbol: 'Φ', meaning: '磁通量', unit: 'Wb' },
          { symbol: 'dA', meaning: '面积矢量', unit: 'm²' },
        ],
        physics: '∇·B=0 表示不存在磁单极子，磁力线必须闭合或延伸到无穷远。在环形装置中，磁力线绕环闭合。',
        stellarator: '磁通面是磁场约束的几何骨架：如果磁力线在截面上形成嵌套闭合曲线，粒子径向输运会被显著抑制。',
        code: '# 磁场强度标量\nBmag = np.linalg.norm(B_vector, axis=-1)\n# 磁通量需要沿曲面积分，本项目暂以截面点分布近似观察',
        experiment: { label: '磁场查询', page: 'field' },
      },
      {
        term: '毕奥-萨伐尔定律',
        english: 'Biot-Savart Law',
        intro: '电流元产生磁场的积分公式，是本项目磁场计算的核心。',
        formula: 'B(r) = μ0 I / (4π) · ∮ dl × (r − r′) / |r − r′|³',
        params: [
          { symbol: 'μ0', meaning: '真空磁导率 4π×10⁻⁷', unit: 'T·m/A' },
          { symbol: 'I', meaning: '线圈电流', unit: 'A' },
          { symbol: 'dl', meaning: '线圈微元', unit: 'm' },
          { symbol: 'r′', meaning: '线圈微元位置', unit: 'm' },
          { symbol: 'r', meaning: '场点位置', unit: 'm' },
        ],
        physics: '磁场由电流分布线性叠加产生。距离越近、电流越大，磁场越强；方向由右手定则决定。',
        stellarator: '把每个线圈离散成有限线段后即可求出三维磁场。真实工程线圈需要有限截面与结构支撑，本项目使用离散细丝近似。',
        code: 'from backend.physics.biot_savart import biot_savart_field\nB = biot_savart_field(coil_points, current, field_points)\n# 解析基准：圆形线圈轴线 Bz = mu0*I*R^2/(2*(R^2+z^2)^1.5)',
        experiment: { label: '计算磁场', page: 'field' },
      },
      {
        term: '环形背景场',
        english: 'Toroidal Background Field',
        intro: '简化的环向场模型，随大半径 R 按 1/R 衰减，用于教学与背景场近似。',
        formula: 'B_φ = B0 · R0 / R',
        params: [
          { symbol: 'B0', meaning: '参考半径 R0 处的环向场', unit: 'T' },
          { symbol: 'R0', meaning: '大半径', unit: 'm' },
          { symbol: 'R', meaning: '当前位置的环向半径', unit: 'm' },
        ],
        physics: '环形几何中，环向场必须随半径变化才能满足 ∇·B=0。1/R 场是最简单的无散环向场近似。',
        stellarator: '它提供主要环向约束，但不能单独产生旋转变换；必须叠加外部线圈产生的三维磁场。',
        code: 'r, phi, z = cartesian_to_toroidal(points)\nb_phi = B0 * R0 / np.maximum(r, 1e-6)\nB_bg = np.stack((-b_phi*np.sin(phi), b_phi*np.cos(phi), np.zeros_like(r)), axis=-1)',
        experiment: { label: '磁场截面热图', page: 'field' },
      },
    ],
  },
  {
    id: 'geometry',
    title: 'Chapter 3 · 仿星器几何',
    subtitle: 'Stellarator Geometry',
    entries: [
      {
        term: '场周期',
        english: 'Field Periods',
        intro: '磁场沿环向重复的周期数 N。五周期意味着绕环一周磁场结构重复五次。',
        formula: 'φ_k = φ0 + 2πk/N',
        params: [
          { symbol: 'N', meaning: '场周期数', unit: '—' },
          { symbol: 'φ_k', meaning: '第 k 个对称面环向角', unit: 'rad' },
        ],
        physics: '周期性降低设计自由度，并决定共振与磁岛可能出现的位置。更多周期通常意味着更复杂线圈与更精细磁场结构。',
        stellarator: '本项目默认 N=5。Poincaré 截面在 N 个对称面上记录交点，这些点在理想对称下可以折叠到同一平面。',
        code: 'N = 5\nphi0 = 0.0\nfor k in range(N):\n    plane = phi0 + 2*np.pi*k/N',
        experiment: { label: 'Poincaré 截面', page: 'poincare' },
      },
      {
        term: '磁轴与磁通面',
        english: 'Magnetic Axis & Flux Surfaces',
        intro: '磁轴是磁通面的中心闭合曲线；嵌套磁通面是一族互不相交的环形曲面。',
        formula: 'ψ = const 定义磁通面；磁轴处 ∇ψ = 0',
        params: [
          { symbol: 'ψ', meaning: '磁通函数', unit: 'Wb' },
          { symbol: 'R_axis', meaning: '磁轴大半径', unit: 'm' },
        ],
        physics: '粒子沿磁力线运动，若磁力线被限制在磁通面上，径向输运就很弱。磁通面遭破坏时约束下降。',
        stellarator: '本项目用几何中心近似磁轴，并用 Poincaré 截面点判断是否存在嵌套结构；这不是专业平衡求解器算出的磁轴。',
        code: 'axis = {"R_m": major_radius, "Z_m": 0.0, "note": "geometric approximation"}\n# 真实磁轴需要 DESC/VMEC 等平衡求解器',
        experiment: { label: '三维磁轴视图', page: 'lab3d' },
      },
      {
        term: '螺旋绕组',
        english: 'Helical Winding / Torsatron-like Coils',
        intro: '导线沿环向前进的同时绕磁轴极向旋转，形成具有旋转变换的三维磁场。',
        formula: 'θ = N·φ + 2πj/M',
        params: [
          { symbol: 'θ', meaning: '极向角', unit: 'rad' },
          { symbol: 'φ', meaning: '环向角', unit: 'rad' },
          { symbol: 'j', meaning: '绕组编号', unit: '—' },
          { symbol: 'M', meaning: '导线数量', unit: '—' },
        ],
        physics: '螺旋电流同时具有环向与极向分量，因此能直接产生具有旋转变换的磁场，类似 torsatron 的思想。',
        stellarator: '这是本项目默认几何。它比倾斜圆环线圈更容易产生可观察的 ι≈0.1–0.3，但仍属教学近似。',
        code: 't = np.linspace(0, 2*np.pi, 160, endpoint=False)\ntheta = N*t + 2*np.pi*j/M\npoints = np.stack(((R0+a*np.cos(theta))*np.cos(t),\n                   (R0+a*np.cos(theta))*np.sin(t),\n                   a*np.sin(theta)), axis=-1)',
        experiment: { label: '查看线圈几何', page: 'lab3d' },
      },
    ],
  },
  {
    id: 'fieldline',
    title: 'Chapter 4 · 磁力线追踪',
    subtitle: 'Field Line Tracing',
    entries: [
      {
        term: '磁力线微分方程',
        english: 'Field Line ODE',
        intro: '磁力线处处与磁场矢量相切，用弧长参数 s 归一化后积分。',
        formula: 'dr/ds = B(r) / |B(r)|',
        params: [
          { symbol: 'r', meaning: '三维位置矢量', unit: 'm' },
          { symbol: 's', meaning: '沿磁力线的弧长', unit: 'm' },
          { symbol: 'B', meaning: '磁场矢量', unit: 'T' },
        ],
        physics: '归一化后积分步长直接对应空间长度，便于比较步长敏感性与收敛性。',
        stellarator: '磁力线是否在预期约束区域内闭合，是评估仿星器磁场质量的第一步。',
        code: 'def rhs(s, y):\n    b = model.field_at(y[None, :])[0]\n    return b / np.linalg.norm(b)\nsolve_ivp(rhs, (0, max_length), start, method="RK45", rtol=1e-7, atol=1e-9)',
        experiment: { label: '追踪磁力线', page: 'lab3d' },
      },
      {
        term: 'Runge-Kutta 与自适应步长',
        english: 'Runge-Kutta & Adaptive Step',
        intro: 'RK45 在每个步长内用多个阶段估计局部误差，自动调整步长以平衡精度与效率。',
        formula: 'y_{n+1} = y_n + h·Σ c_i k_i',
        params: [
          { symbol: 'h', meaning: '积分步长', unit: 'm' },
          { symbol: 'rtol/atol', meaning: '相对/绝对容差', unit: '—' },
          { symbol: 'k_i', meaning: '各阶段斜率估计', unit: '—' },
        ],
        physics: '磁场在靠近线圈时变化剧烈，自适应步长能在场变化小的区域节省计算，在变化大的区域提高精度。',
        stellarator: 'Poincaré 分析需要长距离积分，步长设置直接影响交点数量与 ι 估计可靠性。',
        code: 'solve_ivp(rhs, (0, L), start, method="RK45",\n          max_step=0.12, rtol=1e-7, atol=1e-9)',
        experiment: { label: '磁力线积分', page: 'studio' },
      },
      {
        term: '异常终止处理',
        english: 'Termination & Numerical Safety',
        intro: '磁力线可能进入低场区、飞出计算域或遇到数值发散，必须明确记录终止原因。',
        formula: '|B| < B_min 或 R > R_domain → terminate',
        params: [
          { symbol: 'B_min', meaning: '最低有效磁场', unit: 'T' },
          { symbol: 'R_domain', meaning: '计算域半径', unit: 'm' },
        ],
        physics: '磁场过小时方向未定义；越界意味着轨迹不再处于模型有效区域。不能把这些结果当作正常闭合磁力线。',
        stellarator: '本平台会显示 low_field / out_of_domain / integration_failure，并在分析报告中给出 warning。',
        code: 'if magnitude < 1e-8:\n    return np.zeros(3)  # low_field\nif np.hypot(y[0], y[1]) > domain:\n    outside = True',
        experiment: { label: '查看任务日志', page: 'studio' },
      },
    ],
  },
  {
    id: 'poincare',
    title: 'Chapter 5 · Poincaré 截面与拓扑',
    subtitle: 'Poincaré Section & Topology',
    entries: [
      {
        term: 'Poincaré 截面',
        english: 'Poincaré Section',
        intro: '记录磁力线每次穿过固定环向平面时的 (R, Z) 交点，把三维连续轨迹降维成二维点集。',
        formula: 'R = √(x²+y²), φ = atan2(y,x), g = sin(N(φ−φ0)/2)=0',
        params: [
          { symbol: 'φ0', meaning: '截面环向角', unit: 'rad' },
          { symbol: 'N', meaning: '场周期数', unit: '—' },
          { symbol: 'R, Z', meaning: '截面坐标', unit: 'm' },
        ],
        physics: '若交点落在闭合曲线上，说明磁力线被限制在规则曲面上；若点集弥散，则说明约束被破坏。',
        stellarator: '本项目用事件函数精确检测对称面交点，而不是简单采样邻近点。',
        code: 'def plane_event(s, y):\n    phi = np.arctan2(y[1], y[0])\n    return np.sin(N * (phi - phi0) / 2)\nsolve_ivp(rhs, (0, L), start, events=plane_event)',
        experiment: { label: 'Poincaré 分析', page: 'poincare' },
      },
      {
        term: '旋转变换',
        english: 'Rotational Transform ι',
        intro: '磁力线每绕环一周，在极向转过的圈数。它是仿星器约束的核心参数。',
        formula: 'ι ≈ dθ / dφ',
        params: [
          { symbol: 'ι', meaning: '旋转变换', unit: '—' },
          { symbol: 'θ', meaning: '极向角', unit: 'rad' },
          { symbol: 'φ', meaning: '环向角', unit: 'rad' },
        ],
        physics: 'ι 越大，磁力线在极向覆盖越充分，通常越有利于平均掉漂移；但过大的 ι 也可能带来共振问题。',
        stellarator: '本项目用交点处极角对环向角做线性回归估计 ι，并在 Poincaré 页面展示。',
        code: 'theta = np.unwrap(np.arctan2(Z, R - R0))\nphi_unwrapped = phi0 + 2*np.pi/N * np.arange(len(theta))\niota = abs(np.polyfit(phi_unwrapped, theta, 1)[0])',
        experiment: { label: '查看 ι 指标', page: 'poincare' },
      },
      {
        term: '磁岛与随机场',
        english: 'Magnetic Islands & Stochastic Fields',
        intro: '共振扰动会破坏局部磁通面形成磁岛；多个磁岛重叠会导致随机磁场区域。',
        formula: 'ι = m/n 时有理面可能发生共振',
        params: [
          { symbol: 'm, n', meaning: '极向/环向模数', unit: '—' },
          { symbol: 'σ_R', meaning: '交点径向标准差', unit: 'm' },
        ],
        physics: '磁岛内部的磁力线不再沿单一磁通面，而是围绕 O 点旋转；随机场会使粒子径向扩散显著增强。',
        stellarator: '本项目通过径向标准差与最大间隙做启发式分类，明确标注为 Approximate，不作为严格证明。',
        code: 'spread = np.std(radii)\nif spread > 0.4*minor_radius:\n    label = "possible_stochastic_region"\nelif largest_gap > 0.12*minor_radius:\n    label = "possible_magnetic_island"',
        experiment: { label: '磁通面分类', page: 'poincare' },
      },
    ],
  },
  {
    id: 'mhd',
    title: 'Chapter 6 · MHD 平衡',
    subtitle: 'Magnetohydrodynamics',
    entries: [
      {
        term: '理想 MHD 力平衡',
        english: 'Ideal MHD Force Balance',
        intro: '等离子体压力梯度必须由磁场力平衡，否则等离子体会膨胀或收缩。',
        formula: 'J × B = ∇p   ;   ∇ · B = 0',
        params: [
          { symbol: 'J', meaning: '电流密度', unit: 'A/m²' },
          { symbol: 'p', meaning: '等离子体压力', unit: 'Pa' },
          { symbol: 'B', meaning: '磁场', unit: 'T' },
        ],
        physics: 'MHD 平衡决定了压力剖面、电流剖面与磁通面的自洽关系。没有平衡，磁力线只能反映外部场结构，不能代表等离子体存在时的真实场。',
        stellarator: 'DESC / VMEC++ 可求真实平衡；本项目在这些依赖未安装时只提供 SimplifiedFieldLineModel，并明确标注不是 MHD 平衡。',
        code: 'result = solve_mhd_equilibrium(\n    {"solver": "auto", "pressure_profile": 1000},\n    model_params, poincare\n)\nassert result["is_mhd_equilibrium"] is False',
        experiment: { label: 'MHD Equilibrium', page: 'equilibrium' },
      },
      {
        term: '压力剖面',
        english: 'Pressure Profile',
        intro: '等离子体压力通常从磁轴到边界逐渐下降，剖面形状直接影响平衡与稳定性。',
        formula: 'p(ψ) = p0 · (1 − ψ)^α',
        params: [
          { symbol: 'p0', meaning: '轴心压力', unit: 'Pa' },
          { symbol: 'ψ', meaning: '归一化磁通', unit: '—' },
          { symbol: 'α', meaning: '剖面尖锐程度', unit: '—' },
        ],
        physics: '压力梯度是驱动 MHD 不稳定性的自由能来源。太陡的剖面可能导致交换模或气球模不稳定。',
        stellarator: '本项目把压力参数传给 Adapter，但简化模型不求解压力平衡，因此结果中仅记录输入而不生成伪压力分布。',
        code: 'eq_params = {"pressure_profile": 1000, "solver": "auto"}\n# 未安装专业求解器时返回 solver_unavailable',
        experiment: { label: '查看求解器状态', page: 'equilibrium' },
      },
    ],
  },
  {
    id: 'optimization',
    title: 'Chapter 7 · 数值优化',
    subtitle: 'Numerical Optimization',
    entries: [
      {
        term: '目标函数设计',
        english: 'Objective Function',
        intro: '优化的第一步是把物理目标转化为可计算、可比较的标量。',
        formula: 'J = std(|B|)/mean(|B|)',
        params: [
          { symbol: 'J', meaning: '目标函数', unit: '—' },
          { symbol: '|B|', meaning: '采样点磁场强度', unit: 'T' },
        ],
        physics: '场均匀性越好，J 越小。它只是几何磁场质量的代理指标，不等同于粒子约束时间或聚变增益。',
        stellarator: '本项目用等离子体区域采样点的真实 Biot-Savart 场计算 J，所有优化历史都来自真实求解器调用。',
        code: 'magnitude = np.linalg.norm(model.field_at(points), axis=1)\nJ = np.std(magnitude) / np.mean(magnitude)',
        experiment: { label: 'Optimization Lab', page: 'optimization' },
      },
      {
        term: 'Differential Evolution',
        english: 'Differential Evolution',
        intro: '基于种群的全局优化算法，通过变异、交叉和选择逐步逼近最优解。',
        formula: 'x_new = x_best + F·(x_r1 − x_r2)',
        params: [
          { symbol: 'F', meaning: '缩放因子', unit: '—' },
          { symbol: 'x_r1, x_r2', meaning: '随机个体', unit: '—' },
        ],
        physics: '不需要梯度，适合目标函数计算昂贵且可能有多个局部极小值的问题。',
        stellarator: '本项目用它作为经典优化基线，与贝叶斯和强化学习结果对照。',
        code: 'from scipy.optimize import differential_evolution\nresult = differential_evolution(objective, bounds, maxiter=10, seed=7)',
        experiment: { label: '经典 SciPy 优化', page: 'optimization' },
      },
    ],
  },
  {
    id: 'bayesian',
    title: 'Chapter 8 · 贝叶斯分析',
    subtitle: 'Bayesian Analysis & Optimization',
    entries: [
      {
        term: '高斯过程',
        english: 'Gaussian Process (GP)',
        intro: '高斯过程是函数的概率分布。它把每个设计点处的目标值视为随机变量，并给出均值与不确定性。',
        formula: 'f(x) ~ GP(m(x), k(x,x′))',
        params: [
          { symbol: 'm(x)', meaning: '先验均值函数', unit: '—' },
          { symbol: 'k', meaning: '协方差核函数', unit: '—' },
          { symbol: 'σ²', meaning: '观测噪声', unit: '—' },
        ],
        physics: '对于昂贵的物理仿真，GP 能用少量样本建立代理模型，并明确告诉我们在哪里“不确定”。',
        stellarator: '本项目用 RBF 核对线圈参数到场均匀性目标的函数建模，每一次真实 Biot-Savart 评估都会更新后验。',
        code: 'K = rbf_kernel(X, X, length_scale)\nK[np.diag_indices_from(K)] += noise\nL = np.linalg.cholesky(K)\nmu, sigma = gp_predict(X, y, candidates, length_scale, noise)',
        experiment: { label: '贝叶斯自动寻优', page: 'optimization' },
      },
      {
        term: 'RBF 核与长度尺度',
        english: 'RBF Kernel & Length Scale',
        intro: 'RBF 核假设相近输入有相近输出；长度尺度控制“相近”的范围。',
        formula: 'k(x,x′) = exp(−||x−x′||² / 2l²)',
        params: [
          { symbol: 'l', meaning: '长度尺度，越大函数越平滑', unit: '—' },
          { symbol: '||x−x′||', meaning: '设计点距离', unit: '—' },
        ],
        physics: '长度尺度太小会过拟合噪声，太大则会忽略真实变化。它是贝叶斯分析中重要的先验假设。',
        stellarator: '线圈参数空间中，电流与倾角的敏感度不同。当前实现使用各向同性 RBF 作为教学起点，可扩展为各向异性核。',
        code: 'distance = np.sum((a[:,None,:] - b[None,:,:])**2, axis=2)\nreturn np.exp(-distance / (2 * length_scale**2))',
        experiment: { label: '查看 GP 收敛曲线', page: 'optimization' },
      },
      {
        term: 'Expected Improvement',
        english: 'Expected Improvement Acquisition',
        intro: '采集函数平衡“探索高不确定区域”和“利用当前最优附近区域”。',
        formula: 'EI(x) = (η−μ−ξ)Φ(z) + σφ(z), z=(η−μ−ξ)/σ',
        params: [
          { symbol: 'η', meaning: '当前最优观测值', unit: '—' },
          { symbol: 'μ, σ', meaning: 'GP 后验均值与标准差', unit: '—' },
          { symbol: 'ξ', meaning: '探索偏移', unit: '—' },
          { symbol: 'Φ, φ', meaning: '标准正态 CDF/PDF', unit: '—' },
        ],
        physics: 'EI 大的点要么预测目标值很低，要么不确定性很高，值得用真实求解器验证。',
        stellarator: 'Agent 每次选择 EI 最大的设计点调用 Biot-Savart 求解器，形成“采集 → 真实计算 → 更新后验”的闭环。',
        code: 'z = (best - mu - xi) / np.maximum(sigma, 1e-12)\nei = (best - mu - xi) * norm.cdf(z) + sigma * norm.pdf(z)\nnext_x = candidates[np.argmax(ei)]',
        experiment: { label: '贝叶斯 + RL 联合设计', page: 'optimization' },
      },
    ],
  },
  {
    id: 'rl',
    title: 'Chapter 9 · 强化学习',
    subtitle: 'Reinforcement Learning',
    entries: [
      {
        term: '马尔可夫决策过程',
        english: 'Markov Decision Process (MDP)',
        intro: '强化学习把调参过程建模为智能体与环境的交互：状态、动作、奖励、转移。',
        formula: 'MDP = (S, A, P, R, γ)',
        params: [
          { symbol: 'S', meaning: '离散化设计状态', unit: '—' },
          { symbol: 'A', meaning: '参数扰动动作集合', unit: '—' },
          { symbol: 'R', meaning: '真实目标改善奖励', unit: '—' },
          { symbol: 'γ', meaning: '折扣因子', unit: '—' },
        ],
        physics: '与监督学习不同，RL 没有标准答案，只能通过试错获得奖励信号。',
        stellarator: '本项目把线圈参数离散为状态，把“增大/减小某个参数”作为动作，把目标函数改善作为奖励。',
        code: 'state = state_index(x_normalized, bins)\nnext_x = np.clip(x + delta*step_size, 0, 1)\nreward = (J_initial - J_next) / J_initial',
        experiment: { label: '强化学习调参', page: 'optimization' },
      },
      {
        term: 'Q-learning 更新',
        english: 'Q-learning TD Update',
        intro: 'Q-learning 学习“在某状态下采取某动作的长期价值”，用时序差分误差逐步更新。',
        formula: 'Q(s,a) ← Q(s,a) + α[r + γ·max Q(s′,a′) − Q(s,a)]',
        params: [
          { symbol: 'α', meaning: '学习率', unit: '—' },
          { symbol: 'γ', meaning: '折扣因子', unit: '—' },
          { symbol: 'r', meaning: '即时奖励', unit: '—' },
        ],
        physics: 'TD 误差表示“预期”与“实际”的差距。反复更新后，Q 值收敛到动作的真实长期回报。',
        stellarator: '每一次 Q 更新背后都对应一次真实场计算，因此学习曲线反映真实物理目标的改善，而非模拟奖励。',
        code: 'td_target = reward + gamma * np.max(q_table[next_state])\nq_table[state, action] += alpha * (td_target - q_table[state, action])',
        experiment: { label: '查看 RL 学习曲线', page: 'optimization' },
      },
      {
        term: 'ε-greedy 探索',
        english: 'Epsilon-Greedy Exploration',
        intro: '以 ε 概率随机探索，以 1−ε 概率选择当前最优动作；ε 随训练衰减。',
        formula: 'a = random_action with ε, else argmax_a Q(s,a)',
        params: [
          { symbol: 'ε', meaning: '探索概率', unit: '—' },
          { symbol: 'epsilon_decay', meaning: '衰减系数', unit: '—' },
        ],
        physics: '探索不足会陷入局部最优；探索过多则浪费昂贵的物理求解器调用。',
        stellarator: '本平台从 ε=0.9 逐步衰减，让 Agent 先广泛采样再专注优化，同时保留每步真实求解器记录。',
        code: 'if rng.random() < epsilon:\n    action = rng.integers(n_actions)\nelse:\n    action = np.argmax(q_table[state])\nepsilon = max(epsilon_min, epsilon * epsilon_decay)',
        experiment: { label: '贝叶斯 + RL 联合设计', page: 'optimization' },
      },
    ],
  },
  {
    id: 'ai4physics',
    title: 'Chapter 10 · AI for Physics',
    subtitle: 'PINN, Operators & Surrogates',
    entries: [
      {
        term: '物理信息神经网络',
        english: 'Physics-Informed Neural Network (PINN)',
        intro: '把 PDE 残差与边界条件加入神经网络损失，使模型在少量数据下也能遵守物理规律。',
        formula: 'L = L_data + λ L_PDE + μ L_BC',
        params: [
          { symbol: 'L_PDE', meaning: '微分方程残差损失', unit: '—' },
          { symbol: 'L_BC', meaning: '边界条件损失', unit: '—' },
          { symbol: 'λ, μ', meaning: '损失权重', unit: '—' },
        ],
        physics: 'PINN 的核心是用自动微分计算网络输出对输入的导数，从而把物理方程作为可优化约束。',
        stellarator: 'PINN 目前作为教学模块入口，不用于替代真实磁场求解器；后续可用于 PDE 教学案例。',
        code: '# 概念示意：residual = f(u, grad u, x)\n# loss = mse(data) + lambda*mse(residual)\n# 当前项目未把 PINN 用作平衡求解器',
        experiment: { label: 'AI Scientific Computing', page: 'ai' },
      },
      {
        term: '神经算子与代理模型',
        english: 'Neural Operator & Surrogate Model',
        intro: '神经算子学习参数到场的映射；代理模型学习参数到指标的快速近似。',
        formula: 'G_θ: a(x) → u(x)',
        params: [
          { symbol: 'a(x)', meaning: '输入参数场', unit: '—' },
          { symbol: 'u(x)', meaning: '输出物理场', unit: '—' },
          { symbol: 'G_θ', meaning: '神经网络算子', unit: '—' },
        ],
        physics: '传统求解器每次都要重新计算；代理模型训练后可快速预测，但必须由求解器数据训练并在独立测试集验证。',
        stellarator: '本项目实际运行二阶多项式代理模型，用真实求解器生成数据并报告 R² 与 MAE。',
        code: 'coeffs = np.linalg.lstsq(features(train_x), train_y, rcond=None)[0]\npred = features(test_x) @ coeffs\nr2 = 1 - np.sum((test_y-pred)**2)/np.sum((test_y-test_y.mean())**2)',
        experiment: { label: '训练代理模型', page: 'ai' },
      },
    ],
  },
]
