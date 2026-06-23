"""Authentication routes — register, login, me."""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.auth.dependencies import get_current_user
from app.auth.jwt import create_access_token, hash_password, verify_password
from app.config import get_settings
from app.database import get_db
from app.models import User, UserConfig
from app.schemas import TokenResponse, UserLogin, UserOut, UserRegister

router = APIRouter(prefix="/api/auth", tags=["auth"])


def _default_config() -> dict:
    """Minimal config scaffold matching desktop app shape."""
    return {
        "profile": {
            "first_name": "",
            "last_name": "",
            "email": "",
            "phone_country_code": "+55",
            "phone": "",
            "city": "",
            "state": "",
            "country": "Brazil",
            "bio": "",
        },
        "search": {
            "job_titles": [],
            "locations": [],
            "remote_only": False,
        },
        "bot": {
            "apply_mode": "review",
            "max_applications_per_day": 15,
            "platforms": ["linkedin"],
        },
        "llm": {
            "provider": "",
            "model": "",
        },
    }


@router.post("/register", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
def register(body: UserRegister, db: Session = Depends(get_db)) -> TokenResponse:
    settings = get_settings()
    if settings.invite_only:
        if not body.invite_code or body.invite_code not in settings.invite_code_list:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Valid invite code required",
            )

    existing = db.scalar(select(User).where(User.email == body.email.lower()))
    if existing:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Email already registered")

    user = User(
        email=body.email.lower(),
        password_hash=hash_password(body.password),
        display_name=body.display_name,
    )
    db.add(user)
    db.flush()

    config = UserConfig(user_id=user.id, config_json=_default_config(), setup_complete=False)
    db.add(config)
    db.commit()
    db.refresh(user)

    token, expires_in = create_access_token(user.id)
    return TokenResponse(access_token=token, expires_in=expires_in)


@router.post("/login", response_model=TokenResponse)
def login(body: UserLogin, db: Session = Depends(get_db)) -> TokenResponse:
    user = db.scalar(select(User).where(User.email == body.email.lower()))
    if not user or not verify_password(body.password, user.password_hash):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid email or password")
    if not user.is_active:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Account disabled")

    token, expires_in = create_access_token(user.id)
    return TokenResponse(access_token=token, expires_in=expires_in)


@router.get("/me", response_model=UserOut)
def me(current_user: User = Depends(get_current_user)) -> User:
    return current_user
