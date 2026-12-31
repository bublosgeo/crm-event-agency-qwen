from fastapi import FastAPI, Depends
from fastapi.templating import Jinja2Templates
from starlette.middleware.sessions import SessionMiddleware
from sqlalchemy import text
from sqladmin import Admin, ModelView
from wtforms import SelectField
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


# --- Админка (встроенная форма входа SQLAdmin) ---
admin = Admin(app, engine, authentication_backend=backend)


# --- Общие choices ---
ROLE_CHOICES = [
    ("Admin", "Администратор"),
    ("Principal", "Владелец"),
    ("Manager", "Менеджер"),
    ("Viewer", "Наблюдатель"),
]

CLIENT_STATUS_CHOICES = [
    ("lead", "Лид"),
    ("active", "Активный"),
    ("archived", "Архив"),
]

CLIENT_ENTITY_CHOICES = [
    ("legal_ru", "Юрлицо РФ"),
    ("legal_intl", "Иностранное юрлицо"),
    ("individual", "Физлицо"),
]

INFLUENCER_ENTITY_CHOICES = [
    ("individual_ru", "Физлицо РФ"),
    ("self_employed", "Самозанятый"),
    ("legal_ru", "ИП/Юрлицо РФ"),
    ("legal_intl", "Иностранное юрлицо"),
]

CONTRACTOR_TYPE_CHOICES = [
    ("venue", "Площадка"),
    ("equipment", "Оборудование"),
    ("catering", "Кейтеринг"),
    ("other", "Другое"),
]

PROJECT_STATUS_CHOICES = [
    ("lead", "Лид"),
    ("briefing", "Брифинг"),
    ("budget_approval", "Согласование бюджета"),
    ("contract_signed", "Договор подписан"),
    ("preparation", "Подготовка"),
    ("event_done", "Мероприятие проведено"),
    ("reporting", "Отчетность"),
    ("closed", "Закрыт"),
]

INVOICE_STATUS_CHOICES = [
    ("not_requested", "Не запрашивался"),
    ("requested", "Запрошен"),
    ("issued", "Выставлен"),
    ("paid", "Оплачен"),
]

PAYMENT_STATUS_CHOICES = [
    ("unpaid", "Не оплачено"),
    ("partial", "Частично"),
    ("paid", "Оплачено"),
    ("acts_signed", "Акты подписаны"),
]

RELATIONSHIP_TYPE_CHOICES = [
    ("manager", "Менеджер"),
    ("agent", "Агент"),
    ("agency", "Агентство"),
]

CURRENCY_CHOICES = [
    ("RUB", "RUB (₽)"),
    ("USD", "USD ($)"),
    ("EUR", "EUR (€)"),
    ("AED", "AED (د.إ)"),
    ("CNY", "CNY (¥)"),
]


# --- Пользователи ---
class UserAdmin(ModelView, model=User):
    column_list = [User.id, User.full_name, User.position, User.email, User.role, User.created_at]
    column_searchable_list = [User.full_name, User.email]
    form_overrides = {
        "role": SelectField,
    }
    form_args = {
        "role": {"choices": ROLE_CHOICES},
    }
    name = "Пользователь"
    name_plural = "Пользователи"


# --- Валюты ---
class CurrencyAdmin(ModelView, model=Currency):
    column_list = [Currency.code, Currency.name, Currency.symbol]
    column_searchable_list = [Currency.code, Currency.name]
    name = "Валюта"
    name_plural = "Валюты"


# --- Курсы валют ---
class CurrencyRateAdmin(ModelView, model=CurrencyRate):
    column_list = [CurrencyRate.id, CurrencyRate.from_currency, CurrencyRate.to_currency,
                   CurrencyRate.rate, CurrencyRate.updated_at]
    form_include_pk = True
    form_excluded_columns = [CurrencyRate.id, CurrencyRate.updated_by]
    form_overrides = {
        "from_currency": SelectField,
        "to_currency": SelectField,
    }
    form_args = {
        "from_currency": {"choices": CURRENCY_CHOICES},
        "to_currency": {"choices": CURRENCY_CHOICES},
    }
    name = "Курс валют"
    name_plural = "Курсы валют"


# --- Клиенты ---
class ClientAdmin(ModelView, model=Client):
    column_list = [Client.id, Client.name, Client.industry, Client.country,
                   Client.status, Client.created_at]
    column_searchable_list = [Client.name]
    form_include_pk = True
    form_excluded_columns = [Client.contacts, Client.id]
    form_overrides = {
        "status": SelectField,
        "entity_type": SelectField,
    }
    form_args = {
        "status": {"choices": CLIENT_STATUS_CHOICES},
        "entity_type": {"choices": CLIENT_ENTITY_CHOICES},
    }
    name = "Клиент"
    name_plural = "Клиенты"


# --- Контакты клиентов ---
class ClientContactAdmin(ModelView, model=ClientContact):
    column_list = [ClientContact.id, ClientContact.client, ClientContact.name,
                   ClientContact.position, ClientContact.email, ClientContact.phone_1]
    column_searchable_list = [ClientContact.name, ClientContact.email]
    form_include_pk = True
    form_excluded_columns = [ClientContact.id, ClientContact.client_id]
    name = "Контакт клиента"
    name_plural = "Контакты клиентов"


# --- Инфлюенсеры ---
class InfluencerAdmin(ModelView, model=Influencer):
    column_list = [Influencer.id, Influencer.name, Influencer.niche, Influencer.city,
                   Influencer.rating, Influencer.created_at]
    column_searchable_list = [Influencer.name, Influencer.niche]
    form_excluded_columns = [Influencer.representatives, Influencer.project_influencers]
    form_overrides = {
        "entity_type": SelectField,
    }
    form_args = {
        "entity_type": {"choices": INFLUENCER_ENTITY_CHOICES},
    }
    name = "Инфлюенсер"
    name_plural = "Инфлюенсеры"


# --- Представители ---
class RepresentativeAdmin(ModelView, model=Representative):
    column_list = [Representative.id, Representative.name, Representative.relationship_type,
                   Representative.influencer, Representative.contractor]
    column_searchable_list = [Representative.name]
    form_include_pk = True
    form_excluded_columns = [Representative.id, Representative.influencer_id, Representative.contractor_id]
    form_overrides = {
        "relationship_type": SelectField,
    }
    form_args = {
        "relationship_type": {"choices": RELATIONSHIP_TYPE_CHOICES},
    }
    name = "Представитель"
    name_plural = "Представители"


# --- Подрядчики ---
class ContractorAdmin(ModelView, model=Contractor):
    column_list = [Contractor.id, Contractor.name, Contractor.type, Contractor.city,
                   Contractor.rating, Contractor.created_at]
    column_searchable_list = [Contractor.name]
    form_excluded_columns = [Contractor.representatives]
    form_overrides = {
        "type": SelectField,
        "entity_type": SelectField,
    }
    form_args = {
        "type": {"choices": CONTRACTOR_TYPE_CHOICES},
        "entity_type": {"choices": INFLUENCER_ENTITY_CHOICES},
    }
    name = "Подрядчик"
    name_plural = "Подрядчики"


# --- Проекты (ИСПРАВЛЕНО: убрано дублирование Client/Client Id и Responsible User/Responsible User Id) ---
class ProjectAdmin(ModelView, model=Project):
    column_list = [Project.id, Project.name, Project.client, Project.status,
                   Project.budget_total, Project.budget_currency, Project.created_at]
    column_searchable_list = [Project.name]
    form_include_pk = True
    form_excluded_columns = [
        Project.influencers,
        Project.contractors,
        Project.budget_items,
        Project.client_id,  # Исключаем FK, оставляем relationship client
        Project.responsible_user_id,  # Исключаем FK, оставляем relationship responsible_user
        Project.id,  # Id генерируется автоматически
    ]
    form_overrides = {
        "status": SelectField,
        "budget_currency": SelectField,
    }
    form_args = {
        "status": {"choices": PROJECT_STATUS_CHOICES},
        "budget_currency": {"choices": CURRENCY_CHOICES},
    }
    name = "Проект"
    name_plural = "Проекты"


# --- Инфлюенсеры в проектах ---
class ProjectInfluencerAdmin(ModelView, model=ProjectInfluencer):
    column_list = [ProjectInfluencer.id, ProjectInfluencer.project, ProjectInfluencer.influencer,
                   ProjectInfluencer.fee, ProjectInfluencer.currency_code,
                   ProjectInfluencer.invoice_status, ProjectInfluencer.payment_status]
    form_include_pk = True
    form_excluded_columns = [ProjectInfluencer.id, ProjectInfluencer.project_id, ProjectInfluencer.influencer_id]
    form_overrides = {
        "currency_code": SelectField,
        "invoice_status": SelectField,
        "payment_status": SelectField,
    }
    form_args = {
        "currency_code": {"choices": CURRENCY_CHOICES},
        "invoice_status": {"choices": INVOICE_STATUS_CHOICES},
        "payment_status": {"choices": PAYMENT_STATUS_CHOICES},
    }
    name = "Инфлюенсер в проекте"
    name_plural = "Инфлюенсеры в проектах"


# --- Подрядчики в проектах ---
class ProjectContractorAdmin(ModelView, model=ProjectContractor):
    column_list = [ProjectContractor.id, ProjectContractor.project, ProjectContractor.contractor,
                   ProjectContractor.fee, ProjectContractor.currency_code,
                   ProjectContractor.invoice_status, ProjectContractor.payment_status]
    form_include_pk = True
    form_excluded_columns = [ProjectContractor.id, ProjectContractor.project_id, ProjectContractor.contractor_id]
    form_overrides = {
        "currency_code": SelectField,
        "invoice_status": SelectField,
        "payment_status": SelectField,
    }
    form_args = {
        "currency_code": {"choices": CURRENCY_CHOICES},
        "invoice_status": {"choices": INVOICE_STATUS_CHOICES},
        "payment_status": {"choices": PAYMENT_STATUS_CHOICES},
    }
    name = "Подрядчик в проекте"
    name_plural = "Подрядчики в проектах"


# --- Статьи бюджета ---
class BudgetItemAdmin(ModelView, model=BudgetItem):
    column_list = [BudgetItem.id, BudgetItem.project, BudgetItem.category,
                   BudgetItem.amount, BudgetItem.currency_code,
                   BudgetItem.invoice_status, BudgetItem.payment_status]
    form_include_pk = True
    form_excluded_columns = [BudgetItem.id, BudgetItem.project_id]
    form_overrides = {
        "currency_code": SelectField,
        "invoice_status": SelectField,
        "payment_status": SelectField,
    }
    form_args = {
        "currency_code": {"choices": CURRENCY_CHOICES},
        "invoice_status": {"choices": INVOICE_STATUS_CHOICES},
        "payment_status": {"choices": PAYMENT_STATUS_CHOICES},
    }
    name = "Статья бюджета"
    name_plural = "Статьи бюджета"


# --- Журнал изменений (только чтение) ---
class AuditLogAdmin(ModelView, model=AuditLog):
    column_list = [AuditLog.id, AuditLog.user, AuditLog.entity_type, AuditLog.entity_id,
                   AuditLog.field_name, AuditLog.changed_at]
    can_create = False
    can_edit = False
    can_delete = False
    name = "Журнал изменений"
    name_plural = "Журнал изменений"


# --- Регистрация всех views ---
admin.add_view(UserAdmin)
admin.add_view(CurrencyAdmin)
admin.add_view(CurrencyRateAdmin)
admin.add_view(ClientAdmin)
admin.add_view(ClientContactAdmin)
admin.add_view(InfluencerAdmin)
admin.add_view(RepresentativeAdmin)
admin.add_view(ContractorAdmin)
admin.add_view(ProjectAdmin)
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
