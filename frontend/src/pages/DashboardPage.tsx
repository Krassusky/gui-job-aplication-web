import { useEffect, useState } from 'react'
import { useAuth } from '../context/AuthContext'
import { api, type BotStatus, type SetupStatus } from '../api/client'
import { t } from '../i18n'

export function DashboardPage() {
  const { user, token } = useAuth()
  const [bot, setBot] = useState<BotStatus | null>(null)
  const [setup, setSetup] = useState<SetupStatus | null>(null)
  const [busy, setBusy] = useState(false)

  useEffect(() => {
    if (!token) return
    Promise.all([api.botStatus(token), api.setupStatus(token)])
      .then(([b, s]) => {
        setBot(b)
        setSetup(s)
      })
      .catch(console.error)
  }, [token])

  async function toggleBot() {
    if (!token || !bot) return
    setBusy(true)
    try {
      const next = bot.running ? await api.botStop(token) : await api.botStart(token)
      setBot(next)
    } finally {
      setBusy(false)
    }
  }

  const name = user?.display_name || user?.email?.split('@')[0] || ''

  return (
    <section className="screen">
      <h2>{t('dashboard.welcome', { name })}</h2>

      {setup?.is_first_run && (
        <div className="alert alert-info">{t('dashboard.setup_incomplete')}</div>
      )}

      <div className="card-grid">
        <article className="card">
          <h3>{t('dashboard.bot_status')}</h3>
          <p className={`status-badge ${bot?.running ? 'running' : 'idle'}`}>
            {bot?.running ? t('dashboard.bot_running') : t('dashboard.bot_idle')}
          </p>
          {!bot?.cloud_ready && (
            <p className="text-dim">{t('dashboard.bot_cloud_stub')}</p>
          )}
          {bot?.message && bot.cloud_ready && <p className="text-dim">{bot.message}</p>}
          <button
            type="button"
            className="btn btn-primary"
            onClick={toggleBot}
            disabled={busy || !bot?.cloud_ready}
          >
            {bot?.running ? t('dashboard.stop_bot') : t('dashboard.start_bot')}
          </button>
        </article>

        <article className="card">
          <h3>{t('nav.settings')}</h3>
          <p>{setup?.ai_available ? 'AI configured' : t('dashboard.ai_not_configured')}</p>
          <p className="text-dim">{t('common.coming_soon')}</p>
        </article>
      </div>
    </section>
  )
}

export function PlaceholderPage({ titleKey }: { titleKey: string }) {
  return (
    <section className="screen">
      <h2>{t(titleKey)}</h2>
      <p className="text-dim">{t('common.coming_soon')}</p>
    </section>
  )
}
