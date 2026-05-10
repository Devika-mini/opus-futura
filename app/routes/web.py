from fastapi import APIRouter, Depends, Request
from sqlmodel import Session, select

from app.core.database import get_session
from app.models.item import Item

router = APIRouter()


@router.get("/")
def home(request: Request):
    return request.app.state.templates.TemplateResponse(
        request,
        "opus_futura_home.html",
        {},
    )


@router.get("/items")
def items_page(request: Request, session: Session = Depends(get_session)):
    items = session.exec(select(Item)).all()
    return request.app.state.templates.TemplateResponse(
        request,
        "index.html",
        {"items": items},
    )


@router.get("/api/items")
def list_items_api(session: Session = Depends(get_session)):
    items = session.exec(select(Item)).all()
    return items
