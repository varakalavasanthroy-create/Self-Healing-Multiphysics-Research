"""Full patch mesh-aware comparison; no fixed grid can hide boundary layers."""
from common import *
import numpy as np
from evaluate import shape2,norms
def loadfield(n):return load(HERE/'NATIVE_CONTACT_ATTEMPTS'/n/'ANALYSIS_V2/NATIVE_FIELDS.json')
def value(field,x,z):
 for f in field['faces']:
  xyz=np.array(f['coordinates_m']);xmin,xmax=xyz[:,0].min(),xyz[:,0].max();zmin,zmax=xyz[:,2].min(),xyz[:,2].max()
  if xmin-1e-15<=x<=xmax+1e-15 and zmin-1e-15<=z<=zmax+1e-15:
   # Corner order is (xmin,zmin),(xmin,zmax),(xmax,zmax),(xmax,zmin).
   a=2*(z-zmin)/(zmax-zmin)-1;b=2*(x-xmin)/(xmax-xmin)-1
   return float(shape2(a,b)@np.array(f['reconstructed_Q1_corner_pressure_Pa']))
 raise ValueError('Outside complete physical support')
def compare(a,b):
 def edges(f,j):return sorted({round(v[j],15) for face in f['faces'] for v in face['coordinates_m']})
 x=sorted(set(edges(a,0)+edges(b,0)));z=sorted(set(edges(a,2)+edges(b,2)));tot1=tot2=den1=den2=0.;mx=denmax=0.;points,weights=np.polynomial.legendre.leggauss(4)
 for x0,x1 in zip(x,x[1:]):
  for z0,z1 in zip(z,z[1:]):
   # Exact bilinear sup attained at vertices of each physical supermesh cell.
   for xx,zz in [(x0,z0),(x1,z0),(x0,z1),(x1,z1)]:
    va=value(a,xx,zz);vb=value(b,xx,zz);mx=max(mx,abs(va-vb));denmax=max(denmax,abs(vb))
   for s,ws in zip(points,weights):
    for t,wt in zip(points,weights):
     xx=(x0+x1)/2+s*(x1-x0)/2;zz=(z0+z1)/2+t*(z1-z0)/2;va=value(a,xx,zz);vb=value(b,xx,zz);w=ws*wt*(x1-x0)*(z1-z0)/4
     tot1+=w*abs(va-vb);tot2+=w*(va-vb)**2;den1+=w*abs(vb);den2+=w*vb**2
 return dict(coarse=a['result']['name'],fine=b['result']['name'],L1=tot1/den1,L2=float(np.sqrt(tot2/den2)),Linf=mx/denmax,complete_physical_area_m2=(x[-1]-x[0])*(z[-1]-z[0]),supermesh_cells=(len(x)-1)*(len(z)-1),extrema='All supermesh vertices; unsmoothed element Q1 values, not fixed samples',status='PASS' if max(tot1/den1,np.sqrt(tot2/den2),mx/denmax)<=.05 else 'REJECTED')
def main():
 names=['PURE_LM_NODAL','PURE_LM_N8','PURE_LM_N12'];fields=[loadfield(n) for n in names];rows=[compare(a,b) for a,b in zip(fields,fields[1:])];csvout(HERE/'FULL_PATCH_PRESSURE_CONVERGENCE.csv',rows)
 rot=loadfield('PURE_LM_ROTATED')['result'];base=fields[0]['result']
 orientation=dict(native_pressure_range_difference_Pa=max(abs(rot['native_pressure_min_Pa']-base['native_pressure_min_Pa']),abs(rot['native_pressure_max_Pa']-base['native_pressure_max_Pa'])),contact_force_difference_N=abs(rot['native_contact_force_N']-base['native_contact_force_N']),scope='Actual 90deg Y rotation, not contact-side swap or arbitrary curved geometry')
 decision='PASS' if all(f['result']['admission']['decision']=='PASS' for f in fields) and rot['admission']['decision']=='PASS' and all(r['status']=='PASS' for r in rows) else 'REJECTED'
 save(HERE/'PATCH_QUALIFICATION.json',dict(decision=decision,scope='CONSTANT_AFFINE_FLAT_FULL_CONTACT_ON_MATCHED_LINEAR_HEX_MESHES_ONLY',meshes=[4,8,12],reference_pressure_Pa=1e6,full_patch_convergence=rows,orientation=orientation,unsmoothed_native_fields=True,pressure_space_stability='CONDITIONAL; three reconstructed finite-mesh beta values decrease; no asymptotic/nonuniform/general inf-sup proof',native_full_system_condition='BLOCKED_READER_ACCESS_VIOLATION',original_Gate6A='REJECTED',capsule_admission=False))
 print(json.dumps(rows));print('Separate patch qualification',decision,'original Gate6A REJECTED')
if __name__=='__main__':main()
