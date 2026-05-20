import hashlib
import secrets
from datetime import datetime, timedelta, timezone

from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.security import verify_password, get_password_hash, create_access_token
from app.models.user import User, UserRole
from app.models.password_reset_token import PasswordResetToken
from app.schemas.auth import (
    LoginRequest,
    RegisterRequest,
    TokenResponse,
    UserResponse,
)


def authenticate_user(db: Session, email: str, password: str) -> User | None:
    user = db.query(User).filter(User.email == email).first()
    if not user:
        return None
    if not verify_password(password, user.password_hash):
        return None
    return user


def login(db: Session, data: LoginRequest) -> TokenResponse | None:
    user = authenticate_user(db, data.email, data.password)
    if not user:
        return None
    if not user.is_active:
        return None

    access_token = create_access_token(data={
        "user_id": user.id,
        "email": user.email,
        "role": user.role.value,
    })

    return TokenResponse(
        access_token=access_token,
        user=UserResponse.model_validate(user),
    )


def register(db: Session, data: RegisterRequest) -> User:
    from fastapi import HTTPException, status

    existing = db.query(User).filter(User.email == data.email).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="El correo ya está registrado",
        )

    user = User(
        name=data.name,
        email=data.email,
        password_hash=get_password_hash(data.password),
        role=UserRole.CUSTOMER,
        is_active=True,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def _hash_token(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()


def forgot_password(db: Session, email: str) -> None:
    user = db.query(User).filter(User.email == email, User.is_active == True).first()
    if not user:
        return

    raw_token = secrets.token_urlsafe(32)
    token_hash = _hash_token(raw_token)
    expires_at = datetime.now(timezone.utc) + timedelta(minutes=30)

    reset = PasswordResetToken(
        user_id=user.id,
        token_hash=token_hash,
        expires_at=expires_at,
    )
    db.add(reset)
    db.commit()

    if settings.APP_ENV == "development":
        link = f"{settings.FRONTEND_URL}/reset-password?token={raw_token}"
        print(f"\n[DEV] Reset password link for {email}:\n  {link}\n")


def reset_password(db: Session, token: str, new_password: str) -> None:
    from fastapi import HTTPException, status

    token_hash = _hash_token(token)
    reset = (
        db.query(PasswordResetToken)
        .filter(
            PasswordResetToken.token_hash == token_hash,
            PasswordResetToken.used_at == None,
        )
        .first()
    )

    if not reset:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Token inválido o ya usado",
        )

    if reset.expires_at.replace(tzinfo=timezone.utc) < datetime.now(timezone.utc):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="El token ha expirado. Solicita uno nuevo",
        )

    user = db.get(User, reset.user_id)
    if not user or not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Usuario no encontrado o inactivo",
        )

    user.password_hash = get_password_hash(new_password)
    reset.used_at = datetime.now(timezone.utc)
    db.commit()
