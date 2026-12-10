import { useEffect, useState } from 'react'
import PlotPanel from '../components/PlotPanel'
import { Badge, Card, Empty, Formula } from '../components/UI'
import { api } from '../services/api'

export default function Equilibrium() {
  const [status, setStatus] = useState<any>(null)
  const [result, setResult] = useState<any>(null)
  const [running, setRunning] = useState(false)
  const [error, setError] = useState('')
  useEffect(() => { api.systemStatus().then(setStatus).catch(() => {}) }, [])

  const run = async (solver: string) => {
    setRunning(true); setError(''); setResult(null)
    try {
      const job = await api.run({
        prompt: `运行 ${solver} 专业求解器计算`,
        tasks: ['model', 'coils', 'poincare', 'equilibrium'],
        equilibrium_params: { solver, pressure_profile: 1000, n_flux_surfaces: 5 },
        poincare_params: { start_radius: 0.09, start_angles_deg: [0, 90, 180], max_length: 120, max_step: 0.2 },
      })
      const timer = window.setInterval(async () => {
        const data = await api.job(job.simulation_id)
        if (data.status === 'completed' || data.status === 'failed') {
          window.clearInterval(timer); setResult(data.result); setRunning(false)
        }
      }, 500)
    } catch (e: any) { setError(e.message); setRunning(false) }
  }

  const eq = result?.results?.equilibrium

  return (
    <div className="page-grid">
      <Card title="MHD 平衡求解器" subtitle="明确区分专业求解器与简化替代模型">
        <div className="solver-list">
          {(status?.solvers || []).map((s: any) => (
            <div className="solver-row" key={s.name}>
              <strong>{s.name}</strong>
              <Badge tone={s.available ? 'green' : 'red'}>{s.available ? '已安装' : '未安装'}</Badge>
              <span>{s.note}</span>
            </div>
          ))}
        </div>
        <div className="btn-row">
          <button className="btn primary" disabled={running} onClick={() => run('auto')}>{running ? '计算中…' : '运行自动求解'}</button>
          <button className="btn ghost" disabled={running} onClick={() => run('desc')}>DESC</button>
          <button className="btn ghost" disabled={running} onClick={() => run('vmec')}>VMEC++</button>
          <button className="btn ghost" disabled={running} onClick={() => run('simsopt')}>SIMSOPT</button>
          <button className="btn ghost" disabled={running} onClick={() => run('simplified')}>简化模型</button>
        </div>
        {error && <p className="error-text">{error}</p>}
        <Formula caption="理想 MHD 力平衡条件">J × B = ∇p ， ∇ · B = 0</Formula>
      </Card>

      <Card title="平衡求解结果">
        {!eq ? <Empty text="运行后显示求解器状态与磁通面信息" /> : (
          <>
            <div className="status-line">
              <Badge tone={eq.status === 'simplified_model_completed' ? 'amber' : 'green'}>{eq.solver}</Badge>
              <Badge tone={eq.is_mhd_equilibrium ? 'green' : 'red'}>
                {eq.is_mhd_equilibrium ? '真实 MHD 平衡' : '非 MHD 平衡'}
              </Badge>
            </div>
            <p>{eq.message || eq.limitations}</p>
            {eq.convergence && eq.convergence.status !== 'not_applicable' && (
              <table className="data-table">
                <thead><tr><th>Converged</th><th>Iterations</th><th>Residual</th><th>Detail</th></tr></thead>
                <tbody>
                  <tr>
                    <td>{String(eq.convergence.converged ?? '—')}</td>
                    <td>{eq.convergence.iterations ?? '—'}</td>
                    <td>{eq.convergence.force_residual ?? eq.convergence.force_residual_max ?? '—'}</td>
                    <td>{eq.convergence.optimizer_message || '—'}</td>
                  </tr>
                </tbody>
              </table>
            )}
            {eq.equilibrium && (
              <table className="data-table">
                <thead><tr><th>Field periods</th><th>Edge ι</th><th>β</th><th>Aspect</th><th>B₀ [T]</th></tr></thead>
                <tbody>
                  <tr>
                    <td>{eq.equilibrium.field_periods}</td>
                    <td>{eq.equilibrium.edge_iota?.toFixed?.(4) ?? '—'}</td>
                    <td>{eq.equilibrium.volume_average_beta?.toExponential?.(2) ?? '—'}</td>
                    <td>{eq.equilibrium.aspect_ratio?.toFixed?.(3) ?? '—'}</td>
                    <td>{eq.equilibrium.field_strength_T?.toFixed?.(3) ?? '—'}</td>
                  </tr>
                </tbody>
              </table>
            )}
            {eq.magnetic_field && (
              <table className="data-table">
                <thead><tr><th>Samples</th><th>Coils</th><th>⟨|B|⟩ [T]</th><th>σ(|B|) [T]</th><th>Uniformity</th></tr></thead>
                <tbody>
                  <tr>
                    <td>{eq.magnetic_field.sample_points}</td>
                    <td>{eq.magnetic_field.coils}</td>
                    <td>{eq.magnetic_field.mean_abs_B_T?.toFixed?.(4) ?? '—'}</td>
                    <td>{eq.magnetic_field.std_abs_B_T?.toFixed?.(4) ?? '—'}</td>
                    <td>{eq.magnetic_field.field_uniformity?.toFixed?.(4) ?? '—'}</td>
                  </tr>
                </tbody>
              </table>
            )}
            {eq.surfaces?.length > 0 && (
              <table className="data-table">
                <thead><tr><th>Surface</th><th>Mean R [m]</th><th>Mean Z [m]</th><th>σ_R [m]</th><th>Samples</th></tr></thead>
                <tbody>
                  {eq.surfaces.map((s: any) => (
                    <tr key={s.surface_id}><td>{s.surface_id}</td><td>{s.mean_R_m.toFixed(3)}</td><td>{s.mean_Z_m.toFixed(3)}</td><td>{s.radial_std_m.toFixed(3)}</td><td>{s.n_samples}</td></tr>
                  ))}
                </tbody>
              </table>
            )}
            {eq.status === 'solver_unavailable' && <p className="warning">⚠ {eq.fallback}</p>}
          </>
        )}
      </Card>
      <PlotPanel
        title="求解器诊断图"
        subtitle="径向剖面、力残差或真空场指标"
        badge={eq?.solver || 'Solver'}
        figure={result?.visualizations?.equilibrium}
        note="DESC / VMEC++ 为真实 MHD 平衡；SIMSOPT 为真空磁场计算。"
        emptyText="运行专业求解器后显示诊断图"
      />
    </div>
  )
}
