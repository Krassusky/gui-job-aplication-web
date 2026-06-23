"""User configuration routes — mirrors desktop /api/config."""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.auth.dependencies import get_current_user
from app.database import get_db
from app.models import User, UserConfig
from app.schemas import ConfigOut, ConfigUpdate, SetupStatusOut

router = APIRouter(prefix="/api", tags=["config"])


def _get_or_create_config(db: Session, user: User) -> UserConfig:
    if user.config:
        return user.config
    cfg = UserConfig(user_id=user.id, config_json={}, setup_complete=False)
    db.add(cfg)
    db.commit()
    db.refresh(cfg)
    return cfg


@router.get("/config", response_model=ConfigOut)
def get_config(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)) -> ConfigOut:
    cfg = _get_or_create_config(db, current_user)
    return ConfigOut(config=cfg.config_json or {}, setup_complete=cfg.setup_complete)


@router.put("/config", response_model=ConfigOut)
def update_config(
    body: ConfigUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ConfigOut:
    cfg = _get_or_create_config(db, current_user)
    merged = dict(cfg.config_json or {})
    for key, value in body.config.items():
        if isinstance(merged.get(key), dict) and isinstance(value, dict):
            merged[key] = {**merged[key], **value}
        else:
            merged[key] = value
    cfg.config_json = merged
    db.commit()
    db.refresh(cfg)
    return ConfigOut(config=cfg.config_json, setup_complete=cfg.setup_complete)


@router.get("/setup/status", response_model=SetupStatusOut)
def setup_status(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)) -> SetupStatusOut:
    from app.config import get_settings
    from app.services.bot_worker import BotWorker

    cfg = _get_or_create_config(db, current_user)
    llm = (cfg.config_json or {}).get("llm", {})
    ai_available = bool(llm.get("provider") and llm.get("api_key"))
    return SetupStatusOut(
        is_first_run=not cfg.setup_complete,
        ai_available=ai_available,
        bot_worker_configured=get_settings().bot_worker_enabled,
    )
