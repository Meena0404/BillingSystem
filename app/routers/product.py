from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import SessionLocal
from app.models import Product

router = APIRouter()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.post("/products")
def add_product(
    product_id: str,
    name: str,
    stock: int,
    price: float,
    tax: float,
    db: Session = Depends(get_db)
):
    product = Product(
        product_id=product_id,
        name=name,
        stock=stock,
        price=price,
        tax=tax
    )

    db.add(product)
    db.commit()
    db.refresh(product)

    return {
        "message": "Product Added Successfully"
    }


@router.get("/products")
def get_products(db: Session = Depends(get_db)):
    return db.query(Product).all()