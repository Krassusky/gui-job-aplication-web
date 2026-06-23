import { Navigate, Outlet } from 'react-router-dom'
import { useAuth } from '../context/AuthContext'
import { t } from '../i18n'

export function ProtectedRoute() {
  const { token, loading } = useAuth()
  if (loading) return <p className="loading">{t('common.loading')}</p>
  if (!token) return <Navigate to="/login" replace />
  return <Outlet />
}
