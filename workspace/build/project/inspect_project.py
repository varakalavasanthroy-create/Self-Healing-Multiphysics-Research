from pathlib import Path
import fitz, zipfile, json
from lxml import etree
root=Path(r'C:\Users\Admin\Desktop\vasanth_25mem4r27')
out=root/'build/project'
out.mkdir(parents=True,exist_ok=True)
paths=[root/'SEMINAR_TECHNICAL_REPORT/Self_Healing_Composite_Seminar_Report_Copyedited.pdf',root/'MATLAB_ONLY_REPORT/MATLAB_ENGINEERING_REPORT.pdf',Path(r'D:\Downloads\MATLAB_Self_Healing_15_Stage_Original_Figures.pdf')]
for path in paths:
 d=fitz.open(path)
 text='\n'.join(f'PAGE {i+1}\n'+p.get_text() for i,p in enumerate(d))
 (out/(path.stem+'.txt')).write_text(text,encoding='utf8')
 print(path.name,len(d),'pages')
 if 'Copyedited' in path.stem: print(text[:7000])
 if 'Original' in path.stem:
  for i in [0,1,3,4,5,14]:
   p=d[i]
   print('PAGE',i+1,p.get_text()[:1400])
   p.get_pixmap(matrix=fitz.Matrix(1.5,1.5)).save(out/f'source_slide_{i+1:02d}.png')
z=zipfile.ZipFile(root/'MATLAB_PRESENTATION_MATLAB_IMAGES/MATLAB_Self_Healing_15_Stage_Original_Figures.pptx')
for name in z.namelist():
 if name.startswith('ppt/media/'):
  (out/Path(name).name).write_bytes(z.read(name))
print('extracted media',len([x for x in z.namelist() if x.startswith('ppt/media/')]))
