import { useCallback, useEffect, useState } from 'react'
import PlotPanel from '../components/PlotPanel'
import { Badge, Card, Empty } from '../components/UI'
import { useJobPolling } from '../hooks/useSimulation'
import { api } from '../services/api'
import type { SimulationResult } from '../types'

export default function Studio() {
  const [templates, setTemplates] = useState<any[]>([])
  const [prompt, setPrompt] = useState('')
  const [jobId, setJobId] = useState<string | null>(null)
  const [result, setResult] = useState<SimulationResult | null>(null)
  const [cachedAt, setCachedAt] = useState('')
  const [error, setError] = useState('')
  const [running, setRunning] = useState(false)

  useEffect(() => { api.templates().then(setTemplates).catch(() => {}) }, [])

  const handleDone = useCallback((r: SimulationResult | null) => {
    if (r) setResult(r)
    setCachedAt('')
    setRunning(false)
  }, [])
  const job = useJobPolling(jobId, handleDone)

  const launch = async (runner: () => Promise<any>) => {
    setError(''); setRunning(true); setResult(null); setCachedAt(''); setJobId(null)
    try {
      const response = await runner()
      if (response.status === 'completed' && response.result) {
        setResult(response.result)
        setCachedAt(response.cached_at || '')
        setRunning(false)
      } else {
        setJobId(response.simulation_id)
      }
    } catch (e: any) {
      setError(e.message); setRunning(false)
    }
  }

  const start = (payload?: Record<string, any>) =>
    launch(() => (payload ? api.run(payload) : api.runDemo()))
  const startDesignDemo = () => launch(() => api.runDesignDemo())

  const logs = job?.logs || result?.logs || []
  const plan = result?.execution_plan || []
  const metrics = result?.analysis?.metrics || {}
  const fmt = (v: any, digits = 4) => typeof v === 'number' ? v.toFixed(digits) : String(v ?? '—')

  return (
    <div className="studio">
      <div className="studio-grid">
        <Card title="自然语言输入" subtitle="描述你想研究的物理问题">
          <textarea
            className="prompt-input"
            value={prompt}
            onChange={e => setPrompt(e.target.value)}
            placeholder="例如：创建五周期仿星器模型，计算磁场，追踪磁力线，生成 Poincaré 截面并分析磁岛..."
          />
          <div className="btn-row">
            <button className="btn primary" disabled={running || !prompt.trim()} onClick={() => start({ prompt })}>
              {running ? '执行中…' : '运行仿真'}
            </button>
            <button className="btn ghost" disabled={running} onClick={() => start()}>Run Full Demo（含 AI 设计）</button>
            <button className="btn primary" disabled={running} onClick={startDesignDemo}>Run AI Design Demo</button>
            <button
              className="btn ghost"
              disabled={running}
              onClick={async () => { await api.clearDemoCache(); start() }}
              title="清除 SQLite 缓存并重新执行完整计算"
            >
              清缓存重算 Demo
            </button>
          </div>
          <p className="limit-note">
            完整 Demo 包含：几何 → 磁场 → 磁力线 → Poincaré → 真实 MHD 平衡 → 贝叶斯优化 → 强化学习 → 方案对比 → 报告。
            AI Design Demo 是只聚焦自动寻优的快捷入口。
          </p>
          {error && <p className="error-text">{error}</p>}
          <div className="template-list">
            <p className="section-label">内置 Prompt 模板</p>
            {templates.map(t => (
              <button key={t.id} className="template-item" onClick={() => setPrompt(t.prompt)}>
                <span>{String(t.id).padStart(2, '0')}</span>{t.title}
              </button>
            ))}
          </div>
        </Card>

        <Card title="Agent 执行过程" subtitle="真实任务状态与工具调用日志">
          <div className="pipeline">
            {['Master Agent', 'Physics Agent', 'Simulation Planner', 'Tool Calling', 'Analysis Agent', 'Explanation Agent'].map((stage, i) => {
              const reached = logs.some((l: any) => l.stage === stage)
              return (
                <div className={`pipeline-step ${reached ? 'done' : ''}`} key={stage}>
                  <span className="step-index">{String(i + 1).padStart(2, '0')}</span>
                  <span>{stage}</span>
                </div>
              )
            })}
          </div>
          {plan.length > 0 && (
            <div className="plan-box">
              <p className="section-label">执行计划</p>
              {plan.map((step: any) => <code key={step.step}>{step.step}. {step.tool}</code>)}
            </div>
          )}
          <div className="log-panel">
            <p className="section-label">实时日志（时间戳来自实际执行）</p>
            {logs.length === 0 ? <Empty text={running ? '等待 Agent 开始…' : '尚未运行任务'} /> : logs.map((log: any, i: number) => (
              <div className={`log-line log-${log.level}`} key={i}>
                <time>{new Date(log.timestamp).toLocaleTimeString('zh-CN', { hour12: false })}</time>
                <b>{log.stage}</b>
                <span>{log.message}</span>
              </div>
            ))}
          </div>
        </Card>

        <Card title="仿真参数与结果" subtitle={result ? `ID: ${result.simulation_id}` : '运行后显示'}>
          {!result ? <Empty text="运行仿真后显示物理指标与报告" /> : (
            <>
              <div className="status-line">
                <Badge tone={result.status === 'completed' ? 'green' : 'red'}>{result.status}</Badge>
                <Badge>{result.analysis.verification}</Badge>
                {(result.analysis.from_cache || cachedAt) && (
                  <Badge tone="amber">来自 SQLite 缓存{cachedAt ? ` · ${new Date(cachedAt).toLocaleString('zh-CN')}` : ''}</Badge>
                )}
              </div>
              <p className="section-label">物理指标</p>
              <div className="metric-list">
                {Object.entries(metrics).map(([key, group]: any) => (
                  <div key={key} className="metric-group">
                    <strong>{key}</strong>
                    {Object.entries(group).map(([k, v]) => (
                      <div className="metric-row" key={k}>
                        <span>{k}</span><code>{Array.isArray(v) ? `${v.length} values` : fmt(v)}</code>
                      </div>
                    ))}
                  </div>
                ))}
              </div>
              <details className="report-preview">
                <summary>查看科学报告</summary>
                <pre>{result.report}</pre>
              </details>
            </>
          )}
        </Card>
      </div>

      {result && (
        <div className="result-visuals">
          <PlotPanel title="磁场截面" subtitle="|B| / Bx / By / Bz 可切换" badge="Biot-Savart" figure={result.visualizations?.field_slice} note="图表左上角按钮切换分量；滚轮缩放。" />
          <PlotPanel title="Poincaré 截面" subtitle="交点、平均半径参考圆与 ι" badge="Topology" figure={result.visualizations?.poincare} />
          <PlotPanel title="三维磁力线" subtitle="RK45 自适应积分" badge="3D" figure={result.visualizations?.field_lines} />
          <PlotPanel title="MHD 平衡诊断" subtitle="真实 DESC / VMEC++ 求解结果" badge="Solver" figure={result.visualizations?.equilibrium} emptyText="本次任务未包含平衡求解" />
          {result.visualizations?.bayesian && (
            <PlotPanel title="贝叶斯优化收敛" subtitle="GP 后验带 + Expected Improvement" badge="GP + EI" figure={result.visualizations.bayesian} />
          )}
          {result.visualizations?.rl && (
            <PlotPanel title="强化学习训练" subtitle="目标、奖励与 ε 衰减" badge="Q-learning" figure={result.visualizations.rl} />
          )}
          {result.visualizations?.design_comparison && (
            <PlotPanel title="设计方案推荐" subtitle="初始 / 贝叶斯 / RL 目标值对比" badge="AI Agent" figure={result.visualizations.design_comparison} />
          )}
          {result.visualizations?.surrogate && (
            <PlotPanel title="代理模型验证" subtitle="求解器实测 vs 模型预测" badge="Surrogate" figure={result.visualizations.surrogate} />
          )}
        </div>
      )}
    </div>
  )
}
