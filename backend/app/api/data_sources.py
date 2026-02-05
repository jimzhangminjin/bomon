from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session, joinedload
from app.database import get_db
from app.models.data_source import DataSource
from app.models.company import Company
from app.schemas.data_source import DataSourceCreate, DataSourceUpdate, DataSourceResponse

router = APIRouter(prefix="/data-sources", tags=["data-sources"])


def _safe_iso(dt) -> str | None:
    if dt is None:
        return None
    try:
        return dt.isoformat() if hasattr(dt, "isoformat") else str(dt)
    except Exception:
        return str(dt) if dt is not None else None


def _to_response(d: DataSource) -> DataSourceResponse:
    # Ensure source_type is str (SQLAlchemy Enum may return enum member)
    st = getattr(d.source_type, "value", d.source_type)
    if st is None:
        st = "company_website"
    return DataSourceResponse(
        id=d.id,
        company_id=d.company_id,
        company_name=d.company.name if d.company else None,
        source_type=str(st),
        name=d.name,
        url=d.url,
        crawl_interval_minutes=d.crawl_interval_minutes,
        enabled=bool(d.enabled),
        last_crawled_at=_safe_iso(d.last_crawled_at),
        created_at=_safe_iso(d.created_at),
    )


@router.get("", response_model=list[DataSourceResponse])
def list_data_sources(
    company_id: int | None = Query(None),
    source_type: str | None = Query(None),
    enabled: bool | None = Query(None),
    db: Session = Depends(get_db),
):
    q = db.query(DataSource).options(joinedload(DataSource.company))
    if company_id is not None:
        q = q.filter(DataSource.company_id == company_id)
    if source_type:
        q = q.filter(DataSource.source_type == source_type)
    if enabled is not None:
        q = q.filter(DataSource.enabled == enabled)
    rows = q.order_by(DataSource.id).all()
    return [_to_response(r) for r in rows]


@router.post("", response_model=DataSourceResponse)
def create_data_source(body: DataSourceCreate, db: Session = Depends(get_db)):
    if body.company_id is not None:
        c = db.get(Company, body.company_id)
        if not c:
            raise HTTPException(404, "Company not found")
    d = DataSource(
        company_id=body.company_id,
        source_type=body.source_type,
        name=body.name,
        url=body.url,
        crawl_interval_minutes=body.crawl_interval_minutes,
        enabled=body.enabled,
    )
    db.add(d)
    db.commit()
    db.refresh(d)
    return _to_response(d)


@router.patch("/{source_id}", response_model=DataSourceResponse)
def update_data_source(source_id: int, body: DataSourceUpdate, db: Session = Depends(get_db)):
    d = db.get(DataSource, source_id)
    if not d:
        raise HTTPException(404, "Data source not found")
    if body.company_id is not None:
        d.company_id = body.company_id
    if body.source_type is not None:
        d.source_type = body.source_type
    if body.name is not None:
        d.name = body.name
    if body.url is not None:
        d.url = body.url
    if body.crawl_interval_minutes is not None:
        d.crawl_interval_minutes = body.crawl_interval_minutes
    if body.enabled is not None:
        d.enabled = body.enabled
    db.commit()
    db.refresh(d)
    return _to_response(d)


@router.delete("/{source_id}")
def delete_data_source(source_id: int, db: Session = Depends(get_db)):
    d = db.get(DataSource, source_id)
    if not d:
        raise HTTPException(404, "Data source not found")
    db.delete(d)
    db.commit()
    return {"ok": True}
