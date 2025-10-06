from datetime import datetime
from typing import Optional
from sqlmodel import SQLModel, Field


class Item(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    source: str = Field(index=True)
    title: str
    link: str = Field(unique=True, index=True)
    company: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow, index=True)


