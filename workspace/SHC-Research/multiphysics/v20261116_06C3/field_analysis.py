"""Full-support physical trace comparisons and conservative rectangular transfer.
Only verified planar Cartesian QUAD4 contact patches are supported. No clipping.
"""
import numpy as np
from common import *
G=1/np.sqrt(3)
GAUSS_RULES={n:np.polynomial.legendre.leggauss(n) for n in [16,32,64,128,256,512]}
def merge_edges(arrays):
 vals=np.sort(np.concatenate(arrays));groups=[]
 for v in vals:
  if not groups or v-groups[-1][-1]>1e-14:groups.append([v])
  else:groups[-1].append(v)
 out=np.array([np.mean(g) for g in groups])
 if max(max(abs(np.asarray(g)-np.mean(g))) for g in groups)>1e-14:raise ValueError('Coordinate cluster tolerance exceeded')
 return out
class Field:
 def __init__(self,data,projection=None):
  if data.get('time')!=1.:raise ValueError('Wrong native result time')
  self.data=data;self.name=data['name'];self.faces=data['faces'];self.xe=merge_edges([np.array([f[k] for f in self.faces]) for k in ['xmin','xmax']]);self.ze=merge_edges([np.array([f[k] for f in self.faces]) for k in ['zmin','zmax']]);self.grid=np.full((len(self.ze)-1,len(self.xe)-1),-1,int)
  self.bounds=np.array([[f['xmin'],f['xmax'],f['zmin'],f['zmax']] for f in self.faces]);self.p=np.array([f['pressure_Pa'] for f in self.faces]);self.status=np.array([f['status'] for f in self.faces]);self.stress=np.mean(np.array([f['native_solid_face_compression_Pa'] for f in self.faces]),axis=2)
  self.projected=np.array([projection['predicted_Gauss_pressure_Pa'][str(f['element'])] for f in self.faces]) if projection else self.p.copy()
  for i,f in enumerate(self.faces):
   if not np.isfinite(f['pressure_Pa']).all() or any(s not in [0,1,2,3] for s in f['status']):raise ValueError('Invalid native pressure/status')
   if any(s in [0,1] and p>34 for s,p in zip(f['status'],f['pressure_Pa'])):raise ValueError('Pressure on unsupported open point')
   expected=np.array([[f['xmax'],0,f['zmin']],[f['xmin'],0,f['zmin']],[f['xmin'],0,f['zmax']],[f['xmax'],0,f['zmax']]])
   if not np.allclose(f['coordinates_m'],expected,atol=1e-14,rtol=0):raise ValueError('Unsupported nonplanar/misordered quad')
   if abs((f['xmax']-f['xmin'])*(f['zmax']-f['zmin'])/f['area_m2']-1)>1e-10:raise ValueError('Unsupported nonrectangular area')
   a=np.searchsorted(self.xe,.5*(f['xmin']+f['xmax']))-1;b=np.searchsorted(self.ze,.5*(f['zmin']+f['zmax']))-1
   if self.grid[b,a]!=-1:raise ValueError('Overlapping faces')
   self.grid[b,a]=i
  if (self.grid<0).any():raise ValueError('Disconnected/hole in patch support')
  if not np.allclose([self.xe[0],self.xe[-1],self.ze[0],self.ze[-1]],[-.001,0,-.001,.001],atol=1e-14,rtol=0):raise ValueError('Full support changed')
 def owner(self,x,z):
  x=np.asarray(x);z=np.asarray(z)
  if (x<self.xe[0]-1e-15).any() or (x>self.xe[-1]+1e-15).any() or (z<self.ze[0]-1e-15).any() or (z>self.ze[-1]+1e-15).any():raise ValueError('Outside physical patch')
  i=np.clip(np.searchsorted(self.xe,x,side='right')-1,0,len(self.xe)-2);j=np.clip(np.searchsorted(self.ze,z,side='right')-1,0,len(self.ze)-2);return self.grid[j,i]
 def value(self,x,z,kind='bilinear',owner=None):
  x=np.asarray(x);z=np.asarray(z);i=self.owner(x,z) if owner is None else owner;b=self.bounds[i];a=1-2*(x-b[...,0])/(b[...,1]-b[...,0]);v=2*(z-b[...,2])/(b[...,3]-b[...,2])-1
  p=self.stress[i] if kind=='solid_stress' else self.projected[i] if kind=='projection' else self.p[i]
  if kind=='mean':return p.mean(axis=-1)
  if kind in {'nearest','status'}:
   j=np.where(v<0,np.where(a<0,0,1),np.where(a>=0,2,3));return np.take_along_axis(self.status[i] if kind=='status' else p,np.asarray(j)[...,None],axis=-1)[...,0]
  w=np.stack([(G-a)*(G-v),(a+G)*(G-v),(a+G)*(v+G),(G-a)*(v+G)],axis=-1)/(4*G*G)
  return np.sum(w*p,axis=-1)
def fields():
 out=[]
 for r in load(HERE/'NATIVE_EXPORT_MANIFEST.json'):
  if sha(HERE/r['path'])!=r['sha256']:raise ValueError('Native export corrupted')
  projected=load(HERE/'projection_fields'/(r['name']+'.json'))
  if projected['source_export_sha256']!=r['sha256']:raise ValueError('Projection bound to different native source')
  out.append(Field(load(HERE/r['path']),projected))
 return out
def grid_sample(A,n,kind):
 x,z=np.meshgrid(np.linspace(-.001,0,n,endpoint=False)+.001/(2*n),np.linspace(-.001,.001,n,endpoint=False)+.002/(2*n));return x,z,A.value(x,z,kind)
def point_norms(a,b):return dict(L1=float(abs(a-b).sum()/abs(b).sum()),L2=float(np.sqrt(np.sum((a-b)**2)/np.sum(b*b))),Linf=float(abs(a-b).max()/abs(b).max()))
def abs_bilinear(c):
 """Integral |bilinear|: analytic x, sign-split z, checked Gaussian refinement."""
 c=np.asarray(c,float);s=np.max(abs(c))
 if s==0:return 0.,0.
 c=c/s;cuts=[0.,1.]
 for a,b in [(c[0],c[2]),(c[1],c[3])]:
  if b!=a and 0 < -a/(b-a) < 1:cuts.append(float(-a/(b-a)))
 def f(t):
  a=c[0]*(1-t)+c[2]*t;b=c[1]*(1-t)+c[3]*t
  return (a*a+b*b)/(2*abs(b-a))
 cuts=sorted(set(cuts));integral=0.;error=0.
 for a,b in zip(cuts[:-1],cuts[1:]):
  mid=(a+b)/2;left=c[0]*(1-mid)+c[2]*mid;right=c[1]*(1-mid)+c[3]*mid
  if left*right>=0:
   val=lambda t:.5*(abs(c[0]*(1-t)+c[2]*t)+abs(c[1]*(1-t)+c[3]*t))
   integral+=(val(a)+val(b))*(b-a)/2
  else:
   prev=None
   for order,(gx,gw) in GAUSS_RULES.items():
    v=float(np.dot(gw,f((gx+1)*(b-a)/2+a))*(b-a)/2)
    change=abs(v-prev) if prev is not None else float('inf')
    if change<=1e-11:
     integral+=v;error+=abs(v-prev);break
    prev=v
   else:raise ArithmeticError('Absolute-bilinear Gaussian refinement not qualified '+repr(dict(corners=c.tolist(),interval=[a,b],integral=v,last_change=change,order=order)))
 return integral*s,error*s
def supermesh(A,B,kind):
 xx=[A.xe,B.xe,np.array([-.0009,-.0001])];zz=[A.ze,B.ze,np.array([-.0008,.0008])]
 if kind=='nearest':xx += [(A.xe[:-1]+A.xe[1:])/2,(B.xe[:-1]+B.xe[1:])/2];zz += [(A.ze[:-1]+A.ze[1:])/2,(B.ze[:-1]+B.ze[1:])/2]
 xe=merge_edges(xx);ze=merge_edges(zz);xl,zl=np.meshgrid(xe[:-1],ze[:-1]);dx,dz=np.meshgrid(np.diff(xe),np.diff(ze));xm=xl+dx/2;zm=zl+dz/2;area=dx*dz;oa=A.owner(xm,zm);ob=B.owner(xm,zm)
 corners_a=np.stack([A.value(xl+u*dx,zl+v*dz,kind,oa) for u,v in [(0,0),(1,0),(0,1),(1,1)]],axis=-1);corners_b=np.stack([B.value(xl+u*dx,zl+v*dz,kind,ob) for u,v in [(0,0),(1,0),(0,1),(1,1)]],axis=-1)
 diff=corners_a-corners_b;l1=[];den1=[];bound=[]
 for d,b in zip(diff.reshape(-1,4),corners_b.reshape(-1,4)):
  v,e=abs_bilinear(d);u,f=abs_bilinear(b);l1.append(v);den1.append(u);bound.append(e+f)
 l1=np.array(l1).reshape(area.shape)*area;den1=np.array(den1).reshape(area.shape)*area;l2=np.zeros_like(area);den2=np.zeros_like(area)
 for a in [-G,G]:
  for b in [-G,G]:
   pa=A.value(xm+dx*a/2,zm+dz*b/2,kind,oa);pb=B.value(xm+dx*a/2,zm+dz*b/2,kind,ob);l2+=(pa-pb)**2*area/4;den2+=pb*pb*area/4
 if abs(area.sum()-2e-6)>1e-18:raise ValueError('Supermesh lost area')
 regions=np.where(abs(zm)>.0008,'END',np.where(xm>-.0001,'FRONT',np.where(xm<-.0009,'BACK','INTERIOR')));results=[]
 for reg in ['FULL','END','FRONT','BACK','INTERIOR']:
  m=np.ones(area.shape,bool) if reg=='FULL' else regions==reg
  if den1[m].sum()<=0 or den2[m].sum()<=0 or np.max(abs(corners_b[m]))<=0:raise ValueError('Relative norm reference is zero')
  results.append(dict(region=reg,L1=float(l1[m].sum()/den1[m].sum()),L2=float(np.sqrt(l2[m].sum()/den2[m].sum())),Linf=float(np.max(abs(diff[m]))/np.max(abs(corners_b[m]))),area_fraction=float(area[m].sum()/area.sum()),L1_error_share=float(l1[m].sum()/l1.sum()) if l1.sum()>0 else 0.,squared_error_share=float(l2[m].sum()/l2.sum()) if l2.sum()>0 else 0.,integration_estimated_absolute_error=float(np.dot(np.array(bound),area.ravel())),cells=int(m.sum())))
 return results
def conservative_transfer(A,n):
 tx=np.linspace(-.001,0,n+1);tz=np.linspace(-.001,.001,n+1);xe=merge_edges([A.xe,tx]);ze=merge_edges([A.ze,tz]);x,z=np.meshgrid((xe[:-1]+xe[1:])/2,(ze[:-1]+ze[1:])/2);dx,dz=np.meshgrid(np.diff(xe),np.diff(ze));area=dx*dz;p=A.value(x,z);ix=np.clip(np.searchsorted(tx,x,side='right')-1,0,n-1);iz=np.clip(np.searchsorted(tz,z,side='right')-1,0,n-1);force=np.bincount((iz*n+ix).ravel(),weights=(p*area).ravel(),minlength=n*n);mapped=force.reshape(n,n)/(2e-6/n**2);native=sum(np.dot(f['pressure_Pa'],f['area_weights_m2']) for f in A.faces)
 return mapped,dict(case=A.name,n=n,native_Gauss_force_N=native,conservative_transferred_force_N=float(force.sum()),relative_transfer_force_error=float(abs(force.sum()/native-1)),same_full_patch_area_m2=float(area.sum()),source='NATIVE_EXPORT_MANIFEST.json; '+A.name)
def main():
 fs=fields();comparisons=[];regional=[];transfer=[];traces=[]
 for A,B in zip(fs[:-1],fs[1:]):
  label=A.name+'__'+B.name
  for kind in ['bilinear','mean','nearest','solid_stress','projection']:
   for n in [81,161]:
    _,_,a=grid_sample(A,n,kind);_,_,b=grid_sample(B,n,kind);comparisons.append(dict(comparison=label,method=kind+'_CELL_CENTER',samples=n,region='FULL',**point_norms(a,b),provenance='FROM_ACTUAL_NATIVE_EXPORTS; projected model explicitly DERIVED',source='NATIVE_EXPORT_MANIFEST.json'))
   exact=supermesh(A,B,kind)
   comparisons.append(dict(comparison=label,method=kind+'_SUPERPOSED_AREA_EXACT_L2_SUP_ADAPTIVE_L1',samples=0,region='FULL',**{k:exact[0][k] for k in ['L1','L2','Linf']},provenance='ADDITIONAL_DIAGNOSTIC_NOT_REPLACEMENT_OF_FROZEN_161_GRID',source='NATIVE_EXPORT_MANIFEST.json'))
   if kind=='bilinear':regional += [dict(comparison=label,**r,source='NATIVE_EXPORT_MANIFEST.json') for r in exact]
  for n in [81,161]:
   a,fa=conservative_transfer(A,n);b,fb=conservative_transfer(B,n);comparisons.append(dict(comparison=label,method='CONSERVATIVE_FINITE_VOLUME_MEANS',samples=n,region='FULL',**point_norms(a,b),provenance='CONSERVATIVE_MAPPING_DIAGNOSTIC_NOT_FROZEN_POINTWISE_METRIC',source='NATIVE_EXPORT_MANIFEST.json'))
 for F in fs:
  for n in [81,161]:
   _,r=conservative_transfer(F,n);_,_,point=grid_sample(F,n,'bilinear');r['point_sampled_force_N']=float(point.mean()*2e-6);r['point_sampled_force_bias_to_native']=float(r['point_sampled_force_N']/r['native_Gauss_force_N']-1);transfer.append(r)
  for trace in ['AXIAL_X_NEG0p483mm','RADIAL_Z_POS0p037mm']:
   v=np.linspace(-.001,.001,501) if trace.startswith('AXIAL') else np.linspace(-.001,0,501);x=np.full_like(v,-.000483) if trace.startswith('AXIAL') else v;z=v if trace.startswith('AXIAL') else np.full_like(v,.000037);owner=F.owner(x,z)
   pp={k:F.value(x,z,k) for k in ['bilinear','mean','nearest','solid_stress','projection','status']}
   for j in range(len(v)):traces.append(dict(case=F.name,trace=trace,x_m=x[j],z_m=z[j],pressure_bilinear_Pa=pp['bilinear'][j],pressure_element_mean_Pa=pp['mean'][j],pressure_nearest_Gauss_Pa=pp['nearest'][j],projected_operator_Pa=pp['projection'][j],native_solid_stress_mapped_Pa=pp['solid_stress'][j],analytical_affine_pressure_Pa=F.data['reference_pressure_Pa'],contact_status_nearest_native=int(pp['status'][j]),element=F.faces[owner[j]]['element'],distance_to_patch_edge_m=min(x[j]+.001,-x[j],z[j]+.001,.001-z[j]),provenance='PHYSICALLY_MATCHED_DERIVED_TRACE; raw native Gauss data unchanged',source='native_exports/'+F.name+'.json'))
 csvout('SPATIAL_PRESSURE_COMPARISON.csv',comparisons);csvout('EXACT_AREA_EDGE_CONTRIBUTIONS.csv',regional);csvout('CONTACT_FORCE_TRANSFER.csv',transfer);csvout('PRESSURE_TRACE_ANALYSIS.csv',traces)
 # Freeze checks cannot be rescued by mean/stress/reduced observables.
 frozen=next(r for r in comparisons if r['comparison']=='compression_s2_fkn1__compression_s3_fkn1' and r['method']=='bilinear_CELL_CENTER' and r['samples']==161)
 expected={'L1':.12734153200370368,'L2':.17485684245014185,'Linf':.5519863184106285}
 if max(abs(frozen[k]-v) for k,v in expected.items())>1e-12:raise ValueError('Frozen comparison not reproduced')
 save(HERE/'FIELD_ANALYSIS_SUMMARY.json',dict(frozen=frozen,max_conservative_force_relative_error=max(r['relative_transfer_force_error'] for r in transfer),contact_state_values=sorted({s for F in fs for f in F.faces for s in f['status']}),raw_native_mesh_conditions=len(fs),new_native_solves=0,trace_rows=len(traces)))
 print('Frozen norms',frozen);print('Exact area',next(r for r in regional if r['comparison']==frozen['comparison'] and r['region']=='FULL'));print('Conservative transfer max',max(r['relative_transfer_force_error'] for r in transfer))
if __name__=='__main__':main()
