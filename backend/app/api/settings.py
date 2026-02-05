from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.setting import Setting
from app.schemas.setting import SettingResponse, SettingUpdate

router = APIRouter(prefix="/settings", tags=["settings"])

DEFAULTS = {
    "email": "marketing@jfgroup.com",
    "daily_email_enabled": "true",
    "high_priority_only": "false",
    "frequency": "daily",
}


def _get_setting(db: Session, key: str) -> str:
    row = db.query(Setting).filter(Setting.key == key).first()
    if row and row.value:
        return row.value
    return DEFAULTS.get(key, "")


def _set_setting(db: Session, key: str, value: str):
    row = db.query(Setting).filter(Setting.key == key).first()
    if row:
        row.value = value
    else:
        db.add(Setting(key=key, value=value))
    db.commit()


@router.get("", response_model=SettingResponse)
def get_settings(db: Session = Depends(get_db)):
    return SettingResponse(
        email=_get_setting(db, "email"),
        daily_email_enabled=_get_setting(db, "daily_email_enabled") == "true",
        high_priority_only=_get_setting(db, "high_priority_only") == "true",
        frequency=_get_setting(db, "frequency") or "daily",
    )


@router.patch("", response_model=SettingResponse)
def update_settings(body: SettingUpdate, db: Session = Depends(get_db)):
    if body.email is not None:
        _set_setting(db, "email", body.email)
    if body.daily_email_enabled is not None:
        _set_setting(db, "daily_email_enabled", "true" if body.daily_email_enabled else "false")
    if body.high_priority_only is not None:
        _set_setting(db, "high_priority_only", "true" if body.high_priority_only else "false")
    if body.frequency is not None:
        _set_setting(db, "frequency", body.frequency)
    return get_settings(db=db)
