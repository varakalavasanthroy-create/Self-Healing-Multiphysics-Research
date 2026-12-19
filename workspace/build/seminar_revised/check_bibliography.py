from pathlib import Path
from urllib.request import urlopen, Request
from urllib.parse import quote
from concurrent.futures import ThreadPoolExecutor
import json
out=Path(__file__).parent
dois=['10.1038/35057232','10.1016/j.polymer.2007.04.008','10.1016/j.polymertesting.2017.10.014','10.1016/j.matdes.2017.05.050','10.1038/s41598-019-54242-7']
def get(doi):
 req=Request('https://api.crossref.org/works/'+quote(doi,safe=''),headers={'User-Agent':'Academic bibliography verification/1.0'})
 try:
  m=json.load(urlopen(req,timeout=25))['message']
  (out/('crossref_'+str(dois.index(doi)+1)+'.json')).write_text(json.dumps(m,ensure_ascii=False,indent=2),encoding='utf8')
  return {k:m.get(k) for k in ['DOI','title','author','container-title','volume','issue','page','article-number','published','published-print','published-online','URL']}
 except Exception as e: return {'doi':doi,'error':str(e)}
with ThreadPoolExecutor(max_workers=5) as pool: data=list(pool.map(get,dois))
(out/'crossref_bibliography.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf8')
print(json.dumps(data,ensure_ascii=False,indent=2))
