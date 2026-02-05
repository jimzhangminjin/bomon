from pydantic import BaseModel
from typing import Optional


class SettingResponse(BaseModel):
    email: Optional[str] = None
    daily_email_enabled: bool = True
    high_priority_only: bool = False
    frequency: str = "daily"


class SettingUpdate(BaseModel):
    email: Optional[str] = None
    daily_email_enabled: Optional[bool] = None
    high_priority_only: Optional[bool] = None
    frequency: Optional[str] = None
