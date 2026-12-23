import { useEffect, useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import {
  AlertTriangle, ArrowRight, BellRing, FilePlus2, FileText, FolderOpen,
  Languages, Network, Search, ShieldAlert, ShieldCheck, TrendingUp, Wallet,
} from 'lucide-react'
import { api } from '../api'
import { BarList, RiskBadge, StatCard, StatusBadge } from '../components/Common'
import { useLanguage } from '../context/LanguageContext'

export default function Dashboard() {
  const { t } = useLanguage()
  const navigate = useNavigate()
  const [stats, setStats] = useState(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    api.stats().then(setStats).catch(() => {}).finally(() => setLoading(false))
  }, [])

  if (loading || !stats) return <div className="card"><div className="empty">Loading command centre...</div></div>

  const riskItems = [
    { label: t('high'), value: stats.risk_breakdown.High || 0, color: '#ef4444' },
    { label: t('medium'), value: stats.risk_breakdown.Medium || 0, color: '#f59e0b' },
    { label: t('low'), value: stats.risk_breakdown.Low || 0, color: '#10b981' },
  ]
  const totalRisk = riskItems.reduce((a, b) => a + b.value, 0) || 1
  const formatINR = (n) => '₹' + Number(n || 0).toLocaleString('en-IN')

  return (
    <div>
      <div className="page-head">
        <div>
          <h1>{t('dashboardTitle')}</h1>
          <p>{t('dashboardDesc')}</p>
        </div>
        <div style={{ display: 'flex', gap: 9, flexWrap: 'wrap' }}>
          <button className="btn btn-primary" onClick={() => navigate('/register')}><FilePlus2 size={16} /> {t('newComplaint')}</button>
          <button className="btn btn-outline" onClick={() => navigate('/connections')}><Network size={16} /> {t('exploreGraph')}</button>
        </div>
      </div>

      <div className="grid stats-grid">
        <StatCard label={t('totalComplaints')} value={stats.total_complaints} foot={`${stats.pending_review} ${t('pendingReview')}`} icon={FolderOpen} color="#2563eb" bg="#eff6ff" />
        <StatCard label={t('investigatedCases')} value={stats.investigated_cases} foot={`${stats.approved_cases} approved`} icon={ShieldCheck} color="#10b981" bg="#d1fae5" />
        <StatCard label={t('highRiskCases')} value={stats.high_risk_cases} foot={`${stats.high_alerts} high-severity alerts`} icon={ShieldAlert} color="#ef4444" bg="#fee2e2" />
        <StatCard label={t('openAlerts')} value={stats.open_alerts} foot={`${stats.flagged_txns} flagged transactions`} icon={BellRing} color="#f59e0b" bg="#fef3c7" />
      </div>

      <div className="grid two-col" style={{ marginBottom: 18 }}>
        <div className="card">
          <div className="card-head">
            <h2><TrendingUp size={17} /> {t('recentCases')}</h2>
            <Link to="/complaints" className="btn btn-ghost btn-sm">{t('viewAll')} <ArrowRight size={14} /></Link>
          </div>
          <div className="table-wrap">
            <table className="data-table">
              <thead>
                <tr>
                  <th>{t('caseId')}</th><th>{t('title')}</th><th>{t('risk')}</th>
                  <th>{t('status')}</th><th>{t('loss')}</th>
                </tr>
              </thead>
              <tbody>
                {stats.recent_cases.map((c) => (
                  <tr key={c.case_id}>
                    <td><Link to={`/complaints/${c.case_id}`} className="case-link">{c.case_id}</Link></td>
                    <td><div className="cell-title">{c.title}</div><div className="cell-sub">{c.district} · {c.language}</div></td>
                    <td><RiskBadge level={c.risk_level} score={c.risk_score} /></td>
                    <td><StatusBadge status={c.status} /></td>
                    <td className="mono">{formatINR(c.amount_loss)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>

        <div className="stack">
          <div className="card">
            <div className="card-head"><h2><AlertTriangle size={17} /> {t('riskDistribution')}</h2></div>
            <div className="card-body">
              <div className="risk-segments">
                {riskItems.map((r) => <div key={r.label} style={{ width: `${(r.value / totalRisk) * 100}%`, background: r.color }} title={`${r.label}: ${r.value}`} />)}
              </div>
              <div className="legend">
                {riskItems.map((r) => <span className="legend-item" key={r.label}><span className="legend-dot" style={{ background: r.color }} /> {r.label}: <strong>{r.value}</strong></span>)}
              </div>
              <div style={{ marginTop: 18, paddingTop: 14, borderTop: '1px solid #e2e8f0', display: 'flex', justifyContent: 'space-between', fontSize: 12.5 }}>
                <span style={{ color: '#64748b' }}>{t('suspiciousAmount')}</span>
                <strong style={{ color: '#b91c1c' }}>{formatINR(stats.suspicious_amount)}</strong>
              </div>
            </div>
          </div>

          <div className="card">
            <div className="card-head"><h2><Languages size={17} /> {t('languageDistribution')}</h2></div>
            <div className="card-body">
              <BarList items={Object.entries(stats.language_breakdown).map(([label, value]) => ({ label, value }))} />
            </div>
          </div>
        </div>
      </div>

      <div className="grid three-col">
        <div className="card">
          <div className="card-head"><h2><Search size={17} /> {t('topCategories')}</h2></div>
          <div className="card-body"><BarList items={Object.entries(stats.category_breakdown).map(([label, value]) => ({ label, value }))} /></div>
        </div>
        <div className="card">
          <div className="card-head"><h2><Wallet size={17} /> District Spread</h2></div>
          <div className="card-body"><BarList items={Object.entries(stats.district_breakdown).map(([label, value]) => ({ label, value }))} color="linear-gradient(90deg,#0ea5e9,#34d399)" /></div>
        </div>
        <div className="card">
          <div className="card-head"><h2><FileText size={17} /> {t('quickActions')}</h2></div>
          <div className="card-body" style={{ display: 'flex', flexDirection: 'column', gap: 9 }}>
            <Link to="/register" className="btn btn-primary"><FilePlus2 size={16} /> {t('newComplaint')}</Link>
            <Link to="/connections" className="btn btn-outline"><Network size={16} /> {t('exploreGraph')}</Link>
            <Link to="/alerts" className="btn btn-outline"><BellRing size={16} /> {t('alerts')} ({stats.open_alerts})</Link>
            <Link to="/reports" className="btn btn-outline"><FileText size={16} /> {t('reports')} ({stats.reports_generated})</Link>
          </div>
        </div>
      </div>
    </div>
  )
}
