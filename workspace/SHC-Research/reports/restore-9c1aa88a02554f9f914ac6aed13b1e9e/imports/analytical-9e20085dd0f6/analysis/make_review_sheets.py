from pathlib import Path
from PIL import Image,ImageOps,ImageDraw
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'analysis'
groups=[('figures',sorted((ROOT/'06_computational_workflow'/'visualizations').rglob('*.png'))),('video',sorted((OUT/'video_frames').glob('*_final.png')))]
for label,paths in groups:
    for start in range(0,len(paths),6):
        sheet=Image.new('RGB',(1600,1560),'#eeeeee')
        draw=ImageDraw.Draw(sheet)
        for offset,p in enumerate(paths[start:start+6]):
            x=(offset%2)*800;y=(offset//2)*520
            with Image.open(p) as im:
                im=ImageOps.contain(im.convert('RGB'),(790,475))
                sheet.paste(im,(x+(800-im.width)//2,y+32))
            draw.text((x+10,y+8),p.name,fill='black')
        sheet.save(OUT/f'{label}_review_{start//6+1}.jpg')
