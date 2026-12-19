from PIL import Image,ImageOps,ImageDraw
from pathlib import Path
P=Path(__file__).parent
files=sorted(P.glob('review-*.png'))
for start in range(0,len(files),6):
 subset=files[start:start+6];canvas=Image.new('RGB',(1500,1450),'#cccccc')
 for i,p in enumerate(subset):
  im=Image.open(p);im.thumbnail((490,680));x=(i%3)*500;y=(i//3)*725;canvas.paste(im,(x,y+25));ImageDraw.Draw(canvas).text((x+5,y+5),p.name,fill='black')
 canvas.save(P/f'contact-{start//6}.png')
