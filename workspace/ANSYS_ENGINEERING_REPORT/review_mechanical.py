from pathlib import Path
from PIL import Image,ImageDraw
import csv,sys

root=Path(__file__).resolve().parent
qa=root/'MECHANICAL_CAPTURE_QA.csv'
with qa.open(encoding='utf-8-sig',newline='') as f:
    rows=list(csv.DictReader(f))

if len(sys.argv)>1 and sys.argv[1]=='annotate':
    rows=[r for r in rows if r['view']!='convergence_from_log']
    for row in rows:
        if row['quality_pass']!='True':
            continue
        if row['view']=='geometry':
            row['notes']='Native geometry with scale bar and axes. Separate engineering dimension annotations are unavailable.'
        if row['view']=='deformation':
            row['notes']='Saved total deformation with native legend and scale.'
        if row['view']=='stress':
            row['notes']='Saved stress result with native contour legend.'
        if row['view']=='mesh_quality':
            row['notes']='Native element quality histogram and mesh panel visible.'
        if row['view']=='convergence_history':
            row['notes']='Force Convergence panel shows No data to display. The history curve remains missing.'
        if row['view']=='analysis_settings':
            row['notes']='Native Analysis Settings and step controls visible.'
        if row['view']=='loads_and_constraints':
            row['notes']='Shows the selected APDL case command or analysis panel. Complete individual load and support dialogs remain unavailable.'
        if row['view']=='materials':
            row['notes']='Shows Mechanical Material View and assignment count. The assigned property tables and curves remain unverified.'
    import re,hashlib
    import numpy as np
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    predicate=re.compile(r'FORCE CONVERGENCE VALUE\s*=\s*([\d.E+\-]+)\s+CRITERION\s*=\s*([\d.E+\-]+)')
    for case_id,case in sorted({(x['case_id'],x['case']) for x in rows}):
        work=root/'captures/MECHANICAL'/case/'isolated_project_copy'
        log=work/(case+'_files')/'dp0/SYS-1/MECH/solve.out'
        if not log.is_file():
            continue
        readings=np.array([(float(a),float(b)) for a,b in predicate.findall(log.read_text(encoding='utf-8',errors='replace'))])
        if readings.size==0 or not np.all(readings>0):
            continue
        fig,ax=plt.subplots(figsize=(12.8,7.2),dpi=150,layout='constrained')
        n=np.arange(1,len(readings)+1)
        ax.semilogy(n,readings[:,0],'.-',label='Recorded force norm',color='#1c6886')
        ax.semilogy(n,readings[:,1],'--',label='Recorded force criterion',color='#a7492a')
        ax.set(title=f'{case} | archived solver convergence trace',
               xlabel='Force convergence entries in file order',ylabel='Force norm and criterion (N)')
        ax.legend()
        ax.grid(True,alpha=.25)
        fig.text(.10,.025,'Read from the copied solve.out. Entry number is not physical time or an iteration count.',fontsize=9)
        out=root/'captures/MECHANICAL'/case/'convergence_from_log.png'
        fig.savefig(out)
        plt.close(fig)
        with Image.open(out) as im:
            a=np.asarray(im.convert('RGB'),dtype=float)
            h,w=a.shape[:2]
        v=float(np.mean(np.var(a[h//4:3*h//4,w//4:3*w//4],axis=(0,1))))
        size=out.stat().st_size
        rows.append({'case_id':case_id,'case':case,'view':'convergence_from_log','path':out.relative_to(root.parent).as_posix(),
                     'capture_method':'Saved log plot','active_object':'Archived solve.out','bytes':size,'width':w,'height':h,
                     'central_variance':round(v,2),'quality_pass':str(size>30720 and w>=1280 and h>=720 and v>25),
                     'notes':f'{len(n)} saved force norm and criterion entries. This is an archived log reconstruction.'})
    with qa.open('w',encoding='utf-8-sig',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)

for case in sorted({x['case'] for x in rows}):
    found=[x for x in rows if x['case']==case and x['quality_pass']=='True']
    overview=Image.new('RGB',(1200,max(1,(len(found)+2)//3)*255),'white')
    draw=ImageDraw.Draw(overview)
    for n,row in enumerate(found):
        im=Image.open(root.parent/row['path'])
        im.thumbnail((390,222))
        x=(n%3)*400
        y=(n//3)*255
        draw.text((x+4,y+2),row['view'],fill='black')
        overview.paste(im,(x,y+21))
    overview.save(root/f'qa_{case}.jpg')
print(f'{"Case":32} {"View":24} {"Bytes":>9} {"Pixels":>12}  Status')
for row in rows:
    pixels=f'{row["width"]}x{row["height"]}'
    print(f'{row["case"]:32} {row["view"]:24} {row["bytes"]:>9} {pixels:>12}  '+('PASS' if row['quality_pass']=='True' else 'UNAVAILABLE'))
