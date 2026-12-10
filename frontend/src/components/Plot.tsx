import { useEffect, useRef } from 'react'
import Plotly from 'plotly.js-dist-min'
import type { Figure } from '../types'

interface Props {
  figure?: Figure
  height?: number
  className?: string
}

export default function Plot({ figure, height = 420, className }: Props) {
  const container = useRef<HTMLDivElement>(null)

  useEffect(() => {
    if (!container.current) return
    if (!figure || !figure.data?.length) {
      Plotly.purge(container.current)
      return
    }
    Plotly.react(container.current, figure.data, { ...figure.layout, height }, {
      responsive: true,
      displaylogo: false,
      scrollZoom: true,
      displayModeBar: true,
      modeBarButtonsToRemove: ['lasso2d', 'select2d', 'toggleSpikelines'],
      toImageButtonOptions: {
        format: 'png',
        filename: 'stellarator-figure',
        scale: 2,
      },
    } as any)
    return () => {
      if (container.current) Plotly.purge(container.current)
    }
  }, [figure, height])

  return <div ref={container} className={`plot ${className || ''}`} style={{ height }} />
}
