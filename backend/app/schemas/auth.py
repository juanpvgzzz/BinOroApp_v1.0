from pydantic import BaseModel, EmailStr, Field

from app.models.user import UserRole


class LoginRequest(BaseModel):
    email: str
    password: str


class RegisterRequest(BaseModel):
    name: str = Field(min_length=1, max_length=255)
    email: EmailStr = Field(max_length=255)
    password: str = Field(min_length=6, max_length=128)


class RegisterResponse(BaseModel):
    message: str = "Cuenta creada correctamente"
    user: "UserResponse"


class ForgotPasswordRequest(BaseModel):
    email: EmailStr


class ForgotPasswordResponse(BaseModel):
    message: str = "Si el correo existe, recibirás instrucciones para recuperar tu cuenta"


class ResetPasswordRequest(BaseModel):
    token: str
    password: str = Field(min_length=6, max_length=128)


class ResetPasswordResponse(BaseModel):
    message: str = "Contraseña actualizada correctamente"


class UserResponse(BaseModel):
    id: int
    name: str
    email: str
    role: UserRole
    avatar_url: str | None = None

    model_config = {"from_attributes": True}


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse
