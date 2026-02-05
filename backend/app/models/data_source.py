from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Enum, Boolean
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base


class DataSource(Base):
    """商机数据来源：企业官网、RSS、第三方新闻等，供爬虫与 NLP 使用"""
    __tablename__ = "data_sources"

    id = Column(Integer, primary_key=True, autoincrement=True)
    company_id = Column(Integer, ForeignKey("companies.id"), nullable=True, index=True)  # 空表示行业/通用源
    source_type = Column(
        Enum("company_website", "rss", "news_site"),
        nullable=False,
        index=True,
    )
    name = Column(String(255), nullable=False)
    url = Column(String(512), nullable=False)
    crawl_interval_minutes = Column(Integer, nullable=False, default=1440)  # 默认每日
    enabled = Column(Boolean, nullable=False, default=True)
    last_crawled_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    company = relationship("Company", backref="data_sources")
