from pathlib import Path
from collections import Counter,defaultdict
import csv,hashlib,io,json,re,textwrap,zipfile
import fitz
from PIL import Image,ImageOps,ImageSequence

O=Path(__file__).resolve().parent
R=O.parent
Z=R/'claude_code project (1).zip'
W=R/'SHC-Research'

def read(p):
    with p.open(encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f))
def write(p,fields,rows):
    with p.open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f);w.writerow(fields);w.writerows(rows)
def order(x):
    src=x['path'].lower()
    ranks=('captures/','v20261118_06c7_workbench','workbench_multiphysics_campaign_v11','/research_figures/','08_fluent_cases','11_animation_frames')
    return next((i for i,t in enumerate(ranks) if t in src),len(ranks)),src

image_rows=read(O/'IMAGE_MANIFEST.csv')
cases=read(O/'CASE_MANIFEST.csv')
eligible=sorted((r for r in image_rows if r['disposition']=='Included'),key=order)
items={}
unread=[]
with zipfile.ZipFile(Z) as archive:
    for r in eligible:
        rel=r['path']
        try:
            data=archive.read(rel) if r['origin']=='Claude ZIP' else (R/rel).read_bytes()
        except (OSError,KeyError) as e:
            unread.append([r['origin'],rel,'','','','Source read failed: '+type(e).__name__])
            continue
        key=hashlib.sha256(data).hexdigest()
        if key not in items:
            items[key]={'first':r,'aliases':[]}
        items[key]['aliases'].append(r)

d=fitz.open(O/'technical_and_case_index.pdf')
front=len(d)
toc=[[1,'Engineering report',1]]
for p in d:
    for line in p.get_text().splitlines():
        if re.match(r'^(?:\d{1,2} |Appendix [AB] )',line) and len(line)<90 and p.number<30:
            toc.append([1,line,p.number+1]);break
annex=d.new_page(width=842,height=595)
toc.append([1,'Appendix C Saved and replayed image atlas',annex.number+1])
annex.insert_text((38,82),'Appendix C   Native evidence image atlas',fontsize=25,color=(.08,.20,.30))
annex.insert_textbox(fitz.Rect(38,123,800,500),
    'Images preserve the archived legend, panel labels, and contour settings. Native endpoint replays appear first. Each page identifies the source path and classification. Byte-identical copies share the same pages. Consult the location attachment for every source copy.\n\n'
    'Whole manuscripts, excluded mixed-source plots and out-of-scope documentation are indexed by disposition in the companion image manifest and do not appear as evidence images. A graphic from an archived directory is not independently certified as a successful solve. Its own case, legend, physical time, and evidence receipt control interpretation.\n\n'
    'Use the PDF bookmarks to jump between results families.',fontsize=12,lineheight=1.45)

def figure_kind(r):
    s=r['path'].lower()
    if s.endswith('/convergence_from_log.png'):
        return 'Derived plot from archived native solver log'
    if r['origin']=='New native export':
        return 'New native read-only graphics export'
    if re.search(r'(schematic|startup_blocker|import_summary|gui_replay)',s):
        return 'Archived application view'
    if '/research_figures/' in s or re.search(r'(phase_flux|comparison|verification|sensitivity|balance)',s):
        return 'Archived diagnostic or solver-derived figure'
    if re.search(r'(geometry_library|/previews/|cad_|twelve_designs)',s):
        return 'Archived geometry preparation view'
    return 'Archived image'

def header(page,idx,r,count,k=None):
    name=Path(r['path']).name
    page.draw_rect(fitz.Rect(0,0,842,56),color=None,fill=(.08,.20,.30))
    page.insert_textbox(fitz.Rect(28,12,816,50),f'C-{idx:04d}  {name}'+(f'  / frame {k}' if k is not None else ''),fontsize=12,color=(1,1,1))
    lines=textwrap.wrap(r['path'], width=150, break_on_hyphens=False)
    page.insert_textbox(fitz.Rect(28,515,816,581),figure_kind(r)+f'  |  {count} source location(s)\n'+'\n'.join(lines),fontsize=7.8)
    page.insert_text((785,583),f'{page.number+1}',fontsize=9)

metadata=[]
page_rows=list(unread)
family=None
chapter=None
with zipfile.ZipFile(Z) as archive:
    for idx,(key,item) in enumerate(items.items(),1):
        r=item['first'];rel=r['path'];ext=r['type']; aliases=item['aliases']
        first=len(d)+1
        try:
            data=archive.read(rel) if r['origin']=='Claude ZIP' else (R/rel).read_bytes()
            assert hashlib.sha256(data).hexdigest()==key
            if ext in ('.pdf','.svg'):
                with fitz.open(stream=data,filetype=ext[1:]) as src:
                    pub=fitz.open(stream=src.convert_to_pdf(),filetype='pdf') if ext=='.svg' else src
                    for k in range(len(pub)):
                        page=d.new_page(width=842,height=595)
                        header(page,idx,r,len(aliases),k+1 if len(pub)>1 else None)
                        page.show_pdf_page(fitz.Rect(26,63,816,507),pub,k)
                    if pub is not src:pub.close()
            else:
                with Image.open(io.BytesIO(data)) as img:
                    for k,frame in enumerate(ImageSequence.Iterator(img),1):
                        rgba=ImageOps.exif_transpose(frame).convert('RGBA')
                        rgba.thumbnail((2400,1800))
                        pic=Image.new('RGB',rgba.size,'white')
                        pic.paste(rgba,mask=rgba.getchannel('A'))
                        buf=io.BytesIO()
                        if '/captures/MECHANICAL/' in rel:
                            pic.save(buf,'PNG',compress_level=5)
                        else:
                            pic.save(buf,'JPEG',quality=94,subsampling=0,optimize=True)
                        page=d.new_page(width=842,height=595)
                        header(page,idx,r,len(aliases),k if getattr(img,'n_frames',1)>1 else None)
                        page.insert_image(fitz.Rect(26,63,816,507),stream=buf.getvalue())
            last=len(d)
            if last<first:
                raise ValueError('No rendered frame')
            status='Included'
            rel_parts=rel.split('/')
            current=('New replay graphics' if r['origin']=='New native export' else
                     '/'.join(rel_parts[:3]))
            if current!=family:
                toc.append([2,current,first])
                family=current
            toc.append([3,f'C-{idx:04d} {Path(rel).name}',first])
        except Exception as e:
            first=last=''
            status=f'Render failed: {type(e).__name__}: {e}'
        for alias in aliases:
            page_rows.append([alias['origin'],alias['path'],idx,first,last,status])
        metadata.append((idx,key,first,last,status))
        if idx%125==0:print('Processed unique image assets:',idx,flush=True)
write(O/'IMAGE_PAGES.csv',['origin','path','atlas_id','pdf_first','pdf_last','render_status'],page_rows)

capture_count=Counter()
for row in page_rows:
    if row[-1]=='Included':
        capture_count[row[1].rsplit('/',1)[0]]+=1
record_rows=[]
qa_path=O/'MECHANICAL_CAPTURE_QA.csv'
qa_rows=read(qa_path) if qa_path.exists() else []
qa_groups={'A0313':'A0315','A0314':'A0315','A0315':'A0315','A0307':'A0309','A0308':'A0309','A0309':'A0309'}
for r in cases:
    key=r['evidence_group']
    c=sum(v for folder,v in capture_count.items() if folder==key or folder.startswith(key+'/'))
    linked=qa_groups.get(r['inventory_id'])
    linked_qa=[x for x in qa_rows if x['case_id']==linked]
    passed=[x['view'] for x in linked_qa if x['quality_pass']=='True']
    missing=[x['view'] for x in linked_qa if x['quality_pass']!='True']
    if any(x['view']=='convergence_history' for x in linked_qa):
        missing.append('native force convergence curve (empty panel)')
    disposition=('See per-view verification and semantic notes' if linked_qa else 'Full panel set not established')
    evidence=('Read-only copy graphics linked by project identity' if passed else
              'Archived or adjacent graphics present; check panel type' if c else 'No matching image path under group')
    record_rows.append([r['inventory_id'],key,c,evidence,disposition,len(passed),'; '.join(passed),'; '.join(missing)])
write(O/'CAPTURE_COVERAGE.csv',['id','evidence_group','image_sources_under_group','evidence','panel_coverage','verified_new_mechanical_pngs','verified_views','missing_or_rejected_views'],record_rows)

summary=Counter(r[-1] for r in page_rows)
oneliner=f'{len(metadata)} distinct assets; {summary.get("Included",0)} included image paths; {len(d)-front-1} image pages.'
for filename in ['CASE_MANIFEST.csv','CASE_FILES.csv','REGISTERED_CANDIDATES.csv','WORKBENCH_COMPANION_CHECK.csv','IMAGE_PAGES.csv','CAPTURE_COVERAGE.csv']:
    d.embfile_add(filename,(O/filename).read_bytes(),filename=filename)
for receipt in sorted((O/'captures').glob('*_receipt.json')):
    d.embfile_add(receipt.name,receipt.read_bytes(),filename=receipt.name)
if qa_path.exists():
    d.embfile_add(qa_path.name,qa_path.read_bytes(),filename=qa_path.name)
for case in sorted((O/'captures/FLUENT').glob('CFD*')):
    for setting in sorted(case.glob('*.json')):
        filename=case.name+'_'+setting.name
        d.embfile_add(filename,setting.read_bytes(),filename=filename)
d.set_toc(toc)
d.set_metadata({'title':'ANSYS Structural and Flow Analysis of Self Healing Microcapsules','subject':'Technical report with native case index and image evidence atlas','author':'SHC Research'})
output=O/'ANSYS_STRUCTURAL_AND_FLOW_ENGINEERING_REPORT.pdf'
d.save(output,garbage=3,deflate=True)
print(front,len(d),oneliner,dict(summary),'file bytes',output.stat().st_size)
(O/'DELIVERY_COUNTS.json').write_text(json.dumps({'front_pages':front,'pages':len(d),'distinct_atlas_assets':len(metadata),'image_results':summary,'pdf_bytes':output.stat().st_size},indent=2),encoding='utf8')
with fitz.open(output) as verify:
    assert len(verify)==len(d)
    assert verify.get_toc()==d.get_toc()
    body='\n'.join(page.get_text() for page in verify)
    assert not re.search(r'(?i)\b(MATLAB|Simulink)\b',body)
    assert all(re.search(r'\b'+re.escape(r['inventory_id'])+r'\b',body) for r in cases)
    candidates=read(O/'REGISTERED_CANDIDATES.csv')
    assert all(re.search(r'\b'+re.escape(r['case_id'])+r'\b',body) for r in candidates)
    for i in (0,min(front-1,6),front+1,len(verify)-1):
        verify[i].get_pixmap(matrix=fitz.Matrix(.9,.9)).save(O/f'preview_{i+1}.png')
