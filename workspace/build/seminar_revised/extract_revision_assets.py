from pathlib import Path
import json
import pymupdf as fitz
base=Path(__file__).resolve().parents[1]
source=base/'research'
assets=Path(__file__).parent/'assets'
assets.mkdir(parents=True,exist_ok=True)
specs=[
    ('mcdonald.pdf',3,'mcdonald_fig3a_step2',(96,278,272,412)),
    ('mcdonald.pdf',3,'mcdonald_fig3c_step2',(416,278,557,412)),
    ('mcdonald.pdf',3,'mcdonald_fig3c_steps1and2',(416,164,557,412)),
    ('ahangaran.pdf',3,'ahangaran_fig1b',(215,53,391,188)),
    ('ahangaran.pdf',3,'ahangaran_fig1c',(36,189,213,322)),
    ('ahangaran.pdf',3,'ahangaran_fig1d',(215,189,391,322)),
    ('gilabert.pdf',11,'gilabert_fig15',(132,53,465,215)),
]
records=[]
for filename,page_index,name,bounds in specs:
    pdf=fitz.open(source/filename)
    page=pdf[page_index]
    target=assets/(name+'.png')
    page.get_pixmap(matrix=fitz.Matrix(5,5),clip=fitz.Rect(bounds),alpha=False).save(target)
    records.append({'file':str(target),'source_pdf':str(source/filename),'page':page_index+1,'bounds_pdf_points':bounds})
(assets/'extraction_records.json').write_text(json.dumps(records,indent=2),encoding='utf8')
print(json.dumps(records,indent=2))
