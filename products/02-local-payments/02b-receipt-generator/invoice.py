"""
invoice.py — branded PDF receipt / quote / invoice generator.
Supports English + Amharic via Windows "Ebrima" font (Ethiopic).
Pure ReportLab core, testable without server:  python invoice.py --demo
"""
from __future__ import annotations

import io
from typing import Dict, List, Optional

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    BaseDocTemplate, Frame, PageTemplate, Paragraph, Spacer, Table, TableStyle,
)
from reportlab.lib.styles import ParagraphStyle

_FONT_PATH = r'C:\Windows\Fonts\ebrima.ttf'
_BRAND = colors.HexColor('#1a5c3a')
_BG = colors.HexColor('#f4f7f5')
_DARK = colors.HexColor('#20302a')
_GREY = colors.HexColor('#6b7a72')

try:
    pdfmetrics.registerFont(TTFont('Ebrima', _FONT_PATH))
    pdfmetrics.registerFontFamily('Ebrima', normal='Ebrima', bold='Ebrima', italic='Ebrima', boldItalic='Ebrima')
    FONT = 'Ebrima'
except Exception:
    FONT = 'Helvetica'

L10N = {
    'en': {
        'invoice': 'INVOICE', 'quote': 'QUOTATION', 'receipt': 'RECEIPT',
        'bill_to': 'Bill To', 'invoice_no': 'Invoice No', 'date': 'Date',
        'due': 'Due Date', 'qty': 'Qty', 'item': 'Item', 'unit': 'Unit Price',
        'amount': 'Amount', 'subtotal': 'Subtotal', 'vat': 'VAT (15%)',
        'total': 'Total', 'thanks': 'Thank you for your business!',
        'tel': 'Tel', 'tin': 'TIN', 'items': 'Items', 'customer': 'Customer',
    },
    'am': {
        'invoice': 'ደረሰኝ', 'quote': 'ጥቅስ', 'receipt': 'ደረሰኝ',
        'bill_to': 'ለ /የደንበር', 'invoice_no': 'የደረሰኝ ቁጥር', 'date': 'ቀን',
        'due': 'የመክፈያ ቀን', 'qty': 'ብዛት', 'item': 'እቃ', 'unit': 'የአንዱ ዋጋ',
        'amount': 'ድምር', 'subtotal': 'ክፍል', 'vat': 'ቫት (15%)',
        'total': 'ጠቅላላ', 'thanks': 'እናመሰግናለን!',
        'tel': 'ስልክ', 'tin': 'ቲን', 'items': 'እቃዎች', 'customer': 'ደንበር',
    },
}


def _style(font=FONT, size=10, color=_DARK, bold=False, align=0, leading=None):
    return ParagraphStyle(
        f's{size}_{bold}_{align}', fontName=font, fontSize=size, leading=leading or size * 1.45,
        textColor=color, alignment=align, spaceAfter=2,
    )


def build_pdf(doc_type: str, business: Dict, customer: Dict,
              items: List[Dict], lang: str = 'en',
              vat_rate: float = 0.15, currency: str = 'ETB',
              invoice_no: Optional[str] = None, notes: str = '') -> bytes:
    """Render a branded PDF document. Returns PDF bytes."""
    L = L10N.get(lang, L10N['en'])
    show_vat = vat_rate > 0
    subtotal = sum(i.get('qty', 0) * i.get('price', 0) for i in items)
    vat = subtotal * vat_rate if show_vat else 0
    total = subtotal + vat

    def fmt(n): return f"{currency} {n:,.2f}"

    buf = io.BytesIO()
    doc = BaseDocTemplate(buf, pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm,
                          topMargin=16 * mm, bottomMargin=16 * mm,
                          title=f"{doc_type} {invoice_no or ''}")
    frame = Frame(doc.leftMargin, doc.bottomMargin, doc.width, doc.height, id='f')
    doc.addPageTemplates([PageTemplate(id='p', frames=[frame])])

    story = []
    # header
    header = Table(
        [[Paragraph(business.get('name', ''), _style(size=17, bold=True, color=_BRAND)),
          Paragraph(f"<b>{L.get(doc_type, doc_type)}</b><br/>{invoice_no or ''}",
                    _style(size=13, bold=True, align=2))]],
        colWidths=[doc.width * 0.65, doc.width * 0.35])
    header.setStyle(TableStyle([
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 10),
    ]))
    story.append(header)
    # business detail
    biz_lines = [business.get('address', ''), f"{L['tel']}: {business.get('phone', '')}"]
    if business.get('tin'):
        biz_lines.append(f"{L['tin']}: {business['tin']}")
    story.append(Paragraph('<br/>'.join(x for x in biz_lines if x), _style(color=_GREY, size=8.5)))
    story.append(Spacer(1, 8 * mm))

    # info row
    info = Table(
        [[Paragraph(f"<b>{L['bill_to']}</b>", _style(size=9)),
          Paragraph(f"<b>{L['date']}:</b> {customer.get('date', '')}", _style(size=9)),
          Paragraph(f"<b>{L['due']}:</b> {customer.get('due', '')}", _style(size=9))],
         [Paragraph(customer.get('name', ''), _style(size=10, bold=True)),
          Paragraph(customer.get('company', ''), _style(size=9)),
          Paragraph(customer.get('address', ''), _style(size=9))]],
        colWidths=[doc.width * 0.5, doc.width * 0.25, doc.width * 0.25])
    info.setStyle(TableStyle([('VALIGN', (0, 0), (-1, -1), 'TOP')]))
    story.append(info)
    story.append(Spacer(1, 6 * mm))

    # items
    rows = [[Paragraph(f"<b>{L['qty']}</b>", _style(size=8.5)),
             Paragraph(f"<b>{L['item']}</b>", _style(size=8.5)),
             Paragraph(f"<b>{L['unit']}</b>", _style(size=8.5, align=2)),
             Paragraph(f"<b>{L['amount']}</b>", _style(size=8.5, align=2))]]
    for it in items:
        q = it.get('qty', 1); p = it.get('price', 0)
        rows.append([Paragraph(str(q), _style(size=9)),
                     Paragraph(it.get('description', ''), _style(size=9)),
                     Paragraph(fmt(p), _style(size=9, align=2)),
                     Paragraph(fmt(q * p), _style(size=9, align=2))])
    t = Table(rows, colWidths=[doc.width * 0.07, doc.width * 0.56, doc.width * 0.19, doc.width * 0.18])
    t.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), _BRAND),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, _BG]),
        ('GRID', (0, 0), (-1, -1), 0.4, colors.HexColor('#c9d4cd')),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('TOPPADDING', (0, 0), (-1, -1), 6),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
    ]))
    story.append(t)
    story.append(Spacer(1, 5 * mm))

    # totals
    sum_rows = [[Paragraph(L['subtotal'], _style(size=9, align=2)), Paragraph(fmt(subtotal), _style(size=9, align=2))]]
    if show_vat:
        sum_rows.append([Paragraph(L['vat'], _style(size=9, align=2)), Paragraph(fmt(vat), _style(size=9, align=2))])
    sum_rows.append([Paragraph(f"<b>{L['total']}</b>", _style(size=11, bold=True, align=2)),
                     Paragraph(f"<b>{fmt(total)}</b>", _style(size=11, bold=True, align=2, color=_BRAND))])
    st = Table(sum_rows, colWidths=[doc.width * 0.75, doc.width * 0.25])
    st.setStyle(TableStyle([
        ('LINEBELOW', (0, 0), (-1, -2), 0.4, colors.HexColor('#c9d4cd')),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('TOPPADDING', (0, 0), (-1, -1), 4),
    ]))
    story.append(st)
    story.append(Spacer(1, 6 * mm))
    if notes:
        story.append(Paragraph(notes, _style(size=8.5, color=_GREY)))
    story.append(Spacer(1, 8 * mm))
    story.append(Paragraph(L['thanks'], _style(size=10, bold=True, color=_BRAND, align=1)))

    doc.build(story)
    return buf.getvalue()


if __name__ == '__demo__':
    pass
