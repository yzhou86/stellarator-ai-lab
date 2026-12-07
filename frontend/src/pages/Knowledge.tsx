import { Card, Formula } from '../components/UI'

const CHAPTERS = [
  {
    title: 'Chapter 1 · Magnetic Confinement Fusion',
    items: [
      ['核聚变与磁约束', '带电粒子沿磁力线运动，磁场可限制其横向输运。托卡马克依靠等离子体电流，仿星器依靠外部三维线圈。'],
      ['为什么需要仿星器', '不依赖大环向等离子体电流，具备稳态运行潜力。'],
    ],
  },
  {
    title: 'Chapter 2 · Magnetic Field',
    items: [
      ['Biot-Savart Law', '由电流元积分得到磁场，是本项目的核心计算工具。'],
      ['Lorentz Force', 'F = q(E + v × B)，决定带电粒子的回旋运动。'],
    ],
  },
  {
    title: 'Chapter 3 · Stellarator Geometry',
    items: [
      ['Field Periods', '场周期 N 决定磁场沿环向重复的次数，本项目默认 N = 5。'],
      ['Magnetic Axis & Flux Surfaces', '磁轴是磁通面的中心；嵌套磁通面提供良好约束。'],
    ],
  },
  {
    title: 'Chapter 4 · Field Line Tracing',
    items: [
        ['Field Line Equation', 'dr/ds = B/|B|，用 RK45 自适应积分。'],
        ['Poincaré Section', '记录磁力线每次穿过固定环向截面的位置，是分析磁场拓扑的经典方法。'],
    ],
  },
  {
    title: 'Chapter 5 · Magnetohydrodynamics',
    items: [
      ['MHD Equilibrium', 'J × B = ∇p，描述磁场力与等离子体压力梯度的平衡。'],
      ['Solver Status', 'DESC / VMEC++ 未安装时，本项目只提供明确标注的简化模型，不伪造专业求解结果。'],
    ],
  },
  {
    title: 'Chapter 6 · Stellarator Optimization',
    items: [
      ['Quasisymmetry', '让磁场强度在适当坐标下呈现对称性，以改善粒子约束。'],
      ['Coil Optimization', 'SIMSOPT 等专业工具可优化工程线圈；本项目使用 SciPy 演示数学流程。'],
    ],
  },
  {
    title: 'Chapter 7 · AI for Physics',
    items: [
      ['PINN', '将物理方程残差作为损失项，用神经网络近似物理场。'],
      ['Neural Operator / Surrogate', '用求解器数据训练快速代理模型，并用独立样本验证误差。'],
    ],
  },
]

export default function Knowledge({ onNavigate }: { onNavigate: (p: string) => void }) {
  return (
    <div className="page-grid">
      <Card title="物理知识中心" subtitle="中文解释 · 英文术语 · 数学公式 · 对应实验入口">
        <Formula caption="Biot-Savart Law">B(r) = μ₀ I/(4π) ∮ dl × (r − r′) / |r − r′|³</Formula>
        <Formula caption="Field Line ODE">dr/ds = B(r) / |B(r)|</Formula>
        <Formula caption="Cylindrical Coordinates">R = √(x² + y²) , φ = atan2(y, x)</Formula>
        <Formula caption="MHD Force Balance">J × B = ∇p</Formula>
      </Card>
      {CHAPTERS.map((chapter, i) => (
        <Card key={chapter.title} title={chapter.title} subtitle={`理论模块 ${i + 1}`}>
          <div className="info-grid">
            {chapter.items.map(([title, desc]) => (
              <div key={title}><strong>{title}</strong><p>{desc}</p></div>
            ))}
          </div>
          <button className="btn ghost" onClick={() => onNavigate(['studio', 'field', 'lab3d', 'poincare', 'equilibrium', 'optimization', 'ai'][i])}>
            前往对应实验 →
          </button>
        </Card>
      ))}
    </div>
  )
}
