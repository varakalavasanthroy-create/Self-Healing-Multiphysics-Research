"""Bounded primary Crossref metadata checks; no credentials or restricted full texts."""
import csv
from concurrent.futures import ThreadPoolExecutor
import difflib
import json
from pathlib import Path
import re
import sys
import urllib.request
import urllib.parse
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'research/literature/v20261108_corpus_01'
rows=list(csv.DictReader((OUT/'paper_manifest.csv').open(encoding='utf-8-sig')))
DEST=OUT/'metadata_crossref';DEST.mkdir(exist_ok=False)

def check(p):
    candidates=json.loads(p['doi_candidates'])
    known={'F20':'10.1038/35057232','F21':'10.1007/BF02412141','F22':'10.1023/B:JMSC.0000016173.73733.dc'}
    doi=known.get(p['f_id'],candidates[0].rstrip('|') if candidates else None)
    if doi is None:return {'doc_id':p['doc_id'],'status':'BLOCKED','reason':'No unambiguous DOI; arXiv/note/unknown identity requires separate review'}
    url='https://api.crossref.org/works/'+urllib.parse.quote(doi,safe='')
    result={'doc_id':p['doc_id'],'f_id':p['f_id'],'doi_requested':doi,'source_url':url,'status':'FAILED'}
    try:
        request=urllib.request.Request(url,headers={'User-Agent':'SHC-local-literature-audit/1.0 (authorized research metadata only)'})
        with urllib.request.urlopen(request,timeout=20) as response:raw=response.read(2_000_001)
        if len(raw)>2_000_000:raise ValueError('Response budget exceeded')
        data=json.loads(raw);m=data['message'];(DEST/(p['doc_id']+'.json')).write_bytes(raw)
        title=' '.join(m.get('title',[]))
        normalize=lambda t:re.sub(r'[^a-z0-9]','',t.casefold())
        score=difflib.SequenceMatcher(None,normalize(title),normalize(p['title'])).ratio()
        result.update(status='VERIFIED' if score>=0.87 else 'NEEDS_REVIEW',doi=m['DOI'],title=title,
            title_similarity=score,authors=m.get('author',[]),publication=m.get('container-title',[]),
            date=m.get('published',{}),page=m.get('page'),volume=m.get('volume'),type=m.get('type'),
            update_to=m.get('update-to',[]),relation=m.get('relation',{}),license=m.get('license',[]),
            notices_status='CROSSREF_FIELDS_CHECKED_NOT_A_COMPLETE_RETRACTION_SEARCH',full_text_status='NOT_DOWNLOADED_THIS_CHECK')
    except Exception as error:result.update(error_type=type(error).__name__,reason=str(error)[:300])
    return result

with ThreadPoolExecutor(max_workers=4) as pool:results=list(pool.map(check,rows))
(OUT/'METADATA_VERIFICATION.json').write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'records':len(results),'counts':{s:sum(r['status']==s for r in results) for s in ['VERIFIED','NEEDS_REVIEW','FAILED','BLOCKED']}}))
