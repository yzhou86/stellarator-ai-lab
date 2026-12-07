import { useEffect, useState } from 'react'
import { Badge, Card } from '../components/UI'
import { api } from '../services/api'

const LAYERS = [
  ['Web Frontend', 'Dashboard · AI Studio · 3D Visualization · Theory'],
  ['Backend API', 'FastAPI REST / WebSocket'],
  ['AI Agent Layer', 'Intent · Physics Planner · Simulation Planner · Tool Calling · Analysis · Explanation'],
  ['Tool Orchestration', 'Model · Coils · Magnetic Field · Field Lines · Poincare · Equilibrium · Optimization · Visualization'],
  ['Physics Computation', 'NumPy · SciPy · Biot-Savart · ODE Integration · Solver Adapters'],
  ['Data & Storage', 'SQLite · NPZ · JSON · Experiment History'],
]

export default function Architecture() {
  const [tools, setTools] = useState<any[]>([])
  const [status, setStatus] = useState<any>(null)
  useEffect(() => {
    api.tools().then(setTools).catch(() => {})
    api.systemStatus().then(setStatus).catch(() => {})
  }, [])

  return (
    <div className="page-grid">
      <Card title="系统架构" subtitle="AI 负责理解和编排 · 求解器负责计算 · 验证保证可信 · 可视化负责解释">
        <div className="arch-stack">
          {LAYERS.map(([title, desc], i) => (
            <div className="arch-layer" key={title}>
              <span className="arch-index">0{i + 1}</span>
              <div><strong>{title}</strong><p>{desc}</p></div>
            </div>
          ))}
        </div>
      </Card>
      <Card title="已注册 Physics Tools" subtitle="所有 Tool 都有明确参数 Schema 与执行记录">
        <table className="data-table">
          <thead><tr><th>Tool</th><th>Description</th><th>Units</th><th>Limitations</th></tr></thead>
          <tbody>
            {tools.map(tool => (
              <tr key={tool.name}>
                <td><code>{tool.name}</code></td>
                <td>{tool.description}</td>
                <td>{Object.values(tool.units || {}).join(', ') || '—'}</td>
                <td>{tool.limitations || '—'}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </Card>
      <Card title="运行环境">
        <div className="status-line">
          <Badge tone={status?.llm?.configured ? 'green' : 'amber'}>
            {status?.llm?.configured ? 'LLM 辅助解释' : '确定性离线规划器（无需 API Key）'}
          </Badge>
          <Badge>物理结果全部来自数值计算</Badge>
        </div>
        <div className="solver-list">
          {(status?.solvers || []).map((s: any) => (
            <div className="solver-row" key={s.name}>
              <strong>{s.name}</strong>
              <Badge tone={s.available ? 'green' : 'red'}>{s.available ? '已安装' : '未安装'}</Badge>
              <span>{s.note}</span>
            </div>
          ))}
        </div>
      </Card>
    </div>
  )
}
