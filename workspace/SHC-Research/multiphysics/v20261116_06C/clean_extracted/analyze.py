"""Read-only native field, projection, spatial-pressure and work analysis."""
import csv,json,re,shutil
import numpy as np
from ansys.mapdl import reader
from common import *
GP=np.array([[-1,-1],[1,-1],[1,1],[-1,1]])/np.sqrt(3)
def shape(a,b):return .25*np.array([(1-a)*(1-b),(1+a)*(1-b),(1+a)*(1+b),(1-a)*(1+b)])
def deriv(a,b):return .25*np.array([[-(1-b),-(1-a)],[(1-b),-(1+a)],[(1+b),(1+a)],[-(1+b),(1-a)]])
def project(point,target):
 ab=np.zeros(2)
 for _ in range(12):
  N=shape(*ab);D=deriv(*ab);res=(N@target-point)[[0,2]];jac=(target.T@D)[[0,2],:]
  if np.linalg.det(jac)==0:raise ValueError('Degenerate target projection')
  delta=np.linalg.solve(jac,res);ab-=delta
  if np.linalg.norm(delta)<1e-13:break
 q=shape(*ab)@target
 if max(abs(ab))>1+1e-8:raise ValueError('Projection outside target')
 return q,ab,float(np.linalg.norm((q-point)[[0,2]]))
def writecsv(name,rows):
 with (HERE/name).open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def records(r,i,kind):
 e,a,_=r.element_solution_data(i,kind);return {int(n):v for n,v in zip(e,a)}
def process(folder):
 factor=1 if folder.name.startswith('FTOL_') else 1e6
 r=reader.read_binary(folder/'crack.rst');assert abs(r.time_values[-1]-1)<1e-12
 x=dict(zip(r.mesh.nnum,r.mesh.nodes));pairs=json.loads((folder/'pairing.json').read_text());conn={int(e[8]):e for e in r.mesh.elem}
 nodemap={int(n):j for j,n in enumerate(r.mesh.nnum)}
 solid=[e for e in r.mesh.elem if e[1]==1];node_to_solid={}
 for e in solid:
  for n in set(e[10:18]):node_to_solid.setdefault(int(n),set()).add(int(e[8]))
 prevp={};prevg={};prevu={n:np.zeros(3) for n in x};prevr={};work_contact=0.;work_external=0.;history=[];final=[];faces=[];comp=[]
 for i,time in enumerate(r.time_values):
  un,uu=r.nodal_solution(i);u=dict(zip(un,uu));mn=records(r,i,'EMN');ms=records(r,i,'EMS');enf=records(r,i,'ENF');eng=records(r,i,'ENG')
  rf,rn,rd=r.nodal_reaction_forces(i);react={(int(n),int(d)):float(f)*factor for f,n,d in zip(rf,rn,rd)}
  for nd in react:
   n,d=nd;work_external+=.5*(react[nd]+prevr.get(nd,0))*(u[n][d-1]-prevu[n][d-1])
  for pair in pairs:
   eid=pair['contact_element'];target=pair['target_element'];ce=conn[eid];te=conn[target]
   assert list(ce[10:14])==pair['lower']
   assert set(te[10:14])==set(pair['upper'])
   lower=np.array([x[n] for n in pair['lower']]);upper=np.array([x[n] for n in pair['upper']]);ld=lower+np.array([u[n] for n in pair['lower']]);ud=upper+np.array([u[n] for n in pair['upper']])
   assert np.max(np.linalg.norm(lower-upper,axis=1))<1e-15
   normal=np.cross(lower[1]-lower[0],lower[3]-lower[0]);normal/=np.linalg.norm(normal);assert np.allclose(normal,[0,1,0])
   p=np.asarray(ms[eid][:4],float)*factor;pn=np.asarray(mn[eid][8:12],float);status=mn[eid][:4];tids=mn[eid][45:49].astype(int)
   # IDs fit exactly in float storage here; native command-reference caution
   # about large IDs remains disclosed. Independent connectivity also checked.
   assert np.all(tids==target)
   side_elements=set.intersection(*(node_to_solid[int(n)] for n in pair['lower']))
   if len(side_elements)!=1:raise ValueError('Underlying face association ambiguous')
   area=np.linalg.norm(np.cross(lower[1]-lower[0],lower[3]-lower[0]));weight=area/4
   gaps=[]
   for k,(a,b) in enumerate(GP):
    cp=shape(a,b)@ld;tp,ab,res=project(cp,ud);gap=float((tp-cp)@normal);gaps.append(gap)
    key=(eid,k);work_contact+=.5*(p[k]+prevp.get(key,0))*(-gap+prevg.get(key,0))*weight;prevp[key]=p[k];prevg[key]=gap
    if i==r.nsets-1:
     row=dict(case=folder.name,element=eid,target=target,underlying_solid=next(iter(side_elements)),sample=k+1,time=float(time),reference_x_m=float((shape(a,b)@lower)[0]),reference_z_m=float((shape(a,b)@lower)[2]),contact_x_m=cp[0],contact_y_m=cp[1],contact_z_m=cp[2],projected_x_m=tp[0],projected_y_m=tp[1],projected_z_m=tp[2],target_xi=ab[0],target_eta=ab[1],normal_x=normal[0],normal_y=normal[1],normal_z=normal[2],native_penetration_m=pn[k],reconstructed_gap_m=gap,penetration_residual_m=pn[k]+gap,tangential_projection_residual_m=res,pressure_Pa=p[k],status=int(status[k]),area_weight_m2=weight)
     final.append(row)
     comp.append(dict(case=folder.name,element=eid,sample=k+1,pressure_Pa=p[k],gap_m=gap,native_penetration_m=pn[k],pressure_gap_product_N_per_m=p[k]*gap,normalized_overlap_product=abs(p[k]*min(gap,0))/(max(p.max(),1)*1.5625e-9),native_tangential_traction_Pa=float(np.hypot(ms[eid][4+k],ms[eid][8+k]))*factor,status=int(status[k])))
   if i==r.nsets-1:
    F=-float(np.sum(np.asarray(enf[eid][:12]).reshape(4,3)[:,1]))*factor
    total=np.asarray(enf[eid]).reshape(-1,3).sum(axis=0)*factor
    faces.append(dict(element=eid,xmin=lower[:,0].min(),xmax=lower[:,0].max(),zmin=lower[:,2].min(),zmax=lower[:,2].max(),area=area,pressure=p.tolist(),force_pressure_N=float(p.sum()*weight),force_native_ENF_N=F,action_reaction_residual_N=float(np.linalg.norm(total)),status=status.tolist()))
  energy=sum(float(v[1])*factor for v in eng.values() if v is not None)
  history.append(dict(time=float(time),incremental_contact_work_accum_J=work_contact,external_work_accum_J=work_external,native_total_SENE_J=energy,work_energy_residual_J=work_external-energy))
  prevu=u;prevr=react
 # Native ENG includes contact contribution; don't add contact work twice.
 hist=history[-1];hist['relative_total_energy_residual']=abs(hist['work_energy_residual_J'])/max(abs(work_external),1e-30)
 hist['contact_work_fraction']=abs(work_contact)/max(abs(work_external),1e-30)
 # Full final-configuration quality, from actual solid topology and RST fields.
 from domain_j import evaluate
 con=np.array([[nodemap[int(n)] for n in e[10:18]] for e in solid]);X=r.mesh.nodes;U=np.array([u[int(n)] for n in r.mesh.nnum]);args=[np.ones(len(con),int),np.full(len(con),185),3.4e9,.35]
 q0=evaluate(X,np.zeros_like(X),con,*args,order=2);q1=evaluate(X+U,np.zeros_like(X),con,*args,order=2)
 quality=[]
 for j,e in enumerate(solid):quality.append(dict(case=folder.name,element=int(e[8]),radius_m=float(np.linalg.norm(X[con[j]].mean(axis=0)[:2])),initial_volume_m3=q0['volume'][j],deformed_volume_m3=q1['volume'][j],initial_det_min_m3=q0['det_min'][j],deformed_det_min_m3=q1['det_min'][j],initial_scaled_jac_min=q0['scaled_jac_min'][j],deformed_scaled_jac_min=q1['scaled_jac_min'][j],deformed_jac_condition=q1['jac_condition'][j],volume_ratio=q1['volume'][j]/q0['volume'][j]))
 data=dict(case=folder.name,points=final,faces=faces,history=history,energy=hist,quality=quality)
 save(HERE/(folder.name+'_fields.json'),{k:v for k,v in data.items() if k!='quality'})
 return data,comp
def spatial_sample(faces,n,region,method='bilinear'):
 xa,xb,za,zb=region;x=xa+(np.arange(n)+.5)*(xb-xa)/n;z=za+(np.arange(n)+.5)*(zb-za)/n
 xx,zz=np.meshgrid(x,z);out=np.full(xx.shape,np.nan)
 A=np.array([[1,a,b,a*b] for a,b in GP])
 for f in faces:
  mask=(xx>=f['xmin'])&(xx<f['xmax'])&(zz>=f['zmin'])&(zz<f['zmax'])
  if method=='mean':out[mask]=np.mean(f['pressure']);continue
  a=2*(xx[mask]-f['xmin'])/(f['xmax']-f['xmin'])-1;b=2*(zz[mask]-f['zmin'])/(f['zmax']-f['zmin'])-1
  # Contact node I->J runs from x=max toward x=min.
  a=-a;coef=np.linalg.solve(A,f['pressure']);out[mask]=coef[0]+coef[1]*a+coef[2]*b+coef[3]*a*b
 if not np.isfinite(out).all():raise ValueError('Incomplete common ROI mapping')
 return xx,zz,out
def main():
 for row in json.loads((OLD/'DELIVERED_MANIFEST.json').read_text()):assert sha(safe(OLD,row['path']))==row['sha256']
 manifest=json.loads((OLD/'NATIVE_EVIDENCE_MANIFEST.json').read_text())
 for row in manifest:assert sha(Path(row['actual_path']))==row['sha256']
 shutil.copy2(OLD/'domain_j.py',HERE/'domain_j.py');shutil.copy2(OLD/'CORRECTED_240_CASE_REGISTRY.csv',HERE/'CORRECTED_240_CASE_REGISTRY.csv')
 output=[];complement=[];allquality=[]
 for name in ['compression_s1_fkn1','compression_s2_fkn1','compression_s3_fkn1','FTOL_absolute_0p5nm_A01','FORCE_UNITS_MN_A02','ENFORCEMENT_FKN0p5_A06']:
  d,c=process(OLD/'CORRECTED_NATIVE_CONTACT_ATTEMPTS'/name);output.append(d);complement+=c;allquality+=d['quality'];print(name,'points',len(d['points']),'energy',d['energy'],flush=True)
 writecsv('CONTACT_POINT_CORRESPONDENCE.csv',[p for d in output for p in d['points']]);writecsv('CONTACT_COMPLEMENTARITY_RESULTS.csv',complement);writecsv('DEFORMED_MESH_QUALITY.csv',allquality)
 spatial=[];regions={'FULL':[-.001,0,-.001,.001],'INTERIOR':[-.0008,-.0002,-.0005,.0005]}
 for region,limits in regions.items():
  for n in [81,161]:
   for method in ['bilinear','mean']:
    fields=[spatial_sample(d['faces'],n,limits,method)[2] for d in output[:3]]
    for i in [0,1]:
     diff=fields[i]-fields[i+1];ref=fields[i+1]
     spatial.append(dict(region=region,n=n,interpolation=method,comparison=['coarse_middle','middle_fine'][i],relative_L1=float(abs(diff).mean()/abs(ref).mean()),relative_L2=float(np.linalg.norm(diff)/np.linalg.norm(ref)),relative_Linf=float(abs(diff).max()/abs(ref).max())))
 writecsv('SPATIAL_PRESSURE_CONVERGENCE.csv',spatial)
 save(HERE/'ANALYSIS_SUMMARY.json',dict(energy=[dict(case=d['case'],**d['energy']) for d in output],force_area=[dict(case=d['case'],pressure_force_N=sum(f['force_pressure_N'] for f in d['faces']),native_force_N=sum(f['force_native_ENF_N'] for f in d['faces']),contact_area_m2=sum(f['area'] for f in d['faces']),max_force_pair_residual_N=max(f['action_reaction_residual_N'] for f in d['faces'])) for d in output],point_residual_max_m=max(abs(p['penetration_residual_m']) for d in output for p in d['points']),projection_tangent_residual_max_m=max(p['tangential_projection_residual_m'] for d in output for p in d['points']),positive_deformed_jacobians=all(q['deformed_det_min_m3']>0 for q in allquality),min_deformed_scaled_jac=min(q['deformed_scaled_jac_min'] for q in allquality),spatial=spatial))
 print('Computed native projection, spatial pressure, deformation quality and six-substep work histories')
if __name__=='__main__':main()
