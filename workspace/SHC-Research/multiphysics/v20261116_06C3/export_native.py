"""Read actual saved RST/mesh/BC fields. No MAPDL process or result writes."""
import re,math
import numpy as np
from common import *
G=1/np.sqrt(3);PTS=np.array([[-G,-G],[G,-G],[G,G],[-G,G]])
def shape(a,b):return .25*np.array([(1-a)*(1-b),(1+a)*(1-b),(1+a)*(1+b),(1-a)*(1+b)])
def deriv(a,b):return .25*np.array([[-(1-b),-(1-a)],[(1-b),-(1+a)],[(1+b),(1+a)],[-(1+b),(1-a)]])
def records(r,key):
 ids,v,n=r.element_solution_data(r.nsets-1,key);return {int(i):(a,b) for i,a,b in zip(ids,v,n)}
def one(folder):
 from ansys.mapdl import reader
 p=folder/'crack.rst';digest=sha(p);r=reader.read_binary(p);i=r.nsets-1
 if float(r.time_values[i])!=1.:raise ValueError('Wrong saved time')
 X={int(n):v for n,v in zip(r.mesh.nnum,r.mesh.nodes)};un,uv=r.nodal_solution(i);U={int(n):v for n,v in zip(un,uv)}
 raw=(folder/'crack.inp').read_text();bc={}
 for n,axis,v in re.findall(r'^D,(\d+),(UX|UY|UZ),([^\r\n,]+)',raw,re.M):bc[(int(n),axis)]=float(v)
 E=float(r.materials[1]['EX'])*1e6;nu=float(r.materials[1]['NUXY']);uy=[(X[n][1],v) for (n,axis),v in bc.items() if axis=='UY' and abs(X[n][1])>1e-15];slope=sum(y*v for y,v in uy)/sum(y*y for y,v in uy)
 if not('NLGEOM,OFF' in raw and 'KEYOPT,3,2,0' in raw and 'KEYOPT,3,4,0' in raw):raise ValueError('Unreviewed contact/kinematic class')
 if re.search(r'^(?:F|SF|SFE|ACEL|BF),',raw,re.M):raise ValueError('Additional load requires reference audit')
 radius=max(np.hypot(v[0],v[1]) for v in X.values());zmin=min(v[2] for v in X.values());zmax=max(v[2] for v in X.values())
 bd=[n for n,x in X.items() if abs(np.hypot(x[0],x[1])-radius)<1e-12 or abs(x[2]-zmin)<1e-12 or abs(x[2]-zmax)<1e-12]
 missing=[(n,axis) for n in bd for axis in ['UX','UY','UZ'] if (n,axis) not in bc]
 if missing:raise ValueError('Reference affine boundary is incomplete')
 bcr=max(abs(v-(slope*X[n][1] if axis=='UY' else 0)) for (n,axis),v in bc.items())
 if bcr>1e-14 or slope>=0:raise ValueError('Reference is not uniform affine compression')
 M=E*(1-nu)/((1+nu)*(1-2*nu));p0=-slope*M
 ms=records(r,'EMS');mn=records(r,'EMN');enf=records(r,'ENF');ens=records(r,'ENS');eng=records(r,'ENG')
 solid={int(e[8]):e for e in r.mesh.elem if int(e[1])==1};by_node={}
 for e,a in solid.items():
  if int(a[0])!=1 or int(a[4])!=0:raise ValueError('Reference material/frame not homogeneous global isotropic')
  for n in set(map(int,a[10:18])):by_node.setdefault(n,set()).add(e)
 pairs=load(folder/'pairing.json');faces=[];nodes={};constraints=[]
 for pair in pairs:
  eid=pair['contact_element'];lo=pair['lower'];hi=pair['upper'];xx=np.array([X[n] for n in lo]);disp=np.array([U[b]-U[a]+X[b]-X[a] for a,b in zip(lo,hi)])
  candidates=set.intersection(*(by_node[n] for n in set(lo)));uppercandidates=set.intersection(*(by_node[n] for n in set(hi)))
  if len(candidates)!=1 or len(uppercandidates)!=1:raise ValueError('Ambiguous underlying solid')
  lowid=next(iter(candidates));upid=next(iter(uppercandidates));corners=[]
  for sid,nnodes in [(lowid,lo),(upid,hi)]:
   values,ids=ens[sid];values=np.asarray(values,float).reshape(-1,6);ids=np.asarray(ids)
   corners.append(np.array([values[ids==n].mean(axis=0) for n in nnodes])*1e6)
  pressure=np.asarray(ms[eid][0][:4],float)*1e6;kn=np.asarray(mn[eid][0][24:28],float)*1e6;penetration=np.asarray(mn[eid][0][8:12],float);status=np.asarray(mn[eid][0][:4],int)
  gp=[];weights=[];stress=[];gap=[]
  for a,b in PTS:
   N=shape(a,b);J=xx.T@deriv(a,b);av=np.cross(J[:,0],J[:,1]);w=np.linalg.norm(av)
   if av[1]<=0:raise ValueError('Reversed contact normal')
   gp.append((N@xx).tolist());weights.append(float(w));gap.append(float(N@disp[:,1]));stress.append([float(-(N@v)[1]) for v in corners])
  for a,b,x,d in zip(lo,hi,xx,disp):
   key=str(a)+':'+str(b)
   if key not in nodes:
    constrained=a==b or ((a,'UY') in bc and (b,'UY') in bc)
    nodes[key]=dict(key=key,lower=a,upper=b,x_m=float(x[0]),z_m=float(x[2]),normal_gap_m=float(d[1]),prescribed_normal_both=(a,'UY') in bc and (b,'UY') in bc,shared_global_node=a==b,constrained_gap=constrained)
  faces.append(dict(element=eid,target=pair['target_element'],lower_solid=lowid,upper_solid=upid,lower_nodes=lo,upper_nodes=hi,node_pair_keys=[str(a)+':'+str(b) for a,b in zip(lo,hi)],coordinates_m=xx.tolist(),xmin=float(xx[:,0].min()),xmax=float(xx[:,0].max()),zmin=float(xx[:,2].min()),zmax=float(xx[:,2].max()),area_m2=sum(weights),pressure_Pa=pressure.tolist(),stiffness_Pa_per_m=kn.tolist(),penetration_m=penetration.tolist(),status=status.tolist(),Gauss_coordinates_m=gp,area_weights_m2=weights,reconstructed_gap_m=gap,native_solid_face_compression_Pa=stress,native_contact_ENF_N=(np.asarray(enf[eid][0],float)*1e6).tolist(),ENS_provenance='Native element-nodal extrapolated stress, duplicate collapsed corners averaged by node ID; then Q1 evaluation on actual face. Not original stress integration-point export.'))
 volume=sum(float(eng[e][0][0]) for e in solid);energy=sum(float(eng[e][0][1]) for e in solid)*1e6
 result=dict(name=folder.name,source_RST=str(p),source_RST_sha256=digest,source_deck_sha256=sha(folder/'crack.inp'),source_pairing_sha256=sha(folder/'pairing.json'),time=1.,material=dict(E_Pa=E,nu=nu),affine_BC_slope=slope,reference_pressure_Pa=p0,reference_strain_energy_J=.5*M*slope*slope*volume,native_solid_strain_energy_J=energy,native_mesh_volume_m3=volume,affine_boundary_residual_m=bcr,all_external_boundary_DOFs_prescribed=True,solid_elements=len(solid),contact_elements=len(faces),nodes=list(nodes.values()),faces=faces,provenance='READ_ONLY_NATIVE_FIELDS_WITH_LABELLED_DERIVED_FACE_MAPPINGS')
 if sha(p)!=digest:raise ValueError('Native result changed during export')
 return result
def main():
 out=HERE/'native_exports';out.mkdir(exist_ok=False);manifest=[]
 folders=[B/'CORRECTED_NATIVE_CONTACT_ATTEMPTS'/n for n in ['compression_s1_fkn1','compression_s2_fkn1','compression_s3_fkn1']]+[C2/'TARGETED_NATIVE_REFINEMENT/AXIAL_EDGE_COSINE_A01']
 for folder in folders:
  data=one(folder);dest=out/(folder.name+'.json');save(dest,data)
  manifest.append(dict(name=folder.name,path=dest.relative_to(HERE).as_posix(),sha256=sha(dest),native_RST=data['source_RST'],native_RST_sha256=data['source_RST_sha256'],source_deck_sha256=data['source_deck_sha256'],new_solver_run=False))
  print(folder.name,data['contact_elements'],'faces; analytical pressure',data['reference_pressure_Pa'],'Pa; source fields read only',flush=True)
 save(HERE/'NATIVE_EXPORT_MANIFEST.json',manifest)
if __name__=='__main__':main()
