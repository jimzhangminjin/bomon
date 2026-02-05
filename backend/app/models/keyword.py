from sqlalchemy import Column, Integer, String, Enum, DateTime
from sqlalchemy.sql import func
from app.database import Base


class Keyword(Base):
    __tablename__ = "keywords"

    id = Column(Integer, primary_key=True, autoincrement=True)
    word = Column(String(128), nullable=False, index=True)
    category = Column(Enum("green", "project"), nullable=False, index=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
