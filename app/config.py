from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    DATABASE_URL: str = "sqlite+aiosqlite:///./crm.db" # Пока используем простую базу для теста
    APP_NAME: str = "CRM Event Agency"
    DEBUG: bool = True
    SECRET_KEY: str = "super-secret-key-for-now"

settings = Settings()
