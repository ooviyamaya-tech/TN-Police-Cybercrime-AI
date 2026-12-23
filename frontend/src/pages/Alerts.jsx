import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { BellRing, Check, ShieldAlert } from 'lucide-react'
import { api } from '../api'
import { EmptyState } from '../components/Common'
import { useLanguage } from '../context/LanguageContext'
import { useToast } from '../context/ToastContext'

const SEVERITY = ['High', 'Medium', 'Low']

export default function Alerts() {
  const { t } = useLanguage()
  const { notify } = useToast()
  const [filters, setFilters] = useState({ severity: 'All', status: 'All' })
  const [data, setData] = useState({ alerts: [], total: 0 })
  const [loading, setLoading] = useState(true)

  const load = () => {
    setLoading(true)
    api.alerts(filters).then(setData).catch((e) => notify(e.message, 'error')).finally(() => setLoading(false))
  }
  useEffect(() => { load() }, [filters])

  const update = async (id, status) => {
    try {
      await api.updateAlert(id, status)
      notify(`Alert ${status.toLowerCase()}`, 'success')
      load()
    } catch (e) { notify(e.message, 'error') }
  }

  return (
    <div>
      <div className="page-head">
        <div><h1>{t('alertsTitle')}</h1><p>{t('alertsDesc')}</p></div>
        <div className="filters" style={{ marginBottom: 0 }}>
          <select className="select" value={filters.severity} onChange={(e) => setFilters((f) => ({ ...f, severity: e.target.value }))}>
            <option value="All">{t('risk')}: {t('all')}</option>
            {SEVERITY.map((s) => <option key={s} value={s}>{s}</option>)}
          </select>
          <select className="select" value={filters.status} onChange={(e) => setFilters((f) => ({ ...f, status: e.target.value }))}>
            <option value="All">{t('status')}: {t('all')}</option>
            {['Open', 'Acknowledged', 'Resolved'].map((s) => <option key={s} value={s}>{s}</option>)}
          </select>
        </div>
      </div>

      <div className="grid three-col" style={{ marginBottom: 18 }}>
        {SEVERITY.map((sev) => {
          const count = data.alerts.filter((a) => a.severity === sev).length
          const color = sev === 'High' ? '#ef4444' : sev === 'Medium' ? '#f59e0b' : '#10b981'
          return (
            <div className="stat-card" key={sev} style={{ '--stat-color': color, '--stat-bg': sev === 'High' ? '#fee2e2' : sev === 'Medium' ? '#fef3c7' : '#d1fae5' }}>
              <div className="stat-top"><div className="stat-icon"><ShieldAlert size={20} /></div><span className={`badge badge-${sev}`}>{sev} Priority</span></div>
              <div className="stat-label">{sev} {t('alerts')}</div>
              <div className="stat-value">{count}</div>
            </div>
          )
        })}
      </div>

      <div className="card">
        <div className="card-head"><h2><BellRing size={17} /> Alert Queue</h2><span className="badge badge-info">{data.total} alerts</span></div>
        {loading ? <div className="empty">Loading alerts...</div> : data.alerts.length === 0 ? (
          <EmptyState icon={BellRing} title="No alerts found" text="Try a different severity or status filter." />
        ) : (
          <div style={{ display: 'flex', flexDirection: 'column' }}>
            {data.alerts.map((a) => (
              <div key={a.id} style={{ padding: '15px 18px', borderBottom: '1px solid #edf2f8', display: 'flex', gap: 14, alignItems: 'flex-start', flexWrap: 'wrap' }}>
                <span className={`badge badge-${a.severity}`} style={{ marginTop: 2 }}>{a.severity}</span>
                <div style={{ flex: 1, minWidth: 240 }}>
                  <div style={{ display: 'flex', gap: 8, alignItems: 'center', flexWrap: 'wrap' }}>
                    <strong style={{ fontSize: 13.5, color: '#0b213f' }}>{a.title}</strong>
                    <Link to={`/complaints/${a.case_id}`} className="case-link">{a.case_id}</Link>
                    <span className="badge badge-purple">{a.category}</span>
                  </div>
                  <div style={{ fontSize: 12.8, color: '#475569', marginTop: 5, lineHeight: 1.55 }}>{a.description}</div>
                  <div style={{ fontSize: 11, color: '#94a3b8', marginTop: 5 }}>{a.created_at?.replace('T', ' ').slice(0, 19)} UTC</div>
                </div>
                <div style={{ display: 'flex', gap: 6, alignItems: 'center' }}>
                  <span className={`badge badge-${a.status.toLowerCase()}`}>{t(a.status.toLowerCase()) || a.status}</span>
                  {a.status === 'Open' && <button className="btn btn-outline btn-sm" onClick={() => update(a.id, 'Acknowledged')}>{t('markAcknowledged')}</button>}
                  {a.status !== 'Resolved' && <button className="btn btn-success btn-sm" onClick={() => update(a.id, 'Resolved')}><Check size={14} /> {t('markResolved')}</button>}
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  )
}
