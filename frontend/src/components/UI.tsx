import type { ReactNode } from 'react'

export function Card({ title, subtitle, children, className = '' }: {
  title?: string; subtitle?: string; children: ReactNode; className?: string
}) {
  return (
    <section className={`card ${className}`}>
      {(title || subtitle) && (
        <header className="card-head">
          {title && <h3>{title}</h3>}
          {subtitle && <p>{subtitle}</p>}
        </header>
      )}
      {children}
    </section>
  )
}

export function Stat({ label, value, unit, accent }: {
  label: string; value: string | number; unit?: string; accent?: string
}) {
  return (
    <div className="stat">
      <span className="stat-label">{label}</span>
      <strong style={{ color: accent || '#eaf3ff' }}>{value}</strong>
      {unit && <span className="stat-unit">{unit}</span>}
    </div>
  )
}

export function Badge({ children, tone = 'blue' }: { children: ReactNode; tone?: string }) {
  return <span className={`badge badge-${tone}`}>{children}</span>
}

export function Empty({ text }: { text: string }) {
  return <div className="empty-state">{text}</div>
}

export function Formula({ children, caption }: { children: ReactNode; caption?: string }) {
  return (
    <div className="formula">
      <code>{children}</code>
      {caption && <span>{caption}</span>}
    </div>
  )
}
