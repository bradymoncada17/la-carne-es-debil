from pathlib import Path
import base64, html, json, re, shutil, subprocess, zipfile

ROOT = Path(__file__).parent
PUBLIC = ROOT / 'public'
DOWNLOADS = PUBLIC / 'downloads'
DOWNLOADS.mkdir(parents=True, exist_ok=True)
raw = (PUBLIC / 'manuscript.txt').read_text(encoding='utf-8')
lines = raw.splitlines()

meta = {
    'title': 'La Carne es Débil',
    'author': 'Brady Moncada',
    'description': 'En un mundo donde lo bello es la prioridad y dignidad de todo ser humano, existe lo inherente que es imposible de expulsar de nuestro ser, porque somos alma y carne juntas, si uno de estos dos pilares faltase, en nosotros mismos como seres humanos, moriríamos de inmediato.',
    'category': 'No ficción · Opinión',
}
section_titles = [
    'La Verdad del Alma (Parte 1)', 'La Verdad del Alma (Parte2)', 'La Verdad del Alma (Parte 3)',
    'Incertidumbre Metafísica (Parte 1)', 'Incertidumbre Metafísica (Parte 2)', 'Incertidumbre Metafísica (Parte 3)',
    'Anatomía de un alma vulnerada', 'La carne que siente antes de razonar'
]
# The manuscript currently contains eight named reading sections after the opening metadata.
sections = []
for i, title in enumerate(section_titles):
    try:
        start = next(j for j, line in enumerate(lines) if line.strip() == title)
    except StopIteration:
        continue
    end = len(lines)
    for j in range(start + 1, len(lines)):
        if lines[j].strip() in section_titles and lines[j].strip() != title:
            end = j
            break
    body = ' '.join(x.strip() for x in lines[start + 1:end] if x.strip() and not set(x.strip()) <= {'-'}).strip()
    body = re.sub(r'\s+', ' ', body)
    if body:
        intro_map = {
            'La Verdad del Alma (Parte 1)': 'Una primera aproximación al significado bíblico del alma y a la relación entre cuerpo, vida y conciencia.',
            'La Verdad del Alma (Parte2)': 'La investigación continúa a través de otros pasajes y de la pregunta por aquello que forma al ser humano.',
            'La Verdad del Alma (Parte 3)': 'El cuerpo, la conciencia y la mortalidad aparecen como partes de una misma experiencia humana.',
            'Incertidumbre Metafísica (Parte 1)': 'Adán, la soledad y el deseo de una compañía semejante abren el dilema de la existencia compartida.',
            'Incertidumbre Metafísica (Parte 2)': 'La decisión de Eva y Adán se observa desde la tensión entre deseo, libertad y obediencia.',
            'Incertidumbre Metafísica (Parte 3)': 'Una interpretación sobre el apego, la tentación y la fragilidad de la carne.',
            'Anatomía de un alma vulnerada': 'La sangre, el cerebro y la respiración revelan la dimensión corporal de la voluntad.',
            'La carne que siente antes de razonar': 'Los sentidos y los impulsos del organismo intervienen antes de que la razón alcance a responder.',
        }.get(title, '')
        sections.append({'title': title, 'label': 'Ensayo', 'intro': intro_map, 'body': body})

# Include the opening description as a short prologue, then the extracted sections.
sections.insert(0, {
    'title': 'La Carne es Débil', 'label': 'Prólogo',
    'intro': 'Una reflexión íntima sobre la vida, el mal, la muerte y la tensión entre el alma y la carne.',
    'body': ' '.join(x.strip() for x in lines[8:10] if x.strip())
})

content_js = 'const BOOK = ' + json.dumps({'meta': meta, 'sections': sections}, ensure_ascii=False, indent=2) + ';\n'
(ROOT / 'content.js').write_text(content_js, encoding='utf-8')

# Readable paragraphs for exported formats.
def paragraphs(text):
    chunks = re.split(r'(?<=[.!?])\s+(?=[A-ZÁÉÍÓÚÜ¿¡«"0-9])', text.strip())
    return [' '.join(chunks[i:i+3]) for i in range(0, len(chunks), 3)]

cover_data = base64.b64encode((PUBLIC / 'cover.png').read_bytes()).decode('ascii')
cover_uri = 'data:image/png;base64,' + cover_data

html_parts = [f'''<!doctype html><html lang="es"><head><meta charset="utf-8"><title>{html.escape(meta['title'])}</title><style>
@page{{size:A5;margin:20mm 18mm}}body{{font-family:Georgia,serif;color:#211b1d;line-height:1.7;font-size:11pt}}.cover{{text-align:center;page-break-after:always}}.cover img{{width:90%;max-height:205mm;object-fit:contain}}h1{{font:700 30pt Arial,sans-serif;letter-spacing:-1px;text-transform:uppercase;margin:12mm 0 4mm}}h1 span{{color:#8e1737}}h2{{font-size:21pt;page-break-before:always;border-bottom:1px solid #8e1737;padding-bottom:6mm}}h3{{font-family:Arial,sans-serif;color:#8e1737;font-size:8pt;letter-spacing:2px;text-transform:uppercase}}.meta{{font-family:Arial,sans-serif;color:#716768;font-size:9pt}}p{{margin:0 0 5mm}}.quote{{border-left:2px solid #8e1737;padding-left:5mm;font-style:italic;color:#5d5657}}.contents{{page-break-after:always}}.contents li{{margin:3mm 0}}
</style></head><body><section class="cover"><img src="{cover_uri}" alt="Portada"><h1>La Carne <span>es Débil</span></h1><p class="meta">Brady Moncada · No ficción / Opinión</p></section><section class="contents"><h2>Índice</h2><ol>''']
for s in sections:
    html_parts.append(f'<li>{html.escape(s["title"])}</li>')
html_parts.append('</ol></section>')
for s in sections:
    html_parts.append(f'<section><h3>{html.escape(s["label"])}</h3><h2>{html.escape(s["title"])}</h2><p class="meta">{html.escape(s["intro"])}</p>')
    for p in paragraphs(s['body']):
        html_parts.append(f'<p>{html.escape(p)}</p>')
    html_parts.append('</section>')
html_parts.append('</body></html>')
export_html = ''.join(html_parts)
(DOWNLOADS / 'la-carne-es-debil.html').write_text(export_html, encoding='utf-8')

# Plain text export.
txt = [meta['title'], f'Autor: {meta["author"]}', meta['category'], '', 'ÍNDICE']
txt += [f'{i+1:02d}. {s["title"]}' for i, s in enumerate(sections)]
txt += ['']
for i, s in enumerate(sections):
    txt += [s['title'].upper(), s['intro'], '']
    txt += paragraphs(s['body'])
    txt += ['', '-' * 60, '']
(DOWNLOADS / 'la-carne-es-debil.txt').write_text('\n'.join(txt), encoding='utf-8')

# EPUB 3 export.
epub = DOWNLOADS / 'la-carne-es-debil.epub'
epub_style = '''body{font-family:Georgia,serif;line-height:1.65;color:#211b1d}h1{font-family:sans-serif;text-transform:uppercase}h2{font-size:1.6em;border-bottom:.08em solid #8e1737;padding-bottom:.4em}h3{font-family:sans-serif;color:#8e1737;font-size:.75em;letter-spacing:.15em;text-transform:uppercase}.cover{text-align:center}.cover img{max-width:100%;max-height:90vh}.meta{color:#716768;font-family:sans-serif;font-size:.85em}.quote{border-left:.2em solid #8e1737;padding-left:1em;font-style:italic}'''
epub_book = ['<?xml version="1.0" encoding="utf-8"?><!DOCTYPE html><html xmlns="http://www.w3.org/1999/xhtml" lang="es"><head><title>La Carne es Débil</title><link rel="stylesheet" href="style.css"/></head><body>']
epub_book.append('<div class="cover"><img src="cover.png" alt="Portada de La Carne es Débil"/><h1>La Carne es Débil</h1><p class="meta">Brady Moncada · No ficción / Opinión</p></div><h2>Índice</h2><ol>')
for i, s in enumerate(sections): epub_book.append(f'<li><a href="chapter-{i+1}.xhtml">{html.escape(s["title"])}</a></li>')
epub_book.append('</ol></body></html>')
container = '<?xml version="1.0" encoding="UTF-8"?><container version="1.0" xmlns="urn:oasis:names:tc:opendocument:xmlns:container"><rootfiles><rootfile full-path="OEBPS/content.opf" media-type="application/oebps-package+xml"/></rootfiles></container>'
manifest = ['<?xml version="1.0" encoding="utf-8"?><package xmlns="http://www.idpf.org/2007/opf" unique-identifier="book-id" version="3.0"><metadata xmlns:dc="http://purl.org/dc/elements/1.1/"><dc:identifier id="book-id">la-carne-es-debil-brady-moncada</dc:identifier><dc:title>La Carne es Débil</dc:title><dc:language>es</dc:language><dc:creator>Brady Moncada</dc:creator><meta property="dcterms:modified">2026-12-20T00:00:00Z</meta></metadata><manifest><item id="nav" href="nav.xhtml" media-type="application/xhtml+xml" properties="nav"/><item id="style" href="style.css" media-type="text/css"/><item id="cover" href="cover.png" media-type="image/png" properties="cover-image"/>']
for i in range(len(sections)): manifest.append(f'<item id="chapter{i+1}" href="chapter-{i+1}.xhtml" media-type="application/xhtml+xml"/>')
manifest.append('</manifest><spine>')
for i in range(len(sections)): manifest.append(f'<itemref idref="chapter{i+1}"/>')
manifest.append('</spine></package>')
with zipfile.ZipFile(epub, 'w') as z:
    z.writestr('mimetype', 'application/epub+zip', compress_type=zipfile.ZIP_STORED)
    z.writestr('META-INF/container.xml', container)
    z.writestr('OEBPS/style.css', epub_style)
    z.writestr('OEBPS/cover.png', (PUBLIC / 'cover.png').read_bytes())
    z.writestr('OEBPS/nav.xhtml', ''.join(epub_book))
    for i, s in enumerate(sections):
        parts = [f'<?xml version="1.0" encoding="utf-8"?><!DOCTYPE html><html xmlns="http://www.w3.org/1999/xhtml" lang="es"><head><title>{html.escape(s["title"])}</title><link rel="stylesheet" href="style.css"/></head><body><h3>{html.escape(s["label"])}</h3><h2>{html.escape(s["title"])}</h2><p class="meta">{html.escape(s["intro"])}</p>']
        parts += [f'<p>{html.escape(p)}</p>' for p in paragraphs(s['body'])]
        parts.append('</body></html>')
        z.writestr(f'OEBPS/chapter-{i+1}.xhtml', ''.join(parts))

# LibreOffice conversions from the print-ready HTML.
source = DOWNLOADS / '_source.html'
source.write_text(export_html, encoding='utf-8')
for target in ('docx', 'pdf'):
    subprocess.run(['libreoffice', '--headless', '--convert-to', target, '--outdir', str(DOWNLOADS), str(source)], check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    produced = DOWNLOADS / f'_source.{target}'
    final = DOWNLOADS / f'la-carne-es-debil.{target}'
    if produced.exists(): produced.replace(final)
source.unlink(missing_ok=True)
print(json.dumps({'sections': len(sections), 'exports': sorted(p.name for p in DOWNLOADS.iterdir())}, ensure_ascii=False))
