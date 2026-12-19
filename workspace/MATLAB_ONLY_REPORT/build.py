from pathlib import Path
import re
from PIL import Image
from docx import Document
from docx.shared import Inches,Pt,RGBColor
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

O=Path(__file__).resolve().parent
doc=Document()
sec=doc.sections[0]
sec.page_width=Inches(8.5)
sec.page_height=Inches(11)
sec.left_margin=sec.right_margin=Inches(.78)
sec.top_margin=Inches(.64)
sec.bottom_margin=Inches(.65)
normal=doc.styles['Normal']
normal.font.name='Calibri'
normal.font.size=Pt(11)
normal.font.color.rgb=RGBColor.from_string('1B2733')
normal.paragraph_format.space_after=Pt(8)
normal.paragraph_format.line_spacing=1.07
for name,size,color in [('Title',29,'15181A'),('Subtitle',13,'375469'),('Heading 1',19,'17394F'),('Heading 2',13,'17394F')]:
    style=doc.styles[name]
    style.font.name='Calibri'
    style.font.size=Pt(size)
    style.font.color.rgb=RGBColor.from_string(color)
    properties=style.element.get_or_add_pPr()
    border=properties.find(qn('w:pBdr'))
    if border is not None:
        properties.remove(border)
footer=sec.footer.paragraphs[0]
footer.alignment=2
r=footer.add_run('MATLAB engineering analysis  ·  ')
r.font.size=Pt(9)
field=OxmlElement('w:fldSimple')
field.set(qn('w:instr'),'PAGE')
footer._p.append(field)
num_eq=num_fig=num_tables=0
table=None
for i,line in enumerate((O/'report.txt').read_text(encoding='utf-8').splitlines()):
    if not line:
        continue
    if line.startswith('|'):
        values=line[1:].split('|')
        header=table is None
        if header:
            num_tables+=1
            table=doc.add_table(rows=0,cols=len(values))
            table.style='Light Shading Accent 1'
        assert len(values)==len(table.columns),line
        row=table.add_row()
        props=row._tr.get_or_add_trPr()
        props.append(OxmlElement('w:cantSplit'))
        if header:
            props.append(OxmlElement('w:tblHeader'))
        for value,cell in zip(values,row.cells):
            p=cell.paragraphs[0]
            p.paragraph_format.space_before=Pt(2)
            p.paragraph_format.space_after=Pt(4)
            if header:
                p.paragraph_format.keep_with_next=True
            r=p.add_run(value)
            r.font.size=Pt(9.5)
            r.bold=header
        continue
    table=None
    if line=='---':
        doc.add_page_break()
    elif line.startswith('# '):
        doc.add_paragraph(line[2:],'Title' if i==0 else 'Heading 1')
    elif line.startswith('## '):
        doc.add_heading(line[3:],2)
    elif i==1:
        doc.add_paragraph(line,'Subtitle')
    elif line.startswith('='):
        num_eq+=1
        p=doc.add_paragraph()
        p.alignment=1
        p.paragraph_format.space_after=Pt(5)
        e=OxmlElement('m:oMath')
        run=OxmlElement('m:r')
        t=OxmlElement('m:t')
        t.text=line[1:].strip()
        run.append(t)
        e.append(run)
        p._p.append(e)
        p.add_run(f'    ({num_eq})')
    elif line.startswith('!'):
        p=doc.add_paragraph()
        p.paragraph_format.space_after=Pt(3)
        r=p.add_run(line[1:])
        r.font.name='Consolas'
        r.font.size=Pt(10)
    elif line.startswith('@'):
        num_fig+=1
        fig,caption=line[1:].split('|',1)
        source=O/'figures'/f'{fig}.png'
        with Image.open(source) as im:
            aspect=im.width/im.height
        p=doc.add_paragraph()
        p.alignment=1
        p.paragraph_format.keep_with_next=True
        p.paragraph_format.space_after=Pt(3)
        p.add_run().add_picture(str(source),width=Inches(min(6.93,2.30*aspect)))
        p=doc.add_paragraph()
        p.paragraph_format.space_after=Pt(8)
        r=p.add_run(f'Figure {num_fig}. ')
        r.bold=True
        for r in [r,p.add_run(caption)]:
            r.font.size=Pt(9.5)
    else:
        doc.add_paragraph(line)
doc.core_properties.title='MATLAB Engineering Analysis of Self Healing Microcapsule Composites'
doc.core_properties.subject='Analytical models, inference, numerical validation and optimization'
doc.save(O/'MATLAB_ENGINEERING_REPORT.docx')
print(num_eq,'equations,',num_fig,'figures,',num_tables,'tables')
