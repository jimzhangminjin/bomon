from sqlalchemy import Column, Integer, String, DateTime, Enum
from sqlalchemy.sql import func
from app.database import Base


class Company(Base):
    __tablename__ = "companies"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(255), nullable=False, index=True)
    industry = Column(String(64), nullable=False, index=True, default="未分类")
    status = Column(Enum("active", "paused"), nullable=False, default="active")
    created_at = Column(DateTime(timezone=True), server_default=func.now())
