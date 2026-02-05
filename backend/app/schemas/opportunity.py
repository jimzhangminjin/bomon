from pydantic import BaseModel
from datetime import datetime
from typing import List, Optional


class OpportunityResponse(BaseModel):
    id: int
    company_id: int
    company_name: Optional[str] = None
    published_at: datetime
    type_: str
    stage: str
    keywords_matched: List[str]
    summary: str
    url: Optional[str] = None
    priority: str
    created_at: datetime

    class Config:
        from_attributes = True


class OpportunityList(BaseModel):
    items: List[OpportunityResponse]
    total: int
