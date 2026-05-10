from fastapi import APIRouter, Depends, Request
from sqlmodel import Session, select

from app.core.database import get_session
from app.models.item import Item

router = APIRouter()


@router.get("/")
def home(request: Request, session: Session = Depends(get_session)):
    items = session.exec(select(Item)).all()
    return request.app.state.templates.TemplateResponse(
        request,
        "index.html",
        {"items": items},
    )


@router.get("/items")
def list_items(session: Session = Depends(get_session)):
    items = session.exec(select(Item)).all()
    return items
