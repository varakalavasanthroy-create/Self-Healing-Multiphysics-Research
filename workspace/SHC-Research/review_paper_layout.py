from pathlib import Path
from pdf2image import convert_from_path
from PIL import Image,ImageOps,ImageDraw
import json,shutil,os
R=Path(os.environ.get('SHC_RESEARCH_ROOT',Path(__file__).resolve().parent));O=Path(os.environ.get('SHC_PAPER_OUTPUT',R/'reports/paper_draft/v20261116_01'));D=O/'layout_review';D.mkdir(exist_ok=True)
pages=convert_from_path(str(O/'DRAFT_RESEARCH_PAPER.pdf'),dpi=130,fmt='png',output_folder=str(D),output_file='page',paths_only=True,thread_count=1)
thumbs=[]
for i,p in enumerate(pages):
 im=Image.open(p).convert('RGB');im.thumbnail((425,550));tile=Image.new('RGB',(445,585),'#dddddd');tile.paste(im,((445-im.width)//2,20));ImageDraw.Draw(tile).text((12,566),f'Page {i+1}',fill='black');thumbs.append(tile)
for start in [0,6]:
 sh=Image.new('RGB',(445*3,585*2),'white')
 for i,t in enumerate(thumbs[start:start+6]):sh.paste(t,((i%3)*445,(i//3)*585))
 sh.save(D/f'contact_sheet_{start+1}_{min(start+6,len(pages))}.jpg',quality=95)
(D/'PAGE_FILES.json').write_text(json.dumps({'poppler':shutil.which('pdftoppm'),'pages':pages},indent=2))
print('Rendered',len(pages),'pages')
