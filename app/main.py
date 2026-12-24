from fastapi import FastAPI
from app.config import settings
from sqladmin import Admin
from app.database import engine, Base

# Создаем таблицы в базе при запуске
import asyncio
async def init_db():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

app = FastAPI(title=settings.APP_NAME)

# Простая проверка, что все работает
@app.get("/")
def read_root():
    return {"message": "CRM Event Agency работает!", "version": "1.0"}

# Запуск инициализации БД при старте
@app.on_event("startup")
async def startup():
    await init_db()
