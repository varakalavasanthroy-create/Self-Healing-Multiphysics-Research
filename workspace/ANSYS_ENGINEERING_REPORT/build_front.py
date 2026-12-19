from pathlib import Path
import csv,html,json,zipfile
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_CENTER
from reportlab.platypus import SimpleDocTemplate,Paragraph,PageBreak,Spacer,Table,TableStyle,Image
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

O=Path(__file__).resolve().parent
ROOT=O.parent
W=ROOT/'SHC-Research'
F=W/'.venv/Lib/site-packages/matplotlib/mpl-data/fonts/ttf'
pdfmetrics.registerFont(TTFont('DV',str(F/'DejaVuSans.ttf')))
pdfmetrics.registerFont(TTFont('DVB',str(F/'DejaVuSans-Bold.ttf')))
INK=colors.HexColor('#152e42')
MID=colors.HexColor('#356084')
LIGHT=colors.HexColor('#eaf0f5')
styles={
  'title':ParagraphStyle('title',fontName='DVB',fontSize=25,leading=30,textColor=INK,spaceAfter=16),
  'h1':ParagraphStyle('h1',fontName='DVB',fontSize=18,leading=23,textColor=INK,spaceAfter=11,keepWithNext=True),
  'h2':ParagraphStyle('h2',fontName='DVB',fontSize=12,leading=17,textColor=MID,spaceBefore=6,spaceAfter=6,keepWithNext=True),
  'p':ParagraphStyle('p',fontName='DV',fontSize=9.7,leading=14.5,textColor=INK,spaceAfter=7),
  'eq':ParagraphStyle('eq',fontName='DV',fontSize=9.5,leading=14,textColor=INK,spaceAfter=7,alignment=TA_CENTER),
  'cell':ParagraphStyle('cell',fontName='DV',fontSize=8.1,leading=11.3,textColor=INK,splitLongWords=True),
  'thead':ParagraphStyle('thead',fontName='DVB',fontSize=8.2,leading=11.3,textColor=colors.white),
  'tiny':ParagraphStyle('tiny',fontName='DV',fontSize=7.1,leading=9.5,textColor=INK,splitLongWords=True)
}
refs=[
 ('ANSYS Mechanical APDL Element Reference','https://ansyshelp.ansys.com/public/Views/Secured/corp/v261/en/pdf/ANSYS_Mechanical_APDL_Element_Reference.pdf'),
 ('ANSYS Mechanical APDL Fracture Analysis Guide','https://ansyshelp.ansys.com/public/Views/Secured/corp/v261/en/pdf/Ansys_Mechanical_APDL_Fracture_Analysis_Guide.pdf'),
 ('Fluent User Guide multiphase setup','https://ansyshelp.ansys.com/public/Views/Secured/corp/v261/en/flu_ug/flu_ug_sec_multiphase_setup.html'),
 ('Fluent Theory Guide volume fraction equation','https://ansyshelp.ansys.com/public/Views/Secured/corp/v242/en/flu_th/flu_th_sec_vof_eq.html')
]

def para(t,role='p'):
    # DejaVu renders ordinary Unicode including Greek and subscripts. Use
    # a display letter for the supplementary-plane script symbol.
    return Paragraph(html.escape(t.replace('𝒢','Gᵣ')),styles[role])
def read(p):
    with p.open(encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f))
def add_table(story,rows,widths,small=False):
    out=[[para(str(v),'thead' if j==0 else 'tiny' if small else 'cell') for v in row] for j,row in enumerate(rows)]
    t=Table(out,colWidths=widths,repeatRows=1,hAlign='LEFT')
    t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),INK),('ROWBACKGROUNDS',(0,1),(-1,-1),[LIGHT,colors.white]),
        ('VALIGN',(0,0),(-1,-1),'TOP'),('LEFTPADDING',(0,0),(-1,-1),6),('RIGHTPADDING',(0,0),(-1,-1),6),
        ('TOPPADDING',(0,0),(-1,-1),4),('BOTTOMPADDING',(0,0),(-1,-1),4),
        ('LINEBELOW',(0,-1),(-1,-1),.35,MID)]))
    story.extend([t,Spacer(1,8)])
def furniture(c,doc):
    c.saveState();w,h=doc.pagesize
    c.setStrokeColor(LIGHT)
    c.line(45,792,550,792);c.line(45,43,550,43)
    c.setFont('DV',8)
    c.setFillColor(MID)
    c.drawString(45,802,'SHC Research  /  ANSYS engineering evidence')
    c.drawRightString(550,31,str(doc.page))
    c.restoreState()

counts=json.loads((O/'AUDIT_COUNTS.json').read_text())
story=[]
table=[]
equations=0
for i,line in enumerate((O/'report.txt').read_text(encoding='utf-8').splitlines()):
    if line.startswith('|'):
        table.append(line[1:].split('|'));continue
    if table:
        widths=[150,352] if len(table[0])==2 else [126,190,186]
        add_table(story,table,widths)
        table=[]
    if line.startswith('# '):
        story.append(para(line[2:],'title' if i==0 else 'h1'))
    elif line.startswith('## '):
        story.append(para(line[3:],'h2'))
    elif line=='---':
        story.append(PageBreak())
    elif line.startswith('='):
        equations+=1
        story.append(para(line[1:].strip()+f'    ({equations})','eq'))
    elif line:
        story.append(para(line))
story.append(Paragraph(' · '.join(f'<link href="{url}" color="#265980">{label}</link>' for label,url in refs),styles['tiny']))

story.extend([PageBreak(),para('11 Native execution index','h1')])
receipts=[]
for product in ('mapdl','fluent','mechanical'):
    receipt=O/'captures'/f'{product}_replay_receipt.json'
    if receipt.exists():receipts.append((product,json.loads(receipt.read_text(encoding='utf-8'))))
rows=[['Replay','Case','Captured native graphics','Readback scope']]
for product,r in receipts:
    for case in r.get('records',[]):
        rows.append([product.upper(),case['case'],', '.join(case.get('figures',[])) or 'Unavailable',
                     '; '.join(case.get('errors',[]))[:240] or 'Read-only; original source hash unchanged' if case.get('pinned_originals_unchanged') else str(r['status'])[:240]])
    if not r.get('records'):
        rows.append([product.upper(),'Replay preflight','Unavailable',str(r['status'])[:240]])
add_table(story,rows,[70,117,150,165])
story.append(para('Graphics exports display native plots. They do not count as completion of a whole settings-dialog or postprocessing capture series. The source case/result files were read and no solve or transient time advancement was triggered.'))
froot=W/'MICROCAPSULE_REAL_ANSYS_SIMULATION/08_fluent_cases'
rows=[['Native Fluent case','Recorded status','Accepted or reported endpoint','Native output']]
for folder in sorted(froot.iterdir()):
    path=folder/'execution.json'
    if not path.is_file():continue
    d=json.loads(path.read_text(encoding='utf-8-sig'))
    step=d.get('steps_completed')
    time=d.get('time_s')
    endpoint=f'{step} steps, {time*1e6:.6g} μs' if isinstance(time,(int,float)) else (f'{step} steps' if step is not None else 'Not recorded')
    rows.append([folder.name,d.get('status','Unknown'),endpoint,'Final pair present' if all((folder/q).is_file() for q in ('final.cas.h5','final.dat.h5')) else 'Partial, initialized or no pair'])
add_table(story,rows,[111,171,103,117],True)

qa_path=O/'MECHANICAL_CAPTURE_QA.csv'
if qa_path.is_file():
    qa=read(qa_path)
    story.extend([PageBreak(),para('11.1 Mechanical screenshot recovery','h2'),
        para('The two Mechanical databases were opened sequentially from isolated copies. The viewport export disables the current-display option while requesting normal resolution, white background and 1920 × 1080 px. Desktop panel captures target the Mechanical window. Output checks require more than 30 KB, at least 1280 × 720 px and nonuniform centre pixels. The semantic notes distinguish a visible panel from a complete engineering record.')])
    rows=[['Evidence and view','Capture method','Bytes and pixels','Acceptance and observations']]
    for r in qa:
        rows.append([r['case_id']+' / '+r['view'],r['capture_method'] or 'Unavailable',
            f"{r['bytes']} / {r['width']} × {r['height']}" if r['bytes']!='0' else '—',
            ('Passed: ' if r['quality_pass']=='True' else 'Excluded: ')+r['notes']])
    add_table(story,rows,[118,90,91,203],True)
    story.append(para('The copied and original database and result files were checked against their pre-capture hashes. This review changes only the viewport and diagnostic display settings of the session. It issues no solution command.'))

story.extend([PageBreak(),para('12 Selected native views','h1'),
    para('The complete in-scope image atlas follows the case index. Each image has a source path and bookmark. The representative views here show what can be read directly from images versus what must be read from settings or result logs.')])
def plate(path, caption, max_height=235):
    pic=Image(str(path));ratio=min(500/pic.imageWidth,max_height/pic.imageHeight)
    pic.drawWidth=pic.imageWidth*ratio;pic.drawHeight=pic.imageHeight*ratio
    story.extend([pic,Spacer(1,4),para(caption,'cell'),Spacer(1,12)])
plate(W/'multiphysics/v20261118_06C7_Workbench/01_workbench_schematic.png',
    'Figure 1. Archived Stage 6C7 Workbench schematic. The visual confirms a saved interface view. Use the transfer receipt for exact project status.')
plate(W/'multiphysics/WORKBENCH_MULTIPHYSICS_CAMPAIGN_v11/G01_COHESIVE_WORKBENCH/G01_COHESIVE_Maximum_Principal_Stress.png',
    'Figure 2. Archived G01 cohesive Workbench maximum principal stress view. The native result reader separately reports zero damage energy for the five-state screen.')
story.extend([PageBreak(),para('12.1 Read only native replays','h2')])
plate(O/'captures/MAPDL/capsule_50536ff0/atlas002.png',
    'Figure 3. New native APDL POST1 export from the matched capsule result set. S1 is the averaged nodal principal stress and the legend is in the source deck’s stress units.')
plate(O/'captures/FLUENT/CFD01_L0_A07/pressure.png',
    'Figure 4. New Fluent static pressure graphics export from the saved A07 endpoint. The localized extreme near the vent differs from the phase-weighted core mean.')

story.extend([PageBreak(),para('Appendix A Native case evidence groups','h1'),
    para(f'The scan inspected {counts["files_seen"]:,} local entries after excluding dependency and cache directories. It enumerated {counts["claude_members"]:,} members of the supplied archive. The {counts["case_groups"]:,} evidence groups below are grouped by source location and native extension. There are {counts["workbench_projects"]} discovered project-file paths with companion checks. Result presence does not establish convergence.')])
cases=read(O/'CASE_MANIFEST.csv')
add_table(story,[['ID','Evidence group location','Native extensions and counts','Presence class']]+
    [[r['inventory_id'],r['evidence_group'],r['artifact_counts'],r['evidence_class']] for r in cases],
    [41,268,87,106],True)

story.extend([PageBreak(),para('Appendix B Historical candidate registry','h1'),
    para('The following rows reproduce the early candidate status for the structural and flow model. The historical blocked statuses remain attached to that edition. Later dispositions for named cases are given in the main report.')])
registry=W/'multiphysics/v20261115_01/project/01_case_registry/MASTER_GEOMETRY_CRACK_MODE_MATRIX.csv'
registered=read(registry)
add_table(story,[['Case ID','Crack','Mode','Structural gate','Fluent gate']]+
    [[r['case_id'],r['crack'],r['mode'],r['mechanical'],r['fluent']] for r in registered],[90,81,38,149,144],True)
with (O/'REGISTERED_CANDIDATES.csv').open('w',encoding='utf-8-sig',newline='') as f:
    writer=csv.writer(f);writer.writerow(['case_id','crack','mode','mechanical','fluent'])
    writer.writerows([r[k] for k in ('case_id','crack','mode','mechanical','fluent')] for r in registered)
SimpleDocTemplate(str(O/'technical_and_case_index.pdf'),pagesize=(595,842),rightMargin=45,leftMargin=45,topMargin=59,bottomMargin=58,
    title='ANSYS Structural and Flow Analysis of Self Healing Microcapsules',author='SHC Research').build(story,onFirstPage=furniture,onLaterPages=furniture)
print('equations',equations,'cases',len(cases),'registered',len(registered))
