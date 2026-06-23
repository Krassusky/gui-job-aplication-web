# JobApply Web

Cloud-hosted web version of [JobApply Assistant](../gui-job-aplication) — share with friends via browser login instead of installing the desktop app.

## Honest limitations

**This is not a Netlify-only app.** Netlify serves the React frontend. You also need:

1. **Backend API** (Railway or Render — free tiers available) — auth, config, future bot queue
2. **PostgreSQL** (Supabase free tier or Railway Postgres) — multi-user data
3. **Bot worker** (future, separate VPS/container) — Playwright cannot run on Netlify serverless

The dashboard shell, login, and config API work today. LinkedIn automation remains **desktop-only** until the bot worker is ported.

See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) for the full hybrid design.

## Quick start (local dev)

### Backend

```powershell
cd backend
py -m venv venv
.\venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
uvicorn app.main:app --reload --port 8000
```

### Frontend

```powershell
cd frontend
npm install
copy .env.example .env.local
npm run dev
```

Open http://localhost:5173 — register a user, explore the dashboard.

### Docker Compose (backend + Postgres + frontend)

```powershell
docker compose up --build
```

## Deploy for friends (simplest path)

### 1. Backend → Render (free)

1. Push this repo to GitHub
2. [Render](https://render.com) → New **Web Service** → connect repo
3. Root directory: `backend`
4. Build: `pip install -r requirements.txt`
5. Start: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
6. Add **PostgreSQL** addon (or use Supabase connection string)
7. Environment variables:

   | Variable | Value |
   |----------|-------|
   | `DATABASE_URL` | From Render Postgres or Supabase |
   | `JWT_SECRET` | Random string (64+ chars) |
   | `CORS_ORIGINS` | Your Netlify URL (set after step 2) |
   | `INVITE_ONLY` | `true` |
   | `INVITE_CODES` | e.g. `friend2026` |

8. Note the API URL, e.g. `https://jobapply-api.onrender.com`

### 2. Frontend → Netlify

1. [Netlify](https://netlify.com) → Import from GitHub
2. Base directory: `frontend`
3. Build command: `npm run build`
4. Publish directory: `frontend/dist`
5. Environment variable: `VITE_API_URL=https://jobapply-api.onrender.com`
6. Deploy — share the Netlify URL with friends

### 3. Update CORS

Go back to Render and set `CORS_ORIGINS` to your Netlify URL (`https://something.netlify.app`).

## Auth: registration vs invite-only

- **Default (local):** open registration (`INVITE_ONLY=false`)
- **Recommended for friends beta:** `INVITE_ONLY=true` + share invite codes privately

## Project structure

```
gui-job-aplication-web/
├── frontend/          # Vite + React → Netlify
├── backend/           # FastAPI → Railway/Render
├── docker-compose.yml # Local full stack
└── docs/
    └── ARCHITECTURE.md
```

## API endpoints (MVP)

| Method | Path | Auth | Description |
|--------|------|------|-------------|
| GET | `/api/health` | No | Health check |
| POST | `/api/auth/register` | No | Create account |
| POST | `/api/auth/login` | No | Get JWT |
| GET | `/api/auth/me` | JWT | Current user |
| GET/PUT | `/api/config` | JWT | User config JSON |
| GET | `/api/setup/status` | JWT | First-run / AI status |
| GET | `/api/bot/status` | JWT | Bot stub status |
| POST | `/api/bot/start` | JWT | Bot stub (disabled) |
| POST | `/api/bot/stop` | JWT | Bot stub |

## Tests

```powershell
cd backend
.\venv\Scripts\activate
pytest -v
```

## Related

- Desktop app: `../gui-job-aplication`
- Bot port tracking: see `docs/ARCHITECTURE.md` Phase 3
