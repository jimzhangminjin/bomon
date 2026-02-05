from pydantic import BaseModel
from typing import List


class TypeDistribution(BaseModel):
    label: str
    value: int


class TrendPoint(BaseModel):
    date: str
    count: int


class DashboardStats(BaseModel):
    today_new: int
    company_count: int
    month_total: int
    high_priority_count: int
    type_distribution: List[TypeDistribution]
    trend_7d: List[TrendPoint]
    latest_opportunities: List[dict]
