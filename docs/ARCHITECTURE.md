# Architecture — JobApply Web

## Why hybrid (Netlify + backend host)?

The desktop **JobApply Assistant** (`gui-job-aplication`) is a local-first application:

| Component | Desktop | Netlify alone |
|-----------|---------|---------------|
| UI (dashboard, settings) | Flask serves static JS | ✅ Static SPA |
| REST API | Long-lived Flask | ❌ Needs persistent server |
| SQLite / user data | `~/.autoapply/` | ❌ No local FS |
| Playwright bot | Daemon thread + Chrome | ❌ No browser, 10s timeout |
| LinkedIn login browser | Spawns system Chrome | ❌ Cannot spawn browsers |
| Socket.IO live updates | Flask-SocketIO | ❌ Needs WebSocket server |
| File uploads (CV, experiences) | Local filesystem | ⚠️ Needs object storage (S3/R2) |

**Conclusion:** Netlify hosts only the **React frontend**. The **FastAPI backend** runs on Railway, Render, or Fly.io. The **Playwright bot** will eventually run as a **separate worker container** (not on Netlify, not in the API process).

```
┌──────────────────┐         HTTPS          ┌─────────────────────┐
│  Netlify (CDN)   │ ◄────────────────────► │  FastAPI API        │
│  React SPA       │   JWT Bearer auth      │  Railway / Render   │
└──────────────────┘                        └──────────┬──────────┘
                                                         │
                    ┌────────────────────────────────────┼────────────────────┐
                    │                                    │                    │
                    ▼                                    ▼                    ▼
            ┌───────────────┐                  ┌─────────────────┐   ┌──────────────┐
            │ PostgreSQL    │                  │ Bot Worker      │   │ Object Store │
            │ Supabase /    │                  │ (future)        │   │ (future)     │
            │ Railway PG    │                  │ Playwright+Chrome│   │ S3 / R2      │
            └───────────────┘                  └─────────────────┘   └──────────────┘
```

## Auth model

| Desktop | Web |
|---------|-----|
| Single local API token in `~/.autoapply/.api_token` | Per-user email/password + JWT |
| One user per machine | Multi-tenant: `users`, `user_configs` tables |

Registration defaults to **open**. Set `INVITE_ONLY=true` and `INVITE_CODES=code1,code2` for invite-only (recommended for friends beta).

## Database schema

- **users** — email, password_hash, display_name
- **user_configs** — JSON config per user (mirrors desktop `AppConfig`)
- **refresh_tokens** — optional session revocation (reserved)
- **bot_jobs** — future job queue for worker

SQLite for local dev; PostgreSQL-compatible types (JSONB on PG, JSON on SQLite).

## Bot worker (stub)

`backend/app/services/bot_worker.py` defines the interface. When `BOT_WORKER_ENABLED=false` (default), API returns:

> Bot automation is not available in the cloud deployment yet.

To port the desktop bot:

1. Extract `bot/bot.py` logic into a worker process
2. Store Chrome profiles per user in encrypted object storage or ephemeral volumes
3. Use a job queue (`bot_jobs` table or Redis)
4. API enqueues jobs; worker polls and reports status via WebSocket or polling

## Feature parity roadmap

| Feature | MVP (this repo) | Phase 2 | Phase 3 |
|---------|-----------------|---------|---------|
| Login / register | ✅ | | |
| Dashboard shell + nav | ✅ | | |
| User config API | ✅ stub | Full CRUD | |
| Bot start/stop | Stub | Worker queue | Full Playwright |
| LinkedIn login | ❌ | Remote browser (Browserless?) | |
| Applications list | Placeholder | Port from `routes/applications.py` | |
| Resume generation | ❌ | AI via backend | |
| Real-time feed | ❌ | WebSocket/SSE | |

## Security notes

- JWT secret must be strong in production (`JWT_SECRET`)
- CORS locked to Netlify domain
- Passwords hashed with bcrypt
- LLM API keys should NOT be stored in JWT — store encrypted in `user_configs` or vault
- Rate limiting TODO (mirror desktop token bucket)

## Deployment env vars

### Frontend (Netlify)
- `VITE_API_URL` — e.g. `https://jobapply-api.onrender.com`

### Backend (Railway/Render)
- `DATABASE_URL` — PostgreSQL connection string
- `JWT_SECRET` — random 64+ char string
- `CORS_ORIGINS` — `https://your-app.netlify.app`
- `INVITE_ONLY` — `true` for friends beta
- `INVITE_CODES` — comma-separated codes
