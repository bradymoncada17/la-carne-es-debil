from pathlib import Path
import html, json, re, zipfile
ROOT = Path(__file__).parent
book = json.loads((ROOT/'content.js').read_text(encoding='utf-8')[len('const BOOK = '):].rstrip(' ;\n'))
out = ROOT/'downloads/la-carne-es-debil.epub'
out.parent.mkdir(exist_ok=True)

def paras(text):
    chunks = re.split(r'(?<=[.!?])\s+(?=[A-ZÁÉÍÓÚÜ¿¡«"0-9])', text.strip())
    return [' '.join(chunks[i:i+3]) for i in range(0, len(chunks), 3)]

def xhtml(title, body):
    return f'''<?xml version="1.0" encoding="utf-8"?>\n<!DOCTYPE html>\n<html xmlns="http://www.w3.org/1999/xhtml" xmlns:epub="http://www.idpf.org/2007/ops" lang="es">\n<head><meta charset="utf-8"/><title>{html.escape(title)}</title><link rel="stylesheet" type="text/css" href="style.css"/></head>\n<body>{body}</body></html>'''

style = '''body{font-family:Georgia,serif;line-height:1.65;color:#211b1d;margin:5%}h1{font-family:Arial,sans-serif;text-transform:uppercase;letter-spacing:-.03em}h2{font-size:1.6em;border-bottom:.08em solid #8e1737;padding-bottom:.4em}h3{font-family:Arial,sans-serif;color:#8e1737;font-size:.75em;letter-spacing:.15em;text-transform:uppercase}.cover{text-align:center}.cover img{max-width:100%;max-height:80vh}.meta{color:#716768;font-family:Arial,sans-serif;font-size:.85em}.quote{border-left:.2em solid #8e1737;padding-left:1em;font-style:italic}a{color:#8e1737}'''
container = '''<?xml version="1.0" encoding="UTF-8"?><container version="1.0" xmlns="urn:oasis:names:tc:opendocument:xmlns:container"><rootfiles><rootfile full-path="OEBPS/content.opf" media-type="application/oebps-package+xml"/></rootfiles></container>'''
nav_items = ''.join(f'<li><a href="chapter-{i+1}.xhtml">{html.escape(s["title"])}</a></li>' for i,s in enumerate(book['sections']))
nav = xhtml('Índice', f'<nav epub:type="toc" id="toc"><h1>Índice</h1><ol>{nav_items}</ol></nav>')
cover = xhtml('Portada', '<section class="cover"><img src="cover.png" alt="Portada de La Carne es Débil"/><h1>La Carne es Débil</h1><p class="meta">Brady Moncada · No ficción / Opinión</p></section>')
manifest = ['''<?xml version="1.0" encoding="utf-8"?>\n<package xmlns="http://www.idpf.org/2007/opf" xmlns:dc="http://purl.org/dc/elements/1.1/" xmlns:dcterms="http://purl.org/dc/terms/" unique-identifier="book-id" version="3.0">\n<metadata><dc:identifier id="book-id">la-carne-es-debil-brady-moncada</dc:identifier><dc:title>La Carne es Débil</dc:title><dc:language>es</dc:language><dc:creator>Brady Moncada</dc:creator><meta property="dcterms:modified">2026-12-20T15:00:00Z</meta><meta name="cover" content="cover-image"/></metadata><manifest>''']
manifest += ['<item id="nav" href="nav.xhtml" media-type="application/xhtml+xml" properties="nav"/>','<item id="style" href="style.css" media-type="text/css"/>','<item id="cover-image" href="cover.png" media-type="image/png" properties="cover-image"/>','<item id="cover-page" href="cover.xhtml" media-type="application/xhtml+xml"/>']
for i in range(len(book['sections'])): manifest.append(f'<item id="chapter{i+1}" href="chapter-{i+1}.xhtml" media-type="application/xhtml+xml"/>')
manifest.append('</manifest><spine><itemref idref="cover-page"/><itemref idref="nav"/>')
for i in range(len(book['sections'])): manifest.append(f'<itemref idref="chapter{i+1}"/>')
manifest.append('</spine></package>')
opf=''.join(manifest)
with zipfile.ZipFile(out,'w') as z:
    z.writestr('mimetype','application/epub+zip',compress_type=zipfile.ZIP_STORED)
    z.writestr('META-INF/container.xml',container)
    z.writestr('OEBPS/style.css',style)
    z.writestr('OEBPS/cover.png',(ROOT/'cover.png').read_bytes())
    z.writestr('OEBPS/cover.xhtml',cover)
    z.writestr('OEBPS/nav.xhtml',nav)
    z.writestr('OEBPS/content.opf',opf)
    for i,s in enumerate(book['sections']):
        body=f'<h3>{html.escape(s["label"])}</h3><h2>{html.escape(s["title"])}</h2><p class="meta">{html.escape(s["intro"])}</p>' + ''.join(f'<p>{html.escape(p)}</p>' for p in paras(s['body']))
        z.writestr(f'OEBPS/chapter-{i+1}.xhtml',xhtml(s['title'],body))
print(out)
