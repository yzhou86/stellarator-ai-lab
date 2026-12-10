import { useEffect, useState, type ReactNode } from 'react'
import { api } from '../services/api'

const NAV = [
  { group: 'Overview', items: [{ id: 'dashboard', label: 'Dashboard', icon: '◈' }] },
  {
    group: 'Simulation',
    items: [
      { id: 'studio', label: 'AI Simulation Studio', icon: '✦' },
      { id: 'lab3d', label: '3D Stellarator Lab', icon: '◉' },
      { id: 'visualization', label: 'Visualization Lab', icon: '▧' },
      { id: 'field', label: 'Magnetic Field Explorer', icon: '⌁' },
      { id: 'poincare', label: 'Poincare Analysis', icon: '◎' },
      { id: 'equilibrium', label: 'MHD Equilibrium', icon: '≋' },
      { id: 'optimization', label: 'Optimization Lab', icon: '↗' },
      { id: 'ai', label: 'AI Scientific Computing', icon: '◇' },
    ],
  },
  {
    group: 'Knowledge',
    items: [
      { id: 'knowledge', label: 'Physics Knowledge', icon: '▤' },
      { id: 'history', label: 'Experiment History', icon: '◷' },
      { id: 'architecture', label: 'System Architecture', icon: '⎔' },
    ],
  },
]

interface Props {
  page: string
  onNavigate: (page: string) => void
  children: ReactNode
}

export default function Layout({ page, onNavigate, children }: Props) {
  const [status, setStatus] = useState<any>(null)
  useEffect(() => {
    api.systemStatus().then(setStatus).catch(() => setStatus(null))
  }, [])
  const active = NAV.flatMap(g => g.items).find(i => i.id === page)

  return (
    <div className="app-shell">
      <aside className="sidebar">
        <div className="brand" onClick={() => onNavigate('dashboard')}>
          <div className="brand-mark">S</div>
          <div>
            <strong>Stellarator</strong>
            <span>AI LAB</span>
          </div>
        </div>
        <nav>
          {NAV.map(group => (
            <div className="nav-group" key={group.group}>
              <p>{group.group}</p>
              {group.items.map(item => (
                <button
                  key={item.id}
                  className={`nav-item ${page === item.id ? 'active' : ''}`}
                  onClick={() => onNavigate(item.id)}
                >
                  <span className="nav-icon">{item.icon}</span>
                  {item.label}
                </button>
              ))}
            </div>
          ))}
        </nav>
        <div className="sidebar-foot">
          <span className={`dot ${status?.llm?.configured ? 'green' : 'amber'}`} />
          {status?.llm?.configured ? 'LLM 已接入' : '确定性离线规划器'}
          <small>v1.0 · Phase 1/2</small>
        </div>
      </aside>
      <main className="main">
        <header className="topbar">
          <div>
            <span className="eyebrow">STELLARATOR AI LAB</span>
            <h1>{active?.label || 'Dashboard'}</h1>
          </div>
          <div className="topbar-status">
            <span className="chip"><span className="dot green" /> Physics Engine Online</span>
            <span className="chip">{status?.solvers?.filter((s: any) => s.available).length || 0}/3 专业求解器</span>
          </div>
        </header>
        <div className="content">{children}</div>
      </main>
    </div>
  )
}
