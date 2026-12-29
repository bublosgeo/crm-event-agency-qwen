from sqlalchemy import Column, Integer, String, Text, Boolean, Date, DateTime, ForeignKey
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.database import Base


class Influencer(Base):
    __tablename__ = "influencers"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    niche = Column(String(100))

    # География
    city = Column(String(100))
    country = Column(String(100))
    travel_ready = Column(Boolean, default=False)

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

    # Тип сущности
    entity_type = Column(String(20))  # individual_ru, self_employed, legal_ru, legal_intl

    # Для физлиц (РФ)
    passport_series = Column(String(10))
    passport_number = Column(String(10))
    passport_issued_by = Column(String(255))
    passport_date = Column(Date)
    inn = Column(String(12))
    snils = Column(String(14))
    registration_address = Column(Text)

    # Для самозанятых
    self_employed_inn = Column(String(12))
    self_employed_status = Column(String(50))

    # Для юрлиц/ИП
    inn_legal = Column(String(12))
    kpp = Column(String(9))
    ogrn_ip = Column(String(15))
    legal_address_ru = Column(Text)
    bank_details_ru = Column(Text)

    # Международные
    tax_id_intl = Column(String(100))
    bank_name_intl = Column(String(255))
    iban = Column(String(34))
    swift_bic = Column(String(11))

    # Метаданные
    rating = Column(Integer)  # 1-5
    flags = Column(String(100))  # reliable, blacklist, prepayment_required
    media_kit_link = Column(Text)
    description = Column(Text)
    next_action_date = Column(Date)
    next_action_note = Column(Text)
    consent_received = Column(Boolean, default=False)
    consent_date = Column(Date)
    consent_doc_link = Column(Text)
    internal_comments = Column(Text)
    source = Column(String(20), default="manual")
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    is_anonymized = Column(Boolean, default=False)

    representatives = relationship("Representative", back_populates="influencer", cascade="all, delete-orphan")
    project_influencers = relationship("ProjectInfluencer", back_populates="influencer")

    def __str__(self):
        return f"{self.name} ({self.niche})" if self.niche else self.name


class Representative(Base):
    __tablename__ = "representatives"

    id = Column(Integer, primary_key=True, index=True)
    influencer_id = Column(Integer, ForeignKey("influencers.id"), nullable=True)
    contractor_id = Column(Integer, ForeignKey("contractors.id"), nullable=True)

    name = Column(String(255), nullable=False)
    position = Column(String(100))
    relationship_type = Column(String(20))  # manager, agent, agency

    # Коммуникации
    phone_1 = Column(String(20))
    phone_2 = Column(String(20))
    telegram = Column(String(100))
    whatsapp = Column(String(20))
    email = Column(String(255))
    website = Column(String(255))

    instagram_id = Column(String(100))
    tiktok_id = Column(String(100))
    youtube_id = Column(String(100))
    vk_id = Column(String(100))
    primary_channel = Column(String(20))

    internal_comments = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    influencer = relationship("Influencer", back_populates="representatives")
    contractor = relationship("Contractor", back_populates="representatives")
