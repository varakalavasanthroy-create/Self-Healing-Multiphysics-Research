"""Authorized institutional-repository PDF retrieval; never executes content."""
from pathlib import Path
import datetime, hashlib, json, urllib.request
from pypdf import PdfReader
import pypdfium2 as pdfium
BASE=Path(__file__).resolve().parent;ROOT=BASE.parents[2]
out=BASE/'literature';out.mkdir(exist_ok=True)
url='https://ir.cwi.nl/pub/29114/29114.pdf';dest=out/'McDonald2019_CWI.pdf'
if not dest.exists():
    try:
        req=urllib.request.Request(url,headers={'User-Agent':'SHC-Research-SourceAudit/1.0'})
        with urllib.request.urlopen(req,timeout=40) as r:data=r.read(20*1024**2+1)
        if len(data)>20*1024**2 or not data.startswith(b'%PDF'):raise ValueError('Unexpected PDF type/size')
        dest.write_bytes(data)
    except Exception as e:
        (out/'acquisition_failure.json').write_text(json.dumps({'url':url,'status':'FAILED','error':type(e).__name__,'detail':str(e)[:300]},indent=2));raise
records=[]
for path,pages in [(dest,[0,3,4,5]),(ROOT/'research/literature/v20261109_master_01/originals/D13.pdf',[2,3])]:
    reader=PdfReader(path)
    if reader.is_encrypted:raise ValueError('Encrypted PDF not parsed')
    document=pdfium.PdfDocument(str(path))
    texts=[{'page':i+1,'text':p.extract_text()} for i,p in enumerate(reader.pages)]
    (out/(path.stem+'_pages.json')).write_text(json.dumps(texts,indent=2),encoding='utf-8')
    for n in pages:
        if n<len(reader.pages):document[n].render(scale=1.6).to_pil().save(out/f'{path.stem}_p{n+1}.png')
    records.append({'file':path.relative_to(ROOT).as_posix(),'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'pages':len(reader.pages),'text_extraction':'EXECUTED','rendered_pdf_pages':[p+1 for p in pages if p<len(reader.pages)],'review':'REQUIRES_READING_AND_VISUAL_CHECK','acquisition_url':url if path==dest else 'EXISTING_LOCAL_ORIGINAL'})
(out/'source_manifest.json').write_text(json.dumps({'execution_id':BASE.name,'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'records':records},indent=2))
print(json.dumps(records,indent=2))
