from datetime import datetime

from sqlmodel import Field, SQLModel


class Item(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    name: str
    value: float
    created_at: datetime = Field(default_factory=datetime.utcnow)
