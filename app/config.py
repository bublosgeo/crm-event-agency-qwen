from pydantic_settings import BaseSettings
from typing import List


class Settings(BaseSettings):
    DATABASE_URL: str = "sqlite+aiosqlite:///./crm.db"
    DATABASE_URL_SYNC: str = "sqlite:///./crm.db"
    APP_NAME: str = "CRM Event Agency"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = True
    SECRET_KEY: str = "super-secret-key-for-now"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 1440
    CORS_ORIGINS: List[str] = ["http://localhost:3000", "http://localhost:8000"]

    # Доступ к админке (замените в продакшене!)
    ADMIN_USERNAME: str = "admin"
    ADMIN_PASSWORD: str = "ChangeMe123!"


settings = Settings()
