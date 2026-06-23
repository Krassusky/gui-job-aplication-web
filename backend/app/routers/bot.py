"""Bot control routes — stub until Playwright worker is deployed."""

from __future__ import annotations

from fastapi import APIRouter, Depends

from app.auth.dependencies import get_current_user
from app.config import get_settings
from app.models import User
from app.schemas import BotStatusOut
from app.services.bot_worker import BotWorker

router = APIRouter(prefix="/api/bot", tags=["bot"])


@router.get("/status", response_model=BotStatusOut)
def bot_status(current_user: User = Depends(get_current_user)) -> BotStatusOut:
    return BotWorker.get_status(user_id=current_user.id)


@router.post("/start", response_model=BotStatusOut)
def bot_start(current_user: User = Depends(get_current_user)) -> BotStatusOut:
    return BotWorker.start(user_id=current_user.id)


@router.post("/stop", response_model=BotStatusOut)
def bot_stop(current_user: User = Depends(get_current_user)) -> BotStatusOut:
    return BotWorker.stop(user_id=current_user.id)
