"""New local pressure/connectivity diagnostics on existing native states; no re-solve."""
from pathlib import Path
import json,csv,hashlib,collections
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
R=Path(__file__).resolve().parent;F=R/'MICROCAPSULE_REAL_ANSYS_SIMULATION';OLD=F/'remaining_stages_validation/v20261116_02';O=F/'remaining_stages_validation/v20261116_03';D=O/'02_filling_gate'
top=np.load(F/'07_fluent_meshes/CFD01_L0/topology.npz');cent=top['centres'];areas=top['areas'];depth=117.6e-6
cutgeo=np.load(OLD/'02_filling_gate/native_flux_readback/FACE_CUT_GEOMETRY.npz');faces=cutgeo['faces'];co=cutgeo['coefficients'];mask=co!=0;c0=faces[:,2]-1;c1=faces[:,3]-1;crack=cent[:,0]>=90e-6
src=np.where(crack[c1],c0,c1);dst=np.where(crack[c1],c1,c0)
adj=[[]for _ in cent]
for a,b in zip(c0,c1):adj[a].append(b);adj[b].append(a)
lines=(F/'07_fluent_meshes/CFD01_L0/CFD01_fluent.msh').read_text().splitlines();seeds=[];inout=False
for line in lines:
 if line.startswith('(13 (6 ')or line.startswith('(13 (7 '):inout=True;continue
 if inout:
  if line.startswith('))'):inout=False;continue
  a,b,c,d=[int(v,16)for v in line.split()];seeds.append(c-1)
hist=json.loads((F/'08_fluent_cases/CFD01_L0_A07/history.json').read_text());rows=[];face_rows=[]
for row in hist:
 raw=F/row['npz'];assert hashlib.sha256(raw.read_bytes()).hexdigest()==row['npz_sha256'];z=np.load(raw);alpha=z['alpha'];p=z['p'];nf=np.load(OLD/f"02_filling_gate/native_flux_readback/native_faces_{row['step']:06d}.npz");q=nf['phase2_mass_flux']*co*depth/970;dp=p[src]-p[dst];qq=q[mask];dd=dp[mask];ww=abs(qq)
 rr={'step':row['step'],'time_s':row['physical_time_s'],'native_liquid_net_into_crack_m3_s':float(qq.sum()),'positive_contributions_m3_s':float(qq[qq>0].sum()),'negative_contributions_m3_s':float(qq[qq<0].sum()),'abs_flux_weighted_adjacent_cell_delta_p_Pa':float(dd@ww/ww.sum())if ww.sum()>0 else None,'active_face_flux_fraction_aligned_with_neighbor_pressure_gradient':float(ww[(qq*dd)>0].sum()/ww.sum())if ww.sum()>0 else None,'interpretation':'Adjacent CELL pressure difference includes interfacial pressure jump; it is not a native pressure-work/curvature balance'}
 for threshold in [.01,.05,.1]:
  gas=alpha<=threshold;todo=collections.deque(i for i in seeds if gas[i]);connected=np.zeros(len(cent),bool);connected[list(todo)]=True
  while todo:
   for b in adj[todo.popleft()]:
    if gas[b]and not connected[b]:connected[b]=True;todo.append(b)
  key=str(threshold).replace('.','p');rr['disconnected_gasrich_volume_m3_alpha_le_'+key]=float(((1-alpha)*areas*gas*~connected).sum()*depth);rr['disconnected_gasrich_cells_alpha_le_'+key]=int(np.count_nonzero(gas&~connected))
 rows.append(rr)
 if row['step']in [800,1000,1200]:
  for i in np.flatnonzero(mask):face_rows.append({'step':row['step'],'time_s':row['physical_time_s'],'mesh_face_index':int(i),'source_cell_id':int(src[i]+1),'crack_cell_id':int(dst[i]+1),'source_cell_alpha':float(alpha[src[i]]),'crack_cell_alpha':float(alpha[dst[i]]),'source_cell_pressure_Pa':float(p[src[i]]),'crack_cell_pressure_Pa':float(p[dst[i]]),'delta_p_Pa':float(dp[i]),'native_phase2_into_crack_m3_s':float(q[i])})
def savecsv(p,rr):
 with p.open('w',newline='')as f:w=csv.DictWriter(f,fieldnames=list(rr[0]));w.writeheader();w.writerows(rr)
savecsv(D/'LOCAL_PRESSURE_AND_GAS_CONNECTIVITY.csv',rows);savecsv(D/'FACE_PRESSURE_FLUX_20_25_30us.csv',face_rows)
setup=json.loads((F/'08_fluent_cases/CFD01_L0_A07/setup.json').read_text());gas=setup['materials']['fluid']['air']
summary={'scope':'New reductions of existing native fields/face flux; no controlled solver experiment or causal proof','gas_material_definition':gas,'gas_density_model':'Constant1.225kg/m3 in saved native setup; no compressible sealed-gas EOS','gas_connectivity_definition':'Thresholded gas-rich cell graph to original pressure outlets; disconnected components depend on alpha threshold and discretization. Not automatic evidence of physically trapped gas.','at_30us':rows[-1],'unique_reverse_flow_cause':'NOT_IDENTIFIED','native_curvature_field_available_in_prior_public_scalar_metadata':False,'next_discriminants':['Matched spatial/temporal solves; existing campaign retains authority','Native curvature/surface-force pressure-balance validation before attributing pressure-gradient alignment to capillarity','Dynamic contact-line measurements; do not infer from a fixed60degree setting']}
(D/'REVERSE_FLOW_DISCRIMINATION.json').write_text(json.dumps(summary,indent=2))
fig,ax=plt.subplots(1,2,figsize=(10,4),constrained_layout=True);t=np.array([v['time_s']for v in rows])*1e6
ax[0].plot(t,[v['native_liquid_net_into_crack_m3_s']*1e9 for v in rows],label='Native liquid entry (pL/µs)');ax[0].axhline(0,color='k',lw=.8);ax[0].set(xlabel='Physical time (µs)',ylabel='Net phase2 entry (pL/µs)')
other=ax[0].twinx();other.plot(t,[np.nan if v['abs_flux_weighted_adjacent_cell_delta_p_Pa']is None else v['abs_flux_weighted_adjacent_cell_delta_p_Pa']for v in rows],color='#c45e19',ls='--');other.set_ylabel('Weighted adjacent-cell Δp (Pa)',color='#c45e19')
for th in ['0p01','0p05','0p1']:ax[1].plot(t,[v['disconnected_gasrich_volume_m3_alpha_le_'+th]*1e15 for v in rows],label='α ≤ '+th.replace('p','.'))
ax[1].set(xlabel='Physical time (µs)',ylabel='Disconnected gas-rich volume (pL)',title='Threshold-defined graph, not trapped-gas proof');ax[1].legend(fontsize=8)
for ext in ['png','svg','tiff']:fig.savefig(O/'09_figures_and_reports'/('R01_PRESSURE_FLUX_CONNECTIVITY.'+ext),dpi=300,bbox_inches='tight')
plt.close(fig);print(json.dumps(summary,indent=2))
