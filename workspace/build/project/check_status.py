from pathlib import Path
import pymupdf as fitz
from PIL import Image
root=Path(r'C:\Users\Admin\Desktop\vasanth_25mem4r27')
out=root/'build/project'
d=fitz.open(root/'ANSYS_ENGINEERING_REPORT/ANSYS_STRUCTURAL_AND_FLOW_ENGINEERING_REPORT.pdf')
print('ANSYS REPORT',len(d),'pages')
text='\n'.join('PAGE '+str(i+1)+'\n'+p.get_text() for i,p in enumerate(d))
(out/'ANSYS_report_text.txt').write_text(text,encoding='utf8')
for p in d:
 s=p.get_text()
 if any(x in s.lower() for x in ['pending','matched','not yet','completed','blocked','conclusion']):
  print(s[:5000])
im=Image.open(out/'image-15-1.png')
im.crop((0,0,1215,795)).save(out/'matlab_near_tip_shell_stress.png')
report=fitz.open(root/'SEMINAR_TECHNICAL_REPORT/Self_Healing_Composite_Seminar_Report_Copyedited.pdf')
report[8].get_pixmap(matrix=fitz.Matrix(1.3,1.3)).save(out/'report_page09.png')
