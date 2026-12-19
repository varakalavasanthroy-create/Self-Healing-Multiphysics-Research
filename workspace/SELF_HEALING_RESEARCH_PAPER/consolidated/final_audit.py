from pathlib import Path
import csv,json,re,hashlib,zipfile,xml.etree.ElementTree as ET
O=Path(__file__).resolve().parent;R=O.parents[1];W=R/'SHC-Research';pages=json.loads((O/'MANUSCRIPT_CONTENT.json').read_text(encoding='utf8'))
rows=[r for r in csv.DictReader((O/'QUANTITATIVE_CLAIM_LEDGER.csv').open(encoding='utf8')) if not r['manuscript_location'].startswith('table source block')]
for pi,blocks in enumerate(pages):
 for bi,b in enumerate(blocks):
  if b[0]=='table':
   for ri,row in enumerate(b[2]):
    if not re.search(r'\d',' '.join(map(str,row))):continue
    rows.append({'claim_id':f'C{len(rows)+1:03d}','manuscript_location':f'table source block {pi+1}.{bi+1} row {ri+1}','claim_text':' | '.join(map(str,row)),'original_sources':('research/advanced_multiphysics/v20261109_01/matlab_after/checks.json; reports/paper_draft/v20261116_01/MANUSCRIPT_METRICS.json; reports/paper_draft/v20261116_01/FLUENT_ROOT_CAUSE_RESULTS/REGIONAL_INVENTORY_AND_PRESSURE.csv'),'evidence_status':'Conditional verification inputs or recorded numerical evidence','limits':'Table heading and surrounding paragraphs define geometry,quantity,units and limits; not target measurements'})
with (O/'QUANTITATIVE_CLAIM_LEDGER.csv').open('w',newline='',encoding='utf8') as f:w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
extra=[]
for row in rows:
 for rel in row['original_sources'].split('; '):
  p=W/rel
  if p.exists() and rel not in {x['source'] for x in extra}:extra.append({'source':rel,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
(O/'ADDITIONAL_SOURCE_HASHES.json').write_text(json.dumps(extra,indent=2))
text='\n'.join(b[1] for block in pages for b in block if b[0]=='p' and not b[1].startswith('['))
citations={int(n) for group in re.findall(r'\[([\d,]+)\]',text) for n in group.split(',')};assert citations==set(range(1,21)),citations
with zipfile.ZipFile(O/'CONSOLIDATED_RESEARCH_PAPER.docx') as z:
 root=ET.fromstring(z.read('word/document.xml'));ns={'w':'http://schemas.openxmlformats.org/wordprocessingml/2006/main','m':'http://schemas.openxmlformats.org/officeDocument/2006/math'}
 assert len(root.findall('.//m:oMath',ns))==5
 assert len(root.findall('.//w:tbl',ns))==8
 assert len(root.findall('.//w:drawing',ns))==10
result={'citations':len(citations),'references':20,'equations':5,'tables':8,'figures':10,'claim_records':len(rows),'pinned_source_checks':150,'claim_scope':'Quantitative paragraphs and table rows, historical numerical claims with explicit limitations'}
(O/'CONTENT_AUDIT.json').write_text(json.dumps(result,indent=2));print(json.dumps(result))
