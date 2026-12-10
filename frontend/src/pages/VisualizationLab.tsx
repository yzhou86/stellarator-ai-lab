import { useEffect, useMemo, useState } from 'react'
import PlotPanel from '../components/PlotPanel'
import { Badge, Card, Empty } from '../components/UI'
import { useLatestResult } from '../hooks/useSimulation'
import { api } from '../services/api'
import type { Figure } from '../types'

const CATALOG = [
  {
    key: 'overview_preview', category: 'geometry', title: '默认几何预览',
    subtitle: '未运行仿真时展示的简化线圈结构', badge: 'Overview',
    note: '来自 /api/simulation/overview，不等同于已完成仿真结果。',
  },
  {
    key: 'coils', category: 'geometry', title: '线圈与等离子体边界',
    subtitle: '三维导线中心线与近似边界曲面', badge: '3D',
    note: '边界由主半径、小半径与场周期近似生成，仅用于几何解释。',
  },
  {
    key: 'field_lines', category: 'field', title: '磁力线三维轨迹',
    subtitle: 'RK45 积分结果，白色菱形为积分起点', badge: '3D',
    note: '虚线为几何近似磁轴，不是由 MHD 平衡求解得到。',
  },
  {
    key: 'field_slice', category: 'field', title: '磁场截面',
    subtitle: '可切换 |B|、Bx、By、Bz 分量', badge: 'Biot-Savart',
    note: '按钮位于图表左上角；等值线用于辅助读图。',
  },
  {
    key: 'poincare', category: 'field', title: 'Poincaré 截面',
    subtitle: '交点分布、平均半径参考圆与旋转变换', badge: 'Topology',
    note: '缩放保持 R/Z 等比例；平均半径圆仅作参考。',
  },
  {
    key: 'equilibrium', category: 'equilibrium', title: 'MHD 平衡诊断',
    subtitle: 'VMEC++ 径向剖面或 DESC 力残差', badge: 'Professional Solver',
    note: '数据来自专用 Python 环境中的真实求解器；SIMSOPT 结果会标注为真空场指标。',
  },
  {
    key: 'bayesian', category: 'design', title: '贝叶斯优化收敛',
    subtitle: '目标值、GP 后验带与 Expected Improvement', badge: 'GP + EI',
    note: '所有目标值均来自真实 Biot-Savart 场评估。',
  },
  {
    key: 'rl', category: 'design', title: '强化学习训练过程',
    subtitle: '最优目标、回合奖励与 ε 衰减', badge: 'Q-learning',
    note: 'ε 曲线位于右侧第三坐标轴。',
  },
  {
    key: 'design_comparison', category: 'design', title: '设计方案对比',
    subtitle: '初始 / 贝叶斯 / RL 目标值与相对改进', badge: 'AI Agent',
    note: '悬浮可查看每个方案对应的物理参数。',
  },
  {
    key: 'optimization', category: 'design', title: 'SciPy 优化历史',
    subtitle: '每次评估的目标函数与历史最优点', badge: 'Classical',
    note: '经典优化方法与 AI 自动设计使用同一个目标函数定义。',
  },
  {
    key: 'surrogate', category: 'ml', title: '代理模型验证',
    subtitle: '求解器实测值、预测值与误差', badge: 'Surrogate',
    note: '训练与测试数据均来自已执行的物理求解器。',
  },
] as const

const FILTERS = [
  { id: 'all', label: '全部' },
  { id: 'geometry', label: '几何' },
  { id: 'field', label: '磁场与拓扑' },
  { id: 'equilibrium', label: 'MHD 平衡' },
  { id: 'design', label: 'AI 自动设计' },
  { id: 'ml', label: '代理模型' },
]

export default function VisualizationLab({ onNavigate }: { onNavigate: (p: string) => void }) {
  const { result, refresh } = useLatestResult()
  const [overview, setOverview] = useState<any>(null)
  const [filter, setFilter] = useState('all')
  useEffect(() => { api.overview().then(setOverview).catch(() => {}) }, [])

  const figures = useMemo<Record<string, Figure>>(() => {
    const combined: Record<string, Figure> = {}
    if (overview?.figure) combined.overview_preview = overview.figure
    for (const [key, figure] of Object.entries(result?.visualizations || {})) {
      combined[key] = figure as Figure
    }
    return combined
  }, [overview, result])

  const visible = CATALOG.filter(item => filter === 'all' || item.category === filter)

  return (
    <div className="visual-lab">
      <Card title="可视化中心" subtitle="所有已计算图表的统一浏览、导出与全屏查看入口">
        <div className="visual-toolbar">
          <div className="filter-row">
            {FILTERS.map(item => (
              <button
                key={item.id}
                className={`filter-chip ${filter === item.id ? 'active' : ''}`}
                onClick={() => setFilter(item.id)}
              >
                {item.label}
              </button>
            ))}
          </div>
          <div className="visual-actions">
            <Badge tone={result ? 'green' : 'amber'}>{result ? `结果 ${result.simulation_id}` : '仅默认预览'}</Badge>
            <button className="btn ghost tiny" onClick={refresh}>刷新结果</button>
            <button className="btn ghost tiny" onClick={() => onNavigate('studio')}>去运行仿真</button>
          </div>
        </div>
        <p className="limit-note">
          共 {visible.length} 类图表，当前可显示 {visible.filter(item => figures[item.key]?.data?.length).length} 张。
          点击图表右上角“PNG”导出高清图片，“全屏”进入专注查看模式。
        </p>
      </Card>

      <div className="visual-lab-grid">
        {visible.map(item => (
          <PlotPanel
            key={item.key}
            title={item.title}
            subtitle={item.subtitle}
            badge={item.badge}
            note={item.note}
            figure={figures[item.key]}
            height={item.category === 'geometry' ? 420 : 340}
            emptyText={item.key === 'overview_preview' ? '默认预览加载失败' : '该图表尚未生成，请运行对应仿真'}
          />
        ))}
      </div>
      {visible.every(item => !figures[item.key]?.data?.length) && (
        <Empty text="当前筛选下没有可显示图表，请在 AI Simulation Studio 运行完整 Demo" />
      )}
    </div>
  )
}
