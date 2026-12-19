from pathlib import Path
import fitz,json
from PIL import Image,ImageDraw
O=Path(__file__).resolve().parent;Q=O/'qa';Q.mkdir(exist_ok=True);d=fitz.open(O/'CONSOLIDATED_RESEARCH_PAPER.pdf');records=[]
for i,p in enumerate(d):
 im=p.get_pixmap(matrix=fitz.Matrix(1.3,1.3));im.save(Q/f'page-{i+1:02d}.png')
 records.append({'page':i+1,'characters':len(p.get_text()),'text_boxes_outside_page':[list(b[:4]) for b in p.get_text('blocks') if b[0]<-1 or b[1]<-1 or b[2]>p.rect.width+1 or b[3]>p.rect.height+1]})
for start in range(0,len(d),4):
 canvas=Image.new('RGB',(1500,2050),'#d4d4d4');draw=ImageDraw.Draw(canvas)
 for k in range(start,min(start+4,len(d))):
  im=Image.open(Q/f'page-{k+1:02d}.png');im.thumbnail((735,990));x=((k-start)%2)*750;y=((k-start)//2)*1025;canvas.paste(im,(x,y+25));draw.text((x+5,y+5),'Page '+str(k+1),fill='black')
 canvas.save(Q/f'contact-{start//4}.png')
(Q/'page_checks.json').write_text(json.dumps(records,indent=2));print('Pages:',len(d),'outside boxes:',sum(len(x['text_boxes_outside_page']) for x in records))
