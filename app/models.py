from sqlalchemy import Column, Integer, String, Float

from app.database import Base


class Product(Base):
    __tablename__ = "products"

    id = Column(Integer, primary_key=True, index=True)

    product_id = Column(String, unique=True, nullable=False)

    name = Column(String, nullable=False)

    stock = Column(Integer, nullable=False)

    price = Column(Float, nullable=False)

    tax = Column(Float, nullable=False)

class Purchase(Base):
    __tablename__ = "purchases"

    id = Column(Integer, primary_key=True, index=True)

    customer_email = Column(String)

    product_name = Column(String)

    quantity = Column(Integer)

    unit_price = Column(Float)

    total_price = Column(Float)