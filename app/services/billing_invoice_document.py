from decimal import Decimal
from io import BytesIO
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle


def render_invoice_pdf(invoice, company) -> bytes:
    output = BytesIO()
    styles = getSampleStyleSheet()
    text = lambda value: Paragraph(escape(str(value)), styles["BodyText"])
    date = lambda value: value.strftime("%d %b %Y") if value else "-"
    money = lambda value: f"{invoice.currency} {Decimal(value):,.2f}"
    status = getattr(invoice.status, "value", invoice.status)
    rows = [[text("Description"), text("Amount")]]
    for item in invoice.line_items or []:
        rows.append([text(item.get("label") or item.get("description") or "Item"),
                     text(money(str(item.get("amount", 0))))])
    for label, amount in (
        ("Subtotal", invoice.subtotal), ("Tax", invoice.tax), ("Total", invoice.total),
        ("Paid", invoice.amount_paid),
        ("Balance due", Decimal(invoice.total) - Decimal(invoice.amount_paid)),
    ):
        rows.append([text(label), text(money(amount))])
    table = Table(rows, colWidths=[350, 140], repeatRows=1)
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.whitesmoke),
        ("GRID", (0, 0), (-1, -1), 0.3, colors.lightgrey),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
        ("TOPPADDING", (0, 0), (-1, -1), 7),
    ]))
    story = [
        Paragraph("Subscription Invoice", styles["Title"]), Spacer(1, 12),
        text(f"Invoice: {invoice.number}"), text(f"Company: {company.legal_name or company.name}"),
        text(f"Issued: {date(invoice.issued_at)}"), text(f"Due: {date(invoice.due_at)}"),
        text(f"Status: {status}"), Spacer(1, 16), table,
    ]
    if invoice.notes:
        story.extend([Spacer(1, 12), text(f"Notes: {invoice.notes}")])
    SimpleDocTemplate(output).build(story)
    return output.getvalue()
