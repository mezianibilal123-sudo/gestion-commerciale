from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle

METHOD_TEXT = {"especes": "Espèces", "carte": "Carte bancaire",
               "cheque": "Chèque", "virement": "Virement"}
PAY_TEXT = {"non_paye": "Non payé", "partiel": "Partiel", "paye": "Payé"}
ACCENT = colors.HexColor("#1f6aa5")


def money(value):
    return f"{float(value):.2f} DH"


# data: قاموس getInvoiceData  |  lines: لائحة getInvoiceLines
def buildInvoicePdf(path, data, lines):
    doc = SimpleDocTemplate(path, pagesize=A4, title=f"Facture {data['number']}",
                            leftMargin=2 * cm, rightMargin=2 * cm,
                            topMargin=2 * cm, bottomMargin=2 * cm)
    styles = getSampleStyleSheet()
    normal = styles["Normal"]
    title = ParagraphStyle("title", parent=styles["Title"], alignment=0, textColor=ACCENT)
    elements = []

    # ---- الرأس ----
    elements.append(Paragraph("FACTURE", title))
    elements.append(Paragraph(f"<b>N° {escape(data['number'])}</b>", normal))
    elements.append(Spacer(1, 0.6 * cm))

    # ---- الزبون (يسار) والمعلومات (يمين) ----
    clientLines = [f"<b>Facturé à</b>", escape(data["client"] or "-")]
    for key in ("phone", "email", "address"):
        if data[key]:
            clientLines.append(escape(data[key]))
    infoLines = [f"<b>Date :</b> {escape(data['date'])}",
                 f"<b>Commande :</b> #{data['order_id']}",
                 f"<b>Paiement :</b> {METHOD_TEXT.get(data['method'], data['method'])}",
                 f"<b>Statut :</b> {PAY_TEXT.get(data['status'], data['status'])}"]
    head = Table([[Paragraph("<br/>".join(clientLines), normal),
                   Paragraph("<br/>".join(infoLines), normal)]],
                 colWidths=[8.5 * cm, 8.5 * cm])
    head.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP")]))
    elements.append(head)
    elements.append(Spacer(1, 0.8 * cm))

    # ---- جدول السطور ----
    rows = [["Produit", "Quantité", "Prix unitaire", "Sous-total"]]
    subtotal = 0.0
    for name, qty, price, sub in lines:
        subtotal += float(sub)
        rows.append([Paragraph(escape(name or "-"), normal), str(qty), money(price), money(sub)])

    table = Table(rows, colWidths=[8 * cm, 2.5 * cm, 3.2 * cm, 3.3 * cm], repeatRows=1)
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), ACCENT),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("ALIGN", (1, 0), (-1, -1), "RIGHT"),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.lightgrey),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f2f6fa")]),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
    ]))
    elements.append(table)
    elements.append(Spacer(1, 0.6 * cm))

    # ---- الخصم والمجموع ----
    discount = round(subtotal - data["total"], 2)
    totals = Table([["Sous-total", money(subtotal)],
                    [f"Remise ({data['remise']:g} %)", f"- {money(discount)}"],
                    ["TOTAL", money(data["total"])]],
                   colWidths=[5 * cm, 4 * cm], hAlign="RIGHT")
    totals.setStyle(TableStyle([
        ("ALIGN", (1, 0), (1, -1), "RIGHT"),
        ("FONTNAME", (0, 2), (-1, 2), "Helvetica-Bold"),
        ("LINEABOVE", (0, 2), (-1, 2), 1, ACCENT),
        ("TEXTCOLOR", (0, 2), (-1, 2), ACCENT),
    ]))
    elements.append(totals)

    doc.build(elements)