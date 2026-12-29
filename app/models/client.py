from sqlalchemy import Column, Integer, String, Text, Boolean, Date, DateTime, ForeignKey
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.database import Base


class Client(Base):
    __tablename__ = "clients"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    industry = Column(String(100))
    country = Column(String(100))
    status = Column(String(20), default="lead")  # lead, active, archived

    # Российские реквизиты
    inn = Column(String(12))
    kpp = Column(String(9))
    ogrn = Column(String(15))
    legal_address_ru = Column(Text)
    bank_name_ru = Column(String(255))
    bik = Column(String(9))
    corr_account = Column(String(20))
    settlement_account = Column(String(20))

    # Международные реквизиты
    company_registration_number = Column(String(100))
    tax_id_vat = Column(String(100))
    legal_address_intl = Column(Text)
    bank_name_intl = Column(String(255))
    iban = Column(String(34))
    swift_bic = Column(String(11))
    correspondent_bank = Column(String(255))

    entity_type = Column(String(20))  # legal_ru, legal_intl, individual

    # Метаданные
    description = Column(Text)
    next_action_date = Column(Date)
    next_action_note = Column(Text)
    source = Column(String(20), default="manual")
    created_by = Column(Integer, ForeignKey("users.id"))
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    is_anonymized = Column(Boolean, default=False)

    contacts = relationship("ClientContact", back_populates="client", cascade="all, delete-orphan")
    projects = relationship("Project", back_populates="client")
    created_by_user = relationship("User", back_populates="created_clients")

    def __str__(self):
        return f"{self.name} ({self.country})" if self.country else self.name


class ClientContact(Base):
    __tablename__ = "client_contacts"

    id = Column(Integer, primary_key=True, index=True)
    client_id = Column(Integer, ForeignKey("clients.id"), nullable=False)
    name = Column(String(255), nullable=False)
    position = Column(String(100))

    # Коммуникации
    phone_1 = Column(String(20))
    phone_2 = Column(String(20))
    telegram = Column(String(100))
    whatsapp = Column(String(20))
    email = Column(String(255))
    website = Column(String(255))

    # Соцсети
    instagram_id = Column(String(100))
    tiktok_id = Column(String(100))
    youtube_id = Column(String(100))
    vk_id = Column(String(100))
    primary_channel = Column(String(20))

    # Юридические
    consent_received = Column(Boolean, default=False)
    consent_date = Column(Date)
    consent_doc_link = Column(Text)

    # Метаданные
    internal_comments = Column(Text)
    source = Column(String(20), default="manual")
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    is_anonymized = Column(Boolean, default=False)

    client = relationship("Client", back_populates="contacts")
