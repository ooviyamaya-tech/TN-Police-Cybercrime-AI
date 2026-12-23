import { useMemo, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { MousePointerClick } from 'lucide-react'

const KINDS = [
  { key: 'all', label: 'All Nodes', color: '#38bdf8' },
  { key: 'case', label: 'Cases', color: '#38bdf8' },
  { key: 'phone', label: 'Phone', color: '#f59e0b' },
  { key: 'upi', label: 'UPI ID', color: '#a78bfa' },
  { key: 'account', label: 'Account', color: '#34d399' },
  { key: 'txn', label: 'Transaction', color: '#facc15' },
  { key: 'url', label: 'URL', color: '#fb7185' },
  { key: 'ip', label: 'IP', color: '#f472b6' },
]

export default function ConnectionGraph({ graph }) {
  const navigate = useNavigate()
  const [filter, setFilter] = useState('all')
  const [selected, setSelected] = useState(null)

  const { nodes, links } = useMemo(() => {
    if (!graph) return { nodes: [], links: [] }
    if (filter === 'all') return { nodes: graph.nodes, links: graph.links }
    const visibleIds = new Set(graph.nodes.filter((n) => n.kind === filter || n.kind === 'case').map((n) => n.id))
    return {
      nodes: graph.nodes.filter((n) => visibleIds.has(n.id)),
      links: graph.links.filter((l) => visibleIds.has(l.source) && visibleIds.has(l.target)),
    }
  }, [graph, filter])

  const nodeById = useMemo(() => Object.fromEntries(nodes.map((n) => [n.id, n])), [nodes])
  const active = selected && nodeById[selected] ? nodeById[selected] : null

  return (
    <div>
      <div className="graph-toolbar">
        {KINDS.map((k) => (
          <button key={k.key} className={`chip ${filter === k.key ? 'active' : ''}`} onClick={() => setFilter(k.key)}>
            <span style={{ display: 'inline-block', width: 8, height: 8, borderRadius: '50%', background: k.color, marginRight: 6 }} />
            {k.label}
          </button>
        ))}
      </div>
      <div className="graph-canvas">
        <svg viewBox="0 0 1040 600" role="img" aria-label="NetworkX fraud connection graph">
          <defs>
            <filter id="glow"><feGaussianBlur stdDeviation="3" result="coloredBlur" /><feMerge><feMergeNode in="coloredBlur" /><feMergeNode in="SourceGraphic" /></feMerge></filter>
          </defs>
          {links.map((l, i) => {
            const a = nodeById[l.source]; const b = nodeById[l.target]
            if (!a || !b) return null
            const hi = active && (l.source === active.id || l.target === active.id)
            return (
              <line
                key={i}
                x1={a.x} y1={a.y} x2={b.x} y2={b.y}
                className={`graph-link ${l.relation === 'transaction_link' || a.kind === 'txn' || b.kind === 'txn' ? 'txn' : ''} ${hi ? 'highlight' : ''}`}
                opacity={active && !hi ? 0.16 : 0.75}
              />
            )
          })}
          {nodes.map((n) => {
            const label = n.label.length > 22 ? n.label.slice(0, 21) + '…' : n.label
            const isActive = active?.id === n.id
            return (
              <g
                key={n.id}
                className="graph-node"
                onClick={() => {
                  setSelected(n.id)
                  if (n.kind === 'case') navigate(`/complaints/${n.label}`)
                }}
                opacity={active && !isActive && !links.some((l) => (l.source === active.id && l.target === n.id) || (l.target === active.id && l.source === n.id)) ? 0.35 : 1}
              >
                {isActive && <circle cx={n.x} cy={n.y} r={n.size + 7} fill="none" stroke="#38bdf8" strokeWidth="2" opacity="0.8" />}
                <circle cx={n.x} cy={n.y} r={n.size} fill={n.color} filter={isActive ? 'url(#glow)' : undefined} />
                {n.kind === 'case' && <text x={n.x} y={n.y + 3.5} textAnchor="middle" style={{ fontSize: 8, fill: '#071427', fontWeight: 800, stroke: 'none' }}>CASE</text>}
                <text x={n.x} y={n.y + n.size + 14} textAnchor="middle">{label}</text>
              </g>
            )
          })}
        </svg>
        <div className="graph-info">
          {active ? (
            <div style={{ display: 'flex', alignItems: 'center', gap: 10, flexWrap: 'wrap' }}>
              <span className="legend-dot" style={{ background: active.color, width: 11, height: 11 }} />
              <strong style={{ color: '#fff' }}>{active.label}</strong>
              <span style={{ color: '#94a3b8' }}>•</span>
              <span>{active.kind.toUpperCase()}</span>
              <span style={{ color: '#94a3b8' }}>•</span>
              <span>{active.degree} connection(s)</span>
              {active.meta?.amount && <span>• Amount: INR {Number(active.meta.amount).toLocaleString('en-IN')}</span>}
              {active.kind === 'case' && <em style={{ color: '#38bdf8' }}>Click to open case details</em>}
            </div>
          ) : (
            <div style={{ display: 'flex', alignItems: 'center', gap: 8, color: '#cbd5e1' }}>
              <MousePointerClick size={15} color="#38bdf8" />
              Click any node to inspect its connections. Click a CASE node to open the full investigation file.
            </div>
          )}
        </div>
      </div>
      <div className="legend" style={{ marginTop: 12 }}>
        {KINDS.slice(1).map((k) => (
          <span className="legend-item" key={k.key}><span className="legend-dot" style={{ background: k.color }} /> {k.label}</span>
        ))}
        <span className="legend-item"><span style={{ width: 16, borderTop: '2px dashed #facc15' }} /> Money flow</span>
      </div>
    </div>
  )
}
