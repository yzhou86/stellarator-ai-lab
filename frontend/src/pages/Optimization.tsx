import { useState } from 'react'
import Plot from '../components/Plot'
import { Badge, Card, Empty, Stat } from '../components/UI'
import { api } from '../services/api'

export default function Optimization() {
  const [objective, setObjective] = useState('field_uniformity')
  const [iterations, setIterations] = useState(8)
  const [result, setResult] = useState<any>(null)
  const [running, setRunning] = useState(false)
  const [error, setError] = useState('')

  const run = async () => {
    setRunning(true); setError(''); setResult(null)
    try {
      const job = await api.run({
        prompt: '使用 SciPy 优化仿星器线圈参数，记录每轮目标函数',
        tasks: ['model', 'coils', 'optimize'],
        optimization_params: { objective, algorithm: 'differential_evolution', max_iterations: iterations, sample_points: 20 },
        grid_params: { resolution: 8 },
      })
      const timer = window.setInterval(async () => {
        const data = await api.job(job.simulation_id)
        if (data.status === 'completed' || data.status === 'failed') {
          window.clearInterval(timer); setResult(data.result); setRunning(false)
        }
      }, 500)
    } catch (e: any) { setError(e.message); setRunning(false) }
  }

  const opt = result?.results?.optimization

  return (
    <div className="page-grid">
      <Card title="优化参数" subtitle="目标函数由真实 Biot-Savart 场计算得到">
        <label className="field-label">Objective Function
          <select value={objective} onChange={e => setObjective(e.target.value)}>
            <option value="field_uniformity">Field Uniformity · std(|B|)/mean(|B|)</option>
            <option value="field_error">Field Error · mean((|B|−B0)²)</option>
          </select>
        </label>
        <label className="field-label">Max Iterations
          <input type="number" min={3} max={40} value={iterations} onChange={e => setIterations(Number(e.target.value))} />
        </label>
        <button className="btn primary" disabled={running} onClick={run}>{running ? '优化中…' : '启动优化任务'}</button>
        {error && <p className="error-text">{error}</p>}
        <p className="limit-note">简化模型中的优化目标仅为数学演示指标，不代表真实核聚变性能。</p>
      </Card>

      <Card title="优化过程" subtitle="每一轮都调用真实物理求解器">
        {result?.visualizations?.optimization ? <Plot figure={result.visualizations.optimization} height={380} /> : <Empty text="运行优化后显示 Loss 曲线" />}
      </Card>

      {opt && (
        <Card title="最优配置">
          <div className="stat-grid">
            <Stat label="Objective Before" value={opt.objective_before.toFixed(5)} />
            <Stat label="Objective After" value={opt.objective_after.toFixed(5)} accent="#06d6a0" />
            <Stat label="Improvement" value={opt.improvement_percent.toFixed(1)} unit="%" accent="#4cc9f0" />
            <Stat label="Solver Calls" value={opt.evaluation_count} />
          </div>
          <table className="data-table">
            <thead><tr><th>Parameter</th><th>Initial</th><th>Optimal</th><th>Bounds</th></tr></thead>
            <tbody>
              <tr><td>tilt_amplitude_rad</td><td>{opt.initial_parameters[0].toFixed(3)}</td><td>{opt.optimal_parameters[0].toFixed(3)}</td><td>{opt.bounds[0].map((v: number) => v.toFixed(2)).join(' – ')}</td></tr>
              <tr><td>coil_current_A</td><td>{opt.initial_parameters[1].toFixed(0)}</td><td>{opt.optimal_parameters[1].toFixed(0)}</td><td>{opt.bounds[1].map((v: number) => v.toFixed(0)).join(' – ')}</td></tr>
            </tbody>
          </table>
          <Badge tone={opt.converged ? 'green' : 'amber'}>{opt.converged ? 'Converged' : 'Stopped at iteration limit'}</Badge>
          <p className="limit-note">{opt.limitations}</p>
        </Card>
      )}
    </div>
  )
}
