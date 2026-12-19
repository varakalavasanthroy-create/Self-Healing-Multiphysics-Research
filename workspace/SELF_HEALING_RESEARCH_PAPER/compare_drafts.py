from pathlib import Path
import json,hashlib
import fitz,zipfile,xml.etree.ElementTree as ET
ROOT=Path(__file__).resolve().parent
ATT=Path('C:/Users/Admin/.codex/codex-remote-attachments/01a1b0b0-960d-77c3-aceb-3d96c91f0e6c/50A5AD8E-EDE2-4DFA-94E3-51D39843A9F6')
OUT=ROOT/'consolidated';OUT.mkdir(exist_ok=True)
for key,name in [('paper3','1-DRAFT_RESEARCH_PAPER_chatgpt2.pdf'),('paper1','2-DRAFT_RESEARCH_PAPER_chatgpt.pdf'),('docx','3-DRAFT_RESEARCH_PAPER.docx')]:
 p=ATT/name
 if p.suffix=='.pdf':
  d=fitz.open(p);text='\n'.join(f'\nPAGE {i+1}\n'+page.get_text() for i,page in enumerate(d))
 else:
  with zipfile.ZipFile(p) as z: d=ET.fromstring(z.read('word/document.xml'))
  ns={'w':'http://schemas.openxmlformats.org/wordprocessingml/2006/main'};text='\n'.join(''.join(t.text or '' for t in x.findall('.//w:t',ns)) for x in d.findall('.//w:p',ns))
 (OUT/(key+'.txt')).write_text(text,encoding='utf8')
 print(key,len(text),hashlib.sha256(p.read_bytes()).hexdigest())
