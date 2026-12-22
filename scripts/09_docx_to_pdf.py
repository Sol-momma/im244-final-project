"""Step 9: make report/IM244C_FinalReport.pdf from the docx, without Microsoft Word.
Run: python3 scripts/09_docx_to_pdf.py   (macOS: uses the installed Times New Roman and Songti fonts)
It reads the docx, so text the team types in Word is included. It supports what this report uses: headings,
paragraphs, bullets, tables, pictures, page breaks and the page number. It stops on anything else it would drop."""
import io, re, sys
from xml.sax.saxutils import escape
from docx import Document
from docx.oxml.ns import qn
from docx.table import Table as DTable
from docx.text.paragraph import Paragraph as DPara
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import cm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import CondPageBreak, Image, KeepTogether, PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

SRC, OUT = "report/IM244C_FinalReport.docx", "report/IM244C_FinalReport.pdf"
FONTS = "/System/Library/Fonts/Supplemental/"
for name, f in (("TNR", ""), ("TNR-B", " Bold"), ("TNR-I", " Italic"), ("TNR-BI", " Bold Italic")):
    pdfmetrics.registerFont(TTFont(name, f"{FONTS}Times New Roman{f}.ttf"))
pdfmetrics.registerFontFamily("TNR", normal="TNR", bold="TNR-B", italic="TNR-I", boldItalic="TNR-BI")
CJK = next(TTFont("CJK", FONTS + "Songti.ttc", subfontIndex=i) for i in range(8)
           if all(ord(c) in TTFont(f"t{i}", FONTS + "Songti.ttc", subfontIndex=i).face.charToGlyph for c in "門壯瀨愛雛記あイ"))
pdfmetrics.registerFont(CJK)
latin = pdfmetrics.getFont("TNR").face.charToGlyph

def markup(p):
    out = []
    for r in p.runs:
        for part in re.findall(r"[ -\u2fff]+|[^ -\u2fff]+|[\n\t]", r.text):
            if part in "\n\t": out.append("<br/>" if part == "\n" else " "); continue
            t = escape(part)
            if any(ord(c) not in latin for c in part): t = f'<font name="CJK">{t}</font>'
            if r.bold: t = f"<b>{t}</b>"
            if r.italic: t = f"<i>{t}</i>"
            attrs = (f' size="{r.font.size.pt:g}"' if r.font.size else "") + (' backColor="yellow"' if r.font.highlight_color else "")
            out.append(f"<font{attrs}>{t}</font>" if attrs else t)
    return "".join(out)

def style(p, in_table=False):
    n = p.style.name; sizes = [r.font.size.pt for r in p.runs if r.font.size]
    size = max(sizes) if sizes else {"Heading 1": 14}.get(n, 12)
    kw = dict(fontName="TNR-B" if n.startswith("Heading") else "TNR", fontSize=size, leading=size * 1.2,
              spaceBefore=0, spaceAfter=0 if in_table else 6, alignment=1 if p.alignment == 1 else 0)
    if n == "Heading 1": kw.update(spaceBefore=12, keepWithNext=1)
    if n == "Heading 2": kw.update(spaceBefore=6, keepWithNext=1)
    if n == "List Bullet": kw.update(leftIndent=18, bulletIndent=6, bulletFontName="TNR", bulletFontSize=12)
    return ParagraphStyle(n, **kw)

def make_table(t):
    data, cmds = [], [("GRID", (0, 0), (-1, -1), 0.5, colors.black), ("VALIGN", (0, 0), (-1, -1), "TOP"),
                      ("LEFTPADDING", (0, 0), (-1, -1), 4), ("RIGHTPADDING", (0, 0), (-1, -1), 4), ("TOPPADDING", (0, 0), (-1, -1), 2), ("BOTTOMPADDING", (0, 0), (-1, -1), 3)]
    for i, row in enumerate(t.rows):
        data.append([[Paragraph(markup(p), style(p, True)) for p in c.paragraphs] for c in row.cells])
        for j, c in enumerate(row.cells):
            shd = c._tc.find(".//" + qn("w:shd"))
            if shd is not None: cmds.append(("BACKGROUND", (j, i), (j, i), colors.HexColor("#" + shd.get(qn("w:fill")))))
    w = [c.width for c in t.rows[0].cells]; full = A4[0] - 5.08 * cm - 12
    total = sum(w) if all(w) else 0
    widths = [full * x / total for x in w] if total else [full / len(w)] * len(w)
    return Table(data, colWidths=widths, style=TableStyle(cmds), repeatRows=1 if len(data) > 1 else 0)

doc = Document(SRC); story = []; pictures = 0; empty_after_table = False
for el in doc.element.body.iterchildren():
    if el.tag == qn("w:tbl"):
        t = DTable(el, doc); m = make_table(t)
        story += [KeepTogether([m]) if len(t.rows) <= 8 else m, Spacer(1, 8)]  # small tables stay on one page
        empty_after_table = True; continue
    if el.tag == qn("w:sectPr"): continue
    if el.tag != qn("w:p"): sys.exit(f"STOPPED. Unsupported content in the docx: {el.tag}")
    p = DPara(el, doc); blips = el.findall(".//" + qn("a:blip"))
    if any(b.get(qn("w:type")) == "page" for b in el.iter(qn("w:br"))): story.append(PageBreak()); empty_after_table = False; continue
    for b in blips:
        ext = el.find(".//" + qn("wp:extent")); w, h = (int(ext.get(k)) / 12700 for k in ("cx", "cy"))
        img = Image(io.BytesIO(doc.part.related_parts[b.get(qn("r:embed"))].blob), w, h); img.keepWithNext = 1  # stay with the caption
        story.append(img); pictures += 1
    st = style(p); nxt = el.getnext()
    if p.style.name.startswith("Heading") and nxt is not None and nxt.tag == qn("w:tbl"):  # let a long table start here and continue on the next page
        st.keepWithNext = 0; story.append(CondPageBreak(130))
    if p.text.strip(): story.append(Paragraph(markup(p), st, bulletText="•" if p.style.name == "List Bullet" else None))
    elif not blips and not empty_after_table: story.append(Spacer(1, 14))
    empty_after_table = False
if pictures != len(doc.inline_shapes): sys.exit(f"STOPPED. {len(doc.inline_shapes)} pictures in the docx, {pictures} placed.")

def footer(c, d):
    c.setFont("TNR", 10); c.drawCentredString(A4[0] / 2, 1.3 * cm, f"IM244C Final Report | Page {d.page}")
pdf = SimpleDocTemplate(OUT, pagesize=A4, leftMargin=2.54*cm, rightMargin=2.54*cm, topMargin=2.54*cm, bottomMargin=2.54*cm,
                        title="IM244C Final Report", author="門間壯宇, 岩瀨友香, 内田愛理, 今村雛乃")
pdf.build(story, onFirstPage=footer, onLaterPages=footer)
print(f"Made {OUT}: {pdf.page} pages, {pictures} pictures")
