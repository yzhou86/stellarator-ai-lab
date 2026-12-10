import { useEffect, useState } from 'react'
import Plot from '../components/Plot'
import { Badge, Card, Stat } from '../components/UI'
import { api } from '../services/api'

export default function Dashboard({ onNavigate }: { onNavigate: (p: string) => void }) {
  const [overview, setOverview] = useState<any>(null)
  const [experiments, setExperiments] = useState<any>(null)
  useEffect(() => {
    api.overview().then(setOverview).catch(() => {})
    api.experiments().then(setExperiments).catch(() => {})
  }, [])

  return (
    <div className="page-grid">
      <section className="hero">
        <div className="hero-copy">
          <Badge tone="cyan">AI Agent × Scientific Computing</Badge>
          <h2>用自然语言驱动<br /><span>仿星器磁场仿真</span></h2>
          <p>AI 负责理解与编排，物理求解器负责计算，数值验证负责保证可信，Web 可视化负责解释。</p>
          <div className="hero-actions">
            <button className="btn primary" onClick={() => onNavigate('studio')}>进入 AI Simulation Studio →</button>
            <button className="btn ghost" onClick={() => onNavigate('lab3d')}>查看三维模型</button>
          </div>
          <div className="hero-metrics">
            <Stat label="Field Periods" value={overview?.geometry.field_periods ?? '5'} />
            <Stat label="Coils" value={overview?.geometry.coil_count ?? '10'} />
            <Stat label="Completed Experiments" value={experiments?.total ?? 0} />
            <Stat label="Physics Tools" value="10" />
          </div>
        </div>
        <div className="hero-visual card">
          <Plot figure={overview?.figure} height={440} />
          <div className="visual-caption">
            <Badge tone="green">Real computed geometry</Badge>
            <span>简化 helical winding 线圈 · 非工程设计方案</span>
          </div>
        </div>
      </section>

      <Card title="快速开始" subtitle="选择一个模块开始探索">
        <div className="quick-grid">
          {[
            ['studio', '✦', '自然语言仿真', '输入研究需求，Agent 自动规划并执行工具链'],
            ['lab3d', '◉', '三维磁场实验室', '旋转、缩放、隐藏线圈与磁力线，查看磁场'],
            ['visualization', '▧', '可视化中心', '按类别浏览所有图表，导出 PNG 或全屏查看'],
            ['poincare', '◎', 'Poincaré 截面', '观察磁通面、旋转变换与可能的磁岛结构'],
            ['optimization', '↗', 'AI 自动设计', '贝叶斯分析 + 强化学习自动寻找最佳磁场设计'],
            ['knowledge', '▤', '物理知识中心', '从磁约束到 MHD 平衡的结构化教程'],
          ].map(([id, icon, title, desc]) => (
            <button className="quick-card" key={id} onClick={() => onNavigate(id)}>
              <span className="quick-icon">{icon}</span>
              <strong>{title}</strong>
              <p>{desc}</p>
            </button>
          ))}
        </div>
      </Card>

      <Card title="Phase 1 / 2 已实现能力" subtitle="所有数值结果都来自实际运行的 Python 工具">
        <div className="capability-grid">
          <div><Badge>01</Badge><strong>简化仿星器几何</strong><p>周期性螺旋绕组与倾斜模块化线圈</p></div>
          <div><Badge>02</Badge><strong>Biot-Savart 磁场</strong><p>矢量积分 + 解析解基准验证</p></div>
          <div><Badge>03</Badge><strong>磁力线追踪</strong><p>SciPy RK45 自适应积分与异常终止处理</p></div>
          <div><Badge>04</Badge><strong>Poincaré 截面</strong><p>对称面事件检测与旋转变换估计</p></div>
          <div><Badge>05</Badge><strong>Agent 工作流</strong><p>意图识别 → 规划 → Tool Calling → 分析 → 报告</p></div>
          <div><Badge>06</Badge><strong>可追溯实验</strong><p>SQLite 元数据 + NPZ/JSON 原始数据</p></div>
          <div><Badge>07</Badge><strong>AI 自动设计</strong><p>贝叶斯优化 + Q-learning 驱动真实场计算寻优</p></div>
        </div>
      </Card>
    </div>
  )
}
