from fastapi import FastAPI, Depends, Request
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from starlette.middleware.sessions import SessionMiddleware
from sqlalchemy import text
from sqladmin import Admin, ModelView
from app.config import settings
from app.database import engine, Base, get_db
from app.admin.auth import backend
from app.models import (
    User, Currency, CurrencyRate,
    Client, ClientContact,
    Influencer, Representative,
    Contractor,
    Project, ProjectInfluencer, ProjectContractor, BudgetItem,
    AuditLog,
)

app = FastAPI(title=settings.APP_NAME)
app.add_middleware(SessionMiddleware, secret_key=settings.SECRET_KEY)
templates = Jinja2Templates(directory="templates")


async def init_db():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


@app.on_event("startup")
async def startup():
    await init_db()


@app.get("/")
def read_root():
    return {"message": "CRM Event Agency работает!", "version": "1.0"}


@app.get("/tables")
async def list_tables(db=Depends(get_db)):
    result = await db.execute(text("SELECT name FROM sqlite_master WHERE type='table'"))
    tables = [row[0] for row in result.fetchall()]
    return {"tables": tables}


# --- Страница входа ---
@app.get("/admin/login")
async def admin_login(request: Request):
    return templates.TemplateResponse("login.html", {"request": request, "error": False})


@app.post("/admin/login")
async def admin_login_post(request: Request):
    ok = await backend.login(request)
    if ok:
        return RedirectResponse("/admin")
    return templates.TemplateResponse("login.html", {"request": request, "error": True})


@app.get("/admin/logout")
async def admin_logout(request: Request):
    await backend.logout(request)
    return RedirectResponse("/admin/login")


# --- Админка с защитой ---
admin = Admin(app, engine, authentication_backend=backend, secret_key=settings.SECRET_KEY)


class UserAdmin(ModelView, model=User):
    column_list = [User.id, User.email, User.role, User.created_at]
    column_searchable_list = [User.email]
    name = "Пользователь"
    name_plural = "Пользователи"


class ClientAdmin(ModelView, model=Client):
    column_list = [Client.id, Client.name, Client.industry, Client.status, Client.created_at]
    column_searchable_list = [Client.name]
    name = "Клиент"
    name_plural = "Клиенты"


class InfluencerAdmin(ModelView, model=Influencer):
    column_list = [Influencer.id, Influencer.name, Influencer.niche, Influencer.rating, Influencer.created_at]
    column_searchable_list = [Influencer.name]
    name = "Инфлюенсер"
    name_plural = "Инфлюенсеры"


class ContractorAdmin(ModelView, model=Contractor):
    column_list = [Contractor.id, Contractor.name, Contractor.type, Contractor.created_at]
    column_searchable_list = [Contractor.name]
    name = "Подрядчик"
    name_plural = "Подрядчики"


class ProjectAdmin(ModelView, model=Project):
    column_list = [Project.id, Project.name, Project.status, Project.budget_total, Project.created_at]
    column_searchable_list = [Project.name]
    name = "Проект"
    name_plural = "Проекты"


admin.add_view(UserAdmin)
admin.add_view(ClientAdmin)
admin.add_view(InfluencerAdmin)
admin.add_view(ContractorAdmin)
admin.add_view(ProjectAdmin)
