import json,csv,hashlib,shutil
from pathlib import Path
import numpy as np
import matplotlib;matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.tri as tri
from matplotlib.patches import Circle,Rectangle
R=Path(__file__).resolve().parents[2];O=R/'SELF_HEALING_RESEARCH_PAPER';W=R/'SHC-Research';C=W/'MICROCAPSULE_REAL_ANSYS_SIMULATION';F=O/'RESEARCH_FIGURES';F.mkdir(exist_ok=True)
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':9,'axes.spines.top':False,'axes.spines.right':False})
provenance=[]
def save(fig,name,source,quantity,units,status,caption):
 for ext in ['png','svg','pdf']:fig.savefig(F/(name+'.'+ext),dpi=400,bbox_inches='tight')
 plt.close(fig)
 sources=[source] if isinstance(source,str) else source
 provenance.append(dict(figure=name,original_data='; '.join(sources),case_id='CFD01_L0_A07' if 'cfd' in name else 'See source',software='Fluent 2026 R1 / MATLAB historical / Python postprocessing',quantity=quantity,units=units,processing_script='figure_generation_scripts/build_figures.py',status=status,caption=caption))
fig,ax=plt.subplots(figsize=(7,1.75));ax.axis('off')
labels=['Loading','Capsule stress','Shell rupture','Liquid release','Crack filling','Cure / recovery']
for i,s in enumerate(labels):
 ax.text((i+.5)/6,.58,s,ha='center',va='center',fontsize=8,bbox=dict(boxstyle='round,pad=.4',fc='#dceaf0' if i<2 else '#f4e7cf',ec='#66727a'))
 if i<5:ax.annotate('',xy=((i+1.12)/6,.58),xytext=((i+.88)/6,.58),arrowprops=dict(arrowstyle='->'))
ax.text(.5,.05,'Conceptual schematic; not a simulation result. Rupture, cure and recovery remain unvalidated.',ha='center',fontsize=8)
save(fig,'figure01_graphical_abstract','Conceptual workflow','Workflow','none','Conceptual','Conceptual schematic; not a simulation result. The study verifies selected numerical components; the entire chain is not demonstrated.')
fig,ax=plt.subplots(figsize=(5.5,3.1));ax.add_patch(Rectangle((-150,-140),440,280,fc='#e6e8eb'));ax.add_patch(Circle((0,0),90,fc='#dd9b5b'));ax.add_patch(Circle((0,0),88.2,fc='#82baca'));ax.plot([90,290],[0,0],c='k');ax.annotate('Core radius 88.2 μm',xy=(55,45),xytext=(110,90),arrowprops=dict(arrowstyle='->'));ax.annotate('Shell 1.8 μm',xy=(0,-89),xytext=(100,-100),arrowprops=dict(arrowstyle='->'));ax.text(-130,110,'Epoxy context');ax.text(-55,0,'Liquid core');ax.text(130,8,'Prescribed crack');ax.set(xlim=(-150,300),ylim=(-145,145),aspect='equal',xlabel='x (μm)',ylabel='y (μm)');
save(fig,'figure02_capsule_geometry',str((C/'07_fluent_meshes/CFD01_L0/geometry.json').relative_to(R)),'Specified CFD geometry','μm','Conceptual dimensions from actual input','Conceptual sectional schematic; not a simulation result. CFD geometry D = 180 μm; separate from the MATLAB D = 40.28 μm benchmark.')
fig,axes=plt.subplots(2,5,figsize=(7.2,2.8));x=np.linspace(0,1,100)
paths=[np.zeros(100),.15*np.sin(8*np.pi*x),.3*np.sin(np.pi*x),.1*np.sin(7*np.pi*x)+.1*np.sin(3*np.pi*x),np.zeros(100)]
for i,(a,y) in enumerate(zip(axes[0],paths)):
 a.plot(x,y,c='#256d87');a.set_title(['Straight','Zigzag*','Curved','Tortuous','Branched'][i],fontsize=8)
 if i==4:a.plot([.4,.8],[0,.3],c='#256d87')
 a.axis('off')
for a,label in zip(axes[1],['Mode I opening','Mode II sliding','Mode III tearing','Mixed loading','*Path schematic']):a.text(.5,.5,label,ha='center',va='center',fontsize=8);a.axis('off')
save(fig,'figure03_cracks_modes','Conceptual crack/load taxonomy','Crack and loading definitions','none','Conceptual','Conceptual schematic; not a simulation result. Path drawings do not assert equivalence to the legacy CAD; loading labels do not demonstrate local mode purity.')
for p in (O/'figures').glob('figure05*'):shutil.copy2(p,F/p.name)
for p in (O/'figures').glob('figure07*'):shutil.copy2(p,F/p.name)
for item in json.loads((O/'figures/provenance.json').read_text()):
 provenance.append(dict(figure='figure'+item['figure'],original_data=item['source'],case_id=item['case'],software=item['software'],quantity=item['quantity'],units=item['units'],processing_script=item['processing_script'],status=item['status'],caption='Historical numerical verification records. No new solver execution or physical validation is implied.'))
mesh=C/'07_fluent_meshes/CFD01_L0/topology.npz';m=np.load(mesh);t=tri.Triangulation(m['points'][:,0]*1e6,m['points'][:,1]*1e6,m['triangles'])
fig,axes=plt.subplots(1,2,figsize=(7.1,2.8),layout='constrained')
for a in axes:a.triplot(t,lw=.13,c='#42758a');a.set_aspect('equal');a.set(xlabel='x (μm)',ylabel='y (μm)')
axes[1].set(xlim=(78,110),ylim=(-15,15));axes[0].set_title('L0 fluid mesh: 16,519 cells');axes[1].set_title('Prescribed throat / crack zoom')
save(fig,'figure08_cfd_mesh',str(mesh.relative_to(R)),'Actual mesh','μm','B native mesh export','Actual L0 triangular mesh and opening zoom. Walls are fixed, opening prescribed; no shell rupture is simulated.')
field=C/'10_raw_field_exports/CFD01_L0_A07/field_001200.npz';d=np.load(field)
fig,axes=plt.subplots(1,3,figsize=(7.2,2.7),layout='constrained')
for a,key,label,cmap in zip(axes,['alpha','p','speed'],['Liquid fraction','Pressure (Pa)','Speed (m/s)'],['viridis','coolwarm','magma']):
 values=np.hypot(d['u'],d['v']) if key=='speed' else d[key]
 image=a.tripcolor(t,facecolors=values,cmap=cmap,shading='flat',**({'vmin':0,'vmax':1} if key=='alpha' else {}))
 a.set(xlim=(70,115),ylim=(-20,20),xlabel='x (μm)',ylabel='y (μm)',aspect='equal',title=label);fig.colorbar(image,ax=a,orientation='horizontal',pad=.25)
save(fig,'figure09_cfd_fields',str(field.relative_to(R)),'Native cell alpha pressure speed','1; Pa; m/s','B/C native exported data, spatial accuracy unresolved','CFD01_L0_A07 at 30 μs, L0 mesh. Native cell values shown without smoothing; zoom covers the prescribed opening. Pressure and velocity include the two-phase domain, not liquid-only values.')
matched=W/'multiphysics/v20261115_02/historical_cfd/matched_regions.csv';rows=list(csv.DictReader(matched.open()))
fig,axes=plt.subplots(1,2,figsize=(7.1,2.65),layout='constrained')
for case in sorted(set(r['case'] for r in rows)):
 data=[r for r in rows if r['case']==case and float(r['time_s'])<=10.0001e-6]
 axes[0].plot([float(r['time_s'])*1e6 for r in data],[float(r['liquid_in_fixed_ROI_m3'])*1e18 for r in data],label=case)
 axes[1].plot([float(r['time_s'])*1e6 for r in data],[float(r['global_inventory_relative_drift']) for r in data],label=case)
axes[0].set(xlabel='Physical time (μs)',ylabel='Fixed ROI liquid volume (10⁻¹⁸ m³)');axes[1].set(xlabel='Physical time (μs)',ylabel='Relative global inventory drift');
for a in axes:a.grid(alpha=.2);a.legend(fontsize=6)
save(fig,'figure10_11_cfd_sensitivity_mass',str(matched.relative_to(R)),'Matched-region liquid inventory and conservation','m³; dimensionless','B/C historical fixed-ROI postprocessing','Matched physical-time comparison over the common interval. L0/L1 differ in spatial/time discretization; conservation does not establish grid independence. Fixed-ROI values differ from legacy cell-region inventory definitions.')
fig,ax=plt.subplots(figsize=(7,2.1));ax.axis('off')
items=[('MATLAB elasticity','Historical numerical agreement'),('Crack benchmarks','Conditional capsule-free verification'),('Fluent transport','Native fields; resolution unresolved'),('Production campaign','240 candidates; zero new solves'),('Experiments / recovery','Not available')]
for i,(a,b) in enumerate(items):ax.text(.02,1-i*.22,a,fontweight='bold',fontsize=9);ax.text(.38,1-i*.22,b,fontsize=9)
save(fig,'figure12_verification_status','Project evidence records','Evidence status','none','Evidence summary','Verification status matrix. Software tests and historical benchmarks are distinct from experimental validation.')
with (O/'FIGURE_PROVENANCE.csv').open('w',newline='',encoding='utf8') as f:w=csv.DictWriter(f,fieldnames=list(provenance[0]));w.writeheader();w.writerows(provenance)
(O/'source_data/figure_records.json').write_text(json.dumps(provenance,indent=2))
print('Figures complete:',len(provenance))
