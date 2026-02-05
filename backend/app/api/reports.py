from datetime import date, timedelta
from urllib.parse import quote
import logging

from fastapi import APIRouter, Depends, Query, HTTPException
from fastapi.responses import Response
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.database import get_db
from app.models.opportunity import Opportunity
from app.models.company import Company
import io
import openpyxl

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/reports", tags=["reports"])


def _opp_row(o: Opportunity) -> dict:
    return {
        "published_at": o.published_at.strftime("%Y-%m-%d %H:%M") if o.published_at else "",
        "company_name": o.company.name if o.company else "",
        "type": o.type_,
        "stage": o.stage,
        "keywords": ",".join(o.keywords_matched or []),
        "summary": (o.summary or "")[:500],
        "priority": o.priority,
    }


@router.get("/daily")
def get_daily_report(
    report_date: date | None = Query(None, description="日期，默认今天"),
    db: Session = Depends(get_db),
):
    from datetime import datetime as dt
    d = report_date or date.today()
    day_start = dt.combine(d, dt.min.time())
    day_end = dt.combine(d, dt.max.time())
    rows = (
        db.query(Opportunity)
        .join(Company)
        .filter(Opportunity.published_at >= day_start, Opportunity.published_at <= day_end)
        .order_by(Opportunity.published_at.desc())
        .all()
    )
    items = [_opp_row(o) for o in rows]
    return {"date": d.isoformat(), "items": items, "total": len(items)}


@router.get("/history/days")
def list_report_days(
    month: str | None = Query(None, description="YYYY-MM"),
    limit: int = Query(30, ge=1, le=90),
    db: Session = Depends(get_db),
):
    if month:
        y, m = map(int, month.split("-"))
        start = date(y, m, 1)
        if m == 12:
            end = date(y, m, 31)
        else:
            end = date(y, m + 1, 1) - timedelta(days=1)
    else:
        end = date.today()
        start = end - timedelta(days=limit)
    from datetime import datetime as dt
    day_start = dt.combine(start, dt.min.time())
    day_end = dt.combine(end, dt.max.time())
    rows = (
        db.query(Opportunity)
        .filter(Opportunity.published_at >= day_start, Opportunity.published_at <= day_end)
        .all()
    )
    by_day = {}
    for o in rows:
        d = o.published_at.date() if o.published_at else None
        if not d:
            continue
        if d not in by_day:
            by_day[d] = {"count": 0, "high_priority_count": 0}
        by_day[d]["count"] += 1
        if o.priority == "high":
            by_day[d]["high_priority_count"] += 1
    result = [
        {"date": k.isoformat(), "count": v["count"], "high_priority_count": v["high_priority_count"]}
        for k, v in sorted(by_day.items(), reverse=True)[:limit]
    ]
    return result


@router.get("/monthly/{month}")
def get_monthly_summary(month: str, db: Session = Depends(get_db)):
    from datetime import datetime as dt
    y, m = map(int, month.split("-"))
    start = date(y, m, 1)
    if m == 12:
        end = date(y, m, 31)
    else:
        end = date(y, m + 1, 1) - timedelta(days=1)
    day_start = dt.combine(start, dt.min.time())
    day_end = dt.combine(end, dt.max.time())
    total = (
        db.query(func.count(Opportunity.id))
        .filter(Opportunity.published_at >= day_start, Opportunity.published_at <= day_end)
        .scalar()
        or 0
    )
    company_count = (
        db.query(func.count(func.distinct(Opportunity.company_id)))
        .filter(Opportunity.published_at >= day_start, Opportunity.published_at <= day_end)
        .scalar()
        or 0
    )
    all_companies = db.query(func.count(Company.id)).filter(Company.status == "active").scalar() or 1
    conversion_rate = round(100.0 * company_count / all_companies, 1) if all_companies else 0
    return {
        "month": month,
        "total_opportunities": total,
        "company_count": company_count,
        "conversion_rate": conversion_rate,
    }


@router.get("/export/excel")
def export_daily_excel(
    report_date: str | None = Query(None, description="日期 YYYY-MM-DD"),
    db: Session = Depends(get_db),
):
    from datetime import datetime as dt
    try:
        d = date.fromisoformat(report_date) if report_date else date.today()
    except ValueError:
        raise HTTPException(status_code=400, detail="report_date 格式应为 YYYY-MM-DD")
    day_start = dt.combine(d, dt.min.time())
    day_end = dt.combine(d, dt.max.time())
    try:
        rows = (
            db.query(Opportunity)
            .join(Company)
            .filter(Opportunity.published_at >= day_start, Opportunity.published_at <= day_end)
            .order_by(Opportunity.published_at.desc())
            .all()
        )
    except Exception as e:
        logger.exception("export excel query failed: %s", e)
        raise HTTPException(status_code=500, detail="查询商机数据失败")
    try:
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "商机日报"
        headers = ["信息发布时间", "企业名称", "商机类型", "商机阶段", "关键词匹配", "内容摘要", "优先级"]
        ws.append(headers)
        for o in rows:
            ws.append([
                o.published_at.strftime("%Y-%m-%d %H:%M") if o.published_at else "",
                o.company.name if o.company else "",
                o.type_,
                o.stage,
                ",".join(o.keywords_matched or []),
                (o.summary or "")[:2000],
                o.priority,
            ])
        buf = io.BytesIO()
        wb.save(buf)
        content = buf.getvalue()
    except Exception as e:
        logger.exception("export excel build failed: %s", e)
        raise HTTPException(status_code=500, detail="生成 Excel 失败")
    filename_ascii = f"report_{d.isoformat()}.xlsx"
    filename_utf8 = f"商机日报_{d.isoformat()}.xlsx"
    # RFC 5987: filename*=UTF-8''encoded; 同时提供 filename 以兼容旧客户端
    disposition = f"attachment; filename=\"{filename_ascii}\"; filename*=UTF-8''{quote(filename_utf8, safe='')}"
    return Response(
        content=content,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": disposition},
    )
