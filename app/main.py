from fastapi import FastAPI, Depends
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


# --- Админка с защитой ---
admin = Admin(app, engine, authentication_backend=backend)


class UserAdmin(ModelView, model=User):
    column_list = [User.id, User.full_name, User.position, User.email, User.role, User.created_at]
    column_searchable_list = [User.full_name, User.email]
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



class CurrencyAdmin(ModelView, model=Currency):
    column_list = [Currency.code, Currency.name, Currency.symbol]
    # "code" is the primary key; SQLAdmin drops PK/FK columns from forms unless
    # form_include_pk is set, so new currencies could not be created from the UI.
    form_columns = [Currency.code, Currency.name, Currency.symbol]
    form_include_pk = True
    name = "Валюта"
    name_plural = "Валюты"


class CurrencyRateAdmin(ModelView, model=CurrencyRate):
    column_list = [CurrencyRate.id, CurrencyRate.from_currency, CurrencyRate.to_currency, CurrencyRate.rate, CurrencyRate.updated_at]
    name = "Курс валют"
    name_plural = "Курсы валют"


class ClientContactAdmin(ModelView, model=ClientContact):
    column_list = [ClientContact.id, ClientContact.client_id, ClientContact.name, ClientContact.position, ClientContact.email, ClientContact.phone_1]
    name = "Контакт клиента"
    name_plural = "Контакты клиентов"


class ProjectInfluencerAdmin(ModelView, model=ProjectInfluencer):
    column_list = [ProjectInfluencer.id, ProjectInfluencer.project_id, ProjectInfluencer.influencer_id, ProjectInfluencer.fee, ProjectInfluencer.currency_code, ProjectInfluencer.payment_status]
    name = "Инфлюенсер в проекте"
    name_plural = "Инфлюенсеры в проектах"


class ProjectContractorAdmin(ModelView, model=ProjectContractor):
    column_list = [ProjectContractor.id, ProjectContractor.project_id, ProjectContractor.contractor_id, ProjectContractor.fee, ProjectContractor.currency_code, ProjectContractor.payment_status]
    name = "Подрядчик в проекте"
    name_plural = "Подрядчики в проектах"


class BudgetItemAdmin(ModelView, model=BudgetItem):
    column_list = [BudgetItem.id, BudgetItem.project_id, BudgetItem.category, BudgetItem.amount, BudgetItem.currency_code, BudgetItem.payment_status]
    name = "Статья бюджета"
    name_plural = "Статьи бюджета"


class AuditLogAdmin(ModelView, model=AuditLog):
    column_list = [AuditLog.id, AuditLog.user_id, AuditLog.entity_type, AuditLog.entity_id, AuditLog.field_name, AuditLog.changed_at]
    name = "Журнал изменений"
    name_plural = "Журнал изменений"
    can_create = False
    can_edit = False
    can_delete = False


admin.add_view(UserAdmin)
admin.add_view(ClientAdmin)
admin.add_view(InfluencerAdmin)
admin.add_view(ContractorAdmin)
admin.add_view(ProjectAdmin)
admin.add_view(CurrencyAdmin)
admin.add_view(CurrencyRateAdmin)
admin.add_view(ClientContactAdmin)
admin.add_view(ProjectInfluencerAdmin)
admin.add_view(ProjectContractorAdmin)
admin.add_view(BudgetItemAdmin)
admin.add_view(AuditLogAdmin)

# SQLAdmin derives URLs by slugifying the class name ("CurrencyRate" -> "currency-rate").
# Normalize the view identities so the short URLs (/admin/currencyrate/list etc.) work.
_IDENTITY_MAP = {
    "currency-rate": "currencyrate",
    "client-contact": "clientcontact",
    "project-influencer": "projectinfluencer",
    "project-contractor": "projectcontractor",
    "budget-item": "budgetitem",
    "audit-log": "auditlog",
}
for _view in admin.views:
    _view.identity = _IDENTITY_MAP.get(_view.identity, _view.identity)
