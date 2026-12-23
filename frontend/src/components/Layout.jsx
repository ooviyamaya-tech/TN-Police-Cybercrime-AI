import { useEffect, useState } from 'react'
import { NavLink, Outlet, useLocation, useNavigate } from 'react-router-dom'
import {
  Activity, BellRing, FileText, Globe2, LayoutDashboard, LogOut, Menu,
  Network, PlusCircle, ShieldCheck, Wallet, X, FolderOpen,
} from 'lucide-react'
import { api } from '../api'
import { useAuth } from '../context/AuthContext'
import { useLanguage } from '../context/LanguageContext'
import { LANG_NATIVE, LANGUAGES } from '../i18n'
import Crest from './Crest'

export default function Layout() {
  const { user, logout } = useAuth()
  const { lang, setLang, t } = useLanguage()
  const navigate = useNavigate()
  const location = useLocation()
  const [menuOpen, setMenuOpen] = useState(false)
  const [counts, setCounts] = useState({ openAlerts: 0, total_complaints: 0 })
  const [engine, setEngine] = useState('')

  useEffect(() => {
    setMenuOpen(false)
    api.health().then((h) => setEngine(h.ai_engine)).catch(() => {})
    api.stats().then((s) => setCounts({ openAlerts: s.open_alerts, total_complaints: s.total_complaints })).catch(() => {})
  }, [location.pathname])

  const navItems = [
    { to: '/dashboard', label: t('dashboard'), icon: LayoutDashboard },
    { to: '/complaints', label: t('complaints'), icon: FolderOpen, count: counts.total_complaints },
    { to: '/register', label: t('register'), icon: PlusCircle },
    { to: '/connections', label: t('connections'), icon: Network },
    { to: '/transactions', label: t('transactions'), icon: Wallet },
    { to: '/alerts', label: t('alerts'), icon: BellRing, count: counts.openAlerts, alert: true },
    { to: '/reports', label: t('reports'), icon: FileText },
  ]

  const current = navItems.find((item) => location.pathname.startsWith(item.to))
  const initials = (user?.full_name || 'TP').split(' ').filter(Boolean).slice(0, 2).map((x) => x[0]).join('').toUpperCase()

  const handleLogout = () => {
    logout()
    navigate('/login', { replace: true })
  }

  return (
    <div className="shell">
      <div className={`backdrop ${menuOpen ? 'show' : ''}`} onClick={() => setMenuOpen(false)} />
      <aside className={`sidebar ${menuOpen ? 'open' : ''}`}>
        <div className="sidebar-brand">
          <Crest size={40} />
          <div>
            <div className="brand-title">{t('appName')}</div>
            <div className="brand-sub">{t('badge')}</div>
          </div>
        </div>
        <div className="sidebar-tag">Investigation Console</div>
        <nav className="sidebar-nav">
          {navItems.map(({ to, label, icon: Icon, count, alert }) => (
            <NavLink key={to} to={to} className={({ isActive }) => `nav-link ${isActive ? 'active' : ''}`}>
              <Icon size={18} />
              <span>{label}</span>
              {count !== undefined && <span className={`nav-count ${alert ? 'alert' : ''}`}>{count}</span>}
            </NavLink>
          ))}
        </nav>
        <div className="sidebar-footer">
          <div className="sidebar-status"><span className="dot" /> System Online · {engine ? 'AI Active' : 'Loading'}</div>
          <div className="user-chip">
            <div className="avatar">{initials}</div>
            <div style={{ minWidth: 0, flex: 1 }}>
              <div className="user-name">{user?.full_name}</div>
              <div className="user-role">{user?.badge_id}</div>
            </div>
            <button className="btn btn-ghost btn-sm" onClick={handleLogout} title={t('logout')} aria-label={t('logout')}>
              <LogOut size={16} />
            </button>
          </div>
        </div>
      </aside>

      <div className="main">
        <header className="topbar">
          <div className="topbar-left">
            <button className="menu-btn" onClick={() => setMenuOpen((v) => !v)} aria-label="Toggle menu">
              {menuOpen ? <X size={22} /> : <Menu size={22} />}
            </button>
            <div>
              <div className="page-kicker">TN Police Hackathon 2026 · {t('demoData')}</div>
              <div className="page-title-top">{current?.label || t('dashboard')}</div>
            </div>
          </div>
          <div className="topbar-right">
            <span className="engine-pill"><Activity size={13} /> {engine || 'AI Engine'}</span>
            <div className="lang-picker" title="Interface language">
              <Globe2 size={16} />
              <select value={lang} onChange={(e) => setLang(e.target.value)} aria-label="Interface language">
                {LANGUAGES.map((l) => <option key={l} value={l}>{LANG_NATIVE[l]}</option>)}
              </select>
            </div>
            <span className="badge badge-info" style={{ padding: '6px 10px' }}><ShieldCheck size={13} /> {user?.role}</span>
          </div>
        </header>
        <main className="content"><Outlet /></main>
      </div>
    </div>
  )
}
