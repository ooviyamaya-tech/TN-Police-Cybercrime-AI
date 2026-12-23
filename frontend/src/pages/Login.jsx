import { useEffect, useState } from 'react'
import { Navigate, useNavigate } from 'react-router-dom'
import { CheckCircle2, Cpu, Fingerprint, Lock, Network, ShieldCheck, User } from 'lucide-react'
import { api } from '../api'
import Crest from '../components/Crest'
import { useAuth } from '../context/AuthContext'
import { useToast } from '../context/ToastContext'

export default function Login() {
  const { user, login } = useAuth()
  const { notify } = useToast()
  const navigate = useNavigate()
  const [username, setUsername] = useState('inspector')
  const [password, setPassword] = useState('Police@2026')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [accounts, setAccounts] = useState([])

  useEffect(() => { api.demoAccounts().then((d) => setAccounts(d.accounts)).catch(() => {}) }, [])

  if (user) return <Navigate to="/dashboard" replace />

  const submit = async (e) => {
    e.preventDefault()
    setError('')
    setLoading(true)
    try {
      const u = await login(username, password)
      notify(`Welcome back, ${u.full_name}`, 'success')
      navigate('/dashboard', { replace: true })
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="login-page">
      <div className="login-hero">
        <div className="brand-lockup">
          <Crest size={52} />
          <div>
            <div className="brand-title">TAMIL NADU POLICE</div>
            <div className="brand-sub">Cyber Crime Investigation Unit · Hackathon 2026</div>
          </div>
        </div>

        <div className="hero-copy">
          <h1>AI-Powered <span>Agentic</span><br />Cybercrime Investigation</h1>
          <p>
            An intelligent investigation console that turns multilingual complaints into actionable intelligence —
            with Gemini forensic analysis, LangGraph agents, NetworkX link maps and suspicious money-trail detection.
          </p>
          <div className="hero-features">
            <div className="hero-feature"><CheckCircle2 size={17} /> Multilingual intake: Tamil, English, Tanglish, Telugu &amp; Hindi</div>
            <div className="hero-feature"><Cpu size={17} /> Autonomous Gemini + LangGraph agent pipeline with audit trail</div>
            <div className="hero-feature"><Network size={17} /> NetworkX correlation of mule accounts, UPI IDs and phone numbers</div>
            <div className="hero-feature"><Fingerprint size={17} /> Risk alerts, officer approval workflow &amp; PDF case reports</div>
          </div>
        </div>

        <div className="hero-footer">
          Fictional demonstration dataset for TN Police Hackathon 2026 · Not an official police system
        </div>
      </div>

      <div className="login-panel">
        <div className="login-card">
          <div style={{ display: 'flex', alignItems: 'center', gap: 10, marginBottom: 18 }}>
            <div style={{ width: 38, height: 38, borderRadius: 10, background: '#eff6ff', display: 'grid', placeItems: 'center', color: '#2563eb' }}>
              <ShieldCheck size={21} />
            </div>
            <div>
              <h2 style={{ margin: 0 }}>Officer Sign In</h2>
              <p className="muted" style={{ margin: 0 }}>Secure access to the investigation console</p>
            </div>
          </div>
          <form onSubmit={submit}>
            <div className="field">
              <label htmlFor="username">Username</label>
              <div className="input-wrap">
                <User size={16} />
                <input id="username" className="input" value={username} onChange={(e) => setUsername(e.target.value)} placeholder="Enter username" autoComplete="username" required />
              </div>
            </div>
            <div className="field">
              <label htmlFor="password">Password</label>
              <div className="input-wrap">
                <Lock size={16} />
                <input id="password" type="password" className="input" value={password} onChange={(e) => setPassword(e.target.value)} placeholder="Enter password" autoComplete="current-password" required />
              </div>
            </div>
            {error && <div className="badge badge-High" style={{ display: 'flex', padding: '8px 12px', marginBottom: 14 }}>{error}</div>}
            <div className="login-actions">
              <span>Authorised personnel only</span>
              <span style={{ display: 'flex', alignItems: 'center', gap: 4 }}><ShieldCheck size={13} /> Encrypted session</span>
            </div>
            <button type="submit" className="btn btn-primary btn-block" disabled={loading}>
              {loading ? <><span className="spinner" /> Authenticating...</> : <><Lock size={16} /> Sign In to Console</>}
            </button>
          </form>

          <div className="demo-box">
            <div className="demo-box-title"><Fingerprint size={14} /> Demo Officer Accounts (click to fill)</div>
            {accounts.map((a) => (
              <button
                type="button"
                key={a.username}
                className="demo-account"
                style={{ width: '100%', background: 'transparent', border: 'none', textAlign: 'left', cursor: 'pointer' }}
                onClick={() => { setUsername(a.username); setPassword(a.password); setError('') }}
              >
                <span><strong>{a.role}</strong><br /><span style={{ color: '#64748b', fontSize: 11 }}>{a.name}</span></span>
                <code>{a.username} / {a.password}</code>
              </button>
            ))}
          </div>
        </div>
      </div>
    </div>
  )
}
