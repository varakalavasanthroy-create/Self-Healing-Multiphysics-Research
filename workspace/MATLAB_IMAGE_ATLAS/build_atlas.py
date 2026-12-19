from pathlib import Path
from collections import defaultdict
import csv, hashlib, io, re, textwrap, zipfile
import fitz
from PIL import Image, ImageOps, ImageSequence

O=Path(__file__).resolve().parent
R=O.parent
Z=R/'claude_code project (1).zip'
I=R/'MATLAB_WORKFLOW_REPORT/engineering_audit/VISUAL_ASSET_INDEX.csv'
exts={'.png','.svg','.jpg','.jpeg','.tiff','.tif','.gif','.bmp','.webp','.fig'}
items={}
rows=[]
def add(data, origin, path, ext):
    key=hashlib.sha256(data).hexdigest()
    if key not in items:
        items[key]={'data':data,'ext':ext,'refs':[]}
    items[key]['refs'].append((origin,path))

with zipfile.ZipFile(Z) as archive:
    members=[x for x in archive.namelist() if Path(x).suffix.lower() in exts and '/.git/' not in x]
    for path in sorted(members,key=lambda s:('visualizations/' not in s,s)):
        add(archive.read(path),'Claude ZIP',path,Path(path).suffix.lower())
    for path in archive.namelist():
        if path.lower().endswith('.pptx') and '/.git/' not in path:
            with zipfile.ZipFile(io.BytesIO(archive.read(path))) as deck:
                for media in deck.namelist():
                    if media.startswith('ppt/media/') and Path(media).suffix.lower() in exts:
                        add(deck.read(media),'Claude ZIP slide media',path+'!'+media,Path(media).suffix.lower())

names={Path(p).name.lower() for p in members}
paths=set()
with I.open(encoding='utf-8-sig') as f:
    for row in csv.DictReader(f):
        s=row['path'].replace('\\','/')
        low=s.lower()
        if s.startswith('Claude ZIP!') or Path(s).suffix.lower() not in exts:
            continue
        if (Path(s).name.lower() in names or re.search(r'/(matlab[^/]*|analytical[^/]*|validation_images|phase11|matlab18)/|matlab[_-]',low)) and not re.search(r'/\.venv[^/]*/|/node_modules/',low):
            paths.add(R/s)
for folder in [R/'MATLAB_ONLY_REPORT/figures',R/'SHC-Research/results/matlab18', R/'SHC-Research/models/analytical-v1',R/'SHC-Research/imports/analytical-9e20085dd0f6']:
    paths.update(p for p in folder.rglob('*') if p.suffix.lower() in exts and p.is_file())
for path in sorted(paths):
    if path.is_file():
        add(path.read_bytes(),'Local',str(path),path.suffix.lower())
    else:
        rows.append(('Local',str(path),'','','File no longer present'))

d=fitz.open()
cover=d.new_page(width=842,height=595)
cover.insert_text((42,72),'MATLAB Results Image Atlas', fontsize=29,color=(.08,.20,.30))
cover.insert_textbox(fitz.Rect(42,112,790,490),
    'Claude archive and local workspace\n\n'
    'The atlas includes all standalone image files found in the Claude archive, including reference and presentation artwork. It also includes supported image assets in the MATLAB-related local folders and matches discovered in archived workspace copies. An image receives one set of pages when its bytes exactly match another copy. Image origins and paths are mapped in MATLAB_IMAGE_LOCATIONS.csv.\n\n'
    'Primary Claude ZIP path\nclaude_code project/06_computational_workflow/visualizations/\n\n'
    'Primary local folder\nSHC-Research/imports/analytical-9e20085dd0f6/06_computational_workflow/visualizations/\n\n'
    'This is an atlas of image files. It does not reproduce full manuscripts, presentations or video streams. Unsupported image objects or failed conversions are listed in the location index.',
    fontsize=13,lineheight=1.4)
toc=[]
for idx,(key,item) in enumerate(items.items(),1):
    refs=item['refs']; data=item['data']; ext=item['ext']; start=d.page_count+1
    title=Path(refs[0][1]).name
    try:
        frames=[]
        if ext=='.svg':
            with fitz.open(stream=data,filetype='svg') as vector:
                pic=vector[0].get_pixmap(matrix=fitz.Matrix(1.7,1.7),alpha=False)
                frames.append(pic.tobytes('png'))
        else:
            with Image.open(io.BytesIO(data)) as im:
                for frame in ImageSequence.Iterator(im):
                    rgba=ImageOps.exif_transpose(frame).convert('RGBA')
                    rgba.thumbnail((2100,1600))
                    rgb=Image.new('RGB',rgba.size,'white')
                    rgb.paste(rgba,mask=rgba.getchannel('A'))
                    buf=io.BytesIO()
                    rgb.save(buf,'PNG')
                    frames.append(buf.getvalue())
        for k,frame in enumerate(frames,1):
            page=d.new_page(width=842,height=595)
            page.draw_rect(fitz.Rect(0,0,842,55),color=None,fill=(.08,.20,.30))
            page.insert_textbox(fitz.Rect(30,14,814,52),f'{idx:03d}   {title}'+(f'   / frame {k}' if len(frames)>1 else ''),fontsize=13,color=(1,1,1))
            page.insert_image(fitz.Rect(30,66,812,505),stream=frame)
            text='\n'.join(textwrap.wrap(refs[0][1],140))
            page.insert_textbox(fitz.Rect(30,516,812,576),f'{refs[0][0]}  |  {len(refs)} source location(s)\n{text}',fontsize=8)
            page.insert_text((780,582),f'{page.number+1}',fontsize=9)
        end=d.page_count
        toc.append([1,title,start])
        status='Included'
    except Exception as exc:
        start=end=''
        status=f'Could not render ({type(exc).__name__})'
    for origin,path in refs:
        rows.append((origin,path,start,end,status))
d.set_toc(toc)
d.save(O/'MATLAB_RESULTS_IMAGE_ATLAS.pdf',garbage=4,deflate=True)
with (O/'MATLAB_IMAGE_LOCATIONS.csv').open('w',encoding='utf-8-sig',newline='') as f:
    w=csv.writer(f);w.writerow(['origin','local_path_or_zip_member','pdf_first_page','pdf_last_page','status']);w.writerows(rows)
print(d.page_count,len(toc),len(rows),[(r[1],r[4]) for r in rows if r[4]!='Included'][:25])
d[1].get_pixmap(matrix=fitz.Matrix(.9,.9)).save(O/'preview.png')
