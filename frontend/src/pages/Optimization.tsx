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

  const [designResult, setDesignResult] = useState<any>(null)
  const [designRunning, setDesignRunning] = useState(false)
  const [designError, setDesignError] = useState('')

  const pollJob = async (id: string, onDone: (r: any) => void, onError: (e: string) => void) => {
    const timer = window.setInterval(async () => {
      try {
        const data = await api.job(id)
        if (data.status === 'completed' || data.status === 'failed') {
          window.clearInterval(timer)
          if (data.status === 'completed') onDone(data.result)
          else onError(data.result?.error || '任务失败')
        }
      } catch (e: any) {
        window.clearInterval(timer); onError(e.message)
      }
    }, 500)
  }

  const run = async () => {
    setRunning(true); setError(''); setResult(null)
    try {
      const job = await api.run({
        prompt: '使用 SciPy 优化仿星器线圈参数，记录每轮目标函数',
        tasks: ['model', 'coils', 'optimize'],
        optimization_params: { objective, algorithm: 'differential_evolution', max_iterations: iterations, sample_points: 20 },
        grid_params: { resolution: 8 },
      })
      pollJob(job.simulation_id, r => { setResult(r); setRunning(false) }, e => { setError(e); setRunning(false) })
    } catch (e: any) { setError(e.message); setRunning(false) }
  }

  const runDesign = async (mode: 'bayesian' | 'rl' | 'both') => {
    setDesignRunning(true); setDesignError(''); setDesignResult(null)
    const tasks = mode === 'both' ? ['model', 'bayesian', 'rl'] : ['model', mode]
    const prompt = mode === 'bayesian'
      ? '使用贝叶斯分析和高斯过程自动调整仿星器设计参数，寻找最佳磁场设计方案'
      : mode === 'rl'
        ? '使用强化学习 Q-learning 驱动 Agent 自动调整仿星器设计参数'
        : '通过 AI Agent 同时使用贝叶斯分析和强化学习进行自动参数调整，对比两种方法并推荐最佳设计方案'
    try {
      const job = await api.run({
        prompt,
        tasks,
        bayesian_params: { n_iterations: 8, n_initial: 6 },
        rl_params: { episodes: 10, horizon: 5 },
      })
      pollJob(job.simulation_id, r => { setDesignResult(r); setDesignRunning(false) }, e => { setDesignError(e); setDesignRunning(false) })
    } catch (e: any) { setDesignError(e.message); setDesignRunning(false) }
  }

  const opt = result?.results?.optimization
  const bayes = designResult?.results?.bayesian
  const rl = designResult?.results?.rl
  const compare = designResult?.results?.compare

  return (
    <div className="page-grid">
      <Card title="AI Agent 自动设计" subtitle="贝叶斯分析 + 强化学习，由 Agent 驱动真实求解器">
        <div className="btn-row">
          <button className="btn primary" disabled={designRunning} onClick={() => runDesign('both')}>{designRunning ? '自动寻优中…' : '贝叶斯 + RL 联合设计'}</button>
          <button className="btn ghost" disabled={designRunning} onClick={() => runDesign('bayesian')}>仅贝叶斯</button>
          <button className="btn ghost" disabled={designRunning} onClick={() => runDesign('rl')}>仅强化学习</button>
        </div>
        {designError && <p className="error-text">{designError}</p>}
        <p className="limit-note">
          设计变量：线圈倾角 tilt、线圈电流 current、线圈半径缩放 radius_scale。目标函数由等离子体区域真实 Biot-Savart 场计算。
        </p>
        {compare && (
          <>
            <div className="stat-grid">
              <Stat label="Recommended" value={compare.recommended_strategy} accent="#4cc9f0" />
              <Stat label="Best Objective" value={compare.recommended_objective.toFixed(5)} accent="#06d6a0" />
              <Stat label="Improvement" value={compare.improvement_vs_initial_percent.toFixed(1)} unit="%" />
            </div>
            <table className="data-table">
              <thead><tr><th>Strategy</th><th>Objective</th><th>tilt</th><th>current [A]</th><th>radius scale</th></tr></thead>
              <tbody>
                {compare.candidates.map((c: any) => (
                  <tr key={c.strategy}>
                    <td>{c.strategy}</td>
                    <td>{c.objective.toFixed(5)}</td>
                    <td>{c.physical[0].toFixed(3)}</td>
                    <td>{c.physical[1].toFixed(0)}</td>
                    <td>{c.physical[2].toFixed(3)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </>
        )}
      </Card>

      <Card title="贝叶斯优化过程" subtitle="高斯过程后验 + Expected Improvement">
        {designResult?.visualizations?.bayesian ? <Plot figure={designResult.visualizations.bayesian} height={360} /> : <Empty text="运行自动设计后显示 GP 收敛曲线" />}
        {bayes && (
          <div className="stat-grid">
            <Stat label="Initial" value={bayes.initial_objective.toFixed(5)} />
            <Stat label="Best" value={bayes.best_objective.toFixed(5)} accent="#06d6a0" />
            <Stat label="Posterior σ" value={bayes.posterior_std_at_best.toFixed(5)} />
            <Stat label="Solver Calls" value={bayes.solver_calls} />
          </div>
        )}
      </Card>

      <Card title="强化学习训练过程" subtitle="Q-learning episode 奖励与最优目标">
        {designResult?.visualizations?.rl ? <Plot figure={designResult.visualizations.rl} height={360} /> : <Empty text="运行自动设计后显示 RL 学习曲线" />}
        {rl && (
          <div className="stat-grid">
            <Stat label="Episodes" value={rl.episodes.length} />
            <Stat label="Best" value={rl.best_objective.toFixed(5)} accent="#f72585" />
            <Stat label="Total Reward" value={rl.total_reward.toFixed(3)} accent="#06d6a0" />
            <Stat label="Q entries" value={rl.q_table_nonzero_entries} />
          </div>
        )}
      </Card>

      {designResult?.visualizations?.design_comparison && (
        <Card title="方案对比" subtitle="仅使用真实计算得到的目标值">
          <Plot figure={designResult.visualizations.design_comparison} height={340} />
        </Card>
      )}

      <Card title="经典 SciPy 优化" subtitle="Differential Evolution / Nelder-Mead">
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

      <Card title="SciPy 优化过程" subtitle="每一轮都调用真实物理求解器">
        {result?.visualizations?.optimization ? <Plot figure={result.visualizations.optimization} height={380} /> : <Empty text="运行优化后显示 Loss 曲线" />}
      </Card>

      {opt && (
        <Card title="SciPy 最优配置">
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
