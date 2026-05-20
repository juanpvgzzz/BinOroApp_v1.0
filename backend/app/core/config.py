from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    DATABASE_URL: str = "postgresql://user:password@host:5432/binoro"
    SECRET_KEY: str = "change-this-to-a-random-secret-key"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60
    FRONTEND_URL: str = "http://localhost:4200"
    APP_ENV: str = "development"
    INITIAL_ADMIN_EMAIL: str = "admin@binoro.com"
    INITIAL_ADMIN_PASSWORD: str = "123456"
    INITIAL_ADMIN_NAME: str = "Administrador"

    model_config = {"env_file": ".env", "env_file_encoding": "utf-8"}


settings = Settings()
