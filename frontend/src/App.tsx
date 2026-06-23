import { BrowserRouter, Navigate, Route, Routes } from 'react-router-dom'
import { AuthProvider } from './context/AuthContext'
import { Layout } from './components/Layout'
import { ProtectedRoute } from './components/ProtectedRoute'
import { DashboardPage, PlaceholderPage } from './pages/DashboardPage'
import { LoginPage } from './pages/LoginPage'
import { RegisterPage } from './pages/RegisterPage'

export default function App() {
  return (
    <AuthProvider>
      <BrowserRouter>
        <Routes>
          <Route path="/login" element={<LoginPage />} />
          <Route path="/register" element={<RegisterPage />} />
          <Route element={<ProtectedRoute />}>
            <Route element={<Layout />}>
              <Route path="/dashboard" element={<DashboardPage />} />
              <Route path="/workflow" element={<PlaceholderPage titleKey="nav.workflow" />} />
              <Route path="/applications" element={<PlaceholderPage titleKey="nav.applications" />} />
              <Route path="/profile" element={<PlaceholderPage titleKey="nav.profile" />} />
              <Route path="/settings" element={<PlaceholderPage titleKey="nav.settings" />} />
              <Route path="/analytics" element={<PlaceholderPage titleKey="nav.analytics" />} />
              <Route path="/resumes" element={<PlaceholderPage titleKey="nav.resumes" />} />
            </Route>
          </Route>
          <Route path="*" element={<Navigate to="/dashboard" replace />} />
        </Routes>
      </BrowserRouter>
    </AuthProvider>
  )
}
