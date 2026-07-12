from fastapi import APIRouter, Request, Depends, Form, HTTPException
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
import asyncio
import os

from app.database import SessionLocal
from app.models import Product, Purchase
from app.email_service import send_invoice
from app.pdf_generator import create_invoice_pdf
from typing import Optional

router = APIRouter()

templates = Jinja2Templates(directory="app/templates")


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.get("/")
def billing_page(request: Request, db: Session = Depends(get_db)):
    products = db.query(Product).all()

    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={
            "request": request,
            "products": products
        }
    )


@router.post("/generate-bill")
async def generate_bill(
    request: Request,
    email: str = Form(...),
    product_id: list[str] = Form(...),
    quantity: list[int] = Form(...),
    paid_amount: float = Form(...),
    db: Session = Depends(get_db)
):

    bill_items = []
    subtotal = 0

    for pid, qty in zip(product_id, quantity):

        product = db.query(Product).filter(
            Product.product_id == pid
        ).first()

        if not product:
            raise HTTPException(
                status_code=404,
                detail=f"Product {pid} not found"
            )

        if product.stock < qty:
            raise HTTPException(
                status_code=400,
                detail=f"Not enough stock for {product.name}"
            )

        total = product.price * qty
        subtotal += total

        bill_items.append({
            "product": product.name,
            "price": product.price,
            "quantity": qty,
            "total": total
        })

        purchase = Purchase(
            customer_email=email,
            product_name=product.name,
            quantity=qty,
            unit_price=product.price,
            total_price=total
        )

        db.add(purchase)

        product.stock -= qty

    db.commit()

    gst = subtotal * 0.18
    grand_total = subtotal + gst

    if paid_amount < grand_total:
        raise HTTPException(
            status_code=400,
            detail=f"Insufficient payment. Need Rs. {round(grand_total-paid_amount,2)} more."
        )

    balance = paid_amount - grand_total

    email_subject = "Billing Invoice"

    email_body = f"""
    <html>
    <head>
    <style>

    body {{
        font-family: Arial, sans-serif;
        background:#f4f4f4;
        padding:20px;
    }}

    .invoice {{
        max-width:650px;
        margin:auto;
        background:white;
        border:1px solid #ddd;
        border-radius:8px;
        padding:20px;
    }}

    h2 {{
        text-align:center;
        color:#0d6efd;
    }}

    table {{
        width:100%;
        border-collapse:collapse;
        margin-top:20px;
    }}

    th {{
        background:#0d6efd;
        color:white;
        padding:10px;
    }}

    td {{
        border:1px solid #ddd;
        padding:10px;
        text-align:center;
    }}

    .total {{
        font-weight:bold;
        background:#f5f5f5;
    }}

    </style>
    </head>

    <body>

    <div class="invoice">

    <h2>Billing Invoice</h2>

    <p><b>Customer :</b> {email}</p>

    <table>

    <tr>
        <th>Product</th>
        <th>Price</th>
        <th>Qty</th>
        <th>Total</th>
    </tr>
    """

    for item in bill_items:

        email_body += f"""
        <tr>
            <td>{item['product']}</td>
            <td>Rs. {item['price']:.2f}</td>
            <td>{item['quantity']}</td>
            <td>Rs. {item['total']:.2f}</td>
        </tr>
        """

    email_body += f"""

    <tr class="total">
        <td colspan="3">Subtotal</td>
        <td>Rs. {subtotal:.2f}</td>
    </tr>

    <tr class="total">
        <td colspan="3">GST (18%)</td>
        <td>Rs. {gst:.2f}</td>
    </tr>

    <tr class="total">
        <td colspan="3">Grand Total</td>
        <td>Rs. {grand_total:.2f}</td>
    </tr>

    <tr class="total">
        <td colspan="3">Paid Amount</td>
        <td>Rs. {paid_amount:.2f}</td>
    </tr>

    <tr class="total">
        <td colspan="3">Balance</td>
        <td>Rs. {balance:.2f}</td>
    </tr>

    </table>

    <br>

    <p style="text-align:center;">
    Thank you for shopping with us!
    </p>

    </div>

    </body>
    </html>
    """

    await send_invoice(
       receiver_email=email,
       subject=email_subject,
       body=email_body
    )

    os.makedirs("invoices", exist_ok=True)

    pdf_name = f"invoices/invoice_{email}.pdf"

    create_invoice_pdf(
        pdf_name,
        email,
        bill_items,
        subtotal,
        gst,
        grand_total
    )

    pdf_url = f"/invoices/invoice_{email}.pdf"

    return templates.TemplateResponse(
        request=request,
        name="invoice.html",
        context={
            "request": request,
            "customer": email,
            "items": bill_items,
            "subtotal": round(subtotal, 2),
            "gst": round(gst, 2),
            "grand_total": round(grand_total, 2),
            "paid_amount": round(paid_amount, 2),
            "balance": round(balance, 2),
            "pdf_url": pdf_url
        }
    )

@router.get("/purchases")
def get_purchases(
    email: Optional[str] = None,
    db: Session = Depends(get_db)
):
    query = db.query(Purchase)

    if email:
        query = query.filter(
            Purchase.customer_email.contains(email)
        )

    return query.all()