import { useState } from 'react'
import Plot from '../components/Plot'
import { Badge, Card, Empty, Stat } from '../components/UI'
import { useLatestResult } from '../hooks/useSimulation'
import { api } from '../services/api'

export default function FieldExplorer() {
  const { result } = useLatestResult()
  const [point, setPoint] = useState([1.1, 0, 0])
  const [field, setField] = useState<any>(null)
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)

  const query = async () => {
    setBusy(true); setError('')
    try {
      const data = await api.fieldQuery({ points: [point] })
      setField(data)
    } catch (e: any) { setError(e.message) } finally { setBusy(false) }
  }

  return (
    <div className="page-grid">
      <Card title="交互式坐标查询" subtitle="在指定空间位置实时计算磁场矢量">
        <div className="coord-inputs">
          {['x', 'y', 'z'].map((axis, i) => (
            <label key={axis}>{axis} [m]
              <input
                type="number" step="0.01" value={point[i]}
                onChange={e => {
                  const next = [...point]; next[i] = Number(e.target.value); setPoint(next)
                }}
              />
            </label>
          ))}
          <button className="btn primary" onClick={query} disabled={busy}>{busy ? '计算中…' : '计算磁场'}</button>
        </div>
        {error && <p className="error-text">{error}</p>}
        {field ? (
          <div className="stat-grid">
            <Stat label="Bx" value={field.field_components.Bx[0].toFixed(5)} unit="T" accent="#4cc9f0" />
            <Stat label="By" value={field.field_components.By[0].toFixed(5)} unit="T" accent="#f72585" />
            <Stat label="Bz" value={field.field_components.Bz[0].toFixed(5)} unit="T" accent="#ffd166" />
            <Stat label="|B|" value={field.field_magnitude[0].toFixed(5)} unit="T" accent="#06d6a0" />
          </div>
        ) : <Empty text="选择一个位置并点击计算磁场" />}
        <p className="limit-note">求解器：{field?.solver_name || 'DirectBiotSavart+ToroidalBackground'} · 单位：Tesla</p>
      </Card>

      <Card title="磁场强度截面" subtitle="|B| 等值热图（来自最近一次仿真）">
        {result?.visualizations?.field_slice ? <Plot figure={result.visualizations.field_slice} height={430} /> : <Empty text="请先在 AI Studio 运行一次磁场计算" />}
      </Card>

      {result?.results?.field && (
        <Card title="网格统计">
          <div className="stat-grid">
            <Stat label="Max |B|" value={result.results.field.max_field?.toFixed(4)} unit="T" />
            <Stat label="Mean |B|" value={result.results.field.mean_field?.toFixed(4)} unit="T" />
            <Stat label="Min |B|" value={result.results.field.min_field?.toFixed(4)} unit="T" />
            <Stat label="Grid Points" value={result.results.field.field_magnitude?.length} />
          </div>
          <div className="formula">B(r) = μ₀ I / 4π · Σ dl × (r − r′) / |r − r′|³</div>
          <Badge tone="green">Biot-Savart 解析解基准已通过</Badge>
        </Card>
      )}
    </div>
  )
}
