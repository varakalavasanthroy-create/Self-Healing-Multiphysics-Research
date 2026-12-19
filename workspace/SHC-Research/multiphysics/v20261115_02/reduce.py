"""Actual nodal aperture extraction and independent native/FE checks."""
from pathlib import Path
import json,sys
import numpy as np
from scipy.io import loadmat
from scipy.spatial import cKDTree
from campaign import HERE,save,sha
def reduce(folder):
 folder=Path(folder);inp=json.loads((folder/'input.json').read_text());lev=inp['level'];m=np.load(HERE/'meshes'/f'L{lev}'/'mesh.npz');X=m['xyz'];tet=m['tet'].astype(int)-1
 raw=np.loadtxt(folder/'displacement.csv',delimiter=',',skiprows=1);U=np.zeros_like(X);U[raw[:len(X),0].astype(int)-1]=raw[:len(X),1:4]
 rf=np.loadtxt(folder/'reactions.csv',delimiter=',',skiprows=1);f=rf[:,1:4];nodes=rf[:,0].astype(int)-1
 pressure=float(np.loadtxt(folder/'pressure.csv'));s=np.loadtxt(folder/'stress_energy.csv',delimiter=',',skiprows=1);bulk=inp.get('core_bulk_Pa',2e9)
 work=float(np.sum(f*U[nodes])/2);coreenergy=.5*float(m['volume_core'])/bulk*pressure**2;energy=float(np.sum(s[:,3]))+coreenergy
 label=f'L{lev}' if bulk==2e9 else f'L{lev}_K{bulk:.0f}'
 ref=loadmat(HERE/'matlab'/label/'reference.mat');mode=int(inp['case_id'][-1])-1;active=ref['active'].ravel().astype(int)-1;v=ref['U'][:-1,mode].reshape(-1,3);du=U[active]-v
 jumps=U[m['crack_pairs'][:,1].astype(int)-1]-U[m['crack_pairs'][:,0].astype(int)-1];pairs=m['crack_pairs'].astype(int)-1
 reverse={int(hi):int(lo) for lo,hi in pairs};faces=[]
 ft=[(0,1,2,4,5,6),(0,1,3,4,9,7),(1,2,3,5,8,9),(2,0,3,6,7,8)] # gmsh tet10 ordering
 for e,t in enumerate(tet):
  if np.mean(X[t[:4],1])<=0:continue
  for loc in ft:
   ids=t[list(loc)]
   if np.max(abs(X[ids,1]))<1e-12 and np.max(X[ids,0])<=float(m['tip_m'])+1e-12:
    faces.append(ids)
 faces=np.array(faces);assert len(faces)>0
 lo=np.array([[reverse.get(int(n),int(n)) for n in face] for face in faces]);hi=faces
 lower=X[lo]+U[lo];upper=X[hi]+U[hi];gaps=upper[:,:,1]-lower[:,:,1]
 # Subdivide quadratic triangles for an explicit, persisted piecewise-linear
 # physical aperture representation; do not report nodal identity as zero interpolation error.
 sub=[(0,3,5),(3,1,4),(5,4,2),(3,4,5)];quadV=0.;linV=0.;area=0.;subtri=[]
 for face,l,h,g in zip(faces,lower,upper,gaps):
  p=X[face[:3]];A=np.linalg.norm(np.cross(p[1]-p[0],p[2]-p[0]))/2;area+=A;quadV+=A*np.mean(g[3:])
  for ind in sub:
   a=X[face[list(ind)]];ar=np.linalg.norm(np.cross(a[1]-a[0],a[2]-a[0]))/2
   linV+=ar*np.mean(g[list(ind)]);subtri.append((l[list(ind)],h[list(ind)]))
 np.savez_compressed(folder/'actual_aperture.npz',case_id=inp['case_id'],lower_m=lower,upper_m=upper,normal_gap_m=gaps,upper_ids=hi+1,lower_ids=lo+1,subtriangles=np.array(subtri),source_rst_sha256=sha(folder/'model.rst'))
 # Capsule remains sealed; computed crack cavity has no fluid-core connection.
 transfer={'case_id':inp['case_id'],'units':'m','source_rst_sha256':sha(folder/'model.rst'),'paired_faces':len(faces),'minimum_gap_m':float(gaps.min()),'maximum_gap_m':float(gaps.max()),'negative_gap_fraction':float(np.mean(gaps < -1e-12)),'quadratic_aperture_volume_m3':quadV,'piecewise_linear_aperture_volume_m3':linV,'relative_interpolation_volume_difference':abs(linV-quadV)/max(abs(quadV),1e-30),'core_connected':False,'reason':'Original G01 crack ends6um outside intact capsule; no damage evolution or rupture-neck event computed','capsule_release_cfd':'NOT_APPLICABLE_TO_THIS_INTACT_FIXED_CRACK_STATE','fluid_domain_export':'BLOCKED_FOR_CAPSULE_RELEASE; actual crack surface pair exported separately','frame':'GLOBAL_CARTESIAN'}
 save(folder/'transfer.json',transfer)
 metric={'case_id':inp['case_id'],'mesh_level':lev,'native_solve':json.loads((folder/'execution.json').read_text())['status'],'shell_max_element_principal_stress_Pa':float(np.max(s[m['material']==2,1])),'max_displacement_m':float(np.max(np.linalg.norm(U,axis=1))),'strain_energy_solid_plus_core_J':energy,'half_reaction_work_J':work,'energy_work_relative_error':abs(energy/work-1),'reaction_balance_normalized':float(np.linalg.norm(f.sum(axis=0))/np.linalg.norm(abs(f).sum(axis=0))),'pressure_Pa':pressure,'pressure_absolute_reference':'OPEN: negative increments do not establish cavitation without initial absolute pressure and vapor pressure','independent_MATLAB_linear_vs_MAPDL_quadratic_displacement_relative_L2':float(np.linalg.norm(du)/np.linalg.norm(v)),'MATLAB_linear_FE_energy_J':float(ref['energy'].ravel()[mode]),'MATLAB_linear_MAPDL_quadratic_energy_relative_difference':float(energy/ref['energy'].ravel()[mode]-1),'COD_max_m':float(jumps[:,1].max()),'sliding_max_abs_m':float(abs(jumps[:,0]).max()),'tearing_max_abs_m':float(abs(jumps[:,2]).max()),'contact_status':'NONPENETRATION_SCREEN_PASS' if gaps.min()>=-1e-12 else 'FAILED_LINEAR_TRIAL_REQUIRES_CONTACT','fracture_parameters':'UNAVAILABLE_IN_PRIMARY_HSFLD242_SOLVE; pressure-equivalent reanalysis not yet qualified','physical_validation':'PENDING_EXPERIMENTAL_EVIDENCE','status':'SOLVED_AWAITING_MESH_CONVERGENCE'}
 save(folder/'metrics.json',metric);print(json.dumps(metric,indent=2))
 return metric
if __name__=='__main__':reduce(Path(sys.argv[1]))
