import { useMemo, useState } from 'react'
import { Badge, Card, Empty, Formula } from '../components/UI'
import { KNOWLEDGE_CHAPTERS, type KnowledgeEntry } from '../data/knowledge'

function EntryBlock({ entry, onNavigate, open }: { entry: KnowledgeEntry; onNavigate: (p: string) => void; open: boolean }) {
  return (
    <details className="knowledge-item" open={open}>
      <summary>
        <span className="knowledge-term">{entry.term}</span>
        <span className="knowledge-en">{entry.english}</span>
        <span className="knowledge-chevron">⌄</span>
      </summary>
      <div className="knowledge-body">
        <p className="knowledge-intro">{entry.intro}</p>

        {entry.formula && <Formula caption="数学表达式">{entry.formula}</Formula>}

        {entry.params && entry.params.length > 0 && (
          <>
            <p className="section-label">符号与参数</p>
            <table className="data-table">
              <thead><tr><th>符号</th><th>含义</th><th>单位</th></tr></thead>
              <tbody>
                {entry.params.map(p => (
                  <tr key={p.symbol}><td><code>{p.symbol}</code></td><td>{p.meaning}</td><td>{p.unit || '—'}</td></tr>
                ))}
              </tbody>
            </table>
          </>
        )}

        <div className="knowledge-explain">
          <div><strong>物理意义</strong><p>{entry.physics}</p></div>
          <div><strong>与仿星器的关系</strong><p>{entry.stellarator}</p></div>
        </div>

        <p className="section-label">对应 Python 实现 / 代码示意</p>
        <pre className="knowledge-code">{entry.code}</pre>

        <div className="knowledge-foot">
          <Badge tone="cyan">Simulation Entry</Badge>
          <button className="btn ghost" onClick={() => onNavigate(entry.experiment.page)}>
            {entry.experiment.label} →
          </button>
        </div>
      </div>
    </details>
  )
}

export default function Knowledge({ onNavigate }: { onNavigate: (p: string) => void }) {
  const [query, setQuery] = useState('')
  const [active, setActive] = useState<string>('all')
  const [expandAll, setExpandAll] = useState(false)

  const chapters = useMemo(() => {
    const q = query.trim().toLowerCase()
    return KNOWLEDGE_CHAPTERS.map(chapter => ({
      ...chapter,
      entries: chapter.entries.filter(entry =>
        !q || [entry.term, entry.english, entry.intro, entry.physics, entry.stellarator]
          .join(' ')
          .toLowerCase()
          .includes(q),
      ),
    })).filter(chapter => chapter.entries.length > 0 && (active === 'all' || chapter.id === active))
  }, [query, active])

  const totalEntries = KNOWLEDGE_CHAPTERS.reduce((sum, c) => sum + c.entries.length, 0)

  return (
    <div className="page-grid">
      <Card title="Physics Knowledge Center" subtitle={`${KNOWLEDGE_CHAPTERS.length} 个章节 · ${totalEntries} 个知识点 · 可展开查看公式、参数、代码与实验入口`}>
        <div className="knowledge-toolbar">
          <input
            className="knowledge-search"
            value={query}
            onChange={e => setQuery(e.target.value)}
            placeholder="搜索概念，例如 Poincaré / EI / Q-learning / 磁岛..."
          />
          <button className="btn ghost" onClick={() => setExpandAll(v => !v)}>
            {expandAll ? '收起全部' : '展开全部'}
          </button>
        </div>
        <div className="chapter-nav">
          <button className={active === 'all' ? 'active' : ''} onClick={() => setActive('all')}>全部章节</button>
          {KNOWLEDGE_CHAPTERS.map(chapter => (
            <button key={chapter.id} className={active === chapter.id ? 'active' : ''} onClick={() => setActive(chapter.id)}>
              {chapter.id === 'bayesian' ? '贝叶斯' : chapter.id === 'rl' ? '强化学习' : chapter.title.replace(/^Chapter \d+ · /, '')}
            </button>
          ))}
        </div>
      </Card>

      {chapters.length === 0 && <Card><Empty text="没有匹配的知识点，换个关键词试试" /></Card>}

      {chapters.map(chapter => (
        <Card key={chapter.id} title={chapter.title} subtitle={`${chapter.subtitle} · ${chapter.entries.length} 个知识点`}>
          <div className="knowledge-list">
            {chapter.entries.map(entry => (
              <div key={entry.term} className={expandAll ? 'force-open' : undefined}>
                <EntryBlock entry={entry} onNavigate={onNavigate} open={expandAll} />
              </div>
            ))}
          </div>
        </Card>
      ))}
    </div>
  )
}
