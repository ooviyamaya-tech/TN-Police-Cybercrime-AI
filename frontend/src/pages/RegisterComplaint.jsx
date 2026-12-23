import { useRef, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { Cpu, FileImage, FlaskConical, Paperclip, Send, Sparkles, UploadCloud, X } from 'lucide-react'
import { api } from '../api'
import { useLanguage } from '../context/LanguageContext'
import { useToast } from '../context/ToastContext'
import { LANG_NATIVE, LANGUAGES, SAMPLE_COMPLAINTS } from '../i18n'

const DISTRICTS = ['Chennai', 'Coimbatore', 'Madurai', 'Salem', 'Tiruchirappalli', 'Vellore', 'Erode', 'Thanjavur', 'Tirunelveli', 'Hosur', 'Other']
const CATEGORIES = ['Auto-Detect', 'UPI / Payment Fraud', 'Investment / Trading Scam', 'Phishing / Fake KYC', 'Job / Task Scam', 'Impersonation / Social Engineering', 'Cyberstalking / Harassment', 'Fake E-Commerce / Delivery Fraud', 'Ransomware / Malware', 'Other Cybercrime']

export default function RegisterComplaint() {
  const { t } = useLanguage()
  const { notify } = useToast()
  const navigate = useNavigate()
  const fileRef = useRef(null)
  const [form, setForm] = useState({
    complainant_name: '', complainant_phone: '', complainant_email: '',
    district: 'Chennai', language: 'English', category: 'Auto-Detect',
    amount_loss: '', title: '', description: '', run_ai: true,
  })
  const [files, setFiles] = useState([])
  const [drag, setDrag] = useState(false)
  const [submitting, setSubmitting] = useState(false)

  const set = (key, value) => setForm((f) => ({ ...f, [key]: value }))

  const addFiles = (list) => {
    const incoming = Array.from(list || []).filter((f) => f.size <= 10 * 1024 * 1024)
    setFiles((prev) => [...prev, ...incoming].slice(0, 8))
    if (incoming.length !== (list?.length || 0)) notify('Some files exceeded the 10 MB limit', 'error')
  }

  const loadSample = () => {
    const sample = SAMPLE_COMPLAINTS[form.language] || SAMPLE_COMPLAINTS.English
    setForm((f) => ({
      ...f,
      title: sample.title,
      description: sample.description,
      amount_loss: String(sample.amount_loss),
      district: sample.district,
      complainant_name: f.complainant_name || 'Sample Complainant (Fictional)',
      complainant_phone: f.complainant_phone || '9840012345',
    }))
    notify(`Loaded fictional ${form.language} sample complaint`, 'success')
  }

  const submit = async (e) => {
    e.preventDefault()
    setSubmitting(true)
    try {
      const fd = new FormData()
      Object.entries(form).forEach(([k, v]) => fd.append(k, k === 'run_ai' ? String(v) : String(v ?? '')))
      files.forEach((f) => fd.append('files', f))
      const data = await api.createComplaint(fd)
      notify(`${data.complaint.case_id} registered · ${data.complaint.risk_level} risk · ${data.complaint.ai_analysis?.engine || 'AI'}`, 'success')
      navigate(`/complaints/${data.complaint.case_id}`)
    } catch (err) {
      notify(err.message, 'error')
    } finally {
      setSubmitting(false)
    }
  }

  return (
    <div>
      <div className="page-head">
        <div>
          <h1>{t('registerTitle')}</h1>
          <p>{t('registerDesc')}</p>
        </div>
        <button type="button" className="btn btn-outline" onClick={loadSample}><FlaskConical size={16} /> {t('loadSample')}</button>
      </div>

      <form onSubmit={submit}>
        <div className="grid two-col" style={{ alignItems: 'start' }}>
          <div className="stack">
            <div className="card">
              <div className="card-head"><h2><FileImage size={17} /> {t('caseDetails')}</h2>
                <div style={{ display: 'flex', gap: 6 }}>
                  {LANGUAGES.map((l) => (
                    <button type="button" key={l} className={`chip ${form.language === l ? 'active' : ''}`} onClick={() => set('language', l)} style={{ padding: '4px 9px', fontSize: 11 }}>
                      {LANG_NATIVE[l]}
                    </button>
                  ))}
                </div>
              </div>
              <div className="card-body">
                <div className="form-grid">
                  <div className="field">
                    <label>{t('complainantName')} *</label>
                    <input className="input" required value={form.complainant_name} onChange={(e) => set('complainant_name', e.target.value)} placeholder="Full name" />
                  </div>
                  <div className="field">
                    <label>{t('complainantPhone')}</label>
                    <input className="input" value={form.complainant_phone} onChange={(e) => set('complainant_phone', e.target.value)} placeholder="10-digit mobile" />
                  </div>
                  <div className="field">
                    <label>{t('complainantEmail')}</label>
                    <input className="input" type="email" value={form.complainant_email} onChange={(e) => set('complainant_email', e.target.value)} placeholder="name@example.com" />
                  </div>
                  <div className="field">
                    <label>{t('district')}</label>
                    <select className="select" value={form.district} onChange={(e) => set('district', e.target.value)}>
                      {DISTRICTS.map((d) => <option key={d}>{d}</option>)}
                    </select>
                  </div>
                  <div className="field">
                    <label>{t('language')} of Complaint</label>
                    <select className="select" value={form.language} onChange={(e) => set('language', e.target.value)}>
                      {LANGUAGES.map((l) => <option key={l} value={l}>{LANG_NATIVE[l]}</option>)}
                    </select>
                  </div>
                  <div className="field">
                    <label>{t('amountLoss')}</label>
                    <input className="input" type="number" min="0" step="0.01" value={form.amount_loss} onChange={(e) => set('amount_loss', e.target.value)} placeholder="0" />
                  </div>
                  <div className="field full">
                    <label>{t('complaintTitle')} *</label>
                    <input className="input" required value={form.title} onChange={(e) => set('title', e.target.value)} placeholder="Short summary of the incident" />
                  </div>
                  <div className="field full">
                    <label>{t('category')}</label>
                    <select className="select" value={form.category} onChange={(e) => set('category', e.target.value)}>
                      {CATEGORIES.map((c) => <option key={c}>{c}</option>)}
                    </select>
                  </div>
                  <div className="field full">
                    <label>{t('complaintDescription')} *</label>
                    <textarea className="textarea" required value={form.description} onChange={(e) => set('description', e.target.value)} placeholder="Describe what happened. Include UPI IDs, phone numbers, account numbers, transaction references or suspicious links if available..." rows={7} />
                    <div style={{ fontSize: 11.5, color: '#64748b', marginTop: 5 }}>
                      Tip: Mention phone numbers, UPI IDs, account numbers or txn refs so NetworkX can link related complaints.
                    </div>
                  </div>
                </div>
              </div>
            </div>

            <div className="card">
              <div className="card-head"><h2><Paperclip size={17} /> {t('evidence')}</h2></div>
              <div className="card-body">
                <div
                  className={`upload-zone ${drag ? 'drag' : ''}`}
                  onDragOver={(e) => { e.preventDefault(); setDrag(true) }}
                  onDragLeave={() => setDrag(false)}
                  onDrop={(e) => { e.preventDefault(); setDrag(false); addFiles(e.dataTransfer.files) }}
                  onClick={() => fileRef.current?.click()}
                  style={{ cursor: 'pointer' }}
                >
                  <UploadCloud size={32} />
                  <p>{t('evidence')}</p>
                  <span>{t('evidenceHint')} · Click or drag &amp; drop</span>
                  <input ref={fileRef} type="file" multiple accept="image/*,.pdf,.txt" hidden onChange={(e) => addFiles(e.target.files)} />
                </div>
                {files.length > 0 && (
                  <div className="file-list">
                    {files.map((f, i) => (
                      <span className="file-pill" key={i}>
                        <Paperclip size={12} /> {f.name} ({(f.size / 1024).toFixed(0)} KB)
                        <button type="button" style={{ border: 'none', background: 'none', color: '#1d4ed8', padding: 0, display: 'flex' }} onClick={() => setFiles((p) => p.filter((_, idx) => idx !== i))} aria-label="Remove file"><X size={13} /></button>
                      </span>
                    ))}
                  </div>
                )}
              </div>
            </div>
          </div>

          <div className="card" style={{ position: 'sticky', top: 82 }}>
            <div className="card-head"><h2><Cpu size={17} /> AI Agent Pipeline</h2></div>
            <div className="card-body">
              <div className="trace-list" style={{ marginBottom: 18 }}>
                {[
                  ['1', 'Intake Agent', 'Language detection, metadata & evidence preservation'],
                  ['2', 'Gemini Analysis Agent', 'Forensic NLP, category, risk score & entity extraction'],
                  ['3', 'NetworkX Correlation Agent', 'Cross-case phone / UPI / account matching'],
                  ['4', 'Alerting Agent', 'High / Medium / Low alerts & risk escalation'],
                  ['5', 'Review Orchestrator', 'Officer approval queue & audit trail'],
                ].map(([n, title, desc]) => (
                  <div className="trace-step" key={n}>
                    <div className="trace-num">{n}</div>
                    <div><div className="trace-title">{title}</div><div className="trace-desc">{desc}</div></div>
                  </div>
                ))}
              </div>
              <label className="checkbox-row" style={{ marginBottom: 16 }}>
                <input type="checkbox" checked={form.run_ai} onChange={(e) => set('run_ai', e.target.checked)} />
                <span><Sparkles size={14} style={{ verticalAlign: -2, color: '#2563eb' }} /> {t('runAi')}</span>
              </label>
              <button type="submit" className="btn btn-primary btn-block" disabled={submitting}>
                {submitting ? <><span className="spinner" /> Agents investigating...</> : <><Send size={16} /> {t('submitComplaint')}</>}
              </button>
              <p style={{ fontSize: 11.5, color: '#64748b', textAlign: 'center', margin: '12px 0 0' }}>
                All demonstration complaints and identities are fictional.
              </p>
            </div>
          </div>
        </div>
      </form>
    </div>
  )
}
