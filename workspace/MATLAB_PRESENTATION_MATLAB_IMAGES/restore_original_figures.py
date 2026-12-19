"""Replace slide redraws with the archived source PNGs and original panel crops."""
from copy import deepcopy
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED

from lxml import etree
from PIL import Image


OUT = Path(__file__).resolve().parent
ROOT = OUT.parent
BASE_DIR = ROOT / 'MATLAB_PRESENTATION_EDITORIAL'
BASE = BASE_DIR / 'MATLAB_Self_Healing_15_Stage_Editorial.pptx'
STEM = 'MATLAB_Self_Healing_15_Stage_Original_Figures'
ARCHIVE = ROOT / 'SHC-Research/imports/analytical-9e20085dd0f6/06_computational_workflow/visualizations/2d_figures'
REPORT = ROOT / 'MATLAB_ONLY_REPORT/figures'
ORIGINALS = ROOT / 'MATLAB_PRESENTATION_OPTIMIZED/figures_original'
NS = {
    'p': 'http://schemas.openxmlformats.org/presentationml/2006/main',
    'a': 'http://schemas.openxmlformats.org/drawingml/2006/main',
    'r': 'http://schemas.openxmlformats.org/officeDocument/2006/relationships',
    'm': 'http://schemas.openxmlformats.org/officeDocument/2006/math',
    'rel': 'http://schemas.openxmlformats.org/package/2006/relationships',
}
EMUS = 914400

# Destination figure box in inches, source PNG, atlas page, and optional source crop.
# Source pixels are copied directly for each crop and are never resized or recoloured.
SOURCES = {
    2: ((.82, 2.15, 11.68, 2.97), REPORT/'frozen_values.png', 131, None),
    4: ((6.35, 1.31, 6.39, 3.97), ARCHIVE/'01_geometry.png', 2, (0, 209, 1080, 850)),
    5: ((4.38, 1.09, 8.39, 4.73), ARCHIVE/'02_crack_field.png', 3, None),
    8: ((4.40, 1.11, 8.38, 4.81), ARCHIVE/'08_shell_failure_probability.png', 9, None),
    9: ((.56, 1.12, 12.21, 3.89), REPORT/'population_convergence.png', 133, None),
    10: ((.56, 1.11, 12.21, 3.89), REPORT/'rupture_sensitivity.png', 135, None),
    11: ((.56, 1.09, 12.21, 3.77), REPORT/'design_screen.png', 129, None),
    12: ((6.06, 1.22, 6.70, 4.05), ARCHIVE/'09_weibull_sensitivity.png', 10, None),
    13: ((4.47, 1.14, 8.30, 4.78), REPORT/'synthetic_rates.png', 139, (0, 0, 1193, 840)),
    14: ((4.57, 1.15, 8.18, 4.79), REPORT/'synthetic_rates.png', 139, (1193, 0, 2430, 840)),
    15: ((.56, 1.04, 12.21, 3.88), REPORT/'shell_loading_angles.png', 137, None),
}

# These pictures were already sourced from the original archives in the editorial deck.
KEEP = {
    1: (ORIGINALS/'01_geometry_capsule_cutaway.png', 203, ORIGINALS/'01_display_geometry_capsule_cutaway.png'),
    3: (ORIGINALS/'03_3D_01_random_capsule_placement_and_crack.png', 35, None),
    6: (ORIGINALS/'06_06_three_region_stress.png', 7, None),
    7: (ORIGINALS/'07_05_C2_angular_response.png', 6, None),
}

FOOTERS = {
    2: 'MATLAB Engineering Report, §2.  Archived benchmark differences, ti.pdf, p. 131.',
    4: 'MATLAB Engineering Report, §4, Eqs. (1–2).  Original crack–capsule section, ti.pdf, p. 2.',
    5: 'MATLAB Engineering Report, §5, Eq. (6).  Archived Williams field, ti.pdf, p. 3.',
    8: 'MATLAB Engineering Report, §8, Eqs. (17–18).  Archived point-law curves, ti.pdf, p. 9.',
    12: 'MATLAB Engineering Report, §12, Eqs. (26–27).  Desktop Phase 11 fit.  Forward plot, ti.pdf, p. 10.',
    15: 'MATLAB Engineering Report, §§15–15.1.  Archived Phase 4 stress maps, ti.pdf, p. 137.',
}


def tag(prefix, name):
    return f'{{{NS[prefix]}}}{name}'


def digest(data):
    return sha256(data).hexdigest()


def as_xml(node):
    return etree.tostring(node, encoding='UTF-8', xml_declaration=True, standalone=True)


def slide_path(number):
    return f'ppt/slides/slide{number}.xml'


def rel_path(number):
    return f'ppt/slides/_rels/slide{number}.xml.rels'


def shapes(slide):
    tree = slide.find('.//p:spTree', NS)
    nodes = [node for node in tree if node.find('.//p:cNvPr', NS) is not None]
    return tree, {int(node.find('.//p:cNvPr', NS).get('id')): node for node in nodes}


def set_text(shape, text):
    old_runs = shape.findall('.//a:t', NS)
    assert len(old_runs) == 1
    old_runs[0].text = text


def transform(shape, *, x=None, y=None, width=None, height=None):
    boxes = [box for box in shape.xpath('.//a:xfrm', namespaces=NS)
             if box.find('a:off', NS) is not None]
    assert boxes, shape.tag
    for box in boxes:
        for child_tag, options in (('off', {'x': x, 'y': y}), ('ext', {'cx': width, 'cy': height})):
            node = box.find(f'a:{child_tag}', NS)
            for key, value in options.items():
                if value is not None:
                    node.set(key, str(round(value * EMUS)))


def add_picture(tree, rels, prototype, number, source):
    pic = deepcopy(prototype)
    prop = pic.find('.//p:cNvPr', NS)
    existing_ids = [int(node.get('id')) for node in tree.findall('.//p:cNvPr', NS)]
    prop.set('id', str(max(existing_ids) + 1))
    prop.set('name', f'Archived figure {number}')
    rel_id = f'rIdArchivedFigure{number}'
    pic.find('.//a:blip', NS).set(tag('r', 'embed'), rel_id)
    filename = f'original_figure_slide_{number:02d}.png'
    etree.SubElement(rels, tag('rel', 'Relationship'), Id=rel_id, Type=NS['r']+'/image',
                     Target='../media/'+filename)
    tree.append(pic)
    return pic, 'ppt/media/'+filename


def load_source(source, crop):
    original = source.read_bytes()
    with Image.open(BytesIO(original)) as image:
        if crop:
            assert crop[0] >= 0 and crop[1] >= 0 and crop[2] <= image.width and crop[3] <= image.height
            image = image.crop(crop)
            buffer = BytesIO()
            image.save(buffer, format='PNG')
            return buffer.getvalue(), image.size, digest(original)
        assert image.format == 'PNG'
        return original, image.size, digest(original)


def place_picture(pic, bounds, pixels):
    x, y, width, height = bounds
    pw, ph = pixels
    scale = min(width/pw, height/ph)
    transform(pic, x=x+(width-pw*scale)/2, y=y+(height-ph*scale)/2,
              width=pw*scale, height=ph*scale)


def adjust_scientific_content(number, tree, objects):
    if number in FOOTERS:
        set_text(objects[3], FOOTERS[number])
    if number == 2:
        for index in (5, 7, 9, 11, 13):
            transform(objects[index], y=1.07)
        for index in (6, 8, 10, 12):
            transform(objects[index], y=1.54)
        for index, y in ((14, 5.24), (15, 5.80), (16, 6.49)):
            transform(objects[index], y=y)
    if number == 4:
        for index in (11, 12, 13, 14, 15, 16, 17, 18, 22, 23, 25, 26, 27, 28):
            tree.remove(objects[index])
        for index, x, y in ((19, 7.00, 5.39), (24, 10.22, 5.39),
                             (20, 7.00, 6.05), (21, 10.22, 6.05)):
            transform(objects[index], x=x, y=y, width=2.45, height=.42)
    if number == 12:
        for index in range(9, 27):
            tree.remove(objects[index])
        set_text(objects[27], 'Forward rupture sensitivity (archived model)')
        transform(objects[27], y=5.15)
    if number == 15:
        set_text(objects[8], 'Each colour bar is in MPa. Crosses mark the sampled peaks at r/b ≈ 0.8818272.')


def main():
    baseline_digest = digest(BASE.read_bytes())
    changes = {}
    manifest = []
    with ZipFile(BASE) as baseline:
        prototype = etree.fromstring(baseline.read(slide_path(1))).find('.//p:pic', NS)
        for number in range(1, 16):
            slide = etree.fromstring(baseline.read(slide_path(number)))
            rels = etree.fromstring(baseline.read(rel_path(number)))
            tree, objects = shapes(slide)
            pictures = tree.findall('p:pic', NS)
            assert len(pictures) in (0, 1)
            if number in KEEP:
                source, page, cropped = KEEP[number]
                crop = 'Archived isolated panel' if cropped else None
                picture = pictures[0]
                supplied = cropped or source
                image_size = Image.open(supplied).size
                original_hash = digest(source.read_bytes())
                embedded = supplied.read_bytes()
            else:
                bounds, source, page, crop = SOURCES[number]
                embedded, image_size, original_hash = load_source(source, crop)
                adjust_scientific_content(number, tree, objects)
                if pictures:
                    picture = pictures[0]
                    picture.find('.//p:cNvPr', NS).set('name', f'Archived figure {number}')
                else:
                    picture, _ = add_picture(tree, rels, prototype, number, source)
                    changes[rel_path(number)] = as_xml(rels)
                place_picture(picture, bounds, image_size)
                changes[slide_path(number)] = as_xml(slide)

            picture.find('.//p:cNvPr', NS).set('descr', f'{source.name}, atlas page {page}')
            rid = picture.find('.//a:blip', NS).get(tag('r', 'embed'))
            relative_file = next(r.get('Target') for r in rels if r.get('Id') == rid)
            assert relative_file.startswith('../media/') and relative_file.endswith('.png')
            media_file = 'ppt/' + relative_file.removeprefix('../')
            if number in KEEP:
                assert baseline.read(media_file) == embedded, (number, media_file)
            else:
                changes[media_file] = embedded
                changes[slide_path(number)] = as_xml(slide)
            manifest.append({
                'slide': number, 'source': source.relative_to(ROOT).as_posix(),
                'atlas_page': page, 'source_sha256': original_hash,
                'crop': crop, 'embedded_media': media_file, 'embedded_sha256': digest(embedded),
                'pixel_dimensions': list(image_size),
            })

        with ZipFile(OUT/(STEM+'.pptx'), 'w', ZIP_DEFLATED, compresslevel=5) as final:
            for name in baseline.namelist():
                final.writestr(name, changes.pop(name) if name in changes else baseline.read(name))
            for name, data in changes.items():
                final.writestr(name, data)

    assert digest(BASE.read_bytes()) == baseline_digest
    manifest_info = {
        'baseline': str(BASE.relative_to(ROOT)),
        'baseline_sha256': baseline_digest,
        'scope': 'Archived project images and report plots of saved MATLAB results. Crops only isolate original panels.',
        'slide_2': 'Archived code regression differences. Desktop software check counts are given as text.',
        'slide_12': 'The image shows forward-model rupture sensitivity. The Phase 11 synthetic fit is reported as text and equations.',
        'figures': manifest,
    }
    (OUT/'Original_Figure_Sources.json').write_text(json.dumps(manifest_info, indent=2, ensure_ascii=False)+'\n', encoding='utf-8')
    print(f'Restored {len(SOURCES)} figures and retained {len(KEEP)} original project figures.')


if __name__ == '__main__':
    main()
