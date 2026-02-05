from pydantic import BaseModel


class KeywordCreate(BaseModel):
    word: str
    category: str  # "green" | "project"


class KeywordResponse(BaseModel):
    id: int
    word: str
    category: str

    class Config:
        from_attributes = True
