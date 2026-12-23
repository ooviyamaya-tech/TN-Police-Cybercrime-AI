import { BrowserRouter, Navigate, Route, Routes } from 'react-router-dom'
import Layout from './components/Layout'
import { AuthProvider, useAuth } from './context/AuthContext'
import { LanguageProvider } from './context/LanguageContext'
import { ToastProvider } from './context/ToastContext'
import Alerts from './pages/Alerts'
import ComplaintDetail from './pages/ComplaintDetail'
import ComplaintsList from './pages/ComplaintsList'
import Connections from './pages/Connections'
import Dashboard from './pages/Dashboard'
import Login from './pages/Login'
import RegisterComplaint from './pages/RegisterComplaint'
import Reports from './pages/Reports'
import Transactions from './pages/Transactions'

function Protected({ children }) {
  const { user, loading } = useAuth()
  if (loading) return <div className="loading-screen"><div className="spinner" /><div>Loading TN Police Console...</div></div>
  if (!user) return <Navigate to="/login" replace />
  return children
}

export default function App() {
  return (
    <ToastProvider>
      <LanguageProvider>
        <AuthProvider>
          <BrowserRouter>
            <Routes>
              <Route path="/login" element={<Login />} />
              <Route path="/" element={<Protected><Layout /></Protected>}>
                <Route index element={<Navigate to="/dashboard" replace />} />
                <Route path="dashboard" element={<Dashboard />} />
                <Route path="complaints" element={<ComplaintsList />} />
                <Route path="complaints/:caseId" element={<ComplaintDetail />} />
                <Route path="register" element={<RegisterComplaint />} />
                <Route path="connections" element={<Connections />} />
                <Route path="transactions" element={<Transactions />} />
                <Route path="alerts" element={<Alerts />} />
                <Route path="reports" element={<Reports />} />
              </Route>
              <Route path="*" element={<Navigate to="/dashboard" replace />} />
            </Routes>
          </BrowserRouter>
        </AuthProvider>
      </LanguageProvider>
    </ToastProvider>
  )
}
