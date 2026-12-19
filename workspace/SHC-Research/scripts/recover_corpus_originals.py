"""One bounded authorized-publisher request per known CC-BY corpus article."""
import csv,json,hashlib,subprocess,sys,urllib.request
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
PRIOR=ROOT/'research/literature/v20261108_corpus_01'
OUT=ROOT/'research/literature/v20261109_master_01'
if OUT.exists():raise SystemExit('Preserve existing version; no automatic replay')
OUT.mkdir();(OUT/'originals').mkdir()
members={m['doc_id']:m for m in csv.DictReader((PRIOR/'paper_manifest.csv').open(encoding='utf-8-sig'))}
items=[('D07','applsci','applsci-08-02241'),('D13','applsci','applsci-09-04098'),
 ('D14','buildings','buildings-14-02201'),('D15','coatings','coatings-09-00239'),
 ('D29','materials','materials-14-03057'),('D30','molecules','molecules-31-00640'),
 ('D39','computation','computation-11-00142')]
results=[]
for ident,journal,stem in items:
    metadata=json.loads((PRIOR/'metadata_crossref'/f'{ident}.json').read_text())['message']
    if not any(l['URL']=='https://creativecommons.org/licenses/by/4.0/' for l in metadata.get('license',[])):
        raise RuntimeError('Missing explicit publisher open-access license')
    url=f'https://mdpi-res.com/d_attachment/{journal}/{stem}/article_deploy/{stem}.pdf'
    r={'doc_id':ident,'doi':metadata['DOI'],'publisher_url':url,'license':'CC-BY-4.0',
       'purpose':'Recover indexed original for source/equation checks, not new target calibration','status':'FAILED'}
    try:
        with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'SHC-authorized-research/1.0'}),timeout=25) as response:
            raw=response.read(20*1024**2+1)
        if len(raw)>20*1024**2 or not raw.startswith(b'%PDF-'):raise ValueError('PDF type/size rejected')
        target=OUT/'originals'/f'{ident}.pdf';target.write_bytes(raw)
        sha=hashlib.sha256(raw).hexdigest()
        r.update(status='EXECUTED',path=str(target.relative_to(ROOT)),sha256=sha,bytes=len(raw),
                 historical_hash_match=sha==members[ident]['historical_pdf_sha256'],scientific_review='NEEDS_REVIEW')
        parsed=target.with_suffix('.parsed.json')
        with (OUT/'parser.log').open('ab') as log:
            p=subprocess.run([sys.executable,'-E',str(ROOT/'scripts/audit_local_literature.py'),'--pdf-worker',str(target),str(parsed)],stdout=log,stderr=log,timeout=35)
        data=json.loads(parsed.read_text());r.update(parsing_status=data['status'],pages=data.get('page_count'),
            scan_status=data.get('scan_status'),metadata=data.get('metadata',{}))
    except Exception as error:r.update(error_type=type(error).__name__,reason=str(error)[:300])
    results.append(r)
    (OUT/'RECOVERY_LOG.json').write_text(json.dumps(results,indent=2),encoding='utf-8')
print(json.dumps({'requested':len(results),'downloaded':sum(r['status']=='EXECUTED' for r in results),
                 'historical_hash_matches':sum(r.get('historical_hash_match',False) for r in results)}))
