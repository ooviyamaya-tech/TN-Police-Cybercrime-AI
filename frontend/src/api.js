const BASE = (import.meta.env.VITE_API_URL || '').replace(/\/$/, '')
const TOKEN_KEY = 'tn_police_token'

let unauthorizedHandler = null
export const setUnauthorizedHandler = (fn) => { unauthorizedHandler = fn }

export const getToken = () => localStorage.getItem(TOKEN_KEY)
export const setToken = (t) => localStorage.setItem(TOKEN_KEY, t)
export const clearToken = () => localStorage.removeItem(TOKEN_KEY)

async function request(path, { method = 'GET', body, isForm = false } = {}) {
  const headers = {}
  const token = getToken()
  if (token) headers.Authorization = `Bearer ${token}`
  if (body && !isForm) headers['Content-Type'] = 'application/json'

  const res = await fetch(`${BASE}${path}`, {
    method,
    headers,
    body: body ? (isForm ? body : JSON.stringify(body)) : undefined,
  })
  if (res.status === 401) {
    clearToken()
    if (unauthorizedHandler) unauthorizedHandler()
    throw new Error('Session expired. Please sign in again.')
  }
  if (!res.ok) {
    let detail = `Request failed (${res.status})`
    try {
      const data = await res.json()
      detail = data.detail || detail
    } catch { /* non-JSON error */ }
    throw new Error(typeof detail === 'string' ? detail : JSON.stringify(detail))
  }
  return res.json()
}

export async function downloadPdf(path, fallbackName = 'investigation-report.pdf') {
  const headers = {}
  const token = getToken()
  if (token) headers.Authorization = `Bearer ${token}`
  const res = await fetch(`${BASE}${path}`, { method: 'POST', headers })
  if (res.status === 401) {
    clearToken()
    if (unauthorizedHandler) unauthorizedHandler()
    throw new Error('Session expired. Please sign in again.')
  }
  if (!res.ok) throw new Error(`Failed to generate PDF (${res.status})`)
  const disposition = res.headers.get('Content-Disposition') || ''
  const match = disposition.match(/filename="?([^";]+)"?/i)
  const filename = match ? match[1] : fallbackName
  const blob = await res.blob()
  const url = URL.createObjectURL(blob)
  const a = document.createElement('a')
  a.href = url
  a.download = filename
  document.body.appendChild(a)
  a.click()
  a.remove()
  URL.revokeObjectURL(url)
  return filename
}

export const api = {
  login: (username, password) => request('/api/auth/login', { method: 'POST', body: { username, password } }),
  me: () => request('/api/auth/me'),
  demoAccounts: () => request('/api/auth/demo-accounts'),
  health: () => request('/api/health'),
  stats: () => request('/api/investigation/stats'),
  graph: () => request('/api/investigation/graph'),
  connections: () => request('/api/investigation/connections'),
  transactions: () => request('/api/investigation/transactions'),
  complaints: (params = {}) => {
    const qs = new URLSearchParams(Object.entries(params).filter(([, v]) => v && v !== 'All')).toString()
    return request(`/api/complaints${qs ? '?' + qs : ''}`)
  },
  complaint: (caseId) => request(`/api/complaints/${encodeURIComponent(caseId)}`),
  createComplaint: (formData) => request('/api/complaints', { method: 'POST', body: formData, isForm: true }),
  reanalyze: (caseId) => request(`/api/complaints/${encodeURIComponent(caseId)}/analyze`, { method: 'POST' }),
  review: (caseId, body) => request(`/api/complaints/${encodeURIComponent(caseId)}/review`, { method: 'POST', body }),
  alerts: (params = {}) => {
    const qs = new URLSearchParams(Object.entries(params).filter(([, v]) => v && v !== 'All')).toString()
    return request(`/api/alerts${qs ? '?' + qs : ''}`)
  },
  updateAlert: (id, status) => request(`/api/alerts/${id}`, { method: 'PATCH', body: { status } }),
  reports: () => request('/api/reports/history'),
  generateReport: (caseId) => downloadPdf(`/api/reports/generate/${encodeURIComponent(caseId)}`, `${caseId}.pdf`),
  evidenceUrl: (caseId, stored) => `${BASE}/api/complaints/${encodeURIComponent(caseId)}/evidence/${encodeURIComponent(stored)}`,
}
