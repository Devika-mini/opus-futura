from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sqlmodel import Session, SQLModel, select

from app.core.database import engine
from app.models.item import Item
from app.routes.web import router as web_router

app = FastAPI()

app.mount("/static", StaticFiles(directory="app/static"), name="static")
app.state.templates = Jinja2Templates(directory="app/templates")
app.include_router(web_router)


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
