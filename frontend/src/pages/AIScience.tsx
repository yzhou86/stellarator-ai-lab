import { useState } from 'react'
import Plot from '../components/Plot'
import { Badge, Card, Empty, Stat } from '../components/UI'
import { api } from '../services/api'

export default function AIScience() {
  const [result, setResult] = useState<any>(null)
  const [running, setRunning] = useState(false)
  const [error, setError] = useState('')

  const run = async () => {
    setRunning(true); setError(''); setResult(null)
    try {
      const job = await api.run({
        prompt: '使用仿真参数训练物理代理模型，并用独立测试集验证预测准确性',
        tasks: ['model', 'coils', 'surrogate'],
      })
      const timer = window.setInterval(async () => {
        const data = await api.job(job.simulation_id)
        if (data.status === 'completed' || data.status === 'failed') {
          window.clearInterval(timer); setResult(data.result); setRunning(false)
        }
      }, 500)
    } catch (e: any) { setError(e.message); setRunning(false) }
  }

  const s = result?.results?.surrogate

  const fallbackFigure = s ? {
    data: [
      { type: 'scatter', mode: 'markers', name: 'Solver measured', x: s.measured_values_T.map((_: any, i: number) => i + 1), y: s.measured_values_T, marker: { color: '#4cc9f0', size: 10 } },
      { type: 'scatter', mode: 'lines+markers', name: 'Surrogate predicted', x: s.measured_values_T.map((_: any, i: number) => i + 1), y: s.predicted_values_T, line: { color: '#f72585' } },
    ],
    layout: { paper_bgcolor: '#070d1c', plot_bgcolor: '#0b1428', font: { color: '#d7e3f4' }, title: 'Solver vs Surrogate', xaxis: { title: 'Test sample' }, yaxis: { title: 'Mean |B| [T]' } },
  } : undefined
  const comparisonFigure = result?.visualizations?.surrogate || fallbackFigure

  return (
    <div className="page-grid">
      <Card title="AI for Physics" subtitle="代理模型训练数据全部来自真实求解器调用">
        <div className="info-grid">
          <div><strong>PINN</strong><p>Physics-Informed Neural Network，将 PDE 残差加入损失函数。当前保留为教学模块入口。</p></div>
          <div><strong>Neural Operator</strong><p>FNO / DeepONet 可学习参数到场的映射，当前工作流以数据生成流程为主。</p></div>
          <div><strong>Surrogate Model</strong><p>本页实际运行：二阶多项式回归，输入线圈参数，输出求解器计算的平均磁场。</p></div>
        </div>
        <button className="btn primary" disabled={running} onClick={run}>{running ? '训练中…' : '训练并验证代理模型'}</button>
        {error && <p className="error-text">{error}</p>}
        {s && <Badge tone={s.test_r2 > 0.7 ? 'green' : 'amber'}>{s.validation}</Badge>}
      </Card>

      <Card title="验证结果">
        {!s ? <Empty text="训练后显示 R² 与测试集对比" /> : (
          <>
            <div className="stat-grid">
              <Stat label="Test R²" value={s.test_r2.toFixed(4)} accent="#06d6a0" />
              <Stat label="Test MAE" value={s.test_mae_T.toFixed(5)} unit="T" />
              <Stat label="Solver Calls" value={s.solver_calls} />
              <Stat label="Train / Test" value={`${s.training_samples} / ${s.test_samples}`} />
            </div>
            <Plot figure={comparisonFigure} height={340} />
            <p className="limit-note">{s.limitations}</p>
          </>
        )}
      </Card>
    </div>
  )
}
