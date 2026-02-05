from pydantic import BaseModel
from typing import Optional


class DataSourceCreate(BaseModel):
    company_id: Optional[int] = None
    source_type: str  # "company_website" | "rss" | "news_site"
    name: str
    url: str
    crawl_interval_minutes: int = 1440
    enabled: bool = True


class DataSourceUpdate(BaseModel):
    company_id: Optional[int] = None
    source_type: Optional[str] = None
    name: Optional[str] = None
    url: Optional[str] = None
    crawl_interval_minutes: Optional[int] = None
    enabled: Optional[bool] = None


class DataSourceResponse(BaseModel):
    id: int
    company_id: Optional[int]
    company_name: Optional[str]
    source_type: str
    name: str
    url: str
    crawl_interval_minutes: int
    enabled: bool
    last_crawled_at: Optional[str]
    created_at: Optional[str]

    class Config:
        from_attributes = True
