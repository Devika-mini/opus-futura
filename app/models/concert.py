from typing import Optional
from datetime import datetime
from sqlmodel import SQLModel, Field


class Concert(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)

    booking_id: str
    date_start: datetime

    title: str
    subtitle: Optional[str] = None

    room: Optional[str] = None

    tag1: Optional[str] = None
    tag2: Optional[str] = None

    genre: Optional[str] = None

    cast_full: Optional[str] = None
    program_full: Optional[str] = None
