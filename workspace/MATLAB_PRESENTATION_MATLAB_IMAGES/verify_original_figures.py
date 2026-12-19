"""Validate original assets, equation preservation, and PowerPoint/PDF rendering."""
from hashlib import sha256
from io import BytesIO
import json
from zipfile import ZipFile

import pymupdf as fitz
from lxml import etree
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont, ImageStat

from restore_original_figures import BASE, KEEP, NS, OUT, ROOT, STEM, rel_path, slide_path, tag


def digest(data):
    return sha256(data).hexdigest()


def equation_content(slide):
    return [etree.tostring(node, method='c14n', exclusive=True)
            for node in slide.findall('.//m:oMath', NS)]


def contact_sheet(images):
    width, height = 640, 377
    canvas = Image.new('RGB', (3*width, 5*height), '#eeeeee')
    draw = ImageDraw.Draw(canvas)
    font = ImageFont.truetype('times.ttf', 17)
    for i, image in enumerate(images):
        thumbnail = image.copy()
        thumbnail.thumbnail((width-12, height-21))
        x, y = (i%3)*width, (i//3)*height
        canvas.paste(thumbnail, (x+(width-thumbnail.width)//2, y+4))
        draw.text((x+7,y+height-18), f'Slide {i+1}', fill='black', font=font)
    canvas.save(OUT/'Original_Figures_Preview.png')


def main():
    manifest = json.loads((OUT/'Original_Figure_Sources.json').read_text(encoding='utf-8'))
    assert digest(BASE.read_bytes()) == manifest['baseline_sha256']
    assert [item['slide'] for item in manifest['figures']] == list(range(1, 16))
    deck = OUT/(STEM+'.pptx')
    pdf = OUT/(STEM+'.pdf')
    renders = []
    comparison = []
    equation_count = 0
    with ZipFile(BASE) as original, ZipFile(deck) as revised, fitz.open(pdf) as document:
        assert revised.testzip() is None
        assert not any('notesSlide' in name or 'notesMaster' in name for name in revised.namelist())
        assert len(document)==15
        for entry in manifest['figures']:
            number = entry['slide']
            base_slide = etree.fromstring(original.read(slide_path(number)))
            slide = etree.fromstring(revised.read(slide_path(number)))
            if number in KEEP:
                assert original.read(slide_path(number)) == revised.read(slide_path(number))
            titles = './/p:sp[p:nvSpPr/p:cNvPr/@name="TITLE"]//a:t/text()'
            assert slide.xpath(titles, namespaces=NS) == base_slide.xpath(titles, namespaces=NS)

            equations = equation_content(slide)
            baseline_equations = equation_content(base_slide)
            equation_count += len(equations)
            if number == 12:
                # Four single-symbol labels belonged to the removed censoring sketch.
                baseline_equations = baseline_equations[:4]+baseline_equations[-1:]
            assert equations == baseline_equations, number

            pictures = slide.findall('.//p:pic', NS)
            assert len(pictures) == 1, number
            picture = pictures[0]
            rid = picture.find('.//a:blip', NS).get(tag('r', 'embed'))
            rels = etree.fromstring(revised.read(rel_path(number)))
            media_path = next(r.get('Target') for r in rels if r.get('Id') == rid)
            assert 'ppt/'+media_path.removeprefix('../') == entry['embedded_media']
            source = (ROOT/entry['source']).read_bytes()
            embedded = revised.read(entry['embedded_media'])
            assert digest(source) == entry['source_sha256']
            assert digest(embedded) == entry['embedded_sha256']
            crop = entry['crop']
            if isinstance(crop, list):
                with Image.open(BytesIO(source)) as orig_image, Image.open(BytesIO(embedded)) as ppt_image:
                    assert ImageChops.difference(ppt_image.convert('RGB'), orig_image.crop(crop).convert('RGB')).getbbox() is None
            elif crop is None:
                assert source == embedded

            size = picture.find('./p:spPr/a:xfrm/a:ext', NS)
            pw, ph = entry['pixel_dimensions']
            assert abs((int(size.get('cx'))/int(size.get('cy')))/(pw/ph)-1) < .001, number
            page = document[number-1]
            assert tuple(page.rect) == (0,0,960,540)
            assert len(page.get_image_info()) == 1, number
            assert 'MATLAB Engineering Report' in page.get_text(), number
            fonts = {font[3] for font in document.get_page_fonts(number-1)}
            assert all('TimesNewRoman' in font or 'CambriaMath' in font for font in fonts), fonts
            native = Image.open(OUT/'rendered_slides'/f'slide-{number:02d}.png').convert('RGB')
            assert native.size == (1920,1080)
            raster = page.get_pixmap(matrix=fitz.Matrix(2,2), alpha=False)
            image = Image.frombytes('RGB', (raster.width, raster.height), raster.samples)
            diff = ImageChops.difference(image.filter(ImageFilter.GaussianBlur(2)),
                                        native.filter(ImageFilter.GaussianBlur(2)))
            mean_difference = round(sum(ImageStat.Stat(diff).mean)/3, 3)
            assert mean_difference < 5, (number,mean_difference)
            comparison.append(mean_difference)
            renders.append(native)

    assert equation_count == 48
    contact_sheet(renders)
    quality = {
        'slide_count': len(renders), 'pdf_page_count': 15,
        'archived_figures': len(manifest['figures']), 'speaker_notes_parts': 0,
        'native_math_objects': equation_count, 'governing_and_result_equations_preserved': True,
        'max_mean_blurred_pdf_vs_native_render_delta': max(comparison),
        'pptx_sha256': digest(deck.read_bytes()), 'pdf_sha256': digest(pdf.read_bytes()),
    }
    (OUT/'Original_Figures_Quality_Checks.json').write_text(json.dumps(quality, indent=2)+'\n', encoding='utf-8')
    print('Verified 15 slides, one archived source image per slide, zero speaker notes, and the native equations.')


if __name__ == '__main__':
    main()
