"""Independent old-norm reproduction and conservative force reconstruction.
No import of Stage6C spatial sampling or force integration routines.
"""
import json,csv,shutil
import numpy as np
from common import *
G=1/np.sqrt(3)
PTS=np.array([[-G,-G],[G,-G],[G,G],[-G,G]])
def N(a,b):return .25*np.array([(1-a)*(1-b),(1+a)*(1-b),(1+a)*(1+b),(1-a)*(1+b)])
def D(a,b):return .25*np.array([[-(1-b),-(1-a)],[(1-b),-(1+a)],[(1+b),(1+a)],[-(1+b),(1-a)]])
def tensor_weights(a,b):
 # Lagrange basis through four Gauss points, no fitted coefficient solve.
 lm=lambda v:(G-v)/(2*G)
 lp=lambda v:(v+G)/(2*G)
 return np.array([lm(a)*lm(b),lp(a)*lm(b),lp(a)*lp(b),lm(a)*lp(b)])
def sample(faces,n,region,mean=False):
 a,b,c,d=region;xx,zz=np.meshgrid(np.linspace(a,b,n,endpoint=False)+(b-a)/(2*n),np.linspace(c,d,n,endpoint=False)+(d-c)/(2*n));out=np.full(xx.shape,np.nan)
 for f in faces:
  sel=(xx>=f['xmin'])&(xx<f['xmax'])&(zz>=f['zmin'])&(zz<f['zmax'])
  xi=1-2*(xx[sel]-f['xmin'])/(f['xmax']-f['xmin']);eta=2*(zz[sel]-f['zmin'])/(f['zmax']-f['zmin'])-1
  out[sel]=np.mean(f['pressure']) if mean else np.einsum('ij,i->j',tensor_weights(xi,eta),f['pressure'])
 if not np.isfinite(out).all():raise ValueError('Common domain incomplete')
 return xx,zz,out
def norms(a,b,mask=None):
 if mask is not None:a,b=a[mask],b[mask]
 d=a-b
 return dict(relative_L1=float(np.sum(abs(d))/np.sum(abs(b))),relative_L2=float(np.sqrt(np.sum(d*d)/np.sum(b*b))),relative_Linf=float(np.max(abs(d))/np.max(abs(b))))
def read(r,i,key):
 ids,vs,_=r.element_solution_data(i,key);return dict(zip(map(int,ids),vs))
def force_records(folder,factor=1e6):
 from ansys.mapdl import reader
 r=reader.read_binary(folder/'crack.rst');i=r.nsets-1;un,u=r.nodal_solution(i);u=dict(zip(un,u));x=dict(zip(r.mesh.nnum,r.mesh.nodes));ms=read(r,i,'EMS');mn=read(r,i,'EMN');enf=read(r,i,'ENF');conn={int(e[8]):e for e in r.mesh.elem};rows=[]
 for pair in json.loads((folder/'pairing.json').read_text()):
  eid=pair['contact_element'];lo=pair['lower'];hi=pair['upper'];X=np.array([x[n] for n in lo]);Xd=X+np.array([u[n] for n in lo]);p=np.asarray(ms[eid][:4],float)*factor
  predicted=np.zeros((4,3));deformed=np.zeros(3);refer=np.zeros(3);status=mn[eid][:4]
  for j,(a,b) in enumerate(PTS):
   shape=N(a,b);jac=X.T@D(a,b);v=np.cross(jac[:,0],jac[:,1]);jd=Xd.T@D(a,b);vd=np.cross(jd[:,0],jd[:,1]);assert v[1]>0
   if status[j] not in [2,3] and p[j]>34:raise ValueError('Pressure/status mismatch')
   refer+=p[j]*v;deformed+=p[j]*vd;predicted-=shape[:,None]*p[j]*v
  # Contact/target pairs share front node IDs only. Their opposite forces
  # cancel on the same physical DOF in the native element nodal vector.
  shared=[j for j,n in enumerate(lo) if n in set(hi)];shared_y=float(-predicted[shared,1].sum()) if shared else 0.
  native_contact=np.asarray(enf[eid][:12]).reshape(4,3)*factor
  pred_merged=predicted.copy();pred_merged[shared]=0
  merged_res=float(np.max(abs(native_contact-pred_merged)))
  native_y=float(-native_contact[:,1].sum());restored=native_y+shared_y
  total=np.asarray(enf[eid]).reshape(-1,3).sum(axis=0)*factor
  area=float(np.linalg.norm(np.cross(X[1]-X[0],X[3]-X[0])))
  rows.append(dict(case=folder.name,element=eid,shared_global_nodes=str([lo[j] for j in shared]),xmax_m=float(X[:,0].max()),zmin_m=float(X[:,2].min()),reference_area_m2=area,pressure_reference_Fy_N=refer[1],pressure_deformed_Fy_N=deformed[1],pressure_deformed_Fx_N=deformed[0],pressure_deformed_Fz_N=deformed[2],native_contact_side_merged_Fy_N=native_y,shared_node_cancellation_N=shared_y,derived_restored_unmerged_Fy_N=restored,consistent_merged_residual_N=refer[1]-shared_y-native_y,nodal_force_max_residual_N=merged_res,paired_action_reaction_residual_N=float(np.linalg.norm(total)),all_targets_match=bool(np.all(mn[eid][45:49]==pair['target_element'])),native_rst_sha256=sha(folder/'crack.rst')))
 return rows
def main():
 for row in json.loads((C/'DELIVERED_MANIFEST.json').read_text()):assert sha(safe(C,row['path']))==row['sha256']
 for row in json.loads((C/'SOURCE_NATIVE_MANIFEST.json').read_text()):assert sha(row['path'])==row['sha256']
 shutil.copy2(C/'criteria.json',HERE/'FROZEN_STAGE6C_CRITERIA.json');shutil.copy2(C/'STAGE6C_CONTACT_ADMISSION.json',HERE/'HISTORICAL_STAGE6C_REJECTION.json');shutil.copy2(C/'CORRECTED_240_CASE_REGISTRY.csv',HERE/'CORRECTED_240_CASE_REGISTRY.csv')
 save(HERE/'DIAGNOSTIC_PLAN.json',dict(before_new_norm_and_force_evaluation=True,thresholds='Stage6C full patch L1/L2/Linf each<=0.05 unchanged',regions='Mutually exclusive END |z|>0.8mm; then FRONT x>-0.1mm; BACK x<-0.9mm; INTERIOR rest. All union is full patch.',sampling=[81,161],additional_area_weighting='Common uniform cells have equal physical area. Regional L1/L2 use same physical weights and retain full-domain results.'))
 old=list(csv.DictReader((C/'SPATIAL_PRESSURE_CONVERGENCE.csv').open()));faces=[json.loads((C/(n+'_fields.json')).read_text())['faces'] for n in ['compression_s1_fkn1','compression_s2_fkn1','compression_s3_fkn1']];results=[]
 for row in old:
  lim=[-.001,0,-.001,.001] if row['region']=='FULL' else [-.0008,-.0002,-.0005,.0005];n=int(row['n']);ii=0 if row['comparison']=='coarse_middle' else 1
  _,_,a=sample(faces[ii],n,lim,row['interpolation']=='mean');_,_,b=sample(faces[ii+1],n,lim,row['interpolation']=='mean');v=norms(a,b)
  results.append({**row,**v,'max_absolute_reproduction_difference':max(abs(v[k]-float(row[k])) for k in v)})
 csvout('ORIGINAL_NORMS_REPRODUCED.csv',results);assert max(r['max_absolute_reproduction_difference'] for r in results)<1e-12
 spatial=[]
 for ii,label in [(0,'coarse_middle'),(1,'middle_fine')]:
  x,z,a=sample(faces[ii],161,[-.001,0,-.001,.001]);_,_,b=sample(faces[ii+1],161,[-.001,0,-.001,.001]);end=abs(z)>.0008;front=(x>-.0001)&~end;back=(x<-.0009)&~end;interior=~(end|front|back)
  for name,mask in [('FULL',np.ones(x.shape,bool)),('END',end),('FRONT',front),('BACK',back),('INTERIOR',interior)]:spatial.append(dict(comparison=label,region=name,area_fraction=float(mask.mean()),fraction_of_total_squared_error=float(np.sum((a[mask]-b[mask])**2)/np.sum((a-b)**2)),**norms(a,b,mask)))
 csvout('SPATIAL_ERROR_LOCALIZATION.csv',spatial)
 rows=[]
 for n in ['compression_s1_fkn1','compression_s2_fkn1','compression_s3_fkn1']:rows+=force_records(B/'CORRECTED_NATIVE_CONTACT_ATTEMPTS'/n)
 csvout('NATIVE_FORCE_RECONCILIATION.csv',rows)
 totals=[]
 for name in sorted({r['case'] for r in rows}):
  rr=[r for r in rows if r['case']==name];pressure=sum(r['pressure_reference_Fy_N'] for r in rr);native=sum(r['native_contact_side_merged_Fy_N'] for r in rr);shared=sum(r['shared_node_cancellation_N'] for r in rr)
  totals.append(dict(case=name,pressure_force_N=pressure,old_native_merged_force_N=native,shared_node_cancellation_N=shared,restored_derived_force_N=native+shared,reconciled_relative_error=abs((native+shared)/pressure-1),max_nodal_force_residual_N=max(r['nodal_force_max_residual_N'] for r in rr),deformed_vs_reference_relative_force=abs(sum(r['pressure_deformed_Fy_N'] for r in rr)/pressure-1)))
 save(HERE/'FORCE_RECONCILIATION_SUMMARY.json',totals)
 save(HERE/'PRESSURE_COMPARISON_METHOD_AUDIT.json',dict(original_rows=len(results),maximum_original_norm_reproduction_error=max(r['max_absolute_reproduction_difference'] for r in results),independent_method='Tensor-product Lagrange interpolation directly through known Gauss samples; no original coefficient-fit/sampling routine imported',source_manifest_sha256=sha(C/'DELIVERED_MANIFEST.json'),areas='Actual quad surface Jacobian; no nodal CAREA used',final_time=1.,physical_units='MN->N factor1e6 for force/pressure',original_failure_retained=True))
 print('Norm reproduction max',max(r['max_absolute_reproduction_difference'] for r in results));print('Force reconciliation',totals);print('Localization',spatial)
if __name__=='__main__':main()
