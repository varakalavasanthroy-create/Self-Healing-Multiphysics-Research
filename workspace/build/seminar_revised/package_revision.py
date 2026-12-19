"""Audit and package the requested revised seminar deliverables."""
from pathlib import Path
import csv, json, re, shutil, hashlib, zipfile
from lxml import etree as E
import pymupdf

ROOT=Path(__file__).resolve().parents[2]
B=ROOT/'build'/'seminar_revised';O=ROOT/'output'/'seminar_revised';R=ROOT/'build'/'research'
stem='Self_Healing_Composite_Seminar_Revised'
shutil.copy2(B/'final_export'/f'{stem}.pdf',O/f'{stem}.pdf')
n={'a':'http://schemas.openxmlformats.org/drawingml/2006/main','p':'http://schemas.openxmlformats.org/presentationml/2006/main'}
with zipfile.ZipFile(O/f'{stem}.pptx') as z:
    slides=[E.fromstring(z.read(f'ppt/slides/slide{i}.xml')) for i in range(1,10)]
    assert len([x for x in z.namelist() if re.fullmatch(r'ppt/slides/slide\d+\.xml',x)])==9
    assert not any('/notesSlides/' in x for x in z.namelist())
    assert E.fromstring(z.read('ppt/theme/theme1.xml')).get('name')=='Office Theme'
    picture_counts=[len(x.findall('.//p:pic',n))for x in slides]
    assert picture_counts==[1,1,0,2,2,2,1,2,0]
    alltext='\n'.join(' '.join(x.xpath('.//a:t/text()',namespaces=n))for x in slides)
    forbidden=['[P]','16.8009','5.5829','40.28','2.38 µm','3.12 GPa','ti.pdf','MATLAB Engineering Report','Claude Code','MATLAB 15-Stage','Archived computational']
    assert not [t for t in forbidden if t.lower() in alltext.lower()]
    assert not re.search(r'\b[^\s]+\.(?:mat|csv|json)\b',alltext,re.I)
    for i,x in enumerate(slides,1):
        st=' '.join(x.xpath('.//a:t/text()',namespaces=n))
        if 'MATLAB' in st or 'ANSYS' in st:assert i==3
        assert not x.findall('.//p:transition',n)
        assert not x.findall('.//p:timing',n)
        for el in x.findall('.//a:latin',n):assert el.get('typeface')=='Times New Roman'
        for el in x.findall('.//a:rPr/a:solidFill/a:srgbClr',n):assert el.get('val')=='000000'
    table=slides[5].find('.//a:tbl',n)
    assert len(table.findall('a:tblGrid/a:gridCol',n))==2
    refs=[]
    for sp in slides[8].findall('.//p:sp',n):
        nm=sp.find('p:nvSpPr/p:cNvPr',n)
        if nm is not None and nm.get('name','').startswith('Reference_'):
            refs.append(''.join(sp.xpath('.//a:t/text()',namespaces=n)))
    assert len(refs)==5

audit=json.loads((B/'final_export'/'powerpoint_text_audit.json').read_text(encoding='utf-8-sig'))
assert not [a for a in audit if a['BoundHeight']>a['Height']+1]
pdf=pymupdf.open(O/f'{stem}.pdf');assert len(pdf)==9
fonts=sorted({f[3] for pg in pdf for f in pg.get_fonts()})
assert all('TimesNewRoman' in f for f in fonts)
pdfreview=B/'pdf_review';pdfreview.mkdir(exist_ok=True)
for i,pg in enumerate(pdf):pg.get_pixmap(matrix=pymupdf.Matrix(1.5,1.5),alpha=False).save(pdfreview/f'slide-{i+1:02}.png')

oldpapers={p['n']:p for p in json.loads((R/'paper_evidence.json').read_text(encoding='utf-8'))['papers']}
official={p['number']:p for p in json.loads((B/'bibliography_verification.json').read_text(encoding='utf-8'))['papers']}
oldcaps={r['file']:r for r in json.loads((R/'manifest_captions.json').read_text(encoding='utf-8'))['captions']}
newprov={r['file']:r for r in json.loads((B/'assets'/'figure_provenance.json').read_text(encoding='utf-8'))['recommended']}
used=[(1,1,'white_fig1.png',R),(2,3,'ahangaran_fig1b.png',B/'assets'),(4,1,'white_fig4a.png',R),(4,1,'white_fig4b.png',R),(5,2,'rule_fig3a.png',R),(5,2,'rule_fig3b.png',R),(6,3,'ahangaran_fig1c.png',B/'assets'),(6,3,'ahangaran_fig4.png',R),(7,4,'gilabert_fig15.png',B/'assets'),(8,5,'mcdonald_fig3a_step2.png',B/'assets'),(8,5,'mcdonald_fig3c_step2.png',B/'assets')]
columns=['Record type','Slide number','Reference number','Complete IEEE reference','DOI','Original figure number','Original caption summary','Source URL','Official bibliographic records','Licence or reproduction status','Evidence classification','Modifications and preserved content','Asset SHA256']
rows=[]
for i,ref in enumerate(refs,1):
    p=oldpapers[i];off=official[i]
    rows.append(['Reference',9,i,ref,p['doi'],'','','https://doi.org/'+p['doi'],' | '.join(off['official_sources']),'Bibliographic record','Published primary research reference','',''])
for slide,num,file,directory in used:
    p=oldpapers[num];off=official[num]
    if file in newprov:
        v=newprov[file];fig=v['figure'];summary=v['original_caption_summary'];url=v['source_url'];lic=v['licence'];pres=v.get('preserved','Original scientific labels preserved.')
        modification=v.get('modification','Original figure or panel isolated; no scientific data changed.')
    else:
        v=oldcaps[file];fig=v['figure'];summary=v['caption_summary'];url=p['source'];lic=p['licence'];pres='Axes, units, legends, error bars or scale bars and panel letters retained as applicable.';modification='Original figure panel isolated; no scientific data changed.'
    if num==4:
        lic='Ghent repository record declares CC BY-NC-ND 4.0; publisher PDF prints ©2017 Elsevier copyright. Selected original model-setup figure retains its content. See https://biblio.ugent.be/publication/8520889 . No separate permission obtained.'
    if num==5:lic+='; https://creativecommons.org/licenses/by/4.0/ ; cropped panels attributed on slide.'
    rows.append(['Figure',slide,num,refs[num-1],p['doi'],fig,summary,url,' | '.join(off['official_sources']),lic,'Published experimental evidence' if num!=4 else 'Published computational model-setup illustration',modification+' '+pres,hashlib.sha256((directory/file).read_bytes()).hexdigest()])
with (O/'Research_Paper_References_and_Figure_Sources.csv').open('w',encoding='utf-8-sig',newline='') as f:
    w=csv.writer(f);w.writerow(columns);w.writerows(rows)

oldhashes=json.loads((B/'original_backup_hashes.json').read_text())
for file,expected in oldhashes.items():
    assert hashlib.sha256((ROOT/'output'/'seminar'/file).read_bytes()).hexdigest()==expected
    assert hashlib.sha256((O/'Original_Backup'/file).read_bytes()).hexdigest()==expected
shutil.copy2(B/'build_deck.mjs',B/'Revised_generation_source.mjs')
sha=hashlib.sha256((O/f'{stem}.pptx').read_bytes()).hexdigest()
quality=f'''# Revised presentation quality check

## Deliverable and backup

- Revised PowerPoint: exactly **nine slides**; matching PDF: **nine pages**.
- Dedicated References slide is slide 9. Latest explicit nine-slide revision replaces the earlier eight-slide request; no separate institutional eight-slide limit was confirmed.
- Original eight-slide PPTX and PDF remain unchanged and are also copied into `Original_Backup` beside the revised deliverables. Their original SHA256 values were checked after revision.
- Revised PPTX SHA256: `{sha}`.
- Editable generation source updated in `build/seminar_revised/build_deck.mjs`; original generation source preserved in the backup folder.

## Content audit

- Student name, registration, programme, supervisor, department, institution and seminar title preserved from the existing deck.
- Slides 1–2 cover motivation, components, published DCPD–Grubbs ROMP example, conditional healing sequence and compact outline.
- Slide 3 is entirely text-only and labelled **Proposed research methodology**. It contains the problem, four objectives, Scope of Work for MATLAB/ANSYS Mechanical/ANSYS Fluent/curing and design/verification and validation, plus the complete proposed plain-text workflow.
- MATLAB, ANSYS Mechanical and ANSYS Fluent appear only on slide 3 as proposed research methods. No completed-run status, validated-performance claim or project results remain.
- Removed all project geometry, stress heatmaps, numerical parameters, equations, comparison columns and internal-source citations. Automated search found no [P], banned project numbers, internal reports, local implementation filenames, source paths or execution records in visible slide text.
- Slides 4–8 retain five individual Aim/Method/Findings literature reviews and relevance statements.
- White selected figures 1 and 4(a,b) remain original and are unaffected by the erratum to Fig.3(b). Up to 75% recovery is limited to the reported tests.
- Rule graph panels 3(a,b) retain original legends, axes, error bars and units. Fixed-weight-fraction liquid-delivery scaling remains explicit; no project geometry or volume-fraction equation remains.
- Ahangaran table has exactly two columns, containing only the published elastic-modulus range 2.386–3.495 GPa and hardness range 0.064–0.219 GPa. These ranges span reported formulation/run means, rather than universal material bounds. No nominal project modulus or calibration comparison remains. Elastic modulus is distinguished from fracture strength. Published SEM panels 1(b), 1(c) and nanoindentation Fig.4 retain scale bars and plot labels.
- Gilabert published **Fig.15 model setup** replaces the prior failure-result illustration. It shows the polymer microcapsule geometry; no local finite-element output or analytical equations appear.
- McDonald Fig.3(a,c), final loading stage, is enlarged into two complementary panels. Its solvent-based system remains distinct from DCPD-ROMP. Blue arrows identify unfilled crack; yellow marks further discharge. Red segmentation is filled crack, not a claim of verified mechanical recovery. Original scale bars, panel letters, scientific arrows and CC BY 4.0 attribution are retained.
- Slide 9 has complete author lists, verified volume/issue/page or article details and linked DOIs for all five papers. No internal or design-guideline reference appears in the slides.
- Scientific image counts by slide: {picture_counts}. Slides 3 and 9 intentionally contain no images.

## Appearance and technical validation

- Same conventional academic 16:9 layout, Office Theme, white backgrounds, black text, left-aligned headings and Times New Roman.
- Titles 32 pt, main title 36 pt; main narrative 22–25 pt; references 18 pt; source captions 14 pt. Administrative text, compact outline, some table cells, relevance and workflow text use 16–20 pt where necessary.
- All editable slide text and table cells encode Times New Roman. Actual PDF font metadata: {', '.join(fonts)}. No substitute font appears.
- No decorative shapes, cards, bars, icons, logos, animation or transitions. Only a native research table has borders; original research artwork retains meaningful scientific color.
- Titles, body, citations, captions and table remain editable. Original research figures are high-resolution image objects.
- First-party finalizer: package integrity, geometry, native table ownership, slide count, font policy and re-import checks all passed with zero findings.
- Microsoft PowerPoint 16.0 opened and exported the finalized deck to PDF and rendered all nine slides. Native text-bound audit found zero overflowing text boxes after corrections. Every slide was visually inspected individually; no visible collisions or clipping remain.
- No speaker notes or presenter script were generated; no notes-slide parts remain.

## Source checks and practical limits

- Bibliographic details checked against DOI-linked publisher records, publisher-deposited Crossref metadata and institution-maintained primary publication records. The CSV records complete citations, original figure identifiers, caption summaries, source URLs, official record URLs and reproduction status.
- All eleven scientific image objects derive from the five selected published research papers. No new/artificial microscopy, synthetic graph or project-generated image was inserted.
- McDonald images are CC BY 4.0; the isolated panels are identified as cropped and the licence is linked. White, Rule and Ahangaran retain publisher copyright; separate reproduction permission was not obtained. Gilabert's repository licence metadata and publisher-PDF copyright notice are distinguished in the CSV.
- The requested reference photograph `IMG_0143(1).jpeg` was not available in the workspace, Downloads or attachments searched. The existing presentation's academic template and the supplied written literature-review arrangement were preserved; exact photographic matching cannot be verified.
- The complete supplied Golden Rules and Ilegbusi guidelines were reviewed previously and their relevant guidance retained. The MIT technical-presentation page was checked again: https://mitcommlab.mit.edu/meche/commkit/technical-presentation/ . Design guidance is excluded from the seminar's reference list as requested.
- Slide 3 combines substantial required scope on one text-only slide, so its descriptions use concise phrases and its three-line workflow is 19.5 pt. The five reviews use the majority of their available lower area for original figures.
- Design timing target: **4 min 20 sec**, following the requested allocation. Actual duration depends on rehearsal; the bibliography is for consultation rather than reading all entries aloud. No timing labels appear on the slides.
'''
(O/'Presentation_Quality_Check.md').write_text(quality,encoding='utf-8')
(B/'revision_audit.json').write_text(json.dumps({'slide_count':9,'pdf_page_count':9,'pdf_fonts':fonts,'picture_counts':picture_counts,'text_overflow_count':0,'reference_count':5,'figure_count':len(used),'pptx_sha256':sha,'originals_unchanged':True},indent=2))
print(json.dumps({'slide_count':9,'pdf_fonts':fonts,'outputs':[(x.name,x.stat().st_size)for x in O.iterdir() if x.is_file()],'originals_unchanged':True},indent=2))
