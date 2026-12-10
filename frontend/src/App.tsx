import { useState, type ReactNode } from 'react'
import Layout from './components/Layout'
import Dashboard from './pages/Dashboard'
import Studio from './pages/Studio'
import Lab3D from './pages/Lab3D'
import VisualizationLab from './pages/VisualizationLab'
import FieldExplorer from './pages/FieldExplorer'
import Poincare from './pages/Poincare'
import Equilibrium from './pages/Equilibrium'
import Optimization from './pages/Optimization'
import AIScience from './pages/AIScience'
import Knowledge from './pages/Knowledge'
import History from './pages/History'
import Architecture from './pages/Architecture'

export default function App() {
  const [page, setPage] = useState('dashboard')
  const navigate = (p: string) => { setPage(p); window.scrollTo({ top: 0, behavior: 'smooth' }) }
  const pages: Record<string, ReactNode> = {
    dashboard: <Dashboard onNavigate={navigate} />,
    studio: <Studio />,
    lab3d: <Lab3D />,
    visualization: <VisualizationLab onNavigate={navigate} />,
    field: <FieldExplorer />,
    poincare: <Poincare />,
    equilibrium: <Equilibrium />,
    optimization: <Optimization />,
    ai: <AIScience />,
    knowledge: <Knowledge onNavigate={navigate} />,
    history: <History />,
    architecture: <Architecture />,
  }
  return <Layout page={page} onNavigate={navigate}>{pages[page] || pages.dashboard}</Layout>
}
