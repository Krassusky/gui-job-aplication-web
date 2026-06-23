import { NavLink, Outlet } from 'react-router-dom'
import { useAuth } from '../context/AuthContext'
import { getLocale, setLocale, t } from '../i18n'

const NAV_ITEMS = [
  { to: '/dashboard', key: 'nav.dashboard' },
  { to: '/workflow', key: 'nav.workflow' },
  { to: '/applications', key: 'nav.applications' },
  { to: '/profile', key: 'nav.profile' },
  { to: '/settings', key: 'nav.settings' },
  { to: '/analytics', key: 'nav.analytics' },
  { to: '/resumes', key: 'nav.resumes' },
]

export function Layout() {
  const { user, logout } = useAuth()
  const locale = getLocale()

  return (
    <div className="app-shell">
      <header className="topbar">
        <div className="brand">
          Job<span>Apply</span> Web
        </div>
        <div className="topbar-actions">
          <select
            aria-label="Language"
            value={locale}
            onChange={(e) => {
              setLocale(e.target.value as 'en' | 'pt')
              window.location.reload()
            }}
          >
            <option value="pt">PT-BR</option>
            <option value="en">EN</option>
          </select>
          <span className="user-email">{user?.email}</span>
          <button type="button" className="btn btn-ghost" onClick={logout}>
            {t('auth.logout')}
          </button>
        </div>
      </header>

      <nav className="navbar" aria-label="Main navigation">
        <ul className="nav-tabs" role="tablist">
          {NAV_ITEMS.map((item) => (
            <li key={item.to} role="presentation">
              <NavLink
                to={item.to}
                role="tab"
                className={({ isActive }) => (isActive ? 'active' : undefined)}
              >
                {t(item.key)}
              </NavLink>
            </li>
          ))}
        </ul>
      </nav>

      <main className="main-content">
        <Outlet />
      </main>
    </div>
  )
}
