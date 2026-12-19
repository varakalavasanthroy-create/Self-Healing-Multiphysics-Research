"""Read-only scientific reductions and plots of previously executed solver fields."""
import json,csv,hashlib,shutil,math,datetime,os
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.tri as mtri
R=Path(os.environ.get('SHC_RESEARCH_ROOT',Path(__file__).resolve().parent)); A=R/'research/advanced_multiphysics/v20261109_01';F=R/'MICROCAPSULE_REAL_ANSYS_SIMULATION'
O=Path(os.environ.get('SHC_PAPER_OUTPUT',R/'reports/paper_draft/v20261116_01'));P=O/'RESEARCH_FIGURES';D=O/'FLUENT_ROOT_CAUSE_RESULTS'
for p in [O,P,D]:p.mkdir(parents=True,exist_ok=True)
ledger=[];figures=[]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def source(p,role,run=''):
 p=Path(p);ledger.append(dict(evidence_id=f'E{len(ledger)+1:04d}',role=role,run_id=run,path=str(p),sha256=sha(p),status='SOURCE_READ',date_utc=datetime.datetime.now(datetime.timezone.utc).isoformat()));return p
def read(p,role='numerical record',run=''):
 return json.loads(source(p,role,run).read_text())
def writecsv(p,rows):
 with p.open('w',newline='',encoding='utf-8-sig') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def savefig(name,caption,classification='ACTUAL_SOLVER_DATA'):
 plt.gcf().set_facecolor('white')
 for ext in ['png','svg','tiff']:plt.savefig(P/(name+'.'+ext),dpi=300,bbox_inches='tight',facecolor='white')
 plt.close();figures.append(dict(id=name,caption=caption,classification=classification,path=str(P/(name+'.png'))))
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':9,'axes.spines.top':False,'axes.spines.right':False,'savefig.pad_inches':.10})
checks=read(A/'matlab_after/checks.json','executed MATLAB comparisons','advanced_multiphysics_v20261109_01')
manifest=read(A/'FIGURE_MANIFEST.json','corrected figure provenance')
reuse=['S07_crack_mode_stresses','S02_S03_S06_intact_shell','S03_crack_tip_mesh','S12_K_and_J_comparison']
for fig in manifest:
 if fig['figure_id'] not in reuse:continue
 for path,h in fig['source_sha256'].items():
  p=source(R/path,'figure input',fig['execution_id']);assert sha(p)==h,(p,'changed')
 for rel in fig['outputs']:
  p=source(R/rel,'corrected figure export',fig['execution_id']);shutil.copy2(p,P/p.name)
 figures.append(dict(id=fig['figure_id'],caption=fig['caption'],classification=fig['classification'],path=str(P/(fig['figure_id']+'.png'))))
hist={}
for name in ['CFD01_L0_A07','CFD01_L1_A01','CFD01_L1_A02']:
 hist[name]=read(F/'08_fluent_cases'/name/'history.json','saved transient inventory',name)
 read(F/'08_fluent_cases'/name/'execution.json','native execution record',name)
source(F/'08_fluent_cases/CFD01_L0_A07/native.trn','actual transient transcript','CFD01_L0_A07')
source(F/'08_fluent_cases/CFD01_L0_A07/final.cas.h5','native capsule/crack case','CFD01_L0_A07')
top=np.load(source(F/'07_fluent_meshes/CFD01_L0/topology.npz','actual triangular mesh'))
tri=mtri.Triangulation(top['points'][:,0]*1e6,top['points'][:,1]*1e6,top['triangles'])
depth=117.6e-6;Ro=90e-6;Ri=88.2e-6;h=10e-6;length=200e-6
derived=[];raw={}
def clip_x(poly,x0):
 out=[]
 for a,b in zip(poly,np.roll(poly,-1,axis=0)):
  ia=a[0]>=x0;ib=b[0]>=x0
  if ia:out.append(a)
  if ia!=ib:out.append(a+(b-a)*(x0-a[0])/(b[0]-a[0]))
 return np.array(out)
def area(p):
 if len(p)<3:return 0.
 return abs(np.sum(p[:,0]*np.roll(p[:,1],-1)-p[:,1]*np.roll(p[:,0],-1)))/2
# Exact clipping of each triangle at x=outer radius, independent of centroid classification.
cutareas=np.array([area(clip_x(top['points'][t],Ro)) for t in top['triangles']])
for row in hist['CFD01_L0_A07']:
 path=F/row['npz'];assert sha(path)==row['npz_sha256'];source(path,'native exported cell fields','CFD01_L0_A07')
 dp=F/row['data_file'];assert sha(dp)==row['data_sha256'];source(dp,'saved native transient state','CFD01_L0_A07')
 z=np.load(path);raw[row['step']]={k:z[k] for k in z.files};al=z['alpha'];aa=z['areas'];xy=z['xyz'];pr=z['p'];vel=np.hypot(z['u'],z['v'])
 total=float(al@aa*depth);assert abs(total-row['total_liquid_m3'])<1e-24
 core=np.linalg.norm(xy,axis=1)<Ri;crack=xy[:,0]>=Ro
 def weighted(mask,weight):
  ww=aa*weight*mask;return float(pr@ww/ww.sum()) if ww.sum()>0 else None
 rr={'time_s':row['physical_time_s'],'total_m3':total,'core_m3':row['capsule_liquid_m3'],'crack_centroid_m3':row['crack_liquid_m3'],'crack_clipped_m3':float(al@cutareas*depth),'other_opening_m3':row['other_opening_liquid_m3'],'core_liquid_Pa':weighted(core,al),'crack_gas_Pa':weighted(crack,1-al),'neck_mixture_Pa':weighted((xy[:,0]>=Ri)&(xy[:,0]<Ro)&(abs(xy[:,1])<=h/2),np.ones(len(al))),'near_core_liquid_Pa':weighted((xy[:,0]>=80e-6)&(xy[:,0]<Ri)&(abs(xy[:,1])<=h/2),al),'near_crack_gas_Pa':weighted((xy[:,0]>=Ro)&(xy[:,0]<100e-6),1-al),'equivalent_length_m':row['equivalent_crack_liquid_length_m'],'alpha05_front_m':row['x_front_alpha05_m'],'filling_fraction':row['crack_filling_fraction'],'maximum_speed_m_s':float(vel.max())}
 derived.append(rr)
writecsv(D/'REGIONAL_INVENTORY_AND_PRESSURE.csv',derived)
# Real field panels: flat element values, no invented intermediate states.
fig,axs=plt.subplots(2,3,figsize=(10,5.8),constrained_layout=True)
for ax,step in zip(axs.ravel(),[0,80,240,400,800,1200]):
 z=raw[step];pc=ax.tripcolor(tri,facecolors=z['alpha'],shading='flat',vmin=0,vmax=1,cmap='viridis',rasterized=True)
 ax.set(xlim=(80,110),ylim=(-12,12),aspect='equal',title=f"t = {float(z['time_s'])*1e6:.1f} µs",xlabel='x (µm)',ylabel='y (µm)');ax.axvline(90,color='white',ls=':',lw=.8)
fig.colorbar(pc,ax=axs.ravel().tolist(),label='Liquid volume fraction α');savefig('P05_native_VOF_neck','CFD01_L0_A07: six saved Fluent cell-volume-fraction fields at the prescribed opening; x=90 µm is the outer shell radius. Flat cell values; no interpolation. This is a fixed-wall, prescribed-rupture demonstration, not computed fracture.')
fig,axs=plt.subplots(1,3,figsize=(10,3.2),constrained_layout=True);z=raw[1200]
for ax,values,label,cmap in zip(axs,[z['p'],np.hypot(z['u'],z['v']),z['alpha']],['Gauge pressure (Pa)','Speed (m/s)','Liquid fraction α'],['coolwarm','magma','viridis']):
 pc=ax.tripcolor(tri,facecolors=values,shading='flat',cmap=cmap,rasterized=True);ax.set(xlim=(75,112),ylim=(-16,16),aspect='equal',xlabel='x (µm)',ylabel='y (µm)');fig.colorbar(pc,ax=ax,label=label,shrink=.75)
savefig('P06_native_pressure_speed_VOF','CFD01_L0_A07, t=30 µs. Actual Fluent element fields in the prescribed opening. Speed is localized and is not a measurement of net liquid flux. Independent field units and colour scales are shown.')
t=np.array([r['time_s'] for r in derived]);init=derived[0]['total_m3']
fig,axs=plt.subplots(1,3,figsize=(10,3),constrained_layout=True)
axs[0].plot(t*1e6,[r['equivalent_length_m']*1e6 for r in derived],label='Volume-equivalent length');axs[0].plot(t*1e6,[r['alpha05_front_m']*1e6 for r in derived],label='α ≥ 0.5 cell front');axs[0].axhline(4,color='k',ls=':',label='Historical screen');axs[0].set(xlabel='Physical time (µs)',ylabel='Length beyond outer radius (µm)');axs[0].legend(fontsize=6)
axs[1].plot(t*1e6,[(init-r['core_m3'])*1e15 for r in derived],label='Core depletion');axs[1].plot(t*1e6,[r['crack_centroid_m3']*1e15 for r in derived],label='Crack');axs[1].plot(t*1e6,[r['other_opening_m3']*1e15 for r in derived],label='Other openings');axs[1].set(xlabel='Physical time (µs)',ylabel='Liquid volume (pL)');axs[1].legend(fontsize=6)
axs[2].plot(t*1e6,[(r['total_m3']-init)/init for r in derived]);axs[2].set(xlabel='Physical time (µs)',ylabel='Relative global inventory change');savefig('P07_inventory_and_front','Actual saved CFD01_L0_A07 inventory and front metrics, 0–30 µs. Core depletion splits between the crack and other prescribed openings. Volume-equivalent filling and the α≥0.5 cell-front metric are different observables. Global conservation does not establish interface accuracy.')
# Matched times; L0 vs L1 changed both grid and time step; temporal pair changes dt only.
common=[]
for ref,cand,label in [('CFD01_L0_A07','CFD01_L1_A01','Combined grid/dt diagnostic'),('CFD01_L1_A01','CFD01_L1_A02','Same-mesh time-step sensitivity')]:
 for a in hist[ref]:
  b=next((v for v in hist[cand] if abs(v['physical_time_s']-a['physical_time_s'])<1e-14),None)
  if b:common.append({'comparison':label,'reference':ref,'candidate':cand,'time_s':a['physical_time_s'],'reference_crack_m3':a['crack_liquid_m3'],'candidate_crack_m3':b['crack_liquid_m3'],'relative_difference':abs(b['crack_liquid_m3']-a['crack_liquid_m3'])/a['crack_liquid_m3'] if a['crack_liquid_m3']>0 else None})
writecsv(D/'MATCHED_TIME_SENSITIVITY.csv',common)
fig,axs=plt.subplots(1,2,figsize=(9,3),constrained_layout=True)
for ax,(cases,title) in zip(axs,[(['CFD01_L0_A07','CFD01_L1_A01'],'Combined grid/time change; not spatial convergence'),(['CFD01_L1_A01','CFD01_L1_A02'],'Same grid: 5 ns versus 7.5 ns')]):
 for case in cases:
  hh=[v for v in hist[case] if v['physical_time_s']<=10.01e-6];ax.plot([v['physical_time_s']*1e6 for v in hh],[v['crack_liquid_m3']*1e15 for v in hh],'.-',label=case)
 ax.set(title=title,xlabel='Physical time (µs)',ylabel='Crack liquid (pL)');ax.legend(fontsize=7)
savefig('P08_CFD_numerical_sensitivity','Completed native runs compared at common physical times. Left: grid, time step and partition changed together, so this is not an isolated spatial convergence study. Right: same L1 mesh and two CPUs; only 5 ns versus 7.5 ns time steps. Two time-step levels do not establish an asymptotic order or GCI.')
fig,axs=plt.subplots(1,2,figsize=(9,3),constrained_layout=True)
for family in ['I','II','III']:
 rr=[v for v in checks['fracture'] if v['family']==family];xx=[768,6144,20736]
 axs[0].loglog(xx,[v['K_max_normalized_error']*100 for v in rr],'o-',label=family)
 axs[1].loglog(xx,[v['J_relative_error']*100 for v in rr],'o-',label=family)
for ax,label in zip(axs,['Maximum normalized K error (%)','J relative error (%)']):ax.set(xlabel='Elements',ylabel=label);ax.legend(title='Mode')
savefig('P03_structural_mesh_errors','Actual MATLAB reductions of native ANSYS CINT outputs for three fixed-crack meshes per pure mode; central crack-front node and contours 3–6. Mode II/III K errors are not monotonic; no GCI is claimed. This benchmark contains no capsule.')
# Executed MATLAB finite-reservoir fixture: use saved outputs rather than a new curve.
ME=R/'multiphysics/v20261115_01/project/08_results/matlab/execution.json';me=read(ME,'executed finite-reservoir MATLAB fixture','stage1_20261115_01')
fixture=me['finite_slit_fixture'];tt=[0,1e-6,1e-4,1,1e6]
finite=[dict(time_s=a,front_m=b,filled_m3=c,remaining_m3=d,flow_m3_s=e) for a,b,c,d,e in zip(tt,fixture['front_m'],fixture['filled_m3'],fixture['remaining_m3'],fixture['flow_m3_s'])];writecsv(D/'EXECUTED_MATLAB_FINITE_SLIT.csv',finite)
# Consistent schematic; explicitly not a result contour.
fig,ax=plt.subplots(figsize=(10,2.2));ax.axis('off')
boxes=[('Source evidence','Material specificity'),('MATLAB + ANSYS','Elastic cross-verification'),('Prescribed opening','Finite-capsule Fluent'),('Open evidence gates','Rupture / cure / recovery')]
for i,(s1,s2) in enumerate(boxes):
 x=.01+i*.25;ax.text(x+.105,.57,s1+'\n'+s2,ha='center',va='center',transform=ax.transAxes,bbox=dict(boxstyle='round,pad=.65',fc=['#e4edf6','#dceee7','#fff0cd','#f4dfdf'][i],ec='#435366'),fontsize=10)
 if i<3:ax.annotate('',xy=(x+.245,.57),xytext=(x+.217,.57),xycoords='axes fraction',arrowprops=dict(arrowstyle='->',color='#435366'))
ax.text(.5,.05,'SCHEMATIC — verification stages are separate; no computed fracture-to-flow coupling',ha='center',transform=ax.transAxes,fontsize=9)
savefig('P01_graphical_abstract','Graphical abstract (schematic). Independently verified elastic subproblems and diagnostic prescribed-opening flow are evidence-linked; crack-triggered rupture, curing and mechanical recovery are open gates. No schematic field is presented as a solver result.','SCHEMATIC')
# Full native mesh/initial-phase geometry (actual cells, no conceptual flow).
fig,axs=plt.subplots(1,2,figsize=(10,3.6),constrained_layout=True)
pc=axs[0].tripcolor(tri,facecolors=raw[0]['alpha'],shading='flat',cmap='viridis',vmin=0,vmax=1,rasterized=True)
axs[0].set(aspect='equal',xlabel='x (µm)',ylabel='y (µm)',title='Native initial liquid and connected void')
fig.colorbar(pc,ax=axs[0],label='Liquid fraction α')
axs[1].triplot(tri,lw=.3,color='#3b5368');axs[1].set(xlim=(80,108),ylim=(-13,13),aspect='equal',xlabel='x (µm)',ylabel='y (µm)',title='Actual L0 opening mesh')
savefig('P04_native_geometry_mesh','CFD01_L0_A07 actual triangular fluid mesh and initial phase distribution. Only the circular cavity, prescribed openings and crack are fluid; matrix and shell are fixed boundary context, not fluid-filled solids. Coordinates in micrometres; 16,519 triangular cells. Liquid is initially confined to the capsule core.')
# Inventory-derived average is expressly not an actual native face flux.
for r0,r1 in zip(derived[:-1],derived[1:]):
 r1['inventory_rate_m3_s']=(r1['crack_centroid_m3']-r0['crack_centroid_m3'])/(r1['time_s']-r0['time_s'])
writecsv(D/'INVENTORY_RATE_NOT_FACE_FLUX.csv',[{'time_s':r['time_s'],'inventory_rate_m3_s':r.get('inventory_rate_m3_s'),'definition':'Difference of saved crack inventories / elapsed time; NOT Fluent face flux'} for r in derived])
end=derived[-1];commonlast=[r for r in common if r['comparison'].startswith('Same')][-1]
metrics={'date_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'run_id':'paper_draft_v20261116_01','matlab_checks':checks,'finite_fixture':finite,'finite_stop_time_s':fixture['stopTime_s'],'CFD01_L0_A07_final':end,'maximum_relative_inventory_change':max(abs(r['total_m3']-init)/init for r in derived),'clipped_vs_centroid_relative_difference_final':(end['crack_clipped_m3']-end['crack_centroid_m3'])/end['crack_centroid_m3'],'common_time_last':commonlast,'ideal_capillary_pressure_Pa':2*.032*math.cos(math.pi/3)/h,'ideal_LW_at_30us_m':math.sqrt(h*.032*.5/(3*.004)*30e-6),'neck_slit_resistance_estimate_Pa_s_m3':12*.004*(Ro-Ri)/(depth*h**3),'assumption_for_neck_estimate':'Uniform 10um aperture, 1.8um path, planar fully wetted no entrance/contact-line correction; not actual face resistance.'}
(O/'MANUSCRIPT_METRICS.json').write_text(json.dumps(metrics,indent=2));(P/'FIGURE_PROVENANCE.json').write_text(json.dumps(figures,indent=2));writecsv(O/'RESULT_EVIDENCE_LEDGER.csv',ledger)
print(json.dumps({k:v for k,v in metrics.items() if k not in ['matlab_checks','finite_fixture']},indent=2));print('FIGURES',len(figures),'EVIDENCE',len(ledger))
