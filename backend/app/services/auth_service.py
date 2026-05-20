from sqlalchemy.orm import Session

from app.core.security import verify_password, create_access_token
from app.models.user import User
from app.schemas.auth import LoginRequest, TokenResponse, UserResponse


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
