"""Retrieve public primary sources; preserve bytes, hashes and extraction locators."""
from pathlib import Path
import urllib.request, hashlib, json, datetime, xml.etree.ElementTree as ET
from pypdf import PdfReader
ROOT=Path(__file__).resolve().parent
SOURCES={
 'romp_multistep.pdf':'https://open.metu.edu.tr/bitstream/handle/11511/114724/%C3%B6zero%C4%9Flu-%C3%B6zkan-2025-investigating-the-multistep-polymerization-reactions-of-dcpd-with-grubbs-first-generation-catalyst.pdf',
 'rheokinetics.xml':'https://www.ebi.ac.uk/europepmc/webservices/rest/PMC12756721/fullTextXML',
 'epoxy_fatigue.xml':'https://www.ebi.ac.uk/europepmc/webservices/rest/PMC10384437/fullTextXML',
 'stereoisomer_kinetics.xml':'https://www.ebi.ac.uk/europepmc/webservices/rest/PMC2359848/fullTextXML',
 'pmma_fibers.pdf':'https://mdpi-res.com/d_attachment/coatings/coatings-15-00727/article_deploy/coatings-15-00727.pdf',
 'romp_multistep_SI.pdf':'https://acs.figshare.com/doi/suppl/10.1021/acsapm.5c00740',
}
def main():
 records=[]
 for name,url in SOURCES.items():
  rec={'file':name,'url':url,'retrieved_utc':datetime.datetime.now(datetime.timezone.utc).isoformat()}
  try:
   req=urllib.request.Request(url,headers={'User-Agent':'Research literature review (public full text)'})
   with urllib.request.urlopen(req,timeout=45) as r: data=r.read();rec.update(status=r.status,final_url=r.url,content_type=r.headers.get('Content-Type'))
   if name.endswith('.pdf') and not data.startswith(b'%PDF'): raise ValueError('Response is not PDF; not saved as PDF')
   if name.endswith('.xml'): ET.fromstring(data)
   (ROOT/name).write_bytes(data)
   rec.update(bytes=len(data),sha256=hashlib.sha256(data).hexdigest(),accepted=True)
   if name.endswith('.pdf'):
    pages=PdfReader(ROOT/name).pages
    text='\n\n'.join(f'=== PDF PAGE {i+1} ===\n'+(p.extract_text() or '') for i,p in enumerate(pages))
    rec['pages']=len(pages)
   else:
    tree=ET.fromstring(data)
    text='\n'.join(''.join(e.itertext()) for e in tree.iter() if e.tag in ('article-title','p','table-wrap'))
    tables=[{'id':e.get('id'),'text':' '.join(e.itertext())} for e in tree.iter('table-wrap')]
    (ROOT/(name+'.tables.json')).write_text(json.dumps(tables,indent=2),encoding='utf-8')
   (ROOT/(name+'.txt')).write_text(text,encoding='utf-8')
  except Exception as exc: rec.update(accepted=False,error=str(exc))
  records.append(rec)
  print(name,rec.get('accepted'),rec.get('bytes'),rec.get('error',''))
 (ROOT/'DOWNLOAD_MANIFEST.json').write_text(json.dumps(records,indent=2),encoding='utf-8')
if __name__=='__main__': main()
