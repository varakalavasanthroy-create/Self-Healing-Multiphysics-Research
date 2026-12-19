"""Scientific plots and checks from solver files; no synthetic contour fields."""
from __future__ import annotations
import csv
import hashlib
import json
import math
from pathlib import Path
import re
import shutil
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Circle,Patch

PACKAGE=Path(__file__).resolve().parents[1];ROOT=PACKAGE.parents[2];PRIOR=ROOT/'research/engineering/v20261106_01'
plt.rcParams.update({'font.size':11,'axes.titlesize':13,'axes.spines.top':False,'axes.spines.right':False,'savefig.facecolor':'white'})

def rows(path):
    with path.open(encoding='utf-8-sig') as f:return [{k.strip():v for k,v in r.items()} for r in csv.DictReader(f,skipinitialspace=True)]

def numeric(path):return [{k:float(v) for k,v in r.items()} for r in rows(path)]

def writecsv(name,records):
    if not records:return
    with (PACKAGE/'reports'/name).open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=list(records[0]));w.writeheader();w.writerows(records)

def figure(name):
    plt.savefig(PACKAGE/'images'/name,dpi=220,bbox_inches='tight');plt.close()

def native_cases():
    result={}
    for p in (PACKAGE/'raw_solver').glob('*/execution.json'):
        s=json.loads(p.read_text())
        if s.get('graphics_revision')=='v2_explicit_edges_and_scale' and s['status']=='ACTUAL_SOLVER_GRAPHICS_EXPORTED_NOT_PHYSICAL_VALIDATION':
            result[s['kind']]=(p.parent,s)
    if set(result)!={'capsule','crack'}:raise ValueError('Revised native graphics not complete')
    return result

def capsule_check(case):
    folder,state=case
    prior=PRIOR/'raw_solver/cap_40_2_I_0a2bd97b'
    oldh=numeric(prior/'hydro_displacement.csv');oldd=numeric(prior/'deviator_displacement.csv');new=numeric(folder/'combined_displacement.csv')
    uold=np.array([[a['ux_m']+b['ux_m'],a['uy_m']+b['uy_m']] for a,b in zip(oldh,oldd)])
    unew=np.array([[a['ux_m'],a['uy_m']] for a in new]);du=float(np.linalg.norm(unew-uold)/np.linalg.norm(uold))
    hs=numeric(prior/'hydro_stress.csv');ds=numeric(prior/'deviator_stress.csv');sn=numeric(folder/'combined_stress.csv')
    keys=['sxx_Pa','syy_Pa','szz_Pa','sxy_Pa'];oldS=np.array([[a[k]+b[k] for k in keys] for a,b in zip(hs,ds)])
    newS=np.array([[a[k] for k in keys] for a in sn]);dS=float(np.linalg.norm(newS-oldS)/np.linalg.norm(oldS))
    if du>1e-7 or dS>1e-7:raise ValueError('Combined native result does not match preserved hydro+deviator result')
    return dict(case=folder.name,displacement_combined_vs_superposition_relative_L2=du,stress_combined_vs_superposition_relative_L2=dS,
      status='VERIFIED_COMBINED_LOAD_RESULT',scope='Intact concentric capsule; no propagated rupture or calibrated damage')

def geometry():
    c=json.loads((PRIOR/'ansys/verification_parameters.json').read_text());a=c['inner_radius_m']*1e6;b=c['outer_radius_m']*1e6
    fig=plt.figure(figsize=(12,6));ax=fig.add_subplot(121,projection='3d')
    th=np.linspace(0,np.pi,70);phi=np.linspace(0,1.5*np.pi,100);P,T=np.meshgrid(phi,th)
    ax.plot_surface(b*np.sin(T)*np.cos(P),b*np.sin(T)*np.sin(P),b*np.cos(T),color='#e4a14a',alpha=.93,linewidth=0,shade=True)
    P,T=np.meshgrid(np.linspace(0,2*np.pi,100),th)
    ax.plot_surface(a*np.sin(T)*np.cos(P),a*np.sin(T)*np.sin(P),a*np.cos(T),color='#2f8fb7',alpha=.95,linewidth=0,shade=True)
    ax.set_box_aspect([1,1,1]);ax.view_init(elev=22,azim=45);ax.set(xlabel='x (um)',ylabel='y (um)',zlabel='z (um)')
    ax.set_title('Ideal capsule input geometry: cutaway')
    ax=fig.add_subplot(122);ax.add_patch(Circle((0,0),b,color='#e4a14a'));ax.add_patch(Circle((0,0),a,color='#2f8fb7'))
    ax.annotate(f'Outer diameter {2*b:.2f} um',xy=(b,0),xytext=(0,b+5),arrowprops={'arrowstyle':'->'},ha='center')
    ax.annotate(f'Shell thickness {b-a:.2f} um',xy=((a+b)/2*np.cos(.6),(a+b)/2*np.sin(.6)),xytext=(b+2,6),arrowprops={'arrowstyle':'->'},fontsize=10)
    ax.set(xlim=(-b-4,b+24),ylim=(-b-7,b+12),xlabel='x (um)',ylabel='y (um)');ax.set_aspect('equal')
    fig.legend(handles=[Patch(color='#e4a14a',label='PMMA shell'),Patch(color='#2f8fb7',label='DCPD cavity / pressure-only core')],loc='lower center',bbox_to_anchor=(.5,.065),ncol=2)
    fig.suptitle('Geometry from the actual ANSYS input radii',fontsize=16,fontweight='bold');fig.text(.5,.01,'Geometry illustration only. The structural solver uses axisymmetric PLANE183 elements; the liquid is not a shear-bearing solid.',ha='center',fontsize=9)
    fig.tight_layout(rect=[0,.16,1,.94]);figure('geometry_capsule_cutaway.png')

def structural_plots(cases):
    cap=rows(PRIOR/'ANSYS_STRUCTURAL_ANALYTICAL_COMPARISON.csv');cr=rows(PRIOR/'ANSYS_CRACK_ANALYTICAL_COMPARISON.csv')
    cap=sorted([r for r in cap if r['generatorVersion']=='v3' and r['domainFactor']=='40'],key=lambda r:int(r['meshLevel']))
    fig,axs=plt.subplots(1,2,figsize=(12,5.6))
    for key,label in [('displacementRelativeL2','Displacement L2'),('stressCentroidRelativeRMS','Shell tensor RMS'),('pressureRelativeError','Liquid pressure')]:
        axs[0].loglog([float(r['shellElements']) for r in cap],[100*float(r[key]) for r in cap],'-o',label=label)
    axs[0].set(xlabel='Shell elements',ylabel='Difference from analytical reference (%)',title='Intact capsule: fixed-inner-mesh refinement');axs[0].legend();axs[0].grid(True,which='both',alpha=.2)
    for mode in ['I','II','III']:
        group=sorted([r for r in cr if r['family']==mode and float(r['radius_m'])==.001 and float(r['depth_m'])==.002],key=lambda r:int(r['mesh_level']))
        axs[1].loglog([float(r['elements']) for r in group],[100*float(r['J_relative_error']) for r in group],'-o',label='Mode '+mode)
    axs[1].set(xlabel='Matrix elements',ylabel='J-integral relative error (%)',title='Capsule-free crack: numerical convergence');axs[1].legend();axs[1].grid(True,which='both',alpha=.2)
    fig.suptitle('Actual MATLAB-ANSYS benchmark comparisons',fontweight='bold');fig.text(.5,.01,'Matched idealized assumptions; crack mesh aspect-ratio warnings and target physical validation remain open.',ha='center',fontsize=9)
    fig.tight_layout(rect=[0,.04,1,.94]);figure('structural_numerical_convergence.png')
    fig,ax=plt.subplots(figsize=(11,5.8));ax.axis('off')
    records=[]
    for kind,(folder,s) in cases.items():
        records.append([kind,'MAPDL 2026 R1','2',str(s['exit_code']),str(s['error_markers']),str(s['warning_markers']),f"{s['elapsed_seconds']:.2f}"])
    table=ax.table(cellText=records,colLabels=['Scope','Solver','Cores','Exit code','Errors','Warnings','Elapsed (s)'],loc='center',cellLoc='center')
    table.auto_set_font_size(False);table.set_fontsize(11);table.scale(1,2.7)
    ax.set_title('Structural execution records from archived ANSYS logs',fontweight='bold',pad=25)
    ax.text(.02,.12,'Capsule: five linear load solves including the combined field.\nCrack: postprocessing of a previously solved result; no new crack solve.\nWarnings are retained. They do not establish a qualified target crack-capsule model.',transform=ax.transAxes,fontsize=11)
    fig.tight_layout();figure('solver_structural_execution_record.png')

def fluent_case(folder):
    s=json.loads((folder/'execution.json').read_text())
    if s['status']!='SOLVED_REQUIRES_NUMERICAL_COMPARISON':return None
    records=numeric(folder/'field.csv');arr=np.array([[r[k] for k in ['x-coordinate','y-coordinate','x-velocity','y-velocity','pressure']] for r in records])
    h=s['mesh']['aperture_m'];L=s['mesh']['length_m'];nx=s['mesh']['nx'];ny=s['mesh']['ny'];mu=s['viscosity_Pa_s'];dx=L/nx
    # ASCII cell-centre exports on an interior face zone include both vertical
    # and horizontal face locations. Use ONLY vertical faces: their y values
    # align with the transverse finite-volume cell centres used for profiling.
    vertical=arr[(abs(arr[:,0]/dx-np.rint(arr[:,0]/dx))<2e-5)&(arr[:,0]>0)&(arr[:,0]<L)&(arr[:,1]>0)&(arr[:,1]<h)]
    central=vertical[(vertical[:,0]>.3*L)&(vertical[:,0]<.7*L)]
    grad=float(np.polyfit(central[:,0],central[:,4],1)[0]);exact=central[:,1]*(h-central[:,1])/(2*mu*L)
    error=float(np.linalg.norm(central[:,2]-exact)/np.linalg.norm(exact))
    flows=s['mass_flow_kg_s_per_1m_depth'];mi=flows['inlet'];mo=flows['outlet'];mf=.5*(abs(mi)+abs(mo));mexact=s['density_kg_m3']*h**3/(12*mu*L)
    transcript=folder/'fluent.trn'
    if s.get('resume_from'):transcript=PACKAGE/s['resume_from']/'fluent.trn'
    converged='solution is converged' in transcript.read_text(errors='replace')
    row=dict(case=folder.name,through_gap_cells=ny,axial_cells=nx,cells=nx*ny,viscosity_Pa_s=mu,aperture_m=h,length_m=L,
      pressure_gradient_Pa_m=grad,pressure_gradient_relative_error=abs(grad+1/L)/(1/L),velocity_profile_relative_L2=error,
      mass_flow_in_kg_s=mi,mass_flow_out_kg_s=mo,mass_flow_magnitude_kg_s=mf,analytical_mass_flow_kg_s=mexact,
      mass_flow_relative_error=abs(mf-mexact)/mexact,mass_imbalance_relative=abs(mi+mo)/mf,
      solver_reported_converged=converged,accepted_for_refinement=bool(converged and abs(mi+mo)/mf<.001 and error<.05),
      Re=s['density_kg_m3']*(mf/s['density_kg_m3']/h)*h/mu,
      scope='Steady single-phase unit-depth slit verification; not finite capsule release or healing validation')
    return row,vertical,s

def fluent_plots(results):
    unique={}
    for r,v,s in results:
        if r['accepted_for_refinement']:unique[r['through_gap_cells'],r['viscosity_Pa_s']]=(r,v,s)
    seq=[unique[k] for k in [(8,.004),(16,.004),(32,.004)] if k in unique]
    if not seq:return [],{}
    metrics=[x[0] for x in results];writecsv('FLUENT_SLIT_COMPARISONS.csv',metrics)
    fig,axs=plt.subplots(1,2,figsize=(12,5.6));ys=np.linspace(0,1,201)
    axs[0].plot(6*ys*(1-ys),ys,'k-',lw=2,label='Exact plane-Poiseuille')
    for r,v,s in seq:
        h=r['aperture_m'];L=r['length_m'];mid=v[abs(v[:,0]-L/2)<L/240*1e-4];mid=mid[np.argsort(mid[:,1])]
        Ubar=h*h/(12*r['viscosity_Pa_s']*L);axs[0].plot(mid[:,2]/Ubar,mid[:,1]/h,'o-',ms=4,label=f"Fluent: {r['through_gap_cells']} gap cells")
    axs[0].set(xlabel='u / analytical mean velocity',ylabel='y / aperture',title='Actual exported Fluent profiles');axs[0].legend();axs[0].grid(alpha=.2)
    axs[1].loglog([r['through_gap_cells'] for r,_,_ in seq],[100*r['velocity_profile_relative_L2'] for r,_,_ in seq],'-o',label='Velocity profile L2')
    axs[1].loglog([r['through_gap_cells'] for r,_,_ in seq],[100*r['mass_flow_relative_error'] for r,_,_ in seq],'-s',label='Flow rate')
    axs[1].set(xlabel='Cells across aperture',ylabel='Relative error (%)',title='Transverse mesh refinement');axs[1].legend();axs[1].grid(which='both',alpha=.2)
    fig.suptitle('ANSYS-derived gap to Fluent constant-slit benchmark',fontweight='bold');fig.text(.5,.01,'One-way reduction of a single FE gap. No free surface, capsule rupture, finite reservoir or ROMP is modelled.',ha='center',fontsize=9)
    fig.tight_layout(rect=[0,.05,1,.94]);figure('fluent_profile_and_mesh_convergence.png')
    r,v,s=seq[-1];h=r['aperture_m'];L=r['length_m'];ny=r['through_gap_cells'];nx=r['axial_cells']
    fig,ax=plt.subplots(figsize=(12,4.6));x0=.45*L;x1=.55*L
    for x in np.linspace(0,L,nx+1):
        if x0<=x<=x1:ax.plot([x*1e6]*2,[0,h*1e6],color='#24647d',lw=.6)
    for y in np.linspace(0,h,ny+1):ax.plot([x0*1e6,x1*1e6],[y*1e6]*2,color='#24647d',lw=.6)
    ax.set(xlim=(x0*1e6,x1*1e6),ylim=(0,h*1e6),xlabel='x (um)',ylabel='y (um)',title=f'Fluent-read quadrilateral mesh: central 10% of channel | {nx} x {ny} cells in full domain')
    fig.text(.5,.015,'Generated slit.msh was checked by Fluent. Local mesh view; axes scaled independently for legibility.',ha='center',fontsize=9)
    fig.tight_layout(rect=[0,.06,1,1]);figure('fluent_geometry_mesh.png')
    xi=np.rint(v[:,0]/(L/nx)).astype(int)-1;yi=np.rint(v[:,1]/(h/ny)-.5).astype(int)
    U=np.full((ny,nx-1),np.nan);P=U.copy()
    for x,y,row in zip(xi,yi,v):
        if 0<=x<nx-1 and 0<=y<ny:U[y,x]=row[2];P[y,x]=row[4]
    if not np.isfinite(U).all():raise ValueError('Incomplete Fluent field mapping')
    for name,field,label,cmap in [('velocity',U*1e6,'x velocity (um/s)','viridis'),('pressure',P,'Static gauge pressure (Pa)','plasma')]:
        fig,ax=plt.subplots(figsize=(13,4.8));im=ax.imshow(field,origin='lower',extent=[L/nx*1e6,L*(nx-1)/nx*1e6,0,h*1e6],aspect='auto',cmap=cmap)
        fig.colorbar(im,ax=ax,label=label);ax.set(xlabel='Streamwise x (um)',ylabel='Gap y (um)',title=f'Actual Fluent {name}: constant-slit verification')
        fig.text(.5,.015,'Axes scaled independently for visibility; physical length/aperture = 100. Field values are unmodified solver exports.',ha='center',fontsize=9)
        fig.tight_layout(rect=[0,.06,1,1]);figure('fluent_'+name+'_field.png')
    # Residual curves must come from an actual solved run rather than a resumed
    # postprocessing-only transcript. Refined case normally has full history.
    folder=PACKAGE/'raw_solver'/r['case'];trn=(folder/'fluent.trn').read_text(errors='replace');history=[]
    for line in trn.splitlines():
        match=re.match(r'^\s*(\d+)\s+([\d.eE+-]+)\s+([\d.eE+-]+)\s+([\d.eE+-]+)\s+\d+:',line)
        if match:history.append([int(match[1]),float(match[2]),float(match[3]),float(match[4])])
    if history:
        history=np.array(history);fig,ax=plt.subplots(figsize=(11,5.6))
        for j,label in enumerate(['Continuity','x velocity','y velocity'],1):ax.semilogy(history[:,0],history[:,j],label=label)
        ax.set(xlabel='Solver iteration',ylabel='Reported scaled residual',title='Fluent residual history from the actual solver transcript');ax.legend();ax.grid(alpha=.2)
        fig.tight_layout();figure('fluent_solver_residuals.png')
        writecsv('FLUENT_RESIDUAL_HISTORY.csv',[dict(iteration=int(x[0]),continuity=x[1],x_velocity=x[2],y_velocity=x[3]) for x in history])
    for name in ['velocity','pressure']:
        src=folder/('native_'+name+'.png')
        if src.exists():shutil.copy2(src,PACKAGE/'images'/('fluent_native_'+name+'.png'))
    fine=seq[-1][0];gates=dict(three_transverse_meshes=len(seq)==3,
      fine_velocity_L2_below_1percent=fine['velocity_profile_relative_L2']<.01,fine_flow_error_below_1percent=fine['mass_flow_relative_error']<.01,
      mass_imbalance_below_0_1percent=all(r['mass_imbalance_relative']<.001 for r,_,_ in seq),
      target_transport_validation=False)
    if len(seq)==3:gates['fine_middle_flow_change_below_2percent']=abs(seq[2][0]['mass_flow_magnitude_kg_s']-seq[1][0]['mass_flow_magnitude_kg_s'])/seq[2][0]['mass_flow_magnitude_kg_s']<.02
    if (32,.001) in unique and (32,.004) in unique:
        ratio=unique[32,.001][0]['mass_flow_magnitude_kg_s']/unique[32,.004][0]['mass_flow_magnitude_kg_s']
        gates['inverse_viscosity_flow_ratio']=ratio;gates['viscosity_ratio_check_passed']=abs(ratio-4)/4<.005
    return metrics,gates

def main():
    cases=native_cases();check=capsule_check(cases['capsule']);geometry();structural_plots(cases)
    flu=[x for p in (PACKAGE/'raw_solver').glob('fluent_slit_*') if (p/'execution.json').exists() and (x:=fluent_case(p))]
    metrics,gates=fluent_plots(flu)
    ctx=json.loads((PACKAGE/'RUN_CONTEXT.json').read_text());summary=dict(ctx,combined_capsule_check=check,fluent_cases=metrics,fluent_gates=gates,
      structural_native_images=14,target_validation='OPEN: target rupture/chemistry/fracture evidence not supplied by these benchmarks')
    (PACKAGE/'reports/NUMERICAL_IMAGE_CHECKS.json').write_text(json.dumps(summary,indent=2));print(json.dumps(dict(combined_capsule=check,fluent_gates=gates),indent=2))

if __name__=='__main__':main()
