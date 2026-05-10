from datetime import datetime

from fastapi import Depends, FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sqlmodel import Session, select

from database import engine, get_session
from models import Item, SQLModel

app = FastAPI()

app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")


@app.on_event("startup")
def on_startup():
    SQLModel.metadata.create_all(engine)
    with Session(engine) as session:
        existing = session.exec(select(Item)).first()
        if not existing:
            session.add(Item(name="Widget Alpha", value=42.0))
            session.add(Item(name="Gadget Beta", value=99.99))
            session.add(Item(name="Thingamajig Gamma", value=150.0))
            session.commit()


@app.get("/")
def home(request: Request, session: Session = Depends(get_session)):
    items = session.exec(select(Item)).all()
    return templates.TemplateResponse(
        request,
        "index.html",
        {"items": items},
    )


@app.get("/items")
def list_items(session: Session = Depends(get_session)):
    items = session.exec(select(Item)).all()
    return items
