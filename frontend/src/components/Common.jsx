import { ShieldAlert, ShieldCheck, ShieldQuestion } from 'lucide-react'

export function RiskBadge({ level, score }) {
  const value = level || 'Pending'
  const Icon = value === 'High' ? ShieldAlert : value === 'Medium' ? ShieldQuestion : ShieldCheck
  return (
    <span className={`badge badge-${value}`}>
      <Icon size={12} /> {value}{score !== undefined && score !== null ? ` · ${score}` : ''}
    </span>
  )
}

export function StatusBadge({ status }) {
  return <span className={`badge badge-${status || 'Registered'}`}>{status || 'Registered'}</span>
}

export function StatCard({ label, value, foot, icon: Icon, color = '#2563eb', bg = '#eff6ff' }) {
  return (
    <div className="stat-card" style={{ '--stat-color': color, '--stat-bg': bg }}>
      <div className="stat-top">
        <div className="stat-icon"><Icon size={20} /></div>
      </div>
      <div className="stat-label">{label}</div>
      <div className="stat-value">{value}</div>
      {foot && <div className="stat-foot">{foot}</div>}
    </div>
  )
}

export function BarList({ items, total, color }) {
  const max = Math.max(1, ...items.map((i) => i.value))
  return (
    <div>
      {items.length === 0 && <p style={{ color: '#94a3b8', fontSize: 13 }}>No data yet.</p>}
      {items.map((item) => (
        <div className="bar-row" key={item.label}>
          <span className="bar-label" title={item.label}>{item.label}</span>
          <div className="bar-track">
            <div className="bar-fill" style={{ width: `${(item.value / max) * 100}%`, background: color || undefined }} />
          </div>
          <span className="bar-value">{item.value}</span>
        </div>
      ))}
    </div>
  )
}

export function EmptyState({ icon: Icon, title, text }) {
  return (
    <div className="empty">
      {Icon && <Icon size={34} />}
      <h3>{title}</h3>
      <p>{text}</p>
    </div>
  )
}
