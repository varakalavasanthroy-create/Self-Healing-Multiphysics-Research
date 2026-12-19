from pathlib import Path
import csv, hashlib, json, struct, zipfile, xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'analysis'
files = sorted(p for p in ROOT.rglob('*') if p.is_file() and '.git' not in p.relative_to(ROOT).parts and 'analysis' not in p.relative_to(ROOT).parts)
inventory = []
for p in files:
    inventory.append({'Path':p.relative_to(ROOT).as_posix(),'Bytes':p.stat().st_size,'Extension':p.suffix,'SHA256':hashlib.sha256(p.read_bytes()).hexdigest()})
with (OUT/'source_inventory.csv').open('w', newline='', encoding='utf-8-sig') as f:
    w=csv.DictWriter(f,fieldnames=inventory[0].keys()); w.writeheader(); w.writerows(inventory)
ns={'a':'http://schemas.openxmlformats.org/drawingml/2006/main'}
decks=[]
for p in sorted((ROOT/'ppt').glob('*.pptx')):
    with zipfile.ZipFile(p) as z:
        slide_names=sorted((n for n in z.namelist() if n.startswith('ppt/slides/slide') and n.endswith('.xml')), key=lambda n:int(n.split('slide')[-1].split('.')[0]))
        d={'Path':p.relative_to(ROOT).as_posix(),'slides':[], 'media':[n for n in z.namelist() if n.startswith('ppt/media/')], 'charts':[n for n in z.namelist() if n.startswith('ppt/charts/') and n.endswith('.xml')]}
        for n in slide_names:
            e=ET.fromstring(z.read(n))
            d['slides'].append({'slide':n,'paragraphs':[''.join(t.text or '' for t in para.findall('.//a:t',ns)) for para in e.findall('.//a:p',ns)]})
        d['notes']={n:'\n'.join(t.text or '' for t in ET.fromstring(z.read(n)).findall('.//a:t',ns)) for n in z.namelist() if n.startswith('ppt/notesSlides/notesSlide') and n.endswith('.xml')}
        decks.append(d)
(OUT/'presentation_contents.json').write_text(json.dumps(decks,ensure_ascii=False,indent=2),encoding='utf-8')
image_meta=[]
for p in files:
    if p.suffix.lower()=='.png':
        with Image.open(p) as im:
            im.verify()
        with Image.open(p) as im:
            image_meta.append({'Path':p.relative_to(ROOT).as_posix(),'width':im.width,'height':im.height,'mode':im.mode})
(OUT/'image_metadata.json').write_text(json.dumps(image_meta,indent=2),encoding='utf-8')
hashes=defaultdict(list)
for row in inventory: hashes[row['SHA256']].append(row['Path'])
summary={'count':len(files),'bytes':sum(r['Bytes'] for r in inventory),'extensions':dict(Counter(r['Extension'] for r in inventory)), 'folders':dict(Counter(r['Path'].split('/')[0] for r in inventory)), 'identical_files':[v for v in hashes.values() if len(v)>1], 'decks':[{'Path':d['Path'],'slides':len(d['slides']),'media':len(d['media']),'charts':len(d['charts'])} for d in decks]}
(OUT/'inventory_summary.json').write_text(json.dumps(summary,indent=2),encoding='utf-8')
print(json.dumps(summary,ensure_ascii=False,indent=2))
