from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, Enum, JSON
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base


class Opportunity(Base):
    __tablename__ = "opportunities"

    id = Column(Integer, primary_key=True, autoincrement=True)
    company_id = Column(Integer, ForeignKey("companies.id"), nullable=False, index=True)
    published_at = Column(DateTime(timezone=True), nullable=False, index=True)
    type_ = Column("type", String(64), nullable=False, index=True)  # 商机类型
    stage = Column(String(64), nullable=False, index=True)  # 商机阶段
    keywords_matched = Column(JSON, nullable=False, default=list)  # ["绿电","光伏"]
    summary = Column(Text, nullable=False)
    url = Column(String(512), nullable=True)
    priority = Column(Enum("high", "medium", "low"), nullable=False, default="medium", index=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    company = relationship("Company", backref="opportunities")
