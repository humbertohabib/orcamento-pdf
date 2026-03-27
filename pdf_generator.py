from __future__ import annotations

from decimal import Decimal
from io import BytesIO

from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT, TA_RIGHT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle


def _currency(value: Decimal | str | int | float) -> str:
    amount = Decimal(str(value))
    return f"R$ {amount:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def build_quote_pdf(company: dict, client: dict, quote: dict) -> bytes:
    buffer = BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        leftMargin=16 * mm,
        rightMargin=16 * mm,
        topMargin=16 * mm,
        bottomMargin=16 * mm,
        title=f"Orçamento {quote['quote_number']}",
    )

    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        "Title",
        parent=styles["Heading1"],
        fontName="Helvetica-Bold",
        fontSize=18,
        leading=22,
        textColor=colors.HexColor("#13315c"),
        spaceAfter=6,
    )
    label_style = ParagraphStyle(
        "Label",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=9,
        textColor=colors.HexColor("#5b6472"),
    )
    body_style = ParagraphStyle(
        "Body",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=9.5,
        leading=13,
        textColor=colors.HexColor("#212936"),
    )
    small_right = ParagraphStyle("SmallRight", parent=body_style, alignment=TA_RIGHT)
    small_left = ParagraphStyle("SmallLeft", parent=body_style, alignment=TA_LEFT)

    story = [
        Paragraph(company["name"], title_style),
        Paragraph(
            f"{company['document']}<br/>{company['address']}<br/>{company['phone']} | "
            f"{company['email']} | {company['website']}",
            body_style,
        ),
        Spacer(1, 8),
    ]

    header_table = Table(
        [
            [
                Paragraph("<b>ORÇAMENTO</b>", title_style),
                Paragraph(
                    f"<b>Número:</b> {quote['quote_number']}<br/>"
                    f"<b>Emissão:</b> {quote['issue_date']}<br/>"
                    f"<b>Validade:</b> {quote['valid_until']}<br/>"
                    f"<b>Status:</b> {quote['status']}",
                    small_right,
                ),
            ]
        ],
        colWidths=[110 * mm, 60 * mm],
    )
    header_table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#f5f7fb")),
                ("BOX", (0, 0), (-1, -1), 0.6, colors.HexColor("#d9deea")),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("LEFTPADDING", (0, 0), (-1, -1), 10),
                ("RIGHTPADDING", (0, 0), (-1, -1), 10),
                ("TOPPADDING", (0, 0), (-1, -1), 10),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 10),
            ]
        )
    )
    story.extend([header_table, Spacer(1, 8)])

    client_table = Table(
        [
            [
                Paragraph("<b>Cliente</b>", label_style),
                Paragraph("<b>Contato</b>", label_style),
            ],
            [
                Paragraph(
                    f"{client['name']}<br/>{client.get('trade_name') or ''}<br/>{client['document']}<br/>"
                    f"{client['street']}, {client['number']} - {client['district']}<br/>"
                    f"{client['city']}/{client['state']} - CEP {client['postal_code']}",
                    body_style,
                ),
                Paragraph(
                    f"{client.get('contact_name') or '-'}<br/>{client.get('contact_role') or '-'}<br/>"
                    f"{client.get('phone') or '-'}<br/>{client.get('whatsapp') or '-'}<br/>"
                    f"{client.get('email') or '-'}",
                    body_style,
                ),
            ],
        ],
        colWidths=[95 * mm, 75 * mm],
    )
    client_table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#eaf1ff")),
                ("BOX", (0, 0), (-1, -1), 0.6, colors.HexColor("#d9deea")),
                ("LINEBELOW", (0, 0), (-1, 0), 0.6, colors.HexColor("#d9deea")),
                ("LEFTPADDING", (0, 0), (-1, -1), 8),
                ("RIGHTPADDING", (0, 0), (-1, -1), 8),
                ("TOPPADDING", (0, 0), (-1, -1), 7),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ]
        )
    )
    story.extend([client_table, Spacer(1, 10)])

    story.append(Paragraph(f"<b>{quote['title']}</b>", styles["Heading2"]))
    if quote.get("description"):
        story.extend([Paragraph(quote["description"], body_style), Spacer(1, 6)])
    if quote.get("scope"):
        story.extend(
            [
                Paragraph("<b>Escopo do orçamento</b>", label_style),
                Paragraph(quote["scope"], body_style),
                Spacer(1, 6),
            ]
        )

    item_rows = [
        [
            Paragraph("<b>Item</b>", label_style),
            Paragraph("<b>Qtd.</b>", label_style),
            Paragraph("<b>Un.</b>", label_style),
            Paragraph("<b>Valor unitário</b>", label_style),
            Paragraph("<b>Desconto</b>", label_style),
            Paragraph("<b>Total</b>", label_style),
        ]
    ]
    for item in quote["items"]:
        item_rows.append(
            [
                Paragraph(item["description"], body_style),
                Paragraph(str(item["quantity"]), small_right),
                Paragraph(item["unit"], small_left),
                Paragraph(_currency(item["unit_price"]), small_right),
                Paragraph(_currency(item["discount"]), small_right),
                Paragraph(_currency(item["line_total"]), small_right),
            ]
        )

    items_table = Table(
        item_rows,
        colWidths=[71 * mm, 16 * mm, 18 * mm, 27 * mm, 22 * mm, 24 * mm],
        repeatRows=1,
    )
    items_table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#13315c")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("BOX", (0, 0), (-1, -1), 0.6, colors.HexColor("#d9deea")),
                ("INNERGRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#d9deea")),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f8faff")]),
                ("LEFTPADDING", (0, 0), (-1, -1), 6),
                ("RIGHTPADDING", (0, 0), (-1, -1), 6),
                ("TOPPADDING", (0, 0), (-1, -1), 6),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ]
        )
    )
    story.extend([items_table, Spacer(1, 8)])

    totals_table = Table(
        [
            ["Subtotal", _currency(quote["subtotal"])],
            ["Desconto geral", _currency(quote["discount_amount"])],
            ["Frete", _currency(quote["shipping_amount"])],
            ["Impostos", _currency(quote["tax_amount"])],
            ["Valor total", _currency(quote["total"])],
        ],
        colWidths=[38 * mm, 35 * mm],
        hAlign="RIGHT",
    )
    totals_table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -2), colors.HexColor("#f5f7fb")),
                ("BACKGROUND", (0, -1), (-1, -1), colors.HexColor("#dbe8ff")),
                ("TEXTCOLOR", (0, -1), (-1, -1), colors.HexColor("#13315c")),
                ("FONTNAME", (0, 0), (-1, -1), "Helvetica-Bold"),
                ("BOX", (0, 0), (-1, -1), 0.6, colors.HexColor("#d9deea")),
                ("INNERGRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#d9deea")),
                ("ALIGN", (1, 0), (1, -1), "RIGHT"),
                ("LEFTPADDING", (0, 0), (-1, -1), 8),
                ("RIGHTPADDING", (0, 0), (-1, -1), 8),
                ("TOPPADDING", (0, 0), (-1, -1), 6),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
            ]
        )
    )
    story.extend([totals_table, Spacer(1, 8)])

    detail_blocks = [
        ("Condições de pagamento", quote.get("payment_terms") or "A definir."),
        ("Prazo de entrega ou execução", quote.get("delivery_time") or "A combinar."),
        ("Garantia", quote.get("warranty") or "Conforme legislação aplicável."),
        ("Observações adicionais", quote.get("notes") or "Sem observações adicionais."),
    ]
    for title, text in detail_blocks:
        story.append(Paragraph(f"<b>{title}</b>", label_style))
        story.append(Paragraph(text, body_style))
        story.append(Spacer(1, 4))

    story.append(Spacer(1, 10))
    story.append(
        Paragraph(
            "Este orçamento foi gerado digitalmente e pode ser enviado por e-mail ou WhatsApp ao cliente.",
            body_style,
        )
    )

    doc.build(story)
    return buffer.getvalue()
