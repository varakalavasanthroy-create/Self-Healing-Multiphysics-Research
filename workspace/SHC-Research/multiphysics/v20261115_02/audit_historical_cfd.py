"""Independent matched-time clipping/inventory audit of preserved native fields.
No new Fluent solve; no fabricated third mesh or timestep independence.
"""
import json,csv
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
from campaign import HERE,ROOT,save,sha
def clip(poly,axis,bound,sign):
 out=[]
 for a,b in zip(poly,poly[1:]+poly[:1]):
  ia=sign*(a[axis]-bound)>=0;ib=sign*(b[axis]-bound)>=0
  if ia:out.append(a)
  if ia!=ib:out.append(a+(b-a)*(bound-a[axis])/(b[axis]-a[axis]))
 return out
def area(poly):
 if len(poly)<3:return 0.
 p=np.array(poly);return abs(np.sum(p[:,0]*np.roll(p[:,1],-1)-p[:,1]*np.roll(p[:,0],-1)))/2
def main():
 base=ROOT/'MICROCAPSULE_REAL_ANSYS_SIMULATION';out=HERE/'historical_cfd';out.mkdir(exist_ok=False)
 rows=[];sources=[]
 for case,mesh in [('CFD01_L0_A07','CFD01_L0'),('CFD01_L1_A01','CFD01_L1'),('CFD01_L1_A02','CFD01_L1')]:
  md=base/'07_fluent_meshes'/mesh;top=np.load(md/'topology.npz');g=json.loads((md/'geometry.json').read_text());roi=[90e-6,290e-6,-5e-6,5e-6];weights=[]
  for tri in top['triangles']:
   poly=list(top['points'][tri])
   for ax,b,sg in [(0,roi[0],1),(0,roi[1],-1),(1,roi[2],1),(1,roi[3],-1)]:
    if poly:poly=clip(poly,ax,b,sg)
   weights.append(area(poly))
  weights=np.array(weights);assert abs(weights.sum()/((roi[1]-roi[0])*(roi[3]-roi[2]))-1)<1e-6
  fields=sorted((base/'10_raw_field_exports'/case).glob('*.npz'));initial=None
  for f in fields:
   d=np.load(f);distance,idx=cKDTree(top['centres']).query(d['xyz']);assert distance.max()<1e-10 and len(set(idx))==len(idx)
   alpha=d['alpha'];vol=float(np.sum(alpha*d['areas'])*g['equivalent_depth_m'])
   if initial is None:initial=vol
   liquid=alpha*weights[idx];summ=float(liquid.sum());velocity=np.hypot(d['u'],d['v'])
   rows.append({'case':case,'time_s':float(d['time_s']),'liquid_in_fixed_ROI_m3':summ*g['equivalent_depth_m'],'filling_fraction_fixed_ROI':summ/weights.sum(),'liquid_weighted_pressure_Pa':float(liquid@d['p']/summ) if summ else None,'max_speed_in_ROI_m_s':float(velocity[weights[idx]>0].max()),'global_inventory_relative_drift':abs(vol/initial-1),'source':str(f.relative_to(ROOT))})
   sources.append({'path':str(f.relative_to(ROOT)),'sha256':sha(f)})
 with (out/'matched_regions.csv').open('x',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
 comparisons=[]
 for row in rows:
  if row['case']!='CFD01_L0_A07' or row['time_s']==0:continue
  for other in rows:
   if other['case']=='CFD01_L1_A01' and abs(other['time_s']-row['time_s'])<1e-12:
    comparisons.append({'time_s':row['time_s'],'L0_volume_m3':row['liquid_in_fixed_ROI_m3'],'L1_volume_m3':other['liquid_in_fixed_ROI_m3'],'ratio_L1_L0':other['liquid_in_fixed_ROI_m3']/row['liquid_in_fixed_ROI_m3'] if row['liquid_in_fixed_ROI_m3'] else None})
 save(out/'audit.json',{'sources':sources,'ROI_m':roi,'integration':'Exact triangle/rectangle clipping of piecewise-constant native alpha; native cell order matched by coordinates','matched_time_grid_comparisons':comparisons,'spatial_levels':2,'time_levels_on_L1':2,'convergence_status':'NOT_ESTABLISHED; no third grid, different original timestep/mesh/partition; matching time and ROI does not remove these confounders','source_status':'Native fields reprocessed; no new Fluent iterations; original stale RUNNING diagnostic is not proof of active process','coupling':'Prescribed historical openings unrelated to newly computed G01 intact state'})
 print(json.dumps(comparisons,indent=2))
if __name__=='__main__':main()
