"""
BotWorker stub — Playwright automation runs in a separate long-lived process.

The desktop app runs bot/bot.py in a daemon thread with local Chrome + filesystem.
That CANNOT run on Netlify serverless functions (timeout, no browser, no persistent FS).

Future architecture:
  ┌─────────────┐     REST/WS      ┌──────────────┐     queue     ┌─────────────┐
  │ Netlify SPA │ ◄──────────────► │ FastAPI API  │ ◄────────────► │ Bot Worker  │
  └─────────────┘                  └──────────────┘                │ (Railway/   │
                                                                    │  Fly.io VPS)│
                                                                    └─────────────┘
                                                                         │
                                                                         ▼
                                                                   Playwright +
                                                                   Chrome profile
                                                                   per user (S3?)
"""

from __future__ import annotations

from app.config import get_settings
from app.schemas import BotStatusOut

_STUB_MESSAGE = (
    "Bot automation is not available in the cloud deployment yet. "
    "Playwright requires a dedicated worker container — see docs/ARCHITECTURE.md."
)


class BotWorker:
    """Interface for bot lifecycle. Replace stub with queue + worker when ready."""

    _running_users: set[str] = set()

    @classmethod
    def get_status(cls, user_id: str) -> BotStatusOut:
        settings = get_settings()
        cloud_ready = settings.bot_worker_enabled
        running = user_id in cls._running_users and cloud_ready
        return BotStatusOut(
            running=running,
            state="idle" if not running else "running",
            message=_STUB_MESSAGE if not cloud_ready else "Worker connected (stub)",
            ai_available=False,
            cloud_ready=cloud_ready,
        )

    @classmethod
    def start(cls, user_id: str) -> BotStatusOut:
        settings = get_settings()
        if not settings.bot_worker_enabled:
            return cls.get_status(user_id)
        cls._running_users.add(user_id)
        return cls.get_status(user_id)

    @classmethod
    def stop(cls, user_id: str) -> BotStatusOut:
        cls._running_users.discard(user_id)
        return cls.get_status(user_id)
