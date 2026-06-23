import { FormEvent, useState } from 'react'
import { Link, Navigate } from 'react-router-dom'
import { ApiError } from '../api/client'
import { useAuth } from '../context/AuthContext'
import { t } from '../i18n'

export function RegisterPage() {
  const { register, token } = useAuth()
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [displayName, setDisplayName] = useState('')
  const [inviteCode, setInviteCode] = useState('')
  const [error, setError] = useState('')
  const [submitting, setSubmitting] = useState(false)

  if (token) return <Navigate to="/dashboard" replace />

  async function handleSubmit(e: FormEvent) {
    e.preventDefault()
    setError('')
    setSubmitting(true)
    try {
      await register(email, password, displayName || undefined, inviteCode || undefined)
    } catch (err) {
      const msg = err instanceof ApiError ? String(err.message) : t('auth.error_generic')
      setError(msg)
    } finally {
      setSubmitting(false)
    }
  }

  return (
    <div className="auth-page">
      <div className="auth-card">
        <h1 className="brand-title">
          Job<span>Apply</span> Web
        </h1>
        <h2>{t('auth.register_title')}</h2>
        <form onSubmit={handleSubmit}>
          <label>
            {t('auth.display_name')}
            <input type="text" value={displayName} onChange={(e) => setDisplayName(e.target.value)} autoComplete="name" />
          </label>
          <label>
            {t('auth.email')}
            <input type="email" value={email} onChange={(e) => setEmail(e.target.value)} required autoComplete="email" />
          </label>
          <label>
            {t('auth.password')}
            <input type="password" value={password} onChange={(e) => setPassword(e.target.value)} required minLength={8} autoComplete="new-password" />
          </label>
          <label>
            {t('auth.invite_code')} <span className="hint">(optional if invite-only disabled)</span>
            <input type="text" value={inviteCode} onChange={(e) => setInviteCode(e.target.value)} autoComplete="off" />
          </label>
          {error && <p className="error" role="alert">{error}</p>}
          <button type="submit" className="btn btn-primary" disabled={submitting}>
            {submitting ? t('common.loading') : t('auth.register_button')}
          </button>
        </form>
        <p className="auth-switch">
          {t('auth.has_account')}{' '}
          <Link to="/login">{t('auth.login_link')}</Link>
        </p>
      </div>
    </div>
  )
}
