import { useCallback, useEffect, useState } from 'react'
import { Link, useParams } from 'react-router-dom'
import {
  ArrowLeft, Bot, CheckCircle2, Download, FileImage, Link2, Paperclip,
  RefreshCw, ShieldCheck, Wallet,
} from 'lucide-react'
import { api } from '../api'
import { EmptyState, RiskBadge, StatusBadge } from '../components/Common'
import { useLanguage } from '../context/LanguageContext'
import { useToast } from '../context/ToastContext'

export default function ComplaintDetail() {
  const { caseId } = useParams()
  const { t } = useLanguage()
  const { notify } = useToast()
  const [data, setData] = useState(null)
  const [loading, setLoading] = useState(true)
  const [busy, setBusy] = useState('')
  const [review, setReview] = useState({ decision: 'approve', notes: '', assigned_officer: '' })

  const load = useCallback(() => {
    setLoading(true)
    api.complaint(caseId).then(setData).catch((e) => notify(e.message, 'error')).finally(() => setLoading(false))
  }, [caseId])

  useEffect(() => { load() }, [load])

  const reanalyze = async () => {
    setBusy('analyze')
    try {
      const res = await api.reanalyze(caseId)
      setData((d) => ({ ...d, ...res.complaint }))
      notify(`${res.message} · ${res.complaint.risk_level} risk`, 'success')
    } catch (e) { notify(e.message, 'error') } finally { setBusy('') }
  }
  const pdf = async () => {
    setBusy('pdf')
    try { notify(`Downloaded ${await api.generateReport(caseId)}`, 'success') }
    catch (e) { notify(e.message, 'error') } finally { setBusy('') }
  }
  const submitReview = async (e) => {
    e.preventDefault()
    setBusy('review')
    try {
      const body = { decision: review.decision, notes: review.notes }
      if (review.assigned_officer.trim()) body.assigned_officer = review.assigned_officer.trim()
      const res = await api.review(caseId, body)
      setData((d) => ({ ...d, ...res.complaint }))
      setReview({ decision: 'approve', notes: '', assigned_officer: '' })
      notify(res.message, 'success')
    } catch (err) { notify(err.message, 'error') } finally { setBusy('') }
  }

  if (loading) return <div className="card"><div className="empty">Loading case file...</div></div>
  if (!data) return <EmptyState icon={FileImage} title="Case not found" text="Return to complaints list." />

  const analysis = data.ai_analysis || {}
  const entities = data.entities || {}
  const formatINR = (n) => '₹' + Number(n || 0).toLocaleString('en-IN')

  return (
    <div>
      <div className="page-head">
        <div>
          <div style={{ display: 'flex', alignItems: 'center', gap: 10, marginBottom: 6 }}>
            <Link to="/complaints" className="btn btn-outline btn-sm"><ArrowLeft size={14} /> {t('complaints')}</Link>
            <span className="case-link" style={{ fontSize: 14 }}>{data.case_id}</span>
            <RiskBadge level={data.risk_level} score={data.risk_score} />
            <StatusBadge status={data.status} />
          </div>
          <h1>{data.title}</h1>
          <p>{data.ai_summary || data.description.slice(0, 180)}</p>
        </div>
        <div style={{ display: 'flex', gap: 9, flexWrap: 'wrap' }}>
          <button className="btn btn-outline" onClick={reanalyze} disabled={busy === 'analyze'}><RefreshCw size={15} className={busy === 'analyze' ? 'spin' : ''} /> {t('analyse')}</button>
          <button className="btn btn-navy" onClick={pdf} disabled={busy === 'pdf'}><Download size={15} /> {t('downloadPdf')}</button>
        </div>
      </div>

      <div className="detail-grid">
        <div className="stack">
          <div className="card">
            <div className="card-head"><h2><ShieldCheck size={17} /> {t('caseDetails')}</h2>
              {data.cluster_id && <span className="badge badge-purple">Cluster {data.cluster_id}</span>}
            </div>
            <div className="card-body">
              <div className="kv-grid" style={{ marginBottom: 16 }}>
                <div className="kv-item"><label>{t('complainantName')}</label><div>{data.complainant_name}</div></div>
                <div className="kv-item"><label>{t('complainantPhone')}</label><div className="mono">{data.complainant_phone || '—'}</div></div>
                <div className="kv-item"><label>{t('district')}</label><div>{data.district}</div></div>
                <div className="kv-item"><label>{t('language')}</label><div>{data.language}</div></div>
                <div className="kv-item"><label>{t('category')}</label><div>{data.category}</div></div>
                <div className="kv-item"><label>{t('loss')}</label><div style={{ color: '#b91c1c' }}>{formatINR(data.amount_loss)}</div></div>
                <div className="kv-item"><label>Assigned Officer</label><div>{data.assigned_officer}</div></div>
                <div className="kv-item"><label>Registered</label><div>{data.created_at?.replace('T', ' ').slice(0, 19)} UTC</div></div>
              </div>
              <div style={{ fontSize: 12, fontWeight: 700, color: '#334155', marginBottom: 7 }}>Complaint Narrative</div>
              <div className="narrative">{data.description}</div>
              {data.evidence?.length > 0 && (
                <div style={{ marginTop: 16 }}>
                  <div style={{ fontSize: 12, fontWeight: 700, color: '#334155', marginBottom: 7, display: 'flex', alignItems: 'center', gap: 6 }}>
                    <Paperclip size={14} /> Uploaded Evidence ({data.evidence.length})
                  </div>
                  <div className="evidence-thumbs">
                    {data.evidence.map((ev, i) => {
                      const url = api.evidenceUrl(data.case_id, ev.stored_name)
                      const isImg = (ev.content_type || '').startsWith('image/')
                      return (
                        <div className="evidence-thumb" key={i}>
                          {isImg ? <img src={url} alt={ev.original_name} /> : <div style={{ height: 80, display: 'grid', placeItems: 'center', background: '#eff6ff', color: '#2563eb' }}><Paperclip size={22} /></div>}
                          <a href={url} target="_blank" rel="noreferrer" title={ev.original_name}>{ev.original_name}</a>
                        </div>
                      )
                    })}
                  </div>
                </div>
              )}
            </div>
          </div>

          <div className="card">
            <div className="card-head">
              <h2><Bot size={17} /> {t('aiAnalysis')}</h2>
              <span className="badge badge-info">{analysis.engine || 'AI Engine'}</span>
            </div>
            <div className="card-body">
              <div style={{ display: 'flex', gap: 12, flexWrap: 'wrap', marginBottom: 14 }}>
                <span className="badge badge-info">Confidence: {Math.round((analysis.confidence || 0.8) * 100)}%</span>
                <span className="badge badge-purple">Language: {analysis.language_detected || data.language}</span>
                {analysis.graph_risk_boost > 0 && <span className="badge badge-High">Network risk boost +{analysis.graph_risk_boost}</span>}
              </div>
              <p style={{ fontSize: 13.5, lineHeight: 1.7, margin: '0 0 12px', color: '#1e293b' }}><strong>Summary: </strong>{analysis.summary || data.ai_summary}</p>
              <p style={{ fontSize: 13, lineHeight: 1.7, margin: '0 0 16px', color: '#334155' }}><strong>Modus Operandi: </strong>{analysis.modus_operandi || '—'}</p>

              {Object.values(entities).some((v) => v?.length) && (
                <div style={{ marginBottom: 16 }}>
                  <div style={{ fontSize: 12, fontWeight: 800, color: '#1d4ed8', textTransform: 'uppercase', letterSpacing: '.05em', marginBottom: 8 }}>{t('indicators')}</div>
                  <div style={{ display: 'flex', flexWrap: 'wrap', gap: 7 }}>
                    {Object.entries(entities).flatMap(([kind, vals]) => (vals || []).map((v) => (
                      <span className="file-pill mono" key={`${kind}-${v}`}>{kind.replace('_', ' ')}: {v}</span>
                    )))}
                  </div>
                </div>
              )}

              {analysis.recommended_actions?.length > 0 && (
                <div>
                  <div style={{ fontSize: 12, fontWeight: 800, color: '#1d4ed8', textTransform: 'uppercase', letterSpacing: '.05em', marginBottom: 8 }}>{t('recommendedActions')}</div>
                  <ul className="bullet-list">{analysis.recommended_actions.map((a, i) => <li key={i}>{a}</li>)}</ul>
                </div>
              )}
            </div>
          </div>

          <div className="card">
            <div className="card-head"><h2><Link2 size={17} /> {t('linkedCases')}</h2>
              <span className="badge badge-purple">{data.linked_cases?.length || 0} linked</span>
            </div>
            <div className="card-body">
              {!data.linked_cases?.length ? (
                <p style={{ fontSize: 13, color: '#64748b', margin: 0 }}>No shared digital identifiers detected with other cases.</p>
              ) : data.linked_cases.map((m) => (
                <div className="linked-item" key={m.case_id}>
                  <div className="linked-top">
                    <Link to={`/complaints/${m.case_id}`} className="case-link">{m.case_id}</Link>
                    <span className={`badge badge-${m.strength === 'Strong' ? 'High' : 'Medium'}`}>{m.strength} match</span>
                  </div>
                  <div style={{ fontSize: 12.5, color: '#334155', margin: '5px 0' }}>{m.title}</div>
                  <div style={{ display: 'flex', flexWrap: 'wrap', gap: 5 }}>
                    {m.shared_indicators.map((ind) => <span className="badge badge-info mono" key={ind}>{ind}</span>)}
                  </div>
                </div>
              ))}
            </div>
          </div>

          <div className="card">
            <div className="card-head"><h2><Wallet size={17} /> {t('suspiciousTransactions')}</h2></div>
            <div className="table-wrap">
              {!data.transactions?.length ? <div className="empty" style={{ padding: 24 }}>No transactions linked to this case.</div> : (
                <table className="data-table">
                  <thead><tr><th>Txn Ref</th><th>From</th><th>To</th><th>Amount</th><th>Flag Reason</th></tr></thead>
                  <tbody>{data.transactions.map((tx) => (
                    <tr key={tx.id}>
                      <td className="mono">{tx.txn_ref}</td>
                      <td className="mono">{tx.from_account}</td>
                      <td className="mono">{tx.to_account}</td>
                      <td className="mono" style={{ fontWeight: 700 }}>{formatINR(tx.amount)}</td>
                      <td style={{ fontSize: 12, color: '#b45309' }}>{tx.flag_reason}</td>
                    </tr>
                  ))}</tbody>
                </table>
              )}
            </div>
          </div>
        </div>

        <div className="stack">
          <div className="card">
            <div className="card-head"><h2><Bot size={17} /> {t('agentTrail')}</h2></div>
            <div className="card-body">
              <div className="trace-list">
                {(data.agent_trace || []).map((step, i) => (
                  <div className="trace-step" key={i}>
                    <div className="trace-num">{i + 1}</div>
                    <div style={{ flex: 1 }}>
                      <div className="trace-title">{step.agent}</div>
                      <div className="trace-desc">{step.action}</div>
                      <div className="trace-desc" style={{ color: '#1d4ed8' }}>{step.result}</div>
                    </div>
                    <div className="trace-time">{step.timestamp}</div>
                  </div>
                ))}
              </div>
            </div>
          </div>

          <div className="card">
            <div className="card-head"><h2><CheckCircle2 size={17} /> {t('officerReview')}</h2></div>
            <div className="card-body">
              {data.reviewed_by && (
                <div className="badge badge-info" style={{ display: 'block', padding: '9px 12px', marginBottom: 14, whiteSpace: 'normal', lineHeight: 1.5 }}>
                  Last reviewed by <strong>{data.reviewed_by}</strong> on {data.reviewed_at?.replace('T', ' ').slice(0, 19)}<br />
                  {data.review_notes && <span style={{ color: '#475569' }}>“{data.review_notes}”</span>}
                </div>
              )}
              <form onSubmit={submitReview}>
                <div className="field">
                  <label>Decision</label>
                  <select className="select" value={review.decision} onChange={(e) => setReview((r) => ({ ...r, decision: e.target.value }))}>
                    <option value="approve">{t('approve')} (Approved)</option>
                    <option value="investigate">{t('investigate')} (Investigating)</option>
                    <option value="reject">{t('reject')} (Rejected)</option>
                  </select>
                </div>
                <div className="field">
                  <label>Assigned Officer (optional)</label>
                  <input className="input" value={review.assigned_officer} onChange={(e) => setReview((r) => ({ ...r, assigned_officer: e.target.value }))} placeholder="Leave unchanged" />
                </div>
                <div className="field">
                  <label>{t('reviewNotes')}</label>
                  <textarea className="textarea" style={{ minHeight: 90 }} value={review.notes} onChange={(e) => setReview((r) => ({ ...r, notes: e.target.value }))} placeholder="Investigation directions, bank freeze status, FIR reference..." />
                </div>
                <button type="submit" className="btn btn-primary btn-block" disabled={busy === 'review'}>
                  {busy === 'review' ? <span className="spinner" /> : <><ShieldCheck size={16} /> Submit Officer Decision</>}
                </button>
              </form>
              {data.alerts?.length > 0 && (
                <div style={{ marginTop: 18, paddingTop: 14, borderTop: '1px solid #e2e8f0' }}>
                  <div style={{ fontSize: 12, fontWeight: 800, color: '#1d4ed8', marginBottom: 8 }}>Active Alerts ({data.alerts.length})</div>
                  {data.alerts.map((a) => (
                    <div key={a.id} style={{ display: 'flex', gap: 7, alignItems: 'flex-start', marginBottom: 8, fontSize: 12 }}>
                      <span className={`badge badge-${a.severity}`}>{a.severity}</span>
                      <span style={{ color: '#334155' }}>{a.title}</span>
                    </div>
                  ))}
                </div>
              )}
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}
