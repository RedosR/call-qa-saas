from fastapi import APIRouter, Depends, HTTPException
from jose import JWTError, jwt
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps.auth import get_current_user
from app.config import settings
from app.infrastructure.db.session import get_db
from app.infrastructure.security.auth import create_access_token, create_refresh_token, verify_password
from app.models.entities import User
from app.models.enums import ROLE_LABELS
from app.schemas.auth import LoginRequest, MeResponse, RefreshRequest, TokenPairResponse

router = APIRouter()


@router.post("/login", response_model=TokenPairResponse, summary="Вход пользователя")
def login(payload: LoginRequest, db: Session = Depends(get_db)):
    user = db.execute(select(User).where(User.email == payload.email)).scalar_one_or_none()
    if not user or not verify_password(payload.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="Неверный email или пароль.")
    return TokenPairResponse(
        access_token=create_access_token(str(user.id)),
        refresh_token=create_refresh_token(str(user.id)),
    )


@router.post("/refresh", response_model=TokenPairResponse, summary="Обновление токенов")
def refresh(payload: RefreshRequest):
    try:
        data = jwt.decode(payload.refresh_token, settings.jwt_secret_key, algorithms=[settings.jwt_algorithm])
        if data.get("type") != "refresh":
            raise HTTPException(status_code=401, detail="Некорректный refresh token.")
        user_id = data.get("sub")
    except JWTError as exc:
        raise HTTPException(status_code=401, detail="Некорректный refresh token.") from exc
    return TokenPairResponse(
        access_token=create_access_token(user_id),
        refresh_token=create_refresh_token(user_id),
    )


@router.get("/me", response_model=MeResponse, summary="Профиль текущего пользователя")
def me(current: User = Depends(get_current_user)):
    return MeResponse(
        id=str(current.id),
        email=current.email,
        full_name=current.full_name,
        role_code=current.role.code.value,
        role_label=ROLE_LABELS[current.role.code],
        team_name=current.team.name if current.team else None,
    )
