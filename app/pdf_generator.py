from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet

def create_invoice_pdf(
    filename,
    customer,
    items,
    subtotal,
    gst,
    grand_total
):
    doc = SimpleDocTemplate(filename)

    styles = getSampleStyleSheet()

    elements = []

    elements.append(Paragraph("<b>Billing Invoice</b>", styles["Title"]))
    elements.append(Paragraph(f"Customer : {customer}", styles["Normal"]))
    elements.append(Paragraph("<br/>", styles["Normal"]))

    data = [
        ["Product", "Price", "Qty", "Total"]
    ]

    for item in items:
        data.append([
            item["product"],
            f"₹{item['price']}",
            item["quantity"],
            f"₹{item['total']}"
        ])

    data.append(["", "", "Subtotal", f"₹{subtotal:.2f}"])
    data.append(["", "", "GST", f"₹{gst:.2f}"])
    data.append(["", "", "Grand Total", f"₹{grand_total:.2f}"])

    table = Table(data)

    table.setStyle(TableStyle([
        ("BACKGROUND", (0,0), (-1,0), colors.grey),
        ("TEXTCOLOR",(0,0),(-1,0),colors.white),
        ("GRID",(0,0),(-1,-1),1,colors.black),
        ("BACKGROUND",(0,1),(-1,-1),colors.beige),
        ("ALIGN",(0,0),(-1,-1),"CENTER"),
        ("BOTTOMPADDING",(0,0),(-1,0),10),
    ]))

    elements.append(table)

    doc.build(elements)