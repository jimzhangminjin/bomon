from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.keyword import Keyword
from app.schemas.keyword import KeywordCreate, KeywordResponse

router = APIRouter(prefix="/keywords", tags=["keywords"])


@router.get("", response_model=list[KeywordResponse])
def list_keywords(
    category: str | None = None,
    db: Session = Depends(get_db),
):
    q = db.query(Keyword)
    if category in ("green", "project"):
        q = q.filter(Keyword.category == category)
    return q.order_by(Keyword.id).all()


@router.post("", response_model=KeywordResponse)
def create_keyword(body: KeywordCreate, db: Session = Depends(get_db)):
    k = Keyword(word=body.word.strip(), category=body.category)
    db.add(k)
    db.commit()
    db.refresh(k)
    return k


@router.delete("/{keyword_id}")
def delete_keyword(keyword_id: int, db: Session = Depends(get_db)):
    k = db.get(Keyword, keyword_id)
    if not k:
        raise HTTPException(404, "Keyword not found")
    db.delete(k)
    db.commit()
    return {"ok": True}
