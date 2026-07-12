from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from app.database import Base, engine
from app.routers import product
from app.routers import billing
from app.routers import dashboard

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Billing System")

app.mount("/static", StaticFiles(directory="app/static"), name="static")
app.mount("/invoices", StaticFiles(directory="invoices"), name="invoices")

templates = Jinja2Templates(directory="app/templates")

app.include_router(product.router)
app.include_router(billing.router)
app.include_router(dashboard.router)