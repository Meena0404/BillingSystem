from fastapi import APIRouter, Request, Depends
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.database import SessionLocal
from app.models import Product, Purchase

router = APIRouter()

templates = Jinja2Templates(directory="app/templates")


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.get("/dashboard")
def dashboard(request: Request, db: Session = Depends(get_db)):

    total_products = db.query(Product).count()

    total_orders = db.query(Purchase).count()

    total_revenue = db.query(
        func.sum(Purchase.total_price)
    ).scalar() or 0

    low_stock = db.query(Product).filter(Product.stock < 20).count()

    recent_purchases = (
        db.query(Purchase)
        .order_by(Purchase.id.desc())
        .limit(5)
        .all()
    )

    return templates.TemplateResponse(
        request=request,
        name="dashboard.html",
        context={
            "request": request,
            "total_products": total_products,
            "total_orders": total_orders,
            "total_revenue": total_revenue,
            "low_stock": low_stock,
            "recent_purchases": recent_purchases,
        }
    )