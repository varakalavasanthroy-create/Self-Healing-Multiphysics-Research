"""Plot preserved numerical records; never synthesize solver fields."""
import csv,json,hashlib,shutil
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parents[2];OUT=ROOT/'SELF_HEALING_RESEARCH_PAPER'
WORK=ROOT/'SHC-Research'
def main():
    (OUT/'figures').mkdir(exist_ok=True);(OUT/'tables').mkdir(exist_ok=True)
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.spines.top':False,'axes.spines.right':False})
    records=[]
    p=WORK/'imports/analytical-9e20085dd0f6/07_multiphysics_validation/STAGE7_pde_convergence.csv'
    rows=list(csv.DictReader(p.open(encoding='utf-8-sig')))
    fig,ax=plt.subplots(figsize=(6.4,3.3),layout='constrained')
    ax.plot([int(r['degreesOfFreedom']) for r in rows],[float(r['peakShellStress'])/1e6 for r in rows],'o-',label='Historical axisymmetric PDE solution')
    ax.axhline(16.8008718218197,color='#b24b23',ls='--',label='Historical analytical peak')
    ax.set(xlabel='Degrees of freedom',ylabel='Peak shell principal stress (MPa)',title='Spherical elasticity benchmark — historical records')
    ax.legend(fontsize=8);ax.grid(alpha=.2)
    for suffix in ['svg','pdf','png']:fig.savefig(OUT/f'figures/figure05_matlab_verification.{suffix}',dpi=450)
    plt.close(fig)
    shutil.copy2(p,OUT/'tables/matlab_mesh_convergence.csv')
    records.append({'figure':'05','source':str(p.relative_to(ROOT)),'case':'Stage7 spherical benchmark','quantity':'Peak shell principal stress','units':'MPa','status':'B historical CSV; not rerun','software':'MATLAB PDE Toolbox, historical report','sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
    p=WORK/'research/advanced_multiphysics/v20261109_01/STRUCTURAL_EXECUTION.json'
    cases=json.loads(p.read_text())['cases'];values=[c['comparison'] for c in cases]
    with (OUT/'tables/structural_benchmarks.csv').open('w',newline='') as f:
        keys=['case','family','mesh_level','nodes','elements','signed_SIF_max_normalized_error','J_relative_error','warning_count','scope']
        writer=csv.DictWriter(f,fieldnames=keys,extrasaction='ignore');writer.writeheader();writer.writerows(values)
    fig,axes=plt.subplots(1,2,figsize=(7,3.3),layout='constrained')
    for mode in ['I','II','III']:
        data=sorted([v for v in values if v['family']==mode],key=lambda x:x['elements'])
        for ax,key in zip(axes,['signed_SIF_max_normalized_error','J_relative_error']):
            ax.plot([v['elements'] for v in data],[100*v[key] for v in data],'o-',label='Mode '+mode)
    for ax,label in zip(axes,['Normalized signed SIF error (%)','Relative J error (%)']):
        ax.set(xlabel='Elements',ylabel=label);ax.grid(alpha=.2);ax.legend(fontsize=8)
    fig.suptitle('Historical capsule-free crack benchmarks')
    for suffix in ['svg','pdf','png']:fig.savefig(OUT/f'figures/figure07_fracture_benchmarks.{suffix}',dpi=450)
    plt.close(fig)
    records.append({'figure':'07','source':str(p.relative_to(ROOT)),'case':'crack_I/II/III at recorded mesh levels','quantity':'SIF and J benchmark errors','units':'percent','status':'B historical execution record; native result matching pending','software':'ANSYS MAPDL v261 per project records','sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
    for r in records:r['processing_script']='figure_generation_scripts/plot_verified_records.py'
    (OUT/'figures/provenance.json').write_text(json.dumps(records,indent=2))
    print('Two quantitative figures exported as SVG, PDF and 450 dpi PNG; two source tables preserved.')
if __name__=='__main__':main()
