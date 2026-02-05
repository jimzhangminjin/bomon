from pydantic import BaseModel
from typing import Optional


class CompanyCreate(BaseModel):
    name: str
    industry: str = "未分类"
    status: str = "active"


class CompanyUpdate(BaseModel):
    name: Optional[str] = None
    industry: Optional[str] = None
    status: Optional[str] = None


class CompanyResponse(BaseModel):
    id: int
    name: str
    industry: str
    status: str

    class Config:
        from_attributes = True
