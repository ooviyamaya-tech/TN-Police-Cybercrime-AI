import { useEffect, useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { Download, Eye, FilePlus2, FolderOpen, RefreshCw, Search } from 'lucide-react'
import { api } from '../api'
import { EmptyState, RiskBadge, StatusBadge } from '../components/Common'
import { useLanguage } from '../context/LanguageContext'
import { useToast } from '../context/ToastContext'

export default function ComplaintsList() {
  const { t } = useLanguage()
  const { notify } = useToast()
  const navigate = useNavigate()
  const [filters, setFilters] = useState({ search: '', language: 'All', risk: 'All', status: 'All' })
  const [data, setData] = useState({ complaints: [], total: 0 })
  const [loading, setLoading] = useState(true)
  const [busy, setBusy] = useState('')

  const load = () => {
    setLoading(true)
    api.complaints(filters).then(setData).catch((e) => notify(e.message, 'error')).finally(() => setLoading(false))
  }
  useEffect(() => { const id = setTimeout(load, 180); return () => clearTimeout(id) }, [filters])

  const generate = async (caseId) => {
    setBusy(caseId)
    try {
      const name = await api.generateReport(caseId)
      notify(`Report downloaded: ${name}`, 'success')
      api.reports().catch(() => {})
    } catch (e) { notify(e.message, 'error') } finally { setBusy('') }
  }
  const quickApprove = async (caseId) => {
    try {
      await api.review(caseId, { decision: 'approve', notes: 'Approved from complaints console.' })
      notify(`${caseId} approved`, 'success')
      load()
    } catch (e) { notify(e.message, 'error') }
  }

  return (
    <div>
      <div className="page-head">
        <div><h1>{t('complaints')}</h1><p>Search, filter, analyse and approve cybercrime complaints across all supported languages.</p></div>
        <button className="btn btn-primary" onClick={() => navigate('/register')}><FilePlus2 size={16} /> {t('newComplaint')}</button>
      </div>

      <div className="card">
        <div className="card-body" style={{ paddingBottom: 0 }}>
          <div className="filters">
            <div className="search-box">
              <Search size={16} />
              <input className="input" placeholder={t('searchPlaceholder')} value={filters.search} onChange={(e) => setFilters((f) => ({ ...f, search: e.target.value }))} />
            </div>
            <select className="select" value={filters.language} onChange={(e) => setFilters((f) => ({ ...f, language: e.target.value }))}>
              <option value="All">{t('language')}: {t('all')}</option>
              {['English', 'Tamil', 'Tanglish', 'Telugu', 'Hindi'].map((l) => <option key={l}>{l}</option>)}
            </select>
            <select className="select" value={filters.risk} onChange={(e) => setFilters((f) => ({ ...f, risk: e.target.value }))}>
              <option value="All">{t('risk')}: {t('all')}</option>
              {['High', 'Medium', 'Low', 'Pending'].map((r) => <option key={r}>{r}</option>)}
            </select>
            <select className="select" value={filters.status} onChange={(e) => setFilters((f) => ({ ...f, status: e.target.value }))}>
              <option value="All">{t('status')}: {t('all')}</option>
              {['Registered', 'Pending Review', 'Investigating', 'Approved', 'Rejected'].map((s) => <option key={s}>{s}</option>)}
            </select>
            <button className="btn btn-outline btn-sm" onClick={load}><RefreshCw size={14} /> Refresh</button>
            <span className="badge badge-info" style={{ marginLeft: 'auto' }}>{data.total} cases</span>
          </div>
        </div>

        {loading ? <div className="empty">Loading complaints...</div> : data.complaints.length === 0 ? (
          <EmptyState icon={FolderOpen} title="No matching complaints" text="Try changing filters or register a new complaint." />
        ) : (
          <div className="table-wrap">
            <table className="data-table">
              <thead>
                <tr>
                  <th>{t('caseId')}</th><th>{t('title')}</th><th>{t('district')}</th>
                  <th>{t('language')}</th><th>{t('risk')}</th><th>{t('status')}</th>
                  <th>{t('loss')}</th><th>{t('actions')}</th>
                </tr>
              </thead>
              <tbody>
                {data.complaints.map((c) => (
                  <tr key={c.case_id}>
                    <td><Link to={`/complaints/${c.case_id}`} className="case-link">{c.case_id}</Link></td>
                    <td><div className="cell-title">{c.title}</div><div className="cell-sub">{c.complainant_name} · {c.category}</div></td>
                    <td>{c.district}</td>
                    <td><span className="badge badge-purple">{c.language}</span></td>
                    <td><RiskBadge level={c.risk_level} score={c.risk_score} /></td>
                    <td><StatusBadge status={c.status} /></td>
                    <td className="mono">₹{Number(c.amount_loss || 0).toLocaleString('en-IN')}</td>
                    <td>
                      <div style={{ display: 'flex', gap: 5 }}>
                        <Link to={`/complaints/${c.case_id}`} className="btn btn-outline btn-sm" title={t('view')}><Eye size={14} /></Link>
                        <button className="btn btn-outline btn-sm" onClick={() => generate(c.case_id)} disabled={busy === c.case_id} title={t('downloadPdf')}><Download size={14} /></button>
                        {c.status === 'Pending Review' && <button className="btn btn-success btn-sm" onClick={() => quickApprove(c.case_id)} title={t('approve')}>Approve</button>}
                      </div>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </div>
  )
}
