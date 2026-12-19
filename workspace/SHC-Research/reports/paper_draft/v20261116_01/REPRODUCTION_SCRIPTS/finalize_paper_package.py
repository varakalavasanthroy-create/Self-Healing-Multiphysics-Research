from pathlib import Path
import json,csv,hashlib,zipfile,xml.etree.ElementTree as ET,re,shutil,datetime,math
from pypdf import PdfReader
R=Path(__file__).resolve().parent;O=R/'reports/paper_draft/v20261116_01';P=O/'RESEARCH_FIGURES';D=O/'FLUENT_ROOT_CAUSE_RESULTS'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def csvwrite(p,rows):
 with p.open('w',newline='',encoding='utf-8-sig') as f:w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
metrics=json.loads((O/'MANUSCRIPT_METRICS.json').read_text());pages=json.loads((O/'MANUSCRIPT_CONTENT.json').read_text(encoding='utf-8'))
# Rewrite a faithful Unicode-capable LaTeX source. XeLaTeX is intentionally not claimed executed.
def textext(s):
 escapes={'\\':r'\textbackslash{}','&':r'\&','%':r'\%','_':r'\_','#':r'\#','{':r'\{','}':r'\}','$':r'\$'}
 s=''.join(escapes.get(c,c)for c in s)
 sm=str.maketrans('⁰¹²³⁴⁵⁶⁷⁸⁹⁻⁺','0123456789-+')
 s=re.sub('[⁰¹²³⁴⁵⁶⁷⁸⁹⁻⁺]+',lambda m:r'\textsuperscript{'+m[0].translate(sm)+'}',s)
 s=s.replace('ᵢ',r'\textsubscript{i}').replace('ᵣ',r'\textsubscript{r}').replace('ᵐ',r'\textsuperscript{m}')
 return s
tex=[r'% Compile using XeLaTeX. The delivered PDF was rendered independently with reportlab.',r'\documentclass[11pt,letterpaper]{article}',r'\usepackage[margin=0.8in]{geometry}',r'\usepackage{fontspec,unicode-math,graphicx,amsmath,booktabs,tabularx,hyperref}',r'\setmainfont{Times New Roman}\setmathfont{Cambria Math}',r'\setlength{\parindent}{0pt}\setlength{\parskip}{5pt}',r'\begin{document}']
fm={v['id']:v for v in json.loads((P/'FIGURE_PROVENANCE.json').read_text())};n=0
for i,page in enumerate(pages):
 if i:tex.append(r'\clearpage')
 for b in page:
  if b[0]=='title':tex.append(r'\begin{center}{\Large\bfseries '+textext(b[1])+r'}\end{center}')
  elif b[0]=='h':tex.append(r'\section*{'+textext(b[1])+'}')
  elif b[0]=='p':tex.append(textext(b[1])+'\n')
  elif b[0]=='eq':tex.append(r'\['+b[2]+r'\]')
  elif b[0]=='table':
   tex.append(r'\begin{tabularx}{\linewidth}{'+'|'.join(['X']*len(b[1]))+'}')
   for row in [b[1]]+b[2]:tex.append(' & '.join(textext(str(v))for v in row)+r'\\')
   tex.append(r'\end{tabularx}')
  elif b[0]=='fig':
   n+=1;tex.append(r'\begin{center}\includegraphics[width=\linewidth,height=3.55in,keepaspectratio]{RESEARCH_FIGURES/'+b[1]+r'.png}\\{\small Figure '+str(n)+'. '+textext(fm[b[1]]['caption'])+r'}\end{center}')
tex.append(r'\end{document}');(O/'DRAFT_RESEARCH_PAPER.tex').write_text('\n'.join(tex),encoding='utf-8')
# Verify cached Excel numerical results independently without altering the workbook.
ns={'s':'http://schemas.openxmlformats.org/spreadsheetml/2006/main'};cache={};formula_count=0
with zipfile.ZipFile(O/'MATLAB_ANSYS_RESULT_COMPARISON.xlsx') as z:
 for name in z.namelist():
  if name.startswith('xl/worksheets/sheet') and name.endswith('.xml'):
   tree=ET.fromstring(z.read(name));cache[name]={}
   for cell in tree.findall('.//s:c',ns):
    assert cell.attrib.get('t')!='e',(name,cell.attrib)
    if cell.find('s:f',ns)is not None:
     formula_count+=1;v=cell.findtext('s:v',None,ns);assert v is not None,(name,cell.attrib)
     cache[name][cell.attrib['r']]=float(v)
for i,row in enumerate(metrics['matlab_checks']['fracture'],2):assert math.isclose(cache['xl/worksheets/sheet1.xml'][f'H{i}'],row['J_relative_error'],rel_tol=1e-9,abs_tol=1e-13)
for i,row in enumerate(metrics['matlab_checks']['shell']['capsuleComparisons'],2):assert math.isclose(cache['xl/worksheets/sheet2.xml'][f'G{i}'],row['pressureRelativeError'],rel_tol=1e-9,abs_tol=1e-13)
for i in range(2,7):assert math.isclose(cache['xl/worksheets/sheet5.xml'][f'F{i}'],1e-14,rel_tol=1e-12)
# Verify DOCX structure and PDF content; do not claim unexecuted Word visual QA.
with zipfile.ZipFile(O/'DRAFT_RESEARCH_PAPER.docx') as z:
 xml=ET.fromstring(z.read('word/document.xml'));images=len(xml.findall('.//{http://schemas.openxmlformats.org/wordprocessingml/2006/main}drawing'));math_count=len(xml.findall('.//{http://schemas.openxmlformats.org/officeDocument/2006/math}oMath'));assert images==10 and math_count==4
reader=PdfReader(O/'DRAFT_RESEARCH_PAPER.pdf');assert len(reader.pages)==12
txt=re.sub(r'\s+',' ','\n'.join(p.extract_text() for p in reader.pages))
for token in ['1.755','0.150410','312.563825','11.6','0.009794','References','not established']:
 assert token.lower() in txt.lower(),token
assert 'placeholder' not in txt.lower()
# Existing source hash ledger is immutable evidence; verify all pinned sources again.
with (O/'RESULT_EVIDENCE_LEDGER.csv').open(encoding='utf-8-sig') as f:ledger=list(csv.DictReader(f))
for row in ledger:assert sha(Path(row['path']))==row['sha256'],row['path']
source_verified=len(ledger)
by_id={v['figure_id']:v for v in json.loads((R/'research/advanced_multiphysics/v20261109_01/FIGURE_MANIFEST.json').read_text())}
F=R/'MICROCAPSULE_REAL_ANSYS_SIMULATION';raw=F/'10_raw_field_exports/CFD01_L0_A07';hist=F/'08_fluent_cases/CFD01_L0_A07/history.json';checks=R/'research/advanced_multiphysics/v20261109_01/matlab_after/checks.json'
maps={'P01_graphical_abstract':[R/'author_paper_20261116.py'],'P03_structural_mesh_errors':[checks],'P04_native_geometry_mesh':[F/'07_fluent_meshes/CFD01_L0/topology.npz',raw/'field_000000.npz'],'P05_native_VOF_neck':[raw/f'field_{s:06d}.npz'for s in [0,80,240,400,800,1200]],'P06_native_pressure_speed_VOF':[raw/'field_001200.npz',F/'07_fluent_meshes/CFD01_L0/topology.npz'],'P07_inventory_and_front':[hist],'P08_CFD_numerical_sensitivity':[F/'08_fluent_cases'/c/'history.json'for c in ['CFD01_L0_A07','CFD01_L1_A01','CFD01_L1_A02']]}
for key,v in fm.items():
 if key in by_id:maps[key]=[R/p for p in by_id[key]['source_sha256']]
 v['source_sha256']={str(p):sha(p)for p in maps[key]};v['output_sha256']={str(p):sha(p)for p in P.glob(key+'.*')}
(P/'FIGURE_PROVENANCE.json').write_text(json.dumps(list(fm.values()),indent=2))
sources=R/'research/evidence_workflow/v20261108_01/sources'
citations=[
 {'reference':1,'doi':'10.1038/35057232','role':'Mechanistic background only','source_location':'Publisher identity; original full text not newly re-reviewed','local_source':'','status':'METADATA / BACKGROUND'},
 {'reference':2,'doi':'10.1038/s41598-019-54242-7','role':'Direct observation motivates activation/delivery separation','source_location':'Methods; Figures3-4; retained PDF pp4-6 review','local_source':str(sources/'mcdonald2019_bioc.json'),'status':'FULL-TEXT REVIEW RECORD'},
 {'reference':3,'doi':'10.1021/acs.langmuir.0c00399','role':'Inherited PMMA modulus provenance; different core','source_location':'Local F26 extraction; original page verification pending','local_source':str(sources/'peng2020_crossref.json'),'status':'METADATA VERIFIED; QUANTITATIVE EXTRACTION PROVISIONAL'},
 {'reference':4,'doi':'10.3390/coatings15060727','role':'PMMA core-shell fibre chemistry; not capsule calibration','source_location':'Section2.1 Materials and methods; PDF p3','local_source':str(sources/'stajcic2025.pdf'),'status':'FULL TEXT RETAINED'},
 {'reference':5,'doi':'10.1021/acsomega.5c09864','role':'Bulk rheokinetic context; no target parameter transfer','source_location':'Materials/Methods and rheokinetics sections; source XML','local_source':str(sources/'madbouly2025.xml'),'status':'FULL TEXT RETAINED'},
 {'reference':6,'doi':'10.1103/PhysRev.17.273','role':'Capillary theory background; slit derivation given in paper','source_location':'APS publisher identity; planar derivation in manuscript','local_source':'','status':'PRIMARY PUBLISHER METADATA'},
 {'reference':7,'doi':'10.1016/0021-9991(92)90240-Y','role':'Surface-force methodology background','source_location':'Publisher identity and abstract; no numerical constants imported','local_source':'','status':'PRIMARY PUBLISHER METADATA'},
 {'reference':8,'doi':'','role':'API units interpretation, not a verified specific angle readback','source_location':'Official PyFluent units docs and installed flobject.py state_with_units','local_source':str(R/'.venv/Lib/site-packages/ansys/fluent/core/solver/flobject.py'),'status':'INSTALLED SOURCE CHECKED; NATIVE READBACK BLOCKED'}]
csvwrite(O/'CITATION_VERIFICATION.csv',citations)
scripts=O/'REPRODUCTION_SCRIPTS';scripts.mkdir(exist_ok=True)
for name in ['build_paper_evidence_20261116.py','author_paper_20261116.py','render_paper_math.py','render_paper_pdf.py','review_paper_layout.py','finalize_paper_package.py','paper_native_readback_20261116.py']:
 shutil.copy2(R/name,scripts/name)
# Include source MATLAB kernels and executed test records separately, not as newly run solver output.
sd=O/'MATLAB_SOURCE_AND_TEST_RECORDS';sd.mkdir(exist_ok=True)
for name in ['finiteSlit.m','slitNetwork.m','testStage1.m','runStage1.m']:
 shutil.copy2(R/'multiphysics/v20261115_01/IMPROVED_MATLAB_FRAMEWORK'/name,sd/name)
for name in ['execution.json','new_tests.csv','legacy_capillary_tests.csv']:
 shutil.copy2(R/'multiphysics/v20261115_01/project/08_results/matlab'/name,sd/name)
readme='''# Professor-review research package

Execution ID: paper_draft_v20261116_01. Date: 2026-11-16. Primary artifact: DRAFT_RESEARCH_PAPER.pdf (12 pages).

## Delivered
- PDF, editable DOCX, XeLaTeX source; 10 manuscript figure placements, plus one additional corrected comparison figure in RESEARCH_FIGURES. Graphical abstract is schematic; contours derive from actual saved solver fields.
- Six-sheet comparison workbook with recalculated formulas and independent cached-value checks.
- Evidence ledger, figure source/output hashes, citation applicability, root-cause CSVs/reports and missing experimental validation.
- MATLAB finite-reservoir/network sources and their previously executed test records. These records are not a new MATLAB or ANSYS execution in this authoring step.

## Actual status
Elastic fixed-crack and intact-shell benchmarks: CROSS_VERIFIED with stated restrictions. CFD: EXECUTED diagnostic with unresolved spatial sensitivity. Historical 4um screen: FAILED. Shell rupture, cure, mechanical recovery and physical validation: NOT ESTABLISHED. New native face-flux/units readback: BLOCKED by existing OS heavy-solver byte lock. No lock bypass, solver restart, physical-property tuning or acceptance-threshold change was performed.

## Reproduce safely
Keep native research sources at the root identified in RESULT_EVIDENCE_LEDGER.csv. Use a NEW output directory and set SHC_RESEARCH_ROOT to the existing SHC-Research root and SHC_PAPER_OUTPUT to that new directory; do not regenerate into this delivered version.

1. Run REPRODUCTION_SCRIPTS/build_paper_evidence_20261116.py with existing SHC-Research/.venv/Scripts/python.exe (scientific plots/independent numerical reductions).
2. Run author_paper_20261116.py with the bundled document Python runtime recorded in PACKAGE_VERIFICATION.json.
3. Run render_paper_math.py with the existing scientific venv; run render_paper_pdf.py and review_paper_layout.py with the bundled document Python runtime.
4. Copy create_comparison_workbook.mjs to the new paper directory, connect node_modules to the bundled dependency directory, and run it with bundled Node. Preserve the research root's existing reports/paper_draft/version nesting when reproducing the workbook, because its source root is resolved relative to that location.
5. Recheck PDF pages, figure provenance, numerical claims, formulas and original source hashes. Run the project's workflows.evidence_research.verify_baseline() under the existing scientific venv.

The .tex source targets XeLaTeX with Times New Roman and Cambria Math. XeLaTeX is not installed/tested here. The delivered PDF was rendered using bundled reportlab and visually inspected through Poppler page images. LibreOffice is absent. Native Word COM export stalled; only owned hidden export instances were stopped. DOCX structure, native equation count and embedded images were checked, but Word visual pagination remains unverified. No Office/security policy was changed.

Native solver case/data and transcripts remain in their original directories; this package contains paths/hashes rather than duplicating large solver datasets or licensed documents. Do not relaunch native jobs from an LLM loop. Any future simulation must use existing Prefect scheduling, concurrency and physical-evidence gates.
'''
(O/'README.md').write_text(readme,encoding='utf-8')
verification={'execution_id':'paper_draft_v20261116_01','utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'pdf_pages':12,'embedded_docx_figures':images,'native_docx_equations':math_count,'xlsx_formula_count':formula_count,'xlsx_cached_comparisons':'PASSED','pinned_original_sources_unchanged':source_verified,'historical_baseline_files_unchanged':355,'historical_baseline_check':'Executed workflows.evidence_research.verify_baseline(); returned355','figures_in_manuscript':10,'exported_figure_compositions':len(fm),'figure_formats':['PNG','SVG','TIFF'],'pdf_visual_review':'All12 pages reviewed in contact sheets; pages3,9,11 separately at full size','docx_visual_review':'NOT_COMPLETED; native renderer stalled','tex_compilation':'NOT_EXECUTED; XeLaTeX unavailable','numerical_gate':'FAILED / UNRESOLVED; unchanged','native_neck_flux':'BLOCKED by existing OS solver lock','new_solver_steps_this_package':0,'document_runtime':r'C:\Program Files\WindowsApps\OpenAI.CodexPrimaryRuntime.v26-1112-737-0_26.1112.737.0_x64__3k8sg7r9htsxt\dependencies\python\python.exe','scientific_plot_runtime':str(R/'.venv/Scripts/python.exe')}
(O/'PACKAGE_VERIFICATION.json').write_text(json.dumps(verification,indent=2))
vr=json.loads((O/'PDF_RENDER_RESULT.json').read_text());vr['pdf_layout_visual_review']=verification['pdf_visual_review'];(O/'PDF_RENDER_RESULT.json').write_text(json.dumps(vr,indent=2))
# Extend evidence ledger with source-linked generated figures and outputs; no self-referential ledger hash.
known={row['path'] for row in ledger}
for p in list(P.iterdir())+[O/'DRAFT_RESEARCH_PAPER.pdf',O/'DRAFT_RESEARCH_PAPER.docx',O/'DRAFT_RESEARCH_PAPER.tex',O/'MATLAB_ANSYS_RESULT_COMPARISON.xlsx',O/'CITATION_VERIFICATION.csv']:
 if p.is_file()and str(p)not in known:ledger.append(dict(evidence_id=f'E{len(ledger)+1:04d}',role='generated output; see FIGURE_PROVENANCE for dependencies',run_id='paper_draft_v20261116_01',path=str(p),sha256=sha(p),status='GENERATED_AND_CHECKED',date_utc=verification['utc']))
csvwrite(O/'RESULT_EVIDENCE_LEDGER.csv',ledger)
# Self-contained deliverables archive: omit node_modules, bulky previews and debug inspect data.
archive=O/'PROFESSOR_REVIEW_PACKAGE.zip';selected=[]
for p in O.rglob('*'):
 rel=p.relative_to(O)
 if 'node_modules'in rel.parts:continue
 if p.is_file()and p!=archive and 'layout_review'not in rel.parts and not p.name.startswith('workbook_') and '.inspect.'not in p.name:
  selected.append(p)
with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
 for p in selected:z.write(p,p.relative_to(O))
print(json.dumps(verification,indent=2));print('Archive MB',archive.stat().st_size/1e6,'files',len(selected))
