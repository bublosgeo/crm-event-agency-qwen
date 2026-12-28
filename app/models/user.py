from sqlalchemy import Column, Integer, String, DateTime, CheckConstraint
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    full_name = Column(String(255), nullable=False, default="")
    position = Column(String(100), nullable=True)
    role = Column(String(20), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    currency_rates = relationship("CurrencyRate", back_populates="updated_by_user")
    created_clients = relationship("Client", back_populates="created_by_user")
    responsible_projects = relationship("Project", back_populates="responsible_user")

    __table_args__ = (
        CheckConstraint(
            "role IN ('Admin', 'Principal', 'Manager', 'Viewer')",
            name="check_user_role"
        ),
    )

    def __str__(self):
        return f"{self.full_name} ({self.email})" if self.full_name else self.email
