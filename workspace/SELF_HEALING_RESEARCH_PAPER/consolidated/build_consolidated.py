"""Principal Paper 3, source-checked additions, no changes to original research."""
from pathlib import Path
import json,csv,re,html,hashlib,shutil,math
from docx import Document
from docx.shared import Inches,Pt,RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
O=Path(__file__).resolve().parent;R=O.parents[1];W=R/'SHC-Research';B=W/'reports/paper_draft/v20261116_01';F=O/'figures';F.mkdir(exist_ok=True)
assert (O/'CLAIM_COMPARISON_BEFORE_EDIT.csv').exists(),'Compare first'
verification=json.loads((O/'source_verification.json').read_text());assert all(x['matches_pinned'] for x in verification['pinned_source_checks'])
pages=json.loads((B/'MANUSCRIPT_CONTENT.json').read_text(encoding='utf8'));refs=json.loads((O/'references_metadata.json').read_text(encoding='utf8'));fm={v['id']:v for v in json.loads((B/'RESEARCH_FIGURES/FIGURE_PROVENANCE.json').read_text())}
maprefs={1:1,2:15,3:18,4:19,5:20,6:8,7:9}
for blocks in pages:
 for b in blocks:
  if b[0] in ['p','h','title']:
   b[1]=re.sub(r'\[(\d+)\]',lambda m:'['+str(maprefs.get(int(m[1]),int(m[1])))+']',b[1])
  elif b[0]=='table':
   b[2]=[[re.sub(r'\[(\d+)\]',lambda m:'['+str(maprefs.get(int(m[1]),int(m[1])))+']',str(cell)) for cell in row] for row in b[2]]
 # Remove the principal draft bibliography, replaced with full verified metadata.
 refs_start=next((i for i,b in enumerate(blocks) if b[0]=='h' and b[1]=='References'),None)
 if refs_start is not None:del blocks[refs_start:]
pages[0][2]=['p','Consolidated professor-review draft | Paper 3 is the principal text; target-material healing remains experimentally unvalidated.']
# Extend the principal introduction without repeating its formulation-specific discussion.
pages[1].insert(2,['p','Microencapsulation methods [2] and structural-composite healing demonstrations [4] establish routes for distributing reactive liquids, while broader reviews [3,5,14] distinguish capsule, vascular and intrinsic repair mechanisms. Their contribution here is conceptual context, not a transferable target-parameter dataset. Gilabert et al. [6] distinguish capsule breakage, interfacial failure and insufficient activation using XFEM/cohesive modelling. This supports treating each mechanical outcome separately rather than converting an intact stress maximum into a rupture prediction.'])
pages[1].insert(3,['p','Eshelby [12] explains the dependence of elastic perturbations on inclusion geometry; a concentric spherical solution is not exact for irregular or clustered capsules. Rice [11] and Erdogan–Sih [13] provide fracture measures and mixed-loading context, not a calibrated capsule damage law. Hirt–Nichols [10] and Brackbill et al. [9] motivate the VOF/surface-force discretization; Gardner et al. [7] provides a discrete-crack transport comparison in a different substrate. Geometric encounter analysis [17] addresses whether a crack meets a capsule, which is distinct from whether it ruptures. Repair observations in microcapsule/epoxy insulating composites [16] likewise do not supply the present target material calibration.'])
pages[2].append(['h','3.4. Elastic field and hydraulic definitions'])
pages[2].append(['p','In each isotropic solid region, equilibrium and the constitutive relation imply the Navier equation below. The concentric axisymmetric solution decomposes the incident field into hydrostatic n=0 and deviatoric n=2 Legendre modes, with P₂(cos θ)=(3cos²θ−1)/2. Displacement and traction are continuous at the bonded shell–matrix interface. The liquid core carries volumetric pressure but no shear traction. Its pressure-volume closure is a mathematical constitutive assumption, not proof that a liquid can sustain the resulting tensile gauge pressure. All regional elastic constants must be kept with the exact load tensor and geometry.'])
pages[2].append(['eq','G∇²u + (λ+G)∇(∇·u)=0; σ=2Gε+λtr(ε)I',r'G\nabla^2\mathbf{u}+(\lambda+G)\nabla(\nabla\cdot\mathbf{u})=0,\quad \boldsymbol{\sigma}=2G\boldsymbol{\epsilon}+\lambda\,\mathrm{tr}(\boldsymbol{\epsilon})\mathbf{I}'])
pages[6].append(['h','7.1. Historical peak provenance and angle convention'])
pages[6].append(['p','The separate historical MATLAB/PDE record gives a shell principal maximum of 16.8008718 MPa and a PDE estimate of 16.7209115 MPa, a recalculated 0.475929% difference. Its baseline is D=40.28 μm, t=2.38 μm, E_matrix=3.40 GPa, ν_matrix=0.35, E_shell=3.12 GPa, ν_shell=0.37 and core bulk modulus 1.5 GPa. The matched analytical sample at radial coordinate 0 and axial coordinate 17.76 μm has principal eigenvalue 16.8008718 MPa in this review. K_I=0.4213 MPa√m and standoff 201.4 μm give the local incident scale K_I/√(2πd)=11.8398 MPa (approximately). This scalar is not the maximum shell stress. No result establishes the same 16.8009 MPa for the 180 μm CFD capsule, a different modulus pair, or arbitrary remote loading.'])
pages[6].append(['p','The implementation uses θ=atan2(radial,axial). The cited pole sample therefore has θ=0°, while θ=90° denotes the equator. The historical PDE peak-location record gives about 3.29° at its finest sampled grid. Equatorial hoop/radial plots and the separate traction-free Goodier cavity limit are different quantities and boundary-value problems. A bare claim of a 90° global shell maximum is not accepted without its original axes, load and stress definition. This discrepancy is not resolved merely by renaming angles. Peak principal stress, tensor RMS (about 20.313 MPa in the fine FE record), and normalized tensor discrepancy (0.009794%) are distinct observables. The current audit is source/eigenvalue verification, not a fresh MATLAB PDE solve; the earlier reproduction was blocked by the unavailable symbolic dependency.'])
# Replace approximate incident scale by current arithmetic rather than inherited prose.
p=verification['recomputed_metrics']['p_MPa']
pages[6][-2][1]=pages[6][-2][1].replace('11.8398',f'{p:.4f}')
pages[6].append(['table',['Quantity','Historical analytical / comparator','Meaning'],[['Principal stress peak','16.8008718 / 16.7209115 MPa','Spherical analytical / MATLAB PDE'],['Tensor RMS discrepancy','0.009794%','Matched intact MAPDL tensor components'],['Core gauge pressure','−7.31732775 MPa analytical','Absolute-pressure/cavitation gate open'],['Peak angle','0° analytical / about 3.29° PDE','Angle from axial direction, not equatorial sample']]])
# Dedicated explicit V&V section complements, rather than replaces, the principal numerical tests.
pages[-1].insert(0,['h','12. Verification and Validation'])
pages[-1].insert(1,['p','Mathematical verification tests dimensions, boundary conditions and limiting equations; code verification checks implementation against an independent solution. Solution verification estimates spatial, temporal and iterative errors for a specified case. Benchmark agreement requires equivalent geometry, loading and output definitions. Physical validation requires independent matching measurements and uncertainty. These categories are not interchangeable. The stress-tensor error and reaction imbalance demonstrate numerical consistency under conditional assumptions; they do not validate shell strength or the negative-pressure liquid state. Likewise, liquid mass conservation does not establish interface accuracy. No target rupture, curing or recovered toughness experiment is available.'])
for b in pages[-1]:
 if b[0]=='h' and b[1]=='12. Limitations and conclusions':b[1]='13. Limitations and conclusions'
pages[-1].insert(2,['table',['Model or evidence','Demonstrated status','Unresolved requirement'],[['MATLAB/PDE sphere','Historical peak comparison; eigenvalue rechecked','Fresh reproduction and target material applicability'],['Fixed-crack MAPDL','13 conditional elasticity benchmarks','No capsule rupture or propagation'],['Intact MAPDL sphere','Displacement/tensor/pressure agreement','Absolute pressure and cavitation'],['Prescribed-open CFD','Executed fields and conservative inventory','Controlled spatial/time/interface verification'],['240-case registry','Unexecuted candidate design space','Verified cracked geometry and per-case solves'],['Cure and mechanical recovery','No target results','Chemistry and virgin/damaged/healed experiments']]])
reference_blocks=[['h','References']];bib=[]
for i,r in enumerate(refs,1):
 d=r['metadata'];author='; '.join((a.get('given','')+' '+a.get('family','')).strip() for a in d.get('author',[]));year=(d.get('published') or d.get('issued'))['date-parts'][0][0];title=html.unescape(d['title']);journal=html.unescape(d.get('container-title',''));volume=str(d.get('volume',''));page=str(d.get('page',d.get('article-number','')))
 title=re.sub(r'<[^>]+>','',title)
 reference_blocks.append(['p',f'[{i}] {author}. {title}. {journal} {year};{volume}:{page}. https://doi.org/{d["DOI"]}'])
 bib.append('@article{ref'+str(i)+',\n author={'+ ' and '.join(a.get('family','')+', '+a.get('given','') for a in d.get('author',[]))+'},\n title={'+title+'},\n journal={'+journal+'},\n year={'+str(year)+'},\n volume={'+volume+'},\n pages={'+page+'},\n doi={'+d['DOI']+'}\n}')
pages.append(reference_blocks)
(O/'references.bib').write_text('\n\n'.join(bib),encoding='utf8')
# Preserve selected principal figures and equations without regenerating or smoothing fields.
for blocks in pages:
 for b in blocks:
  if b[0]=='fig':
   source=B/'RESEARCH_FIGURES'/(b[1]+'.png');assert source.exists();shutil.copy2(source,F/source.name)
(F/'FIGURE_PROVENANCE.json').write_text(json.dumps(list(fm.values()),indent=2),encoding='utf8')
doc=Document();sec=doc.sections[0];sec.page_width=Inches(8.5);sec.page_height=Inches(11);sec.left_margin=sec.right_margin=Inches(.75);sec.top_margin=sec.bottom_margin=Inches(.65)
normal=doc.styles['Normal'];normal.font.name='Times New Roman';normal.font.size=Pt(11);normal.paragraph_format.line_spacing=1.05;normal.paragraph_format.space_after=Pt(7)
for name in ['Title','Subtitle','Heading 1','Heading 2']:
 doc.styles[name].font.color.rgb=RGBColor(0,0,0)
 doc.styles[name].font.name='Times New Roman'
for name in ['Heading 1','Heading 2']:doc.styles[name].paragraph_format.keep_with_next=True
doc.styles['Title'].font.size=Pt(18);doc.styles['Heading 1'].font.size=Pt(13)
foot=sec.footer.paragraphs[0];foot.alignment=2;foot.add_run('Professor-review draft  •  ');field=OxmlElement('w:fldSimple');field.set(qn('w:instr'),'PAGE');foot._p.append(field)
eqno=0;figno=0;tabno=0;claimrows=[];manifest=[]
for pi,blocks in enumerate(pages):
 # Natural document flow; reserve a fresh reference page only.
 if pi==len(pages)-1:doc.add_page_break()
 for bi,b in enumerate(blocks):
  if b[0] in ['p','title','h']:
   para=doc.add_paragraph(b[1],style='Title' if b[0]=='title' else 'Heading 1' if b[0]=='h' else None)
   if b[0]=='p' and b[1].startswith('['):
    for run in para.runs:run.font.size=Pt(9)
   if b[0]=='p' and re.search(r'\d',b[1]) and not b[1].startswith('['):
    if pi in [7,8,9,10]:sources=['MICROCAPSULE_REAL_ANSYS_SIMULATION/08_fluent_cases/CFD01_L0_A07/history.json','reports/paper_draft/v20261116_01/FLUENT_ROOT_CAUSE_RESULTS/REGIONAL_INVENTORY_AND_PRESSURE.csv','reports/paper_draft/v20261116_01/FLUENT_ROOT_CAUSE_RESULTS/MATCHED_TIME_SENSITIVITY.csv']
    elif pi in [4,5,6]:sources=['research/advanced_multiphysics/v20261109_01/matlab_after/checks.json','research/advanced_multiphysics/v20261109_01/STRUCTURAL_EXECUTION.json']
    elif pi==3:sources=['multiphysics/v20261115_01/ANALYSIS_AND_RUN_STATUS.md','reports/paper_draft/v20261116_01/FLUENT_ROOT_CAUSE_RESULTS/EXECUTED_MATLAB_FINITE_SLIT.csv']
    else:sources=['reports/paper_draft/v20261116_01/MANUSCRIPT_METRICS.json','multiphysics/v20261115_01/ANALYSIS_AND_RUN_STATUS.md']
    if '16.800' in b[1] or '3.29' in b[1]:sources+=['imports/analytical-9e20085dd0f6/07_multiphysics_validation/STAGE7_pde_comparison.csv','research/advanced_multiphysics/v20261109_01/mechanical/shell_2/execution.json','research/advanced_multiphysics/v20261109_01/matlab_after/shell_comparison/mesh_2_matched_comparison.csv']
    claimrows.append({'claim_id':f'C{len(claimrows)+1:03d}','manuscript_location':f'source block {pi+1}.{bi+1}','claim_text':b[1],'original_sources':'; '.join(sources),'evidence_status':'Historical numerical evidence / current arithmetic checks; no physical validation','limits':'Read model,ROI,time,quantity and material restrictions in claim; source ledger provides hashes'})
  elif b[0]=='eq':
   eqno+=1;para=doc.add_paragraph();para.alignment=1
   # Linear Office Math remains editable; numbered display equations use Unicode symbols.
   mathnode=OxmlElement('m:oMath');run=OxmlElement('m:r');text=OxmlElement('m:t');text.text=b[1];run.append(text);mathnode.append(run);para._p.append(mathnode);para.add_run(f'    ({eqno})')
  elif b[0]=='table':
   tabno+=1;table_titles=['Literature relevance','Finite-reservoir benchmark parameters','Executed finite-reservoir results','Fixed-crack fracture benchmarks','Intact-shell mesh comparison','Historical peak-stress provenance','Fluent geometry and fluid parameters','Verification and validation status'];para=doc.add_paragraph(f'Table {tabno}. '+table_titles[tabno-1]);para.paragraph_format.keep_with_next=True
   table=doc.add_table(rows=1,cols=len(b[1]));table.style='Table Grid'
   for cell,text in zip(table.rows[0].cells,b[1]):cell.text=str(text)
   header=table.rows[0]._tr.get_or_add_trPr();header.append(OxmlElement('w:tblHeader'))
   for values in b[2]:
    for cell,text in zip(table.add_row().cells,values):cell.text=str(text)
   for ri,row in enumerate(table.rows):
    row._tr.get_or_add_trPr().append(OxmlElement('w:cantSplit'))
    for cell in row.cells:
     for para in cell.paragraphs:
      para.paragraph_format.space_after=Pt(4)
      for run in para.runs:run.font.size=Pt(9);run.font.bold=ri==0
  elif b[0]=='fig':
   figno+=1;para=doc.add_paragraph();para.alignment=1;para.paragraph_format.keep_with_next=True
   from PIL import Image
   image=F/(b[1]+'.png')
   with Image.open(image) as im:iw,ih=im.size
   width=min(6.7,3.4*iw/ih);para.add_run().add_picture(str(image),width=Inches(width))
   cap=doc.add_paragraph(f'Figure {figno}. '+fm[b[1]]['caption']);cap.paragraph_format.space_after=Pt(8)
   for run in cap.runs:run.font.size=Pt(8.5)
   manifest.append({'figure':figno,'source_figure_id':b[1],'sha256':hashlib.sha256(image.read_bytes()).hexdigest(),'caption':fm[b[1]]['caption']})
doc.core_properties.title=pages[0][0][1];doc.core_properties.author='Vasanth';doc.core_properties.subject='Consolidated professor-review draft; experimental healing unvalidated'
doc.save(O/'CONSOLIDATED_RESEARCH_PAPER.docx')
(O/'MANUSCRIPT_CONTENT.json').write_text(json.dumps(pages,indent=2,ensure_ascii=False),encoding='utf8');(O/'FIGURE_MANIFEST.json').write_text(json.dumps(manifest,indent=2),encoding='utf8')
with (O/'QUANTITATIVE_CLAIM_LEDGER.csv').open('w',newline='',encoding='utf8') as f:writer=csv.DictWriter(f,fieldnames=list(claimrows[0]));writer.writeheader();writer.writerows(claimrows)
shutil.copy2(B/'RESULT_EVIDENCE_LEDGER.csv',O/'SOURCE_HASH_LEDGER.csv')
print('Principal-based consolidated DOCX:',figno,'figures;',eqno,'equations;',tabno,'tables;',len(claimrows),'quantitative paragraph records;',len(refs),'references')
