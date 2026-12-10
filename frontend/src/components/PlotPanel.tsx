import { useId, useRef, useState, type ReactNode } from 'react'
import Plotly from 'plotly.js-dist-min'
import Plot from './Plot'
import { Badge, Empty } from './UI'
import type { Figure } from '../types'

interface Props {
  title: string
  subtitle?: string
  figure?: Figure
  height?: number
  badge?: string
  note?: ReactNode
  emptyText?: string
}

export default function PlotPanel({
  title,
  subtitle,
  figure,
  height = 360,
  badge,
  note,
  emptyText = '尚无图表，请先运行相关仿真',
}: Props) {
  const containerRef = useRef<HTMLDivElement>(null)
  const [expanded, setExpanded] = useState(false)
  const id = useId().replace(/:/g, '')
  const ready = Boolean(figure?.data?.length)

  const download = () => {
    if (!containerRef.current) return
    Plotly.downloadImage(containerRef.current, {
      format: 'png',
      filename: `stellarator-${id}`,
      scale: 2,
    })
  }

  return (
    <section className={`card plot-panel ${expanded ? 'expanded' : ''}`}>
      <header className="card-head plot-panel-head">
        <div>
          <h3>{title}</h3>
          {subtitle && <p>{subtitle}</p>}
        </div>
        <div className="plot-panel-actions">
          {badge && <Badge tone="cyan">{badge}</Badge>}
          <button className="btn ghost tiny" onClick={download} disabled={!ready} title="导出 PNG">PNG</button>
          <button className="btn ghost tiny" onClick={() => setExpanded(v => !v)} title="全屏查看">
            {expanded ? '退出' : '全屏'}
          </button>
        </div>
      </header>
      <div ref={containerRef} className="plot-panel-body">
        {ready ? <Plot figure={figure} height={expanded ? window.innerHeight - 210 : height} /> : <Empty text={emptyText} />}
      </div>
      {note && <p className="plot-note">{note}</p>}
    </section>
  )
}
