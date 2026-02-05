from pydantic import BaseModel
from typing import List, Optional


class ReportDayResponse(BaseModel):
    date: str
    items: List[dict]
    total: int


class ReportMonthSummary(BaseModel):
    month: str
    total_opportunities: int
    company_count: int
    conversion_rate: float
    growth_rate: Optional[float] = None


class HistoryDayItem(BaseModel):
    date: str
    count: int
    high_priority_count: int
