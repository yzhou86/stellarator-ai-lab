import Plot from '../components/Plot'
import { Badge, Card, Empty, Formula, Stat } from '../components/UI'
import { useLatestResult } from '../hooks/useSimulation'

export default function Poincare() {
  const { result } = useLatestResult()
  const metrics = result?.analysis?.metrics?.poincare || {}
  const flux = result?.analysis?.metrics?.flux_surfaces || {}
  const classification = result?.results?.flux?.per_line || []

  return (
    <div className="page-grid">
      <Card title="Poincaré 截面" subtitle="每条磁力线穿过对称面时记录 (R, Z)">
        {result?.visualizations?.poincare ? <Plot figure={result.visualizations.poincare} height={540} /> : <Empty text="请在 AI Studio 运行 Poincaré 分析" />}
      </Card>
      <Card title="约束结构指标">
        {result ? (
          <>
            <div className="stat-grid">
              <Stat label="Crossings" value={metrics.crossing_count ?? '—'} accent="#4cc9f0" />
              <Stat label="Rotational Transform ι" value={metrics.rotational_transform_iota?.toFixed(4) ?? '—'} accent="#06d6a0" />
              <Stat label="R Range" value={`${metrics.radial_range_m?.[0]?.toFixed(2)} – ${metrics.radial_range_m?.[1]?.toFixed(2)}`} unit="m" />
              <Stat label="Z Range" value={`${metrics.vertical_range_m?.[0]?.toFixed(2)} – ${metrics.vertical_range_m?.[1]?.toFixed(2)}`} unit="m" />
            </div>
            <p className="section-label">通量面启发式分类</p>
            <div className="class-list">
              {classification.map((line: any) => (
                <div className="class-row" key={line.line_id}>
                  <span>Line {line.line_id + 1}</span>
                  <Badge tone={line.classification.includes('nested') ? 'green' : 'amber'}>{line.classification}</Badge>
                  <code>σ_R = {line.radial_std_m?.toFixed(3)} m</code>
                </div>
              ))}
            </div>
            <p className="section-label">旋转变换 ι</p>
            <Formula caption="每绕环一周，磁力线在极向转过的圈数">ι ≈ Δθ / 2π per toroidal transit</Formula>
            <Badge tone="amber">Approximate · 启发式拓扑分析</Badge>
            {result.analysis.warnings.map((w, i) => <p className="warning" key={i}>⚠ {w}</p>)}
          </>
        ) : <Empty text="尚无仿真结果" />}
      </Card>
      <Card title="物理解释" subtitle="从截面点分布理解约束">
        <div className="info-grid">
          <div><strong>为什么磁力线会形成闭合曲线？</strong><p>当磁场具有旋转变换且磁通面嵌套时，磁力线在同一截面上反复经过相近区域，形成闭合或准闭合曲线。</p></div>
          <div><strong>什么是磁岛？</strong><p>共振扰动会破坏局部磁通面，形成 O 点与 X 点结构，截面上表现为成对的点链或空腔。</p></div>
          <div><strong>什么是随机磁场区域？</strong><p>多个磁岛重叠后，磁力线在截面上的交点呈弥散分布，约束能力下降。</p></div>
          <div><strong>对粒子约束的影响</strong><p>良好的嵌套磁通面限制粒子径向输运；随机场会增强径向扩散。</p></div>
        </div>
        <p className="limit-note">本项目仅使用有限长度磁力线与统计指标，不能作为磁岛存在的严格证明。</p>
      </Card>
    </div>
  )
}
