"""Use NCBI's documented public BioC service; no CAPTCHA/paywall bypass."""
import concurrent.futures
import datetime as dt
import hashlib
import json
from pathlib import Path
import urllib.request

PACKAGE=Path(__file__).resolve().parents[1]

def fetch(pmc):
    url=f'https://www.ncbi.nlm.nih.gov/research/bionlp/RESTful/pmcoa.cgi/BioC_json/{pmc}/unicode'
    record=dict(pmc_id=pmc,url=url,accessed_utc=dt.datetime.now(dt.timezone.utc).isoformat())
    try:
        with urllib.request.urlopen(url,timeout=45) as response:data=response.read()
        document=json.loads(data)
        if not isinstance(document,(dict,list)):raise ValueError('Invalid BioC response')
        path=PACKAGE/'sources'/(pmc+'_BioC.json');path.write_bytes(data)
        record.update(status='PUBLIC_FULLTEXT_API_DOWNLOADED',bytes=len(data),sha256=hashlib.sha256(data).hexdigest(),file=str(path.relative_to(PACKAGE)))
        passages=[]
        def walk(x):
            if isinstance(x,dict):
                if isinstance(x.get('text'),str):passages.append(x['text'])
                for k,v in x.items():
                    if k!='text':walk(v)
            elif isinstance(x,list):
                for v in x:walk(v)
        walk(document);path.with_suffix('.txt').write_text('\n\n'.join(passages),encoding='utf-8')
    except Exception as e:record.update(status='NOT_ACQUIRED',error_type=type(e).__name__,message=str(e)[:300])
    return record

if __name__=='__main__':
    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:records=list(pool.map(fetch,['PMC12756721','PMC2359848']))
    (PACKAGE/'sources/PRIMARY_FETCH_LOG.json').write_text(json.dumps(records,indent=2));print(json.dumps(records,indent=2))
