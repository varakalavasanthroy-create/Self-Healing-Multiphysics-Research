from pathlib import Path
import csv, json, shutil, zipfile, hashlib, re
from lxml import etree as E
import pymupdf
from PIL import Image, ImageOps

ROOT=Path(__file__).resolve().parents[2]
B=ROOT/'build'/'seminar'; O=ROOT/'output'/'seminar'; R=ROOT/'build'/'research'; P=ROOT/'build'/'project'
stem='Self_Healing_Composite_Seminar_8_Slides'
shutil.copy2(B/'final_export'/f'{stem}.pdf',O/f'{stem}.pdf')
pdf=pymupdf.open(O/f'{stem}.pdf')
assert len(pdf)==8
fonts=sorted({f[3] for page in pdf for f in page.get_fonts()})
assert all('TimesNewRoman' in f for f in fonts),fonts
audit=json.loads((B/'final_export'/'powerpoint_text_audit.json').read_text(encoding='utf-8-sig'))
assert not [r for r in audit if r['BoundHeight']>r['Height']+1]
ns={'a':'http://schemas.openxmlformats.org/drawingml/2006/main','p':'http://schemas.openxmlformats.org/presentationml/2006/main'}
with zipfile.ZipFile(O/f'{stem}.pptx') as z:
    parts=[x for x in z.namelist() if re.fullmatch(r'ppt/slides/slide\d+\.xml',x)]
    assert len(parts)==8
    assert not any('/notesSlides/' in x for x in z.namelist())
    assert E.fromstring(z.read('ppt/theme/theme1.xml')).get('name')=='Office Theme'
    for part in parts:
        rt=E.fromstring(z.read(part))
        assert rt.findall('.//p:pic',ns)
        assert not rt.findall('.//p:transition',ns)
        assert not rt.findall('.//p:timing',ns)
        assert all(el.get('typeface')=='Times New Roman' for el in rt.findall('.//a:latin',ns))

# Render the actual final PDF for the delivered contact sheet and final visual QA.
pdfdir=B/'pdf_review';pdfdir.mkdir(exist_ok=True)
thumbs=[]
for i,page in enumerate(pdf):
    pm=page.get_pixmap(matrix=pymupdf.Matrix(1.5,1.5),alpha=False)
    pm.save(pdfdir/f'slide-{i+1:02}.png')
    im=Image.frombytes('RGB',[pm.width,pm.height],pm.samples)
    im.thumbnail((640,360),Image.Resampling.LANCZOS)
    thumbs.append(im)
sheet=Image.new('RGB',(1304,1484),'#e5e5e5')
for i,im in enumerate(thumbs):sheet.paste(im,(8+(i%2)*648,8+(i//2)*368))
sheet.save(O/'Slide_Contact_Sheet.png')

evidence=json.loads((R/'paper_evidence.json').read_text(encoding='utf-8'))
papers={p['n']:p for p in evidence['papers']}
caps={c['file']:c for c in json.loads((R/'manifest_captions.json').read_text(encoding='utf-8'))['captions']}
used=[(1,1,'white_fig1.png'),(4,1,'white_fig4a.png'),(4,1,'white_fig4b.png'),(5,2,'rule_fig3a.png'),(5,2,'rule_fig3b.png'),(6,3,'ahangaran_fig4.png'),(7,4,'gilabert_fig19.png'),(8,5,'mcdonald_fig3c_step2.png')]
fields=['Slide number','Research paper','DOI','Original figure number','Original figure caption','Caption treatment','Source URL or local file','Licence or reproduction status','Evidence classification','Asset file','SHA256','Crop notes']
rows=[]
for slide,num,file in used:
    paper=papers[num]; c=caps[file]
    orig=(f'Excerpt: {c["original_caption_excerpt"]} ' if c['original_caption_excerpt'] else '')+'Caption summary: '+c['caption_summary']
    rows.append([slide,paper['title'],paper['doi'],c['figure'],orig,'Short original excerpt and clearly identified paraphrase',paper['source'],paper['licence'],'Published experimental evidence' if num!=4 else 'Published computational fracture simulation',file,hashlib.sha256((R/file).read_bytes()).hexdigest(),'Isolated original figure/panel; axes, scale bars and panel identifiers preserved. No data redrawn.'])
rows += [
 [2,'MATLAB Engineering Report / Original Figures presentation','', '§1; atlas p.203','Ideal capsule input geometry: cutaway; shell and encapsulated liquid core.','Original project figure title/description',str(ROOT/'MATLAB_PRESENTATION_OPTIMIZED/figures_original/01_geometry_capsule_cutaway.png'),'User-supplied project material; no external reuse licence asserted.','Project computational geometry','image-1-1.png',hashlib.sha256((P/'image-1-1.png').read_bytes()).hexdigest(),'Losslessly extracted from original PPTX; full cutaway retained.'],
 [3,'MATLAB Engineering Report / Original Figures presentation','', '§15.1, Fig.6; atlas p.137','Local near-tip loading: shell principal stress versus polar angle and normalized radius.','Caption summary',str(ROOT/'MATLAB_ONLY_REPORT/figures/shell_loading_angles.png'),'User-supplied project material; no external reuse licence asserted.','Project analytical MATLAB calculation','matlab_near_tip_shell_stress.png',hashlib.sha256((P/'matlab_near_tip_shell_stress.png').read_bytes()).hexdigest(),'Entire left panel isolated, including axes, MPa color scale and peak marker.']
]
with (O/'Research_Paper_Figure_Source_Manifest.csv').open('w',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f);w.writerow(fields);w.writerows(sorted(rows,key=lambda r:r[0]))

sha=hashlib.sha256((O/f'{stem}.pptx').read_bytes()).hexdigest()
report=f'''# Presentation quality check

Prepared for Varakala Vasanth Roy (25MEM4R27), M.Tech Machine Design, Department of Mechanical Engineering, National Institute of Technology Warangal; supervisor Dr. Satish Ben.

## Verified deliverables

- PowerPoint: exactly 8 slides; 13.3333 × 7.5 in (16:9), matching the supplied reference.
- PDF: exactly 8 pages, exported by Microsoft PowerPoint 16.0.
- Final PPTX SHA256: `{sha}`.
- The first-party finalizer passed package integrity, declared slide count, geometry, Times New Roman policy, native table ownership on slide 6, and import checks with zero findings.
- Every final slide was rendered and visually inspected at full size. The final PDF was also rendered. No visible clipping, collisions or missing scientific assets remain. Native PowerPoint text-bound audit found zero text boxes with overflow.
- All editable text, equations and native table cells use genuine Times New Roman. PDF font metadata contains only: {', '.join(fonts)}. No font substitution remains.
- Office Theme copied from the supplied original PowerPoint; font scheme changed to Times New Roman. White backgrounds and black text throughout. Original scientific colors remain in source figures where meaningful.
- One or more traceable technical figures on each slide; no synthetic data or AI-generated images.
- Literature reviews on slides 4–8; integrated outline on slide 2; all five complete numbered references and project source [P] on slide 8. DOI links remain operational and black.
- Titles, narrative, citations, captions, formulas and the slide 6 table are editable. Scientific figures remain original high-resolution images.
- No speaker-notes parts, slide transitions, animation, decorative shapes, icons or logos.

## Scientific checks

- Administrative information verified against `SEMINAR_TECHNICAL_REPORT/Self_Healing_Composite_Seminar_Report_Copyedited.pdf`, dated 24 November 2026.
- Project geometry D = 40.28 µm, h = 2.38 µm and nominal shell modulus 3.12 GPa verified against the reports. The 16.8009 MPa peak is attributed to the specified analytical MATLAB near-tip case, at the inner shell surface; it is not experimental rupture evidence.
- Recovery notation follows the latest seminar report's Mode I healed/virgin ratio, without adding a critical subscript C.
- White's up-to-75% recovery is qualified by reported test conditions; the selected Figs.1/4 are unaffected by the erratum to Fig.3b.
- Rule's delivered-liquid scaling is stated at fixed weight fraction. Project geometric volume relations are explicitly distinguished.
- Ahangaran's published ranges are means across formulations; 3.12 GPa is an analogue input, not formulation-specific calibration. Epoxy/mercaptan chemistry is distinct from DCPD.
- Gilabert Fig.19 concerns the polymer microscale model: shell breakage left; interface debonding right. No matched quantitative agreement with MATLAB is claimed.
- McDonald uses a solvent system. Blue arrows indicate unfilled crack; yellow marks further discharge. No DCPD-ROMP validation is claimed.
- Completed MATLAB mechanics, conditional rupture, population/design screening and synthetic cure/inference are distinguished from matched ANSYS/Fluent verification and physical validation still required. Existing benchmark trials are acknowledged.
- Independent content review found no substantive scientific errors after the final wording corrections.

## Deliberate compromises within the eight-slide limit

- The requested IMG_0143(1).jpeg was not found in the workspace, Downloads or supplied attachment directory. The presentation follows the available original deck's conventional template and the written Aim/Method/Findings specification; exact matching to the absent photograph cannot be verified.
- Exact FINAL/Blader report filenames were not available. The latest Copyedited seminar report supplied verified identity and project scope.
- Slide 8 retains all five full citations at 14 pt and uses a smaller isolated tomography panel. This is the densest slide; the references are for viewing/consultation rather than reading aloud during the seminar.
- Main narrative is generally 22–25 pt; supporting project status, outline, relevance statements, some table cells and source captions use 14–21 pt as needed. Titles are 32 pt; the seminar title is 36 pt. Original figure lettering is preserved.
- The 45–65% image-area preference is not achieved on every slide: original panel proportions, the required equations and the full reference list take priority over stretching/cropping figures or losing essential caveats.
- Equations are native editable PowerPoint text with superscripts/subscripts, not OMML equation objects. `div σ = 0` is mathematically equivalent to the divergence notation and avoids a missing nabla glyph in genuine Times New Roman. The two displayed elasticity relations remain intact.
- The framework overview and bibliography require exceptions to the 5×5 suggestion. Narrative is condensed; no speaker notes or hidden script were added.
- The design follows the requested 4 min 40 sec allocation. Actual delivery duration requires rehearsal and is not experimentally verified.
- McDonald Fig.3 is CC BY 4.0 (cropped panel identified). Other paper figures retain publisher copyright; no open reuse licence or separate reproduction permission was obtained. The manifest records the status. Captions in the manifest are labelled short excerpts and summaries rather than undisclosed full quotations.

## Presentation guidance applied

Complete supplied Ilegbusi (9 pp) and Golden Rules (2 pp) PDFs were reviewed, along with the MIT Mechanical Engineering Communication Lab technical-presentation page: https://mitcommlab.mit.edu/meche/commkit/technical-presentation/ . Their coherence, signalling, spatial contiguity, short-text and audience guidance informed the design. Explicit eight-slide, five-minute and Times New Roman instructions take precedence over conflicting general recommendations.
'''
(O/'Presentation_Quality_Check.md').write_text(report,encoding='utf-8')

# Deliver a portable source folder with only the assets actually used.
S=O/'PowerPoint_Generation_Source';(S/'assets'/'research').mkdir(parents=True,exist_ok=True);(S/'assets'/'project').mkdir(parents=True,exist_ok=True)
js=(B/'build_deck.mjs').read_text(encoding='utf-8')
js=js.replace("import path from 'node:path';","import path from 'node:path';\nimport {fileURLToPath} from 'node:url';")
js=js.replace("const ROOT='C:/Users/Admin/Desktop/vasanth_25mem4r27';","const ROOT=path.dirname(fileURLToPath(import.meta.url));")
js=js.replace("const BUILD=path.join(ROOT,'build/seminar');","const BUILD=path.join(ROOT,'build');\nawait fs.mkdir(BUILD,{recursive:true});")
js=js.replace("const OUT=path.join(ROOT,'output/seminar');","const OUT=path.join(ROOT,'output');")
js=js.replace("path.join(ROOT,'build/research')","path.join(ROOT,'assets/research')").replace("path.join(ROOT,'build/project')","path.join(ROOT,'assets/project')")
(S/'build_deck.mjs').write_text(js,encoding='utf-8')
py=(B/'prepare_pptx.py').read_text(encoding='utf-8').replace('Path(__file__).resolve().parents[2]','Path(__file__).resolve().parent').replace("BUILD=ROOT/'build'/'seminar'","BUILD=ROOT/'build'")
py=py.replace("with zipfile.ZipFile(ROOT/'MATLAB_PRESENTATION_MATLAB_IMAGES'/'MATLAB_Self_Healing_15_Stage_Original_Figures.pptx') as template:\n                raw=template.read('ppt/theme/theme1.xml')","raw=(ROOT/'assets'/'office_theme.xml').read_bytes()")
(S/'prepare_pptx.py').write_text(py,encoding='utf-8')
shutil.copy2(B/'export_powerpoint.ps1',S/'export_powerpoint.ps1')
for _,_,file in used:shutil.copy2(R/file,S/'assets'/'research'/file)
for file in ['image-1-1.png','matlab_near_tip_shell_stress.png']:shutil.copy2(P/file,S/'assets'/'project'/file)
with zipfile.ZipFile(ROOT/'MATLAB_PRESENTATION_MATLAB_IMAGES'/'MATLAB_Self_Healing_15_Stage_Original_Figures.pptx') as z:(S/'assets'/'office_theme.xml').write_bytes(z.read('ppt/theme/theme1.xml'))
shutil.copy2(B/'final_validation_v3.json',S/'Validation_Receipt.json')
(S/'README.txt').write_text('''Editable generation source

Dependencies: Node.js with the Codex bundled @oai/artifact-tool package; Python with lxml; Windows Microsoft PowerPoint; genuine Times New Roman fonts.

build_deck.mjs creates the 8-slide editable candidate using the supplied figure assets.
prepare_pptx.py restores the reference Office theme, applies Times New Roman, creates editable math typography, keeps links black and removes notes.
export_powerpoint.ps1 exports through Microsoft PowerPoint and renders every slide.
Validation_Receipt.json records the structural/font/layout/import audit for the delivered PPTX.

To rebuild, link this folder's node_modules to the Codex bundled Node modules (or use an environment that resolves @oai/artifact-tool), then run:
  node build_deck.mjs
  python prepare_pptx.py
  powershell -NoProfile -ExecutionPolicy Bypass -File export_powerpoint.ps1 -PptxPath <absolute path to build/typography_prepared.pptx> -ExportDir <absolute output directory>

The editable candidate is build/typography_prepared.pptx. Figures retain their original scientific content and applicable copyright. See the separate source manifest and quality check for provenance, reuse status and documented compromises.
''',encoding='utf-8')

# A convenience bundle contains all requested supporting deliverables, without duplicate PPT/PDF files.
with zipfile.ZipFile(O/'Seminar_Supporting_Files.zip','w',zipfile.ZIP_DEFLATED) as z:
    for name in ['Research_Paper_Figure_Source_Manifest.csv','Presentation_Quality_Check.md','Slide_Contact_Sheet.png']:z.write(O/name,name)
    for file in sorted(S.rglob('*')):
        if file.is_file():z.write(file,file.relative_to(O))
print(json.dumps({'slides':8,'pdf_fonts':fonts,'pptx_sha256':sha,'outputs':[(f.name,f.stat().st_size) for f in O.iterdir() if f.is_file()]},indent=2))
