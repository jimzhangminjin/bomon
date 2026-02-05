from datetime import datetime, timedelta, date
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.database import get_db
from app.models.opportunity import Opportunity
from app.models.company import Company
from app.schemas.opportunity import OpportunityResponse, OpportunityList

router = APIRouter(prefix="/opportunities", tags=["opportunities"])


def _opp_to_dict(o: Opportunity, company_name: str | None = None) -> dict:
    return {
        "id": o.id,
        "company_id": o.company_id,
        "company_name": company_name or (o.company.name if o.company else ""),
        "published_at": o.published_at.isoformat() if o.published_at else "",
        "type": o.type_,
        "stage": o.stage,
        "keywords_matched": o.keywords_matched or [],
        "summary": o.summary,
        "url": o.url,
        "priority": o.priority,
    }


@router.get("", response_model=OpportunityList)
def list_opportunities(
    date_from: date | None = Query(None, description="开始日期"),
    date_to: date | None = Query(None, description="结束日期"),
    company_id: int | None = Query(None),
    priority: str | None = Query(None),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    db: Session = Depends(get_db),
):
    q = db.query(Opportunity).join(Company)
    if date_from:
        q = q.filter(Opportunity.published_at >= datetime.combine(date_from, datetime.min.time()))
    if date_to:
        q = q.filter(Opportunity.published_at <= datetime.combine(date_to, datetime.max.time()))
    if company_id:
        q = q.filter(Opportunity.company_id == company_id)
    if priority:
        q = q.filter(Opportunity.priority == priority)
    total = q.count()
    rows = q.order_by(Opportunity.published_at.desc()).offset(skip).limit(limit).all()
    items = [_opp_to_dict(o) for o in rows]
    return OpportunityList(items=items, total=total)


@router.get("/today", response_model=OpportunityList)
def list_today_opportunities(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    db: Session = Depends(get_db),
):
    today = date.today()
    return list_opportunities(date_from=today, date_to=today, skip=skip, limit=limit, db=db)


@router.get("/latest")
def latest_opportunities(limit: int = Query(10, ge=1, le=50), db: Session = Depends(get_db)):
    rows = (
        db.query(Opportunity)
        .join(Company)
        .order_by(Opportunity.published_at.desc())
        .limit(limit)
        .all()
    )
    return [_opp_to_dict(o) for o in rows]
