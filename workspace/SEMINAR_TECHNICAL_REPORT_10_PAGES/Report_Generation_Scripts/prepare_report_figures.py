"""Copy the archived figures, isolate source panels, and draw the workflow."""
from hashlib import sha256
import json
from pathlib import Path
from shutil import copyfile

from PIL import Image, ImageDraw, ImageFont


SCRIPTS = Path(__file__).resolve().parent
OUT = SCRIPTS.parent
WORKSPACE = OUT.parent
ORIGINALS = OUT / 'Original_MATLAB_Figures'
LAYOUT = SCRIPTS / 'figures_for_layout'
ATLAS = WORKSPACE / 'MATLAB_IMAGE_ATLAS/ti.pdf'
ARCHIVE = WORKSPACE / (
    'SHC-Research/imports/analytical-9e20085dd0f6/'
    '06_computational_workflow/visualizations/2d_figures'
)
REPORT = WORKSPACE / 'MATLAB_ONLY_REPORT/figures'

FIGURES = (
    (2, 'a', 2, ARCHIVE/'01_geometry.png', (0, 209, 1080, 850), 'Archived project geometry panel'),
    (2, 'b', 3, ARCHIVE/'02_crack_field.png', None, 'Archived MATLAB Williams result'),
    (3, '', 7, ARCHIVE/'06_three_region_stress.png', None, 'Archived MATLAB shell stresses'),
    (4, '', 9, ARCHIVE/'08_shell_failure_probability.png', None, 'Archived MATLAB point rupture law'),
    (5, 'a', 133, REPORT/'population_convergence.png', None, 'Report rendering of archived MATLAB population CSV'),
    (5, 'b', 135, REPORT/'rupture_sensitivity.png', None, 'Report rendering of archived MATLAB sensitivity CSVs'),
    (6, '', 129, REPORT/'design_screen.png', None, 'Report rendering of archived and desktop MATLAB designs'),
    (7, '', 139, REPORT/'synthetic_rates.png', None, 'Report rendering of desktop MATLAB synthetic fit and residuals'),
    (8, '', 137, REPORT/'shell_loading_angles.png', None, 'Report rendering of desktop MATLAB saved shell arrays'),
)


def file_hash(path):
    return sha256(path.read_bytes()).hexdigest()


def workflow():
    width, height = 2600, 400
    image = Image.new('RGB', (width, height), 'white')
    chart = ImageDraw.Draw(image)
    text_font = ImageFont.truetype('times.ttf', 59)
    rows = (
        ('Material\ninputs', 'Geometry', 'Crack-tip\nloading', 'Shell\nstresses', 'Rupture\nprobability'),
        ('Verification', 'Cure', 'Optimization', 'Sensitivity', 'Population\nanalysis'),
    )
    xs = [12, 545, 1078, 1611, 2144]
    box_w, box_h = 445, 146
    y_top, y_bottom = 10, 246
    stroke = 5
    for y, captions in zip((y_top,y_bottom),rows):
        for x, label in zip(xs,captions):
            chart.rectangle((x,y,x+box_w,y+box_h),outline='black',width=stroke)
            chart.multiline_text((x+box_w/2,y+box_h/2-5), label, fill='black',
                                 font=text_font, anchor='mm', align='center', spacing=5)
    for a,b in zip(xs,xs[1:]):
        start, end = a+box_w+12, b-12
        y = y_top+box_h/2
        chart.line((start,y,end,y),fill='black',width=stroke)
        chart.polygon(((end,y),(end-22,y+12),(end-22,y-12)),fill='black')
        y = y_bottom+box_h/2
        chart.line((start,y,end,y),fill='black',width=stroke)
        chart.polygon(((start,y),(start+22,y+12),(start+22,y-12)),fill='black')
    x = xs[-1]+box_w/2
    start,end = y_top+box_h+7,y_bottom-7
    chart.line((x,start,x,end),fill='black',width=stroke)
    chart.polygon(((x,end),(x-12,end-22),(x+12,end-22)),fill='black')
    file = LAYOUT/'Fig1_workflow.png'
    image.save(file, dpi=(420,420))
    return file


def main():
    ORIGINALS.mkdir(exist_ok=True)
    LAYOUT.mkdir(exist_ok=True)
    diagram = workflow()
    records = [{'figure':1, 'panel':'', 'atlas_page':None,
                'source':'Original workflow diagram based on accepted MATLAB driver and engineering report',
                'source_sha256':None, 'layout_file':diagram.relative_to(OUT).as_posix(),
                'layout_sha256':file_hash(diagram), 'kind':'Explanatory diagram',
                'drawing_script':'Report_Generation_Scripts/prepare_report_figures.py'}]
    for number,panel,page,source,crop,kind in FIGURES:
        archived = ORIGINALS/source.name
        copyfile(source,archived)
        with Image.open(source) as image:
            layout = archived
            if crop:
                x0,y0,x1,y1 = crop
                assert 0<=x0<x1<=image.width and 0<=y0<y1<=image.height
                layout = LAYOUT/f'Fig{number}{panel}_{source.name}'
                image.crop(crop).save(layout,format='PNG')
            records.append({
                'figure':number,'panel':panel,'atlas_page':page,'kind':kind,
                'source':source.relative_to(WORKSPACE).as_posix(),
                'archived_copy':archived.relative_to(OUT).as_posix(),
                'source_sha256':file_hash(source),'source_pixels':[image.width,image.height],
                'layout_file':layout.relative_to(OUT).as_posix(),
                'layout_sha256':file_hash(layout),'layout_crop_pixels':crop,
            })
    info = {'atlas':ATLAS.relative_to(WORKSPACE).as_posix(), 'atlas_sha256':file_hash(ATLAS),
            'colour_policy':'The archived plots retain their original colours, labels and quantitative scales.',
            'transformations':'A pixel crop isolates the original crack–capsule section from the adjoining aperture plot.',
            'figures':records}
    (OUT/'Figure_Source_Manifest.json').write_text(json.dumps(info,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    print(f'Prepared {len(FIGURES)} archived assets and one workflow drawing for eight numbered figures.')


if __name__ == '__main__':
    main()
