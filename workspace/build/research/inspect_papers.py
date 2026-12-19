from pathlib import Path
import pymupdf as fitz
from PIL import Image, ImageOps, ImageDraw
d=Path(__file__).parent
for name in ['white','rule','ahangaran','gilabert','mcdonald']:
    pdf=fitz.open(d/(name+'.pdf'))
    texts=[]; thumbs=[]
    for i,p in enumerate(pdf):
        texts.append(f'\n--- PAGE {i+1} ---\n'+p.get_text())
        pix=p.get_pixmap(matrix=fitz.Matrix(.6,.6))
        im=Image.frombytes('RGB',[pix.width,pix.height],pix.samples)
        canvas=Image.new('RGB',(380,510),'#eeeeee'); im.thumbnail((370,480));canvas.paste(im,(5,20))
        ImageDraw.Draw(canvas).text((5,3),f'{name} p{i+1}',fill='black')
        thumbs.append(canvas)
    (d/(name+'.txt')).write_text(''.join(texts),encoding='utf8')
    for batch in range(0,len(thumbs),8):
        selected=thumbs[batch:batch+8];sheet=Image.new('RGB',(380*4,510*((len(selected)+3)//4)),'#cccccc')
        for j,im in enumerate(selected):sheet.paste(im,((j%4)*380,(j//4)*510))
        sheet.save(d/f'{name}_contact{batch//8}.png')
    print(name,len(pdf))
