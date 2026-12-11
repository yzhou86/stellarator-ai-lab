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
  const [checkpointInfo, setCheckpointInfo] = useState<any>(null)

  useEffect(() => { api.templates().then(setTemplates).catch(() => {}) }, [])

  const handleDone = useCallback((r: SimulationResult | null) => {
    if (r) setResult(r)
    setCachedAt('')
    setRunning(false)
  }, [])
  const job = useJobPolling(jobId, handleDone)

  useEffect(() => {
    if (jobId && job?.status === 'awaiting_approval') {
      api.checkpoint(jobId).then(setCheckpointInfo).catch(() => setCheckpointInfo(null))
    } else {
      setCheckpointInfo(null)
    }
  }, [jobId, job?.status])

  const decideCheckpoint = async (approve: boolean) => {
    if (!jobId) return
    try {
      await api.approve(jobId, approve)
      setCheckpointInfo(null)
    } catch (e: any) { setError(e.message) }
  }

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
            <button
              className="btn ghost"
              disabled={running || !prompt.trim()}
              onClick={() => launch(() => api.run({ prompt, checkpoints: ['plan'] }))}
              title="生成假设与计划后暂停，等待人工确认"
            >
              带检查点运行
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
          {checkpointInfo && (
            <div className="checkpoint-box">
              <p className="section-label">人在环检查点 · 执行计划待确认</p>
              <p className="limit-note">
                已生成 {checkpointInfo.hypotheses?.length || 0} 条假设、{checkpointInfo.plan?.length || 0} 个计算步骤；
                检索到 {checkpointInfo.experiment_memory?.length || 0} 条相似历史实验。
              </p>
              <ul>
                {(checkpointInfo.hypotheses || []).map((h: any) => <li key={h.hypothesis_id}><strong>{h.hypothesis_id}</strong> {h.statement}</li>)}
              </ul>
              <code>{(checkpointInfo.plan || []).map((s: any) => `${s.step}. ${String(s.tool)}`).join('  →  ')}</code>
              <div className="btn-row">
                <button className="btn primary" onClick={() => decideCheckpoint(true)}>确认并执行</button>
                <button className="btn ghost" onClick={() => decideCheckpoint(false)}>拒绝并中止</button>
              </div>
            </div>
          )}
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

      {result && (
        <div className="agentic-trace">
          <Card title="独立验证与报告评审" subtitle="Verifier Agent / Reviewer Agent 结论">
            {result.verification ? (
              <>
                <div className="status-line">
                  <Badge tone={result.verification.status === 'Passed' ? 'green' : 'amber'}>{result.verification.status}</Badge>
                  <span>{result.verification.verdict}</span>
                </div>
                <table className="data-table">
                  <thead><tr><th>Check</th><th>Status</th><th>Severity</th><th>Message</th></tr></thead>
                  <tbody>
                    {result.verification.checks.map((c: any) => (
                      <tr key={c.name}>
                        <td>{c.name}</td>
                        <td>{c.passed ? 'PASS' : 'FAIL'}</td>
                        <td>{c.severity}</td>
                        <td>{c.message}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </>
            ) : <Empty text="该结果未包含验证报告" />}
            {result.review && (
              <p className="limit-note">
                报告评审：{result.review.status}
                {result.review.issues.length ? ` · ${result.review.issues.length} 项问题` : ' · 无问题'}
              </p>
            )}
          </Card>

          <Card title="证据链与反思" subtitle="每个数值结论追溯到真实工具调用">
            <div className="evidence-list">
              {(result.evidence || []).map((e: any) => (
                <div className="evidence-row" key={e.evidence_id}>
                  <code>{e.evidence_id}</code>
                  <strong>{e.tool_name}</strong>
                  <span>{Object.entries(e.summary || {}).map(([k, v]) => `${k}=${typeof v === 'number' ? Number(v).toFixed(4) : v}`).join(' · ')}</span>
                </div>
              ))}
            </div>
            {(result.reflections || []).length > 0 && (
              <>
                <p className="section-label">反思与重试</p>
                {result.reflections?.map((r: any, i: number) => (
                  <p className="warning" key={i}>{r.tool}: {r.reason}</p>
                ))}
              </>
            )}
          </Card>

          <Card title="假设与历史记忆" subtitle="Hypothesis Agent / Memory Agent">
            <p className="section-label">可检验假设</p>
            <div className="class-list">
              {(result.hypotheses || []).map((h: any) => (
                <div className="class-row" key={h.hypothesis_id}>
                  <code>{h.hypothesis_id}</code>
                  <span>{h.statement}</span>
                  <Badge tone={h.status === 'supported' ? 'green' : 'blue'}>{h.status}</Badge>
                </div>
              ))}
            </div>
            <p className="section-label">相似历史实验</p>
            <div className="class-list">
              {(result.experiment_memory || []).map((m: any) => (
                <div className="class-row" key={m.simulation_id}>
                  <code>{m.simulation_id}</code>
                  <span>{m.lesson}</span>
                  <Badge tone="amber">相似度 {m.similarity}</Badge>
                </div>
              ))}
              {!(result.experiment_memory || []).length && <p className="limit-note">尚无历史实验可供检索。</p>}
            </div>
          </Card>
        </div>
      )}
    </div>
  )
}
