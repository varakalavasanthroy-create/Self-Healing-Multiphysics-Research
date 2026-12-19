import zipfile, xml.etree.ElementTree as E, collections, json, re
from pathlib import Path
root=Path(r'C:\Users\Admin\Desktop\vasanth_25mem4r27\build\seminar_revised')
z=zipfile.ZipFile(root/'typography_prepared.pptx')
ns={'a':'http://schemas.openxmlformats.org/drawingml/2006/main','p':'http://schemas.openxmlformats.org/presentationml/2006/main'}
names=sorted([v for v in z.namelist() if re.fullmatch(r'ppt/slides/slide\d+\.xml',v)],key=lambda v:int(re.search(r'(\d+)\.xml',v).group(1)))
print('SLIDES',len(names))
print('NOTES',[v for v in z.namelist() if re.fullmatch(r'ppt/notesSlides/notesSlide\d+\.xml',v)])
print('FONTS',collections.Counter(v.attrib.get('typeface') for k in names for v in E.fromstring(z.read(k)).findall('.//a:latin',ns)))
for k in names:
    doc=E.fromstring(z.read(k))
    txt=' | '.join(t.text or '' for t in doc.findall('.//a:t',ns))
    print(k,'PICS',len(doc.findall('.//p:pic',ns)),'TABLES',len(doc.findall('.//a:tbl',ns)))
    bad=['[P]','16.8009','5.5829','40.28','2.38 ','3.12','MATLAB Engineering','ti.pdf','Claude','CSV','JSON','MAT files','completed','archived']
    print('FORBIDDEN', [b for b in bad if b.lower() in txt.lower()])
    if k.endswith('slide3.xml') or k.endswith('slide6.xml') or k.endswith('slide9.xml'): print(txt)
