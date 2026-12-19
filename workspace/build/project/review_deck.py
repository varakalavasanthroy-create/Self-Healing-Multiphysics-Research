from pathlib import Path
from zipfile import ZipFile
from lxml import etree as ET
root=Path(r'C:\Users\Admin\Desktop\vasanth_25mem4r27')
p=root/'build/seminar/candidate.pptx'
z=ZipFile(p)
ns={'a':'http://schemas.openxmlformats.org/drawingml/2006/main','p':'http://schemas.openxmlformats.org/presentationml/2006/main'}
all=[]
for i in range(1,9):
 e=ET.fromstring(z.read(f'ppt/slides/slide{i}.xml'))
 text='\n'.join(''.join(s.itertext()) for s in e.findall('.//a:t',ns))
 all.append(f'SLIDE {i}\n{text}\n')
print('\n'.join(all))
(root/'build/project/deck_text_review.txt').write_text('\n'.join(all),encoding='utf8')
