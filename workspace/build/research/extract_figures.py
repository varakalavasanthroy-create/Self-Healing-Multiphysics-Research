from pathlib import Path
import pymupdf as f
import json
d=Path(__file__).parent
specs=[
('white','white_fig1',0,(322,455,520,685)),
('white','white_fig4a',2,(54,276,271,479)),
('white','white_fig4b',2,(64,480,259,633)),
('rule','rule_fig3a',3,(43,67,290,263)),
('rule','rule_fig3b',3,(43,270,290,460)),
('rule','rule_fig4a',4,(43,66,289,257)),
('ahangaran','ahangaran_fig1ab',3,(36,54,390,188)),
('ahangaran','ahangaran_fig4',4,(35,563,291,724)),
('gilabert','gilabert_fig19',13,(115,52,466,237)),
('gilabert','gilabert_fig18',12,(74,254,502,487)),
('mcdonald','mcdonald_fig3',3,(96,43,558,412)),
('mcdonald','mcdonald_fig3_step2',3,(96,268,558,412)),
('mcdonald','mcdonald_fig3c_step2',3,(416,278,557,412)),
]
out=[]
for paper,name,pno,rect in specs:
    p=f.open(d/(paper+'.pdf'))[pno]
    p.get_pixmap(matrix=f.Matrix(4,4),clip=f.Rect(rect),alpha=False).save(d/(name+'.png'))
    out.append(dict(file=str(d/(name+'.png')),paper=paper,page=pno+1,crop=rect))
(d/'extraction.json').write_text(json.dumps(out,indent=2),encoding='utf8')
print('Extracted',len(out),'figures')
