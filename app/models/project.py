from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, Numeric
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.database import Base


class Project(Base):
    __tablename__ = "projects"

    id = Column(Integer, primary_key=True, index=True)
    client_id = Column(Integer, ForeignKey("clients.id"), nullable=False)
    name = Column(String(255), nullable=False)
    
    status = Column(String(30), default="lead")
    # Статусы: lead, briefing, budget_approval, contract_signed, 
    #          preparation, event_done, reporting, closed
    
    budget_total = Column(Numeric(15, 2))
    budget_currency = Column(String(3), ForeignKey("currencies.code"))
    
    responsible_user_id = Column(Integer, ForeignKey("users.id"))
    
    description = Column(Text)
    internal_comments = Column(Text)
    source = Column(String(20), default="manual")
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    client = relationship("Client", back_populates="projects")
    responsible_user = relationship("User", back_populates="responsible_projects")
    influencers = relationship("ProjectInfluencer", back_populates="project", cascade="all, delete-orphan")
    contractors = relationship("ProjectContractor", back_populates="project", cascade="all, delete-orphan")
    budget_items = relationship("BudgetItem", back_populates="project", cascade="all, delete-orphan")

    def __str__(self):
        return f"{self.name} ({self.status})" if self.status else self.name


class ProjectInfluencer(Base):
    __tablename__ = "project_influencers"

    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id", ondelete="CASCADE"), nullable=False)
    influencer_id = Column(Integer, ForeignKey("influencers.id"), nullable=False)
    
    fee = Column(Numeric(15, 2), nullable=False)
    currency_code = Column(String(3), ForeignKey("currencies.code"))
    scope_of_work = Column(Text)
    
    payment_terms = Column(String(100))  # "50/50", "Net 30", "100% предоплата"
    invoice_status = Column(String(20), default="not_requested")
    # Статусы: not_requested, requested, issued, paid
    
    payment_status = Column(String(20), default="unpaid")
    # Статусы: unpaid, partial, paid, acts_signed
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    project = relationship("Project", back_populates="influencers")
    influencer = relationship("Influencer", back_populates="project_influencers")

    def __str__(self):
        return f"{self.influencer} — {self.fee} {self.currency_code}"


class ProjectContractor(Base):
    __tablename__ = "project_contractors"

    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id", ondelete="CASCADE"), nullable=False)
    contractor_id = Column(Integer, ForeignKey("contractors.id"), nullable=False)
    
    fee = Column(Numeric(15, 2), nullable=False)
    currency_code = Column(String(3), ForeignKey("currencies.code"))
    description = Column(Text)
    
    payment_terms = Column(String(100))
    invoice_status = Column(String(20), default="not_requested")
    payment_status = Column(String(20), default="unpaid")
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    project = relationship("Project", back_populates="contractors")
    contractor = relationship("Contractor")

    def __str__(self):
        return f"{self.contractor} — {self.fee} {self.currency_code}"


class BudgetItem(Base):
    __tablename__ = "budget_items"

    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id", ondelete="CASCADE"), nullable=False)
    category = Column(String(100))  # "Инфлюенсеры", "Площадка", "Оборудование"
    description = Column(Text)
    
    amount = Column(Numeric(15, 2), nullable=False)
    currency_code = Column(String(3), ForeignKey("currencies.code"))
    
    payment_terms = Column(String(100))
    invoice_status = Column(String(20), default="not_requested")
    payment_status = Column(String(20), default="unpaid")
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    project = relationship("Project", back_populates="budget_items")

    def __str__(self):
        return f"{self.category}: {self.amount} {self.currency_code}"
