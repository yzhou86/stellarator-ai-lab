import { useEffect, useState } from 'react'
import Plot from '../components/Plot'
import { Badge, Card, Empty } from '../components/UI'
import { useLatestResult } from '../hooks/useSimulation'
import { api } from '../services/api'
import type { Figure } from '../types'

export default function Lab3D() {
  const { result } = useLatestResult()
  const [overview, setOverview] = useState<any>(null)
  const [showCoils, setShowCoils] = useState(true)
  const [showLines, setShowLines] = useState(true)
  const [showAxis, setShowAxis] = useState(true)
  useEffect(() => { api.overview().then(setOverview).catch(() => {}) }, [])

  const figure: Figure | undefined = result?.visualizations?.field_lines || overview?.figure
  const visible = figure && {
    ...figure,
    data: figure.data.filter((trace: any) => {
      const name = String(trace.name || '')
      if (name.includes('Coil')) return showCoils
      if (name.includes('Field line')) return showLines
      if (name.includes('axis')) return showAxis
      return true
    }),
  }

  return (
    <div className="page-grid">
      <Card title="三维仿星器结构" subtitle="鼠标拖拽旋转 · 滚轮缩放 · 右键平移">
        <div className="toggles">
          <label><input type="checkbox" checked={showCoils} onChange={e => setShowCoils(e.target.checked)} /> 线圈 Coils</label>
          <label><input type="checkbox" checked={showLines} onChange={e => setShowLines(e.target.checked)} /> 磁力线 Field Lines</label>
          <label><input type="checkbox" checked={showAxis} onChange={e => setShowAxis(e.target.checked)} /> 磁轴 Magnetic Axis</label>
          <Badge tone={result ? 'green' : 'amber'}>{result ? '来自已完成仿真' : '默认几何预览'}</Badge>
        </div>
        {visible ? <Plot figure={visible as Figure} height={620} /> : <Empty text="加载三维模型失败" />}
      </Card>
      <Card title="结构说明">
        <div className="info-grid">
          <div><strong>Toroidal Structure</strong><p>环向结构由 Major Radius 定义，场周期 N 决定磁场的三维周期性。</p></div>
          <div><strong>Magnetic Coils</strong><p>默认采用 helical winding 近似：螺旋绕组在环向一周内极向绕行 N 圈。</p></div>
          <div><strong>Magnetic Field Lines</strong><p>由 dr/ds = B/|B| 积分得到，颜色区分不同初始位置。</p></div>
          <div><strong>Magnetic Axis</strong><p>虚线为几何近似的磁轴位置，不是由 MHD 平衡求解器计算。</p></div>
        </div>
        <p className="limit-note">注意：该几何是教学级简化模型，不代表真实仿星器工程线圈设计。</p>
      </Card>
    </div>
  )
}
