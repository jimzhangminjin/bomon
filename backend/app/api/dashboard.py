from datetime import date, timedelta
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.database import get_db
from app.models.opportunity import Opportunity
from app.models.company import Company
from app.schemas.dashboard import (
    DashboardStats,
    TypeDistribution,
    TrendPoint,
)

router = APIRouter(prefix="/dashboard", tags=["dashboard"])


@router.get("/stats", response_model=DashboardStats)
def get_dashboard_stats(db: Session = Depends(get_db)):
    from datetime import datetime as dt
    today = date.today()
    month_start = today.replace(day=1)
    today_start = dt.combine(today, dt.min.time())
    today_end = dt.combine(today, dt.max.time())
    month_start_dt = dt.combine(month_start, dt.min.time())

    today_new = (
        db.query(func.count(Opportunity.id))
        .filter(Opportunity.published_at >= today_start, Opportunity.published_at <= today_end)
        .scalar()
        or 0
    )
    company_count = db.query(func.count(Company.id)).filter(Company.status == "active").scalar() or 0
    month_total = (
        db.query(func.count(Opportunity.id))
        .filter(Opportunity.published_at >= month_start_dt)
        .scalar()
        or 0
    )
    high_priority_count = (
        db.query(func.count(Opportunity.id)).filter(Opportunity.priority == "high").scalar() or 0
    )

    type_rows = (
        db.query(Opportunity.type_, func.count(Opportunity.id))
        .group_by(Opportunity.type_)
        .all()
    )
    type_distribution = [TypeDistribution(label=r[0], value=r[1]) for r in type_rows]
    if not type_distribution:
        type_distribution = [
            TypeDistribution(label="绿电直连", value=0),
            TypeDistribution(label="储能项目", value=0),
            TypeDistribution(label="节能改造", value=0),
        ]

    trend_7d = []
    for i in range(6, -1, -1):
        d = today - timedelta(days=i)
        day_start = dt.combine(d, dt.min.time())
        day_end = dt.combine(d, dt.max.time())
        cnt = (
            db.query(func.count(Opportunity.id))
            .filter(Opportunity.published_at >= day_start, Opportunity.published_at <= day_end)
            .scalar()
            or 0
        )
        trend_7d.append(TrendPoint(date=d.strftime("%m-%d"), count=cnt))

    latest = (
        db.query(Opportunity)
        .join(Company)
        .order_by(Opportunity.published_at.desc())
        .limit(5)
        .all()
    )
    latest_opportunities = [
        {
            "id": o.id,
            "company_name": o.company.name if o.company else "",
            "published_at": o.published_at.strftime("%Y-%m-%d %H:%M") if o.published_at else "",
            "type": o.type_,
            "stage": o.stage,
            "summary": (o.summary or "")[:120],
        }
        for o in latest
    ]

    return DashboardStats(
        today_new=today_new,
        company_count=company_count,
        month_total=month_total,
        high_priority_count=high_priority_count,
        type_distribution=type_distribution,
        trend_7d=trend_7d,
        latest_opportunities=latest_opportunities,
    )
