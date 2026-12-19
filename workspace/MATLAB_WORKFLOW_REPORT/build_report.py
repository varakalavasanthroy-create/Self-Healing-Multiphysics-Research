from pathlib import Path
from collections import Counter
import csv
import hashlib
import json
import os
import zipfile

O = Path(__file__).resolve().parent
R = O.parent
W = R / 'SHC-Research'
A = W / 'imports/analytical-9e20085dd0f6'
P = W / 'reports/paper_draft/v20261116_01'
S = W / 'multiphysics/v20261115_01'
Z = R / 'claude_code project (1).zip'

def csv_read(path):
    with path.open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))

def inventory():
    matches = Counter()
    with (O/'FILE_INVENTORY.csv').open('w', encoding='utf-8-sig', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['origin','relative_path','bytes','archive_import_comparison'])
        with zipfile.ZipFile(Z) as z:
            for item in z.infolist():
                if item.is_dir() or '/.git/' in item.filename:
                    continue
                rel = item.filename.split('/', 1)[1]
                local = A / rel
                status = 'no corresponding imported path'
                if local.is_file():
                    with z.open(item) as stream:
                        status = 'byte identical' if hashlib.file_digest(stream, 'sha256').digest() == hashlib.sha256(local.read_bytes()).digest() else 'different bytes'
                matches[status] += 1
                writer.writerow(['Claude ZIP',rel,item.file_size,status])
        for folder, dirs, files in os.walk(W):
            dirs[:] = [d for d in dirs if d not in {'.git','.venv','node_modules','__pycache__'}]
            for name in sorted(files):
                p = Path(folder)/name
                try:
                    writer.writerow(['SHC-Research',p.relative_to(W).as_posix(),p.stat().st_size,''])
                except OSError:
                    continue
    (O/'ARCHIVE_COMPARISON.json').write_text(json.dumps(matches, indent=2))
    print(matches)

def plots():
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(7, 2.55), layout='constrained')
    rows = csv_read(A/'07_multiphysics_validation/STAGE7_pde_convergence.csv')
    ax.plot([int(r['elements']) for r in rows], [float(r['peakShellStress'])/1e6 for r in rows], 'o-', label='PDE sampled maximum')
    ax.axhline(16.8008718218197, ls='--', color='#954b30', label='Analytical maximum')
    ax.set(xlabel='Elements', ylabel='Maximum principal stress (MPa)')
    ax.legend(loc='lower right', frameon=False)
    ax.grid(alpha=.2)
    fig.savefig(O/'PDE_PEAK.png', dpi=300)
    plt.close(fig)
    rows = csv_read(P/'FLUENT_ROOT_CAUSE_RESULTS/EXECUTED_MATLAB_FINITE_SLIT.csv')
    print(rows)
    import numpy as np
    t = np.linspace(0,.0011,241)
    h,w,mu,dp,rn,v0 = 2e-6,1e-4,.004,16000,1e12,1e-14
    aa,bb = 6*mu/h**2,w*h*rn
    x = np.minimum(2*dp*t/(bb+np.sqrt(bb**2+4*aa*dp*t)),v0/(w*h))
    fig, ax = plt.subplots(figsize=(7,2.4),layout='constrained')
    ax.plot(t*1000,x*1e6,label='Independent evaluation of finiteSlit equation')
    ax.axhline(50,ls='--',color='#954b30',label='Supply limit')
    ax.set(xlabel='Time (ms)',ylabel='Wetted length (μm)')
    ax.legend(frameon=False,loc='lower right')
    ax.grid(alpha=.2)
    fig.savefig(O/'FINITE_SLIT.png',dpi=300)
    plt.close(fig)

def docx():
    import sys
    from docx import Document
    from docx.shared import Inches, Pt, RGBColor
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
    from PIL import Image
    doc = Document()
    sec = doc.sections[0]
    sec.top_margin = sec.bottom_margin = Inches(.63)
    sec.left_margin = sec.right_margin = Inches(.78)
    normal = doc.styles['Normal']
    normal.font.name = 'Calibri'
    normal.font.size = Pt(11)
    normal.paragraph_format.space_after = Pt(8)
    normal.paragraph_format.line_spacing = 1.08
    for name, size in [('Title',26),('Heading 1',19),('Heading 2',13)]:
        style = doc.styles[name]
        style.font.name = 'Calibri'
        style.font.size = Pt(size)
        style.font.color.rgb = RGBColor.from_string('142E44')
        props = style.element.get_or_add_pPr()
        border = props.find(qn('w:pBdr'))
        if border is not None:
            props.remove(border)
    foot = sec.footer.paragraphs[0]
    foot.alignment = 2
    foot.add_run('MATLAB workflow and benchmark verification   ·   ')
    field = OxmlElement('w:fldSimple')
    field.set(qn('w:instr'),'PAGE')
    foot._p.append(field)
    eq = fig = 0
    source_text=(O/'report_source.txt').read_text(encoding='utf-8')
    expanded='audit' in sys.argv
    out=O
    name='MATLAB_WORKFLOW_AND_VALIDATION_REPORT'
    if expanded:
        out=O/'engineering_audit'
        name='SHC_ENGINEERING_REPORT'
        appendix=(O/'engineering_appendix.txt').read_text(encoding='utf-8')
        source_text=source_text.replace('# MATLAB Workflow and Benchmark Verification for Self Healing Microcapsules','# Engineering Analysis of Self Healing Microcapsule Composites',1)
        source_text=source_text.replace('## How to read this report','## Executive summary and report scope',1)
        source_text=source_text.replace('# 15 Reproduction checklist and evidence route','# 22 Reproduction checklist and evidence route',1)
        source_text=source_text.replace('# 22 Reproduction checklist and evidence route',appendix.rstrip()+'\n---\n# 22 Reproduction checklist and evidence route',1)
    table=None
    for line in source_text.splitlines():
        if line.startswith('|'):
            values=line.strip('|').split('|')
            header=table is None
            if header:
                table=doc.add_table(rows=0,cols=len(values))
                table.style='Light Shading Accent 1'
            row=table.add_row()
            props=row._tr.get_or_add_trPr()
            props.append(OxmlElement('w:cantSplit'))
            if header:
                props.append(OxmlElement('w:tblHeader'))
            for value,cell in zip(values,row.cells):
                p=cell.paragraphs[0]
                p.paragraph_format.space_after=Pt(4)
                run=p.add_run(value)
                run.font.size=Pt(9)
                run.bold=header
            continue
        table=None
        if line == '---':
            doc.add_page_break()
        elif line.startswith('# '):
            doc.add_paragraph(line[2:],'Title' if len(doc.paragraphs)==0 else 'Heading 1')
        elif line.startswith('## '):
            doc.add_heading(line[3:], level=2)
        elif line.startswith(('=','!')):
            p = doc.add_paragraph()
            p.paragraph_format.space_after=Pt(5)
            if line.startswith('='):
                eq += 1
                p.alignment=1
                run=p.add_run(line[1:]+f'    ({eq})')
                run.font.name='Cambria Math'
            else:
                run=p.add_run(line[1:])
                run.font.name='Consolas'
            run.font.size=Pt(10.5)
        elif line.startswith(('@','%')):
            fig += 1
            if line.startswith('@'):
                figure_name, caption = line[1:].split('|',1)
                source = P/'RESEARCH_FIGURES'/f'{figure_name}.png'
            elif line == '%pde':
                source=O/'PDE_PEAK.png'
                caption='Historical PDE sampled peak versus the analytical reference. Data from STAGE7_pde_convergence.csv. The last interval is still sensitive to mesh and sampling.'
            else:
                source=O/'FINITE_SLIT.png'
                caption='Independent calculation of the Stage 1 slit equation using the executed fixture parameters. Continuous line evaluated from the formula, rather than interpolated solver data.'
            with Image.open(source) as im:
                iw,ih=im.size
            p=doc.add_paragraph()
            p.alignment=1
            p.paragraph_format.keep_with_next=True
            p.add_run().add_picture(str(source),width=Inches(min(6.8,2.9*iw/ih)))
            p=doc.add_paragraph(f'Figure {fig}. {caption}')
            p.paragraph_format.space_after=Pt(10)
            for run in p.runs:
                run.font.size=Pt(9.5)
        elif line:
            doc.add_paragraph(line)
    doc.core_properties.title=source_text.splitlines()[0][2:]
    doc.save(out/f'{name}.docx')
    print(eq,'equations',fig,'figures')

if __name__ == '__main__':
    import sys
    {'inventory':inventory, 'plots':plots, 'docx':docx}[sys.argv[1]]()
