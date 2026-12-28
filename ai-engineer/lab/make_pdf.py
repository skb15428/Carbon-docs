# make_pdf.py: prints the shop's handbook as a two-column PDF with headers, footers and ruled tables, as companies do. Test material for reading documents.
import re
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import BaseDocTemplate, Frame, PageTemplate, Paragraph, Spacer, Table, TableStyle
from shop import DOCS
def make(path, names):
    W, H = A4; body = ParagraphStyle("b", fontName="Helvetica", fontSize=9, leading=12); h1 = ParagraphStyle("h1", fontName="Helvetica-Bold", fontSize=15, leading=19, spaceBefore=8); h2 = ParagraphStyle("h2", fontName="Helvetica-Bold", fontSize=11, leading=15, spaceBefore=5); cell = ParagraphStyle("c", fontName="Helvetica", fontSize=7.5, leading=9)
    def page(c, d): c.setFont("Helvetica", 7.5); c.drawString(40, H - 26, "Kaveri Home  |  Customer handbook  |  Internal copy, do not forward"); c.drawString(40, 20, f"Page {d.page}  |  Printed on 1 July 2026  |  kaverihome.example")
    d = BaseDocTemplate(path, pagesize=A4); w = (W - 100) / 2; d.addPageTemplates(PageTemplate(frames=[Frame(40, 36, w, H - 76, id="l"), Frame(60 + w, 36, w, H - 76, id="r")], onPage=page)); out = []
    for n in names:
        title, date, _, text = DOCS[n]; out += [Paragraph(title, h1), Paragraph(f"Valid from {date}", cell)]
        for part in re.split(r"\n?(?=## )", text):
            if not part.strip(): continue
            head, rest = part.strip().split("\n", 1); out.append(Paragraph(head[3:], h2)); rows = [l for l in rest.split("\n") if l.startswith("|")]; plain = " ".join(l for l in rest.split("\n") if not l.startswith("|"))
            if plain: out.append(Paragraph(plain, body))
            if rows: data = [[Paragraph(x.strip(), cell) for x in r.strip("|").split("|")] for r in rows if not set(r) <= set("|- ")]; out += [Spacer(1, 4), Table(data, colWidths=[w * .96 / len(data[0])] * len(data[0]), style=TableStyle([("GRID", (0, 0), (-1, -1), .4, colors.grey), ("VALIGN", (0, 0), (-1, -1), "TOP")])), Spacer(1, 6)]
    d.build(out)
