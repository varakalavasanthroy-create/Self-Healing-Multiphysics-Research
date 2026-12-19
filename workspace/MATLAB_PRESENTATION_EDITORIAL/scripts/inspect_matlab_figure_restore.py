"""Inspect archived source panels and the editable slide objects they replace."""
from pathlib import Path
from zipfile import ZipFile
import posixpath

import pymupdf as fitz
from lxml import etree
from PIL import Image, ImageDraw

root = Path(__file__).resolve().parents[2]
out = root / 'MATLAB_PRESENTATION_MATLAB_IMAGES'
out.mkdir(exist_ok=True)
pages = (2, 3, 9, 10, 32, 97, 129, 131, 133, 135, 137, 139, 162, 205)
with fitz.open(root / 'MATLAB_IMAGE_ATLAS/ti.pdf') as atlas:
    for index in range(0, len(pages), 6):
        subset = pages[index:index + 6]
        preview = Image.new('RGB', (1440, 360 * 3), '#eeeeee')
        draw = ImageDraw.Draw(preview)
        for cell, page_num in enumerate(subset):
            page = atlas[page_num - 1]
            pix = page.get_pixmap(alpha=False)
            page_image = Image.frombytes('RGB', (pix.width, pix.height), pix.samples)
            page_image.thumbnail((706, 328))
            x, y = (cell % 2) * 720, (cell // 2) * 360
            preview.paste(page_image, (x + (720 - page_image.width) // 2, y + 15))
            draw.text((x + 16, y + 340), f'Atlas page {page_num}', fill='black')
        preview.save(out / f'source_review_{index // 6 + 1}.png')

ns = {
    'p': 'http://schemas.openxmlformats.org/presentationml/2006/main',
    'a': 'http://schemas.openxmlformats.org/drawingml/2006/main',
    'm': 'http://schemas.openxmlformats.org/officeDocument/2006/math',
    'r': 'http://schemas.openxmlformats.org/officeDocument/2006/relationships',
}
with ZipFile(root / 'MATLAB_PRESENTATION_EDITORIAL/MATLAB_Self_Healing_15_Stage_Editorial.pptx') as deck:
    for num in range(1, 16):
        slide = etree.fromstring(deck.read(f'ppt/slides/slide{num}.xml'))
        rels = etree.fromstring(deck.read(f'ppt/slides/_rels/slide{num}.xml.rels'))
        paths = {rel.get('Id'): posixpath.normpath(posixpath.join('ppt/slides', rel.get('Target'))) for rel in rels}
        print(f'--- Slide {num}')
        for shape in slide.find('.//p:spTree', ns):
            prop = shape.find('.//p:cNvPr', ns)
            if prop is None:
                continue
            tr = shape.find('./p:spPr/a:xfrm', ns)
            if tr is None:
                coords = ''
            else:
                pt = tr.find('a:off', ns)
                sz = tr.find('a:ext', ns)
                coords = tuple(round(int(v) / 914400, 2) for v in (pt.get('x'), pt.get('y'), sz.get('cx'), sz.get('cy')))
            para = ' '.join(shape.xpath('.//a:t/text()|.//m:t/text()', namespaces=ns))
            blip = shape.find('.//a:blip', ns)
            media = paths[blip.get(f"{{{ns['r']}}}embed")] if blip is not None else ''
            if num in (2, 4, 12, 15) or media or 'MATLAB Engineering Report' in para:
                print(prop.get('id'), prop.get('name'), coords, para, media)
