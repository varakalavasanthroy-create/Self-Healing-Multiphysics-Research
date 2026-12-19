import numpy as np,json,math
from pathlib import Path
O=Path(__file__).resolve().parent;W=O.parents[1]/'SHC-Research';F=W/'MICROCAPSULE_REAL_ANSYS_SIMULATION'
d=np.load(F/'10_raw_field_exports/CFD01_L0_A07/field_001200.npz');m=np.load(F/'07_fluent_meshes/CFD01_L0/topology.npz');depth=117.6e-6;cut=90e-6
def clip(poly):
 out=[]
 for a,b in zip(poly,np.roll(poly,-1,axis=0)):
  ia=a[0]>=cut;ib=b[0]>=cut
  if ia:out.append(a)
  if ia!=ib:out.append(a+(b-a)*(cut-a[0])/(b[0]-a[0]))
 return np.array(out)
def area(p):return 0 if len(p)<3 else abs(np.sum(p[:,0]*np.roll(p[:,1],-1)-p[:,1]*np.roll(p[:,0],-1)))/2
clipped=sum(area(clip(m['points'][tri]))*alpha for tri,alpha in zip(m['triangles'],d['alpha']))*depth
hist={case:json.loads((F/'08_fluent_cases'/case/'history.json').read_text()) for case in ['CFD01_L0_A07','CFD01_L1_A01','CFD01_L1_A02']}
end=hist['CFD01_L0_A07'][-1];matches={}
for case,h in hist.items():
 t=10e-6 if case!='CFD01_L1_A02' else 9e-6;r=min(h,key=lambda x:abs(x['physical_time_s']-t));matches[case]={'time_s':r['physical_time_s'],'crack_liquid_m3':r['crack_liquid_m3']}
ratio=matches['CFD01_L0_A07']['crack_liquid_m3']/matches['CFD01_L1_A01']['crack_liquid_m3']
assert math.isclose(clipped,1.9865741287e-15,rel_tol=1e-9)
assert math.isclose(float(np.sum(d['alpha']*d['areas'])*depth),end['total_liquid_m3'],rel_tol=1e-10)
result={'native_export_time_s':float(d['time_s']),'clipped_crack_m3':clipped,'legacy_centroid_crack_m3':end['crack_liquid_m3'],'clipping_reduction_percent':100*(1-clipped/end['crack_liquid_m3']),'equivalent_clipped_length_um':clipped/(depth*10e-6)*1e6,'legacy_equivalent_length_um':end['equivalent_crack_liquid_length_m']*1e6,'legacy_front_alpha05_um':end['x_front_alpha05_m']*1e6,'legacy_region_L0_L1_ratio_10us':ratio,'matched_records':matches,'scope':'Recomputed from saved native cell exports and history, not a fresh Fluent solve'}
(O/'CFD_RECHECK.json').write_text(json.dumps(result,indent=2));print(json.dumps(result))
