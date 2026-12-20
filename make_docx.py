from pathlib import Path
import json
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.section import WD_SECTION
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

ROOT = Path(__file__).parent
book = json.loads((ROOT / 'content.js').read_text(encoding='utf-8')[len('const BOOK = '):].rstrip(' ;\n'))
out = ROOT / 'public' / 'downloads' / 'la-carne-es-debil.docx'
doc = Document()
sec = doc.sections[0]
sec.top_margin = Inches(.72); sec.bottom_margin = Inches(.72); sec.left_margin = Inches(.82); sec.right_margin = Inches(.82)
styles = doc.styles
styles['Normal'].font.name = 'Georgia'; styles['Normal'].font.size = Pt(11); styles['Normal']._element.rPr.rFonts.set(qn('w:eastAsia'), 'Georgia')
for name in ('Title', 'Heading 1', 'Heading 2'):
    styles[name].font.name = 'Arial'; styles[name]._element.rPr.rFonts.set(qn('w:eastAsia'), 'Arial')
styles['Heading 1'].font.color.rgb = RGBColor(142, 23, 55)

p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.add_run().add_picture(str(ROOT / 'public' / 'cover.png'), width=Inches(4.3))
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run('LA CARNE '); r.bold = True; r.font.size = Pt(28)
r = p.add_run('ES DÉBIL'); r.bold = True; r.font.size = Pt(28); r.font.color.rgb = RGBColor(142,23,55)
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER; p.add_run('Brady Moncada · No ficción / Opinión').italic = True
doc.add_page_break()

doc.add_heading('Índice', level=1)
for i, s in enumerate(book['sections'], 1):
    doc.add_paragraph(f'{i:02d}. {s["title"]}')
doc.add_page_break()

for i, s in enumerate(book['sections']):
    if i:
        doc.add_page_break()
    p = doc.add_paragraph(); r = p.add_run(s['label'].upper()); r.bold = True; r.font.size = Pt(9); r.font.color.rgb = RGBColor(142,23,55)
    doc.add_heading(s['title'], level=1)
    p = doc.add_paragraph(s['intro']); p.style = doc.styles['Subtitle']
    text = s['body']
    import re
    chunks = re.split(r'(?<=[.!?])\s+(?=[A-ZÁÉÍÓÚÜ¿¡«"0-9])', text.strip())
    for j in range(0, len(chunks), 3):
        doc.add_paragraph(' '.join(chunks[j:j+3]))

# Footer with title and page numbering.
for section in doc.sections:
    footer = section.footer.paragraphs[0]
    footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
    footer.add_run('La Carne es Débil  ·  Brady Moncada').font.size = Pt(8)
doc.save(out)
print(out)
