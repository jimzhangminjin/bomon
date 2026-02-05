from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.company import Company
from app.schemas.company import CompanyCreate, CompanyUpdate, CompanyResponse

router = APIRouter(prefix="/companies", tags=["companies"])


@router.get("", response_model=list[CompanyResponse])
def list_companies(
    industry: str | None = Query(None, description="行业筛选"),
    search: str | None = Query(None, description="企业名称搜索"),
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
    db: Session = Depends(get_db),
):
    q = db.query(Company).filter(Company.status == "active")
    if industry:
        q = q.filter(Company.industry == industry)
    if search:
        q = q.filter(Company.name.contains(search))
    total = q.count()
    rows = q.offset(skip).limit(limit).all()
    return rows


@router.get("/count")
def count_companies(db: Session = Depends(get_db)):
    return {"total": db.query(Company).filter(Company.status == "active").count()}


@router.post("", response_model=CompanyResponse)
def create_company(body: CompanyCreate, db: Session = Depends(get_db)):
    c = Company(name=body.name, industry=body.industry, status=body.status)
    db.add(c)
    db.commit()
    db.refresh(c)
    return c


@router.patch("/{company_id}", response_model=CompanyResponse)
def update_company(company_id: int, body: CompanyUpdate, db: Session = Depends(get_db)):
    c = db.get(Company, company_id)
    if not c:
        raise HTTPException(404, "Company not found")
    if body.name is not None:
        c.name = body.name
    if body.industry is not None:
        c.industry = body.industry
    if body.status is not None:
        c.status = body.status
    db.commit()
    db.refresh(c)
    return c


@router.delete("/{company_id}")
def delete_company(company_id: int, db: Session = Depends(get_db)):
    c = db.get(Company, company_id)
    if not c:
        raise HTTPException(404, "Company not found")
    db.delete(c)
    db.commit()
    return {"ok": True}
