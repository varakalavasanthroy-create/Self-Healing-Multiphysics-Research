"""Build an editable A4 report from the fact-checked Markdown and original figures."""
import argparse
from copy import deepcopy
from functools import lru_cache
import json
import os
from pathlib import Path
import re
import sys

from docx import Document
from docx.enum.style import WD_STYLE_TYPE
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Mm, Pt, RGBColor
from lxml import etree


SCRIPTS = Path(__file__).resolve().parent
OUT = SCRIPTS.parent
STEM = 'Self_Healing_Microcapsule_Seminar_Report'
sys.path.insert(0, str(SCRIPTS / '.dependencies'))
from latex2mathml.converter import convert

CONTENT_WIDTH = 210 / 25.4 - 2
INLINE = re.compile(r'(\\\(.+?\\\)|\*\*[^*]+\*\*)')
MM = {'m': 'http://schemas.openxmlformats.org/officeDocument/2006/math'}
IMAGE_WIDTHS = {1: [6.16], 2: [2.83, 3.33], 3: [4.13], 4: [4.58],
                5: [5.08, 5.08], 6: [5.30], 7: [6.12], 8: [6.12]}
TABLE_WIDTHS = ((1.54, .99, 2.04, 1.69), (1.46, .8, .8, 1.17, 2.02))


def setting(parent, name, value):
    element = OxmlElement(name)
    element.set(qn('w:val'), str(value))
    parent.append(element)
    return element


@lru_cache(maxsize=1)
def math_transform():
    candidates = [os.environ.get('MML2OMML_XSL'), r'C:\Program Files\Microsoft Office\Office16\MML2OMML.XSL',
                  r'C:\Program Files\Microsoft Office\root\Office16\MML2OMML.XSL']
    path = next((Path(candidate) for candidate in candidates if candidate and Path(candidate).is_file()), None)
    if path is None:
        raise FileNotFoundError('Set MML2OMML_XSL to the Office MathML transform.')
    return etree.XSLT(etree.parse(str(path)))


@lru_cache(maxsize=None)
def math_object(source):
    mathml = etree.fromstring(convert(source).encode('utf-8'))
    node = math_transform()(mathml).getroot()
    if node.tag != '{'+MM['m']+'}oMath':
        node = node.find('.//m:oMath', MM)
    assert node is not None and ''.join(node.xpath('.//m:t/text()', namespaces=MM)).strip(), source
    return node


def add_math(paragraph, source):
    paragraph._p.append(deepcopy(math_object(source)))


def rich_text(paragraph, text):
    for token in INLINE.split(text):
        if token.startswith(r'\('):
            add_math(paragraph, token[2:-2])
        elif token.startswith('**'):
            paragraph.add_run(token[2:-2]).bold = True
        elif token:
            paragraph.add_run(token)


def font(style, size, bold=False):
    style.font.name = 'Times New Roman'
    style.font.size = Pt(size)
    style.font.bold = bold
    style.font.color.rgb = RGBColor(0,0,0)
    fonts = style.element.get_or_add_rPr().rFonts
    for attrib in list(fonts.attrib):
        if 'Theme' in attrib:
            del fonts.attrib[attrib]
    for attribute in ('ascii','hAnsi','eastAsia','cs'):
        fonts.set(qn('w:'+attribute), 'Times New Roman')


def configure(document):
    section = document.sections[0]
    section.page_width, section.page_height = Mm(210), Mm(297)
    section.left_margin = section.right_margin = section.top_margin = section.bottom_margin = Inches(1)
    section.footer_distance = Inches(.45)
    for style in document.styles:
        if style.type in (WD_STYLE_TYPE.PARAGRAPH, WD_STYLE_TYPE.CHARACTER):
            font(style, 12)

    specs = {
        'Normal': (12, False, 0, 5, 1.15, WD_ALIGN_PARAGRAPH.JUSTIFY, False),
        'Title': (18, True, 0, 11, 1.08, WD_ALIGN_PARAGRAPH.CENTER, True),
        'Heading 1': (14, True, 0, 8, 1.12, WD_ALIGN_PARAGRAPH.LEFT, True),
        'Heading 2': (12, True, 4, 4, 1.12, WD_ALIGN_PARAGRAPH.LEFT, True),
        'Caption': (10.5, False, 2, 4, 1.05, WD_ALIGN_PARAGRAPH.LEFT, False),
        'Figure': (11, False, 1, 1, 1.0, WD_ALIGN_PARAGRAPH.CENTER, True),
        'Equation': (11.5, False, 1, 4, 1.0, WD_ALIGN_PARAGRAPH.LEFT, False),
        'Reference': (10.5, False, 0, 4.5, 1.06, WD_ALIGN_PARAGRAPH.LEFT, False),
        'Table content': (11, False, 0, 0, 1.03, WD_ALIGN_PARAGRAPH.LEFT, False),
        'Footer': (10.5, False, 0, 0, 1.0, WD_ALIGN_PARAGRAPH.CENTER, False)
    }
    for name, parameters in specs.items():
        size, bold, before, after, spacing, alignment, keep = parameters
        styles = document.styles
        style = styles[name] if name in styles else styles.add_style(name, WD_STYLE_TYPE.PARAGRAPH)
        font(style,size,bold)
        fmt = style.paragraph_format
        fmt.space_before, fmt.space_after = Pt(before), Pt(after)
        fmt.line_spacing = spacing
        fmt.alignment = alignment
        fmt.keep_with_next = keep
        fmt.keep_together = name != 'Normal'
        fmt.widow_control = True
        ppr = style.element.get_or_add_pPr()
        border = ppr.find(qn('w:pBdr'))
        if border is not None:
            ppr.remove(border)

    refs = document.styles['Reference'].paragraph_format
    refs.left_indent = Inches(.34)
    refs.first_line_indent = Inches(-.34)
    math_font = document.settings.element.find('.//'+qn('m:mathFont'))
    if math_font is not None:
        math_font.set(qn('m:val'), 'Cambria Math')

    footer = section.footer.paragraphs[0]
    footer.style = document.styles['Footer']
    field = OxmlElement('w:fldSimple')
    field.set(qn('w:instr'), 'PAGE')
    footer._p.append(field)
    document.core_properties.title = 'MATLAB-Based Multiphysics Analysis and Optimization of Self-Healing Microcapsule Composites'
    document.core_properties.subject = 'Seminar and technical report in mechanical engineering'
    document.core_properties.author = ''
    document.core_properties.last_modified_by = ''


def equation(document, expression, number):
    paragraph = document.add_paragraph(style='Equation')
    stops = paragraph.paragraph_format.tab_stops
    stops.add_tab_stop(Inches(CONTENT_WIDTH/2-.14), WD_TAB_ALIGNMENT.CENTER)
    stops.add_tab_stop(Inches(CONTENT_WIDTH-.02), WD_TAB_ALIGNMENT.RIGHT)
    paragraph.add_run('\t')
    add_math(paragraph, expression)
    paragraph.add_run(f'\t({number})')


def figure(document, number, record):
    parts = record[number]
    widths = IMAGE_WIDTHS[number]
    assert len(parts) == len(widths)
    for index, (source,width) in enumerate(zip(parts,widths)):
        if index == 0 or number != 2:
            paragraph = document.add_paragraph(style='Figure')
        else:
            paragraph.add_run('  ')
        shape = paragraph.add_run().add_picture(str(OUT/source['layout_file']), width=Inches(width))
        shape._inline.docPr.set('descr', f"Figure {number}{source['panel']}. {source['kind']}.")


def table(document, rows, table_index):
    widths = TABLE_WIDTHS[table_index]
    table = document.add_table(rows=len(rows), cols=len(widths))
    table.autofit = False
    for column,width in zip(table.columns,widths):
        column.width = Inches(width)
    pr = table._tbl.tblPr
    borders = OxmlElement('w:tblBorders')
    for edge in ('top','left','bottom','right','insideH','insideV'):
        border = OxmlElement('w:'+edge)
        border.set(qn('w:val'),'single')
        border.set(qn('w:sz'),'4')
        border.set(qn('w:color'),'D9D9D9')
        borders.append(border)
    pr.append(borders)
    margins = OxmlElement('w:tblCellMar')
    for side, size in (('top',24),('bottom',24),('left',72),('right',72)):
        edge = OxmlElement('w:'+side)
        edge.set(qn('w:w'),str(size))
        edge.set(qn('w:type'),'dxa')
        margins.append(edge)
    pr.append(margins)
    for row_number, values in enumerate(rows):
        trpr = table.rows[row_number]._tr.get_or_add_trPr()
        setting(trpr,'w:cantSplit',1)
        if row_number == 0:
            setting(trpr,'w:tblHeader',1)
        for i,(cell,value) in enumerate(zip(table.rows[row_number].cells,values)):
            cell.width = Inches(widths[i])
            paragraph = cell.paragraphs[0]
            paragraph.style = 'Table content'
            paragraph.paragraph_format.keep_with_next = row_number < len(rows)-1
            rich_text(paragraph,value)
            if row_number == 0:
                shading = OxmlElement('w:shd')
                shading.set(qn('w:fill'),'F1F1F1')
                cell._tc.get_or_add_tcPr().append(shading)
                for run in paragraph.runs:
                    run.bold = True


def build(draft, target):
    asset_manifest = json.loads((OUT/'Figure_Source_Manifest.json').read_text(encoding='utf-8'))
    figures = {}
    for record in asset_manifest['figures']:
        figures.setdefault(record['figure'],[]).append(record)
    document = Document()
    configure(document)
    lines = draft.read_text(encoding='utf-8').splitlines()
    number, table_index, index, page = 0, 0, 0, 0
    new_page = False
    while index < len(lines):
        line = lines[index].strip()
        index += 1
        if not line:
            continue
        if page_marker := re.fullmatch(r'<!-- page: (\d+) -->',line):
            assert int(page_marker[1]) == page+1
            page += 1
            new_page = page>1
        elif figure_marker := re.fullmatch(r'<!-- figure: (\d+) -->',line):
            figure(document,int(figure_marker[1]),figures)
        elif line.startswith('|'):
            rows = []
            while line.startswith('|'):
                cells = [item.strip() for item in line.strip('|').split('|')]
                if not all(re.fullmatch(r':?-+:?', cell) for cell in cells):
                    rows.append(cells)
                if index==len(lines) or not lines[index].strip().startswith('|'):
                    break
                line = lines[index].strip()
                index += 1
            table(document,rows,table_index)
            table_index += 1
        elif line.startswith('$$') and line.endswith('$$'):
            number += 1
            equation(document,line[2:-2].strip(),number)
        elif line.startswith('#'):
            prefix, heading = line.split(' ',1)
            style = {'#':'Title','##':'Heading 1','###':'Heading 2'}[prefix]
            paragraph = document.add_paragraph(heading,style)
            if new_page:
                paragraph.paragraph_format.page_break_before = True
                new_page = False
        elif line.startswith(('Fig. ', 'Table ')):
            paragraph = document.add_paragraph(style='Caption')
            if line.startswith('Table '):
                paragraph.paragraph_format.keep_with_next = True
            rich_text(paragraph,line)
        elif page == 10:
            match = re.fullmatch(r'(\[\d+\]) (.+)',line)
            assert match, line
            paragraph = document.add_paragraph(style='Reference')
            paragraph.add_run(match[1]+'\t'+match[2])
            paragraph.paragraph_format.tab_stops.add_tab_stop(Inches(.34))
        else:
            assert not line.startswith('<!--'), line
            rich_text(document.add_paragraph(),line)
    assert page == 10 and number == 20 and table_index == 2
    document.save(target)
    print(f'Wrote {target.name}, with {number} numbered editable Word equations.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--draft',type=Path,default=OUT/'Report_Draft_After_Editing.md')
    parser.add_argument('--output',type=Path,default=OUT/(STEM+'.docx'))
    args = parser.parse_args()
    build(args.draft,args.output)
