import { useEffect, useState } from 'react'
import { Badge, Card, Empty } from '../components/UI'
import { api } from '../services/api'
import type { SimulationResult } from '../types'

export default function History() {
  const [experiments, setExperiments] = useState<any[]>([])
  const [result, setResult] = useState<SimulationResult | null>(null)
  const [error, setError] = useState('')
  useEffect(() => { api.experiments().then(d => setExperiments(d.experiments)).catch(e => setError(e.message)) }, [])

  const load = async (id: string) => {
    try { setResult(await api.result(id)) } catch (e: any) { setError(e.message) }
  }

  return (
    <div className="page-grid">
      <Card title="实验历史" subtitle="SQLite 元数据索引 + NPZ/JSON 原始数据">
        {experiments.length === 0 ? <Empty text="暂无实验记录" /> : (
          <table className="data-table clickable">
            <thead><tr><th>ID</th><th>Time</th><th>Status</th><th>Model</th><th>Prompt</th></tr></thead>
            <tbody>
              {experiments.map(exp => (
                <tr key={exp.simulation_id} onClick={() => load(exp.simulation_id)}>
                  <td><code>{exp.simulation_id.slice(0, 8)}</code></td>
                  <td>{new Date(exp.created_at).toLocaleString('zh-CN')}</td>
                  <td><Badge tone={exp.status === 'completed' ? 'green' : 'red'}>{exp.status}</Badge></td>
                  <td>{exp.physics_model}</td>
                  <td className="truncate">{exp.prompt.slice(0, 60)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
        {error && <p className="error-text">{error}</p>}
      </Card>
      <Card title="实验报告">
        {result ? <pre className="report-full">{result.report}</pre> : <Empty text="点击左侧实验查看完整报告" />}
      </Card>
    </div>
  )
}
