"""Publication exports from identified native fields. No invented solution steps."""
import csv,json,math,shutil
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
from matplotlib.colors import SymLogNorm
from PIL import Image
from audit import sha,save
from grid_mapping import order
BASE=Path(__file__).resolve().parent;ROOT=BASE.parents[2];OUT=BASE/'figures_v2'
plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False,'svg.fonttype':'none'})
records=[]
def export(fig,name,caption,sources,scope='EXECUTED'):
    fig.savefig(OUT/(name+'.png'),dpi=300,bbox_inches='tight')
    fig.savefig(OUT/(name+'.svg'),bbox_inches='tight')
    with Image.open(OUT/(name+'.png')) as im:im.save(OUT/(name+'.tiff'),compression='tiff_lzw',dpi=(300,300))
    plt.close(fig)
    records.append({'figure_id':name,'classification':scope,'caption':caption,'execution_id':BASE.name,'source_sha256':{p.relative_to(ROOT).as_posix():sha(p) for p in sources},'outputs':[str((OUT/(name+ext)).relative_to(ROOT)) for ext in ['.png','.svg','.tiff']]})
def load(p):return json.loads(p.read_text())
def table(p):return np.genfromtxt(p,delimiter=',',names=True,encoding='utf-8')
def crack_polygons(folder):
    m=load(folder/'manifest.json');nodes={int(k):np.array(v[:3]) for k,v in m['nodes'].items()}
    centers=np.array([np.mean([nodes[n] for n in e],axis=0) for e in m['elements']]);z=sorted(set(centers[:,2]));positive=[v for v in z if v>=0];chosen=min(positive)
    ids=np.where(np.isclose(centers[:,2],chosen,atol=1e-12,rtol=0))[0]
    polys=[np.array([nodes[n][:2] for n in dict.fromkeys(m['elements'][i][:4])])*1e6 for i in ids]
    return m,ids,polys
def run():
    OUT.mkdir(exist_ok=False)
    state=load(BASE/'STRUCTURAL_EXECUTION.json')
    if state['status']!='EXECUTED_AND_CROSS_CHECKED_CONDITIONAL_BENCHMARKS':raise RuntimeError('Wait for actual MATLAB comparisons')
    cases=state['cases'];comparisons=[r['comparison'] for r in cases]
    fig,axes=plt.subplots(1,3,figsize=(14,4.4),layout='constrained')
    sources=[]
    for ax,mode,field,label in zip(axes,['I','II','III'],['syy_Pa','sxy_Pa','syz_Pa'],['Normal stress $\\sigma_{yy}$','Shear stress $\\tau_{xy}$','Antiplane shear $\\tau_{yz}$']):
        folder=BASE/'mechanical'/f'crack_{mode}_2';m,idx,poly=crack_polygons(folder);data=table(folder/'stress.csv');values=data[field][idx]/1e6
        lim=max(abs(values.min()),abs(values.max()));pc=PolyCollection(poly,array=values,cmap='RdBu_r',norm=SymLogNorm(linthresh=2,vmin=-lim,vmax=lim,base=10),edgecolors='none');ax.add_collection(pc)
        ax.set(xlim=(-1000,1000),ylim=(-1000,1000),aspect='equal',xlabel='x [µm]',ylabel='y [µm]',title=f'Mode {mode} · {label}')
        fig.colorbar(pc,ax=ax,label='Stress [MPa] · symmetric log scale',shrink=.8);ax.plot([-1000,0],[0,0],color='black',lw=1)
        sources +=[folder/'stress.csv',folder/'manifest.json',folder/'execution.json']
    fig.suptitle('S07 · Actual 3D fixed-crack fields; no crack growth or capsule rupture')
    export(fig,'S07_crack_mode_stresses','Mid-thickness adjacent element layer of three actual SOLID185 solutions. E=3.4GPa, nu=0.35; active K=0.4213MPa sqrt(m); exact leading-field displacements on cylinder and ends. Undeformed coordinates; no capsule. Separate signed color scales; element means, not nodal peaks. Numerical benchmarks only.',sources,'CROSS_VERIFIED')
    fig,ax=plt.subplots(figsize=(7,5),layout='constrained')
    for mode,marker in [('I','o'),('II','s'),('III','^')]:
        rows=sorted([r for r in comparisons if r['family']==mode],key=lambda r:r['mesh_level']);ax.plot([r['elements'] for r in rows],[100*r['signed_SIF_max_normalized_error'] for r in rows],marker=marker,label='Mode '+mode)
    ax.set(xscale='log',yscale='log',xlabel='Actual SOLID185 element count',ylabel='Signed K error / applied K [%]',title='S15 · Structural spatial refinement');ax.legend();ax.grid(alpha=.2)
    export(fig,'S15_structural_refinement','Three executed mesh levels per pure mode. Relative errors use imposed K, not an experimental target. High axial aspect ratios remain a restriction of the z-invariant fixture; no GCI is asserted.',[BASE/'STRUCTURAL_EXECUTION.json'],'CROSS_VERIFIED')
    fig,axes=plt.subplots(1,2,figsize=(11,4.4),layout='constrained')
    for mode,marker in [('I','o'),('II','s'),('III','^')]:
        rows=sorted([r for r in comparisons if r['family']==mode],key=lambda r:r['mesh_level']);key='K'+mode+'_FE';ref='K'+mode+'_reference'
        axes[0].plot([r['mesh_level'] for r in rows],[r[key]/r[ref] for r in rows],marker=marker,label=mode)
        fine=rows[-1];axes[1].plot([3,4,5,6],table(BASE/'mechanical'/f'crack_{mode}_2'/'fracture.csv')['J_J_m2'].reshape(-1,6)[5,2:]/fine['J_reference_J_m2'],marker=marker,label=mode)
    axes[0].axhline(1,c='black',ls='--');axes[0].set(xlabel='Mesh level',ylabel='ANSYS K / analytical K',title='(a) K comparison at fixed load');axes[0].legend(title='Mode')
    axes[1].axhline(1,c='black',ls='--');axes[1].set(xlabel='Contour number',ylabel='Native J / analytical G',title='(b) Central-front contour check');axes[1].legend(title='Mode')
    export(fig,'S12_K_and_J_comparison','Executed MATLAB and independent Python reductions compared with native CINT interaction-integral K and J. Central crack-front node; contours3-6. These are same-boundary mathematical benchmarks, not experimental validation.',[BASE/'matlab_after/matlab_fracture_comparison.csv',BASE/'STRUCTURAL_EXECUTION.json'],'CROSS_VERIFIED')
    shell=BASE/'mechanical/shell_2';m=load(shell/'manifest.json');h=table(shell/'hydro_stress.csv');d=table(shell/'deviator_stress.csv')
    if not np.array_equal(h['element'],d['element']):raise RuntimeError('Loadcase element mismatch')
    tensor=np.zeros((len(h),3,3));tensor[:,0,0]=h['sxx_Pa']+d['sxx_Pa'];tensor[:,1,1]=h['syy_Pa']+d['syy_Pa'];tensor[:,2,2]=h['szz_Pa']+d['szz_Pa'];tensor[:,0,1]=tensor[:,1,0]=h['sxy_Pa']+d['sxy_Pa'];principal=np.linalg.eigvalsh(tensor)[:,-1]/1e6
    polys=[];mat=[]
    for e in m['elements']:
        polys.append(np.array([m['nodes'][str(e['nodes'][k])] for k in [0,4,1,5,2,6,3,7]])*1e6);mat.append(e['material'])
    mat=np.array(mat);sources=[shell/'manifest.json',shell/'hydro_stress.csv',shell/'deviator_stress.csv',shell/'execution.json']
    fig,axes=plt.subplots(1,3,figsize=(14,4.6),layout='constrained')
    for ax in axes:ax.set(aspect='equal',xlim=(0,30),ylim=(0,30),xlabel='Radial r [µm]',ylabel='Axial z [µm]')
    colors=['#2980b9' if x==2 else '#ccd0d2' for x in mat]
    axes[0].add_collection(PolyCollection(polys,facecolors=colors,edgecolors='none'));axes[0].set_title('(a) Intact geometry')
    axes[1].add_collection(PolyCollection(polys,facecolors=colors,edgecolors='#3d4950',linewidths=.2));axes[1].set_title('(b) Actual quadratic element mesh')
    select=mat==2;pc=PolyCollection([p for p,s in zip(polys,select) if s],array=principal[select],cmap='viridis',edgecolors='none');axes[2].add_collection(pc);axes[2].set_title('(c) Shell maximum principal stress');fig.colorbar(pc,ax=axes[2],label='Element-mean tensor eigenvalue [MPa]',shrink=.8)
    fig.suptitle('S02/S03/S06 · Intact capsule benchmark; no shell failure law')
    export(fig,'S02_S03_S06_intact_shell','Axisymmetric intact bonded shell, outer radius20.14µm, inner17.76µm; E_shell3.12GPa and nu0.37 are conditional fixture inputs. Actual hydrostatic plus deviatoric MAPDL element-mean tensors. Matrix3.4GPa/0.35. Core pressure-volume closure; negative gauge pressure and unknown cavitation limit restrict physical applicability. Deformation scale1; geometry is undeformed.',sources,'CROSS_VERIFIED')
    fig,ax=plt.subplots(figsize=(6,5),layout='constrained');pc=PolyCollection(polys,array=principal,cmap='viridis',edgecolors='none');ax.add_collection(pc);ax.set(aspect='equal',xlim=(0,40),ylim=(0,40),xlabel='r [µm]',ylabel='z [µm]',title='S05 · Intact-cell maximum principal stress');fig.colorbar(pc,ax=ax,label='Stress [MPa]')
    export(fig,'S05_intact_stress','Same intact conditional benchmark as S06, including surrounding matrix. Actual element means; no stress threshold is used to infer rupture.',sources,'CROSS_VERIFIED')
    fluid=ROOT/'simulation_capsule_healing/v20261109_01/fluent/common_middle_03';hist=load(fluid/'history.json');fc=load(fluid/'comparison.json');n=load(fluid/'execution.json')['inputs'];fields=[]
    for j in [0,len(hist)//3,2*len(hist)//3,len(hist)-1]:
        row=hist[j];p=fluid/f"field_{row['index']:04d}.npz";a=np.load(p);idx=order(a['xyz'],n['nx'],n['ny']);fields.append((p,a,idx,row))
    fig,axes=plt.subplots(4,1,figsize=(10,6),layout='constrained')
    for ax,(p,a,idx,row) in zip(axes,fields):
        c=ax.imshow(a['alpha'][idx].reshape(n['ny'],n['nx']),origin='lower',extent=[0,400,0,10],aspect='auto',vmin=0,vmax=1,cmap='viridis');ax.set(xlabel='x [µm]',ylabel='y [µm]',title=f"t={float(a['time_s'])*1e6:.1f} µs")
    fig.colorbar(c,ax=axes.tolist(),label='Liquid volume fraction [1]',shrink=.8)
    fig.suptitle('F03 · Actual VOF fields · vertical axis expanded for visibility')
    export(fig,'F03_native_volume_fraction','Saved 400x8 finite-volume fields, 10µm aperture and400µm length; dt15.625ns, 60deg static contact angle, synthetic rho970kg/m3, viscosity0.004Pa s, surface tension0.032N/m. Reservoir-fed slit, not finite capsule. Spatial refinement FAILED; physical validation NOT_ESTABLISHED. No time interpolation.',[p for p,a,i,r in fields]+[fluid/'execution.json'])
    p,a,idx,row=fields[-1]
    for name,values,cmap,label in [('F04_velocity',np.hypot(a['u'],a['v']),'viridis','Velocity magnitude [m/s]'),('F05_pressure',a['p'],'coolwarm','Gauge pressure [Pa]')]:
        fig,ax=plt.subplots(figsize=(10,3),layout='constrained');c=ax.imshow(values[idx].reshape(n['ny'],n['nx']),origin='lower',extent=[0,400,0,10],aspect='auto',cmap=cmap);ax.set(xlabel='x [µm]',ylabel='y [µm]',title=f'{name[:3]} · Actual saved field at500µs; expanded y scale');fig.colorbar(c,ax=ax,label=label)
        export(fig,name,'Same synthetic middle-grid Fluent solution and limitations as F03. Native saved cell quantities, no generated field interpolation.',[p,fluid/'execution.json'])
    analytical=ROOT/'simulation_capsule_healing/v20261109_01/matlab_analytical/executed_02/analytical.csv';A=table(analytical)
    fig,axes=plt.subplots(1,2,figsize=(11,4.5),layout='constrained');sources=[analytical]
    for run in ['common_coarse_03','common_middle_03']:
        folder=fluid.parent/run;H=load(folder/'history.json');T=np.array([r['time_s'] for r in H]);X=np.array([r['x_volume_m'] for r in H]);sources +=[folder/'history.json',folder/'comparison.json'];axes[0].plot(T*1e6,(X-1e-4)*1e6,label=run);axes[1].plot(T*1e6,100*X/4e-4,label=run)
    axes[0].plot(A['time_s']*1e6,(A['gas_corrected_front_m']-1e-4)*1e6,'k--',label='Executed MATLAB, gas resistance');axes[0].set(xlabel='Physical time [µs]',ylabel='Advance from100µm initial front [µm]',title='F06/F07 · Advancing displacement');axes[0].legend(fontsize=8)
    axes[1].set(xlabel='Physical time [µs]',ylabel='Liquid volume / total slit volume [%]',title='F10 · Filling, not mechanical healing');axes[1].legend(fontsize=8)
    export(fig,'F06_F07_F10_front_and_filling','Actual native volume-equivalent fronts, with initial100µm removed to avoid a misleading small relative error. MATLAB uses finite gas resistance. Coarse/middle advances differ materially; fine run diverged. No mesh/time-convergence or capsule-release claim.',sources)
    fig,axes=plt.subplots(1,2,figsize=(10,4.4),layout='constrained');values=[]
    for run in ['common_coarse_03','common_middle_03']:
        c=load(fluid.parent/run/'comparison.json');values.append(c)
    axes[0].bar(['800 cells','3200 cells'],[v['advance_m']*1e6 for v in values],color=['#0072b2','#d55e00']);axes[0].set(ylabel='Advance at500µs [µm]',title='F15 · Mesh convergence NOT established')
    axes[1].bar(['800 cells','3200 cells'],[v['mass_balance_relative'] for v in values],color=['#0072b2','#d55e00']);axes[1].set(yscale='log',ylabel='Final integrated inventory/flux residual [1]',title='F16 · Final conservation checks only')
    export(fig,'F15_F16_refinement_and_balance','Final conservation residual uses integrated boundary phase flux and inventory, not raw volume change. Very small mass residual does not compensate for spatial disagreement. Fine-grid divergence retained in report; time-step independence unestablished.',sources[1:])
    # Same fields in a useful multi-physics comparison; no claimed coupling.
    fig,axes=plt.subplots(1,2,figsize=(12,5),layout='constrained')
    axes[0].imshow(plt.imread(OUT/'S07_crack_mode_stresses.png'));axes[0].axis('off');axes[0].set_title('(a) Structural fixed-crack verification')
    axes[1].imshow(plt.imread(OUT/'F03_native_volume_fraction.png'));axes[1].axis('off');axes[1].set_title('(b) Separate Fluent slit benchmark')
    fig.suptitle('Actual computed fields · independent models · no structural-to-fluid coupling')
    export(fig,'structural_and_fluent_overview','Separate actual structural and fluid benchmarks. Geometry, material formulations and time definitions are not coupled. See individual figure provenance and acceptance reports.',[OUT/'S07_crack_mode_stresses.png',OUT/'F03_native_volume_fraction.png'])
    save(BASE/'FIGURE_MANIFEST.json',records)
    print(json.dumps({'exported_figures':len(records),'formats':['300dpi PNG','SVG','TIFF'],'output':str(OUT)},indent=2))
if __name__=='__main__':run()
