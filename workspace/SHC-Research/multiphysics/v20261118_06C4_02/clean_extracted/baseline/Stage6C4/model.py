"""Independently defined affine 3D patch. No historical dimensions are changed."""
from common import *
import numpy as np
def build(name,n=4,k2=0,k4=0,rotate=False):
 if (k2 in [3,4] and k4==0) or k2==2 or k4 not in [0,1,2,3,4]:raise ValueError('Unsupported or unauthorized contact formulation')
 folder=HERE/'NATIVE_CONTACT_ATTEMPTS'/name;folder.mkdir(parents=True,exist_ok=False)
 L=.001;H=.001;E=3.4e9;nu=.35;p=1e6
 nodes={};index={};solids=[];surfaces=[];targets=[];forces={};bc=[];sid=0
 for body in [0,1]:
  for k in range(n+1):
   for j in range(n+1):
    for i in range(n+1):
     key=(body,i,j,k);index[key]=len(nodes)+1;nodes[index[key]]=[L*i/n,-H+H*j/n if body==0 else H*j/n,L*k/n]
  for k in range(n):
   for j in range(n):
    for i in range(n):
     conn=[index[body,i,j,k],index[body,i+1,j,k],index[body,i+1,j+1,k],index[body,i,j+1,k],index[body,i,j,k+1],index[body,i+1,j,k+1],index[body,i+1,j+1,k+1],index[body,i,j+1,k+1]]
     sid+=1;solids.append(dict(id=sid,nodes=conn,body=body))
 for k in range(n):
  for i in range(n):
   lo=[index[0,i,n,k],index[0,i,n,k+1],index[0,i+1,n,k+1],index[0,i+1,n,k]] # outward +Y
   hi=[index[1,i,0,k],index[1,i,0,k+1],index[1,i+1,0,k+1],index[1,i+1,0,k]]
   sid+=1;targets.append(dict(id=sid,nodes=list(reversed(hi))))
   sid+=1;surfaces.append(dict(id=sid,nodes=lo,upper=hi,target=sid-1,area_m2=(L/n)**2))
   for a in [index[1,i,n,k],index[1,i,n,k+1],index[1,i+1,n,k+1],index[1,i+1,n,k]]:forces[a]=forces.get(a,0)-p*(L/n)**2/4
 for k in range(n+1):
  for i in range(n+1):bc.append([index[0,i,0,k],1,0.])
 # Six compatible in-plane scalar restraints remove the independent in-plane rigid motions.
 for body,j in [(0,0),(1,n)]:bc.extend([[index[body,0,j,0],0,0.],[index[body,0,j,0],2,0.],[index[body,n,j,0],2,0.]])
 if rotate:
  # Proper 90-degree rotation about Y: x'=z,z'=-x, det=+1; no normal/load change.
  nodes={a:[v[2],v[1],-v[0]] for a,v in nodes.items()}
  bc=[[a,2 if ax==0 else 0 if ax==2 else 1,v] for a,ax,v in bc]
 lines=['! Separate force-controlled constant-pressure benchmark, native m/MN.','/CLEAR','/FILNAME,patch','/PREP7','ET,1,SOLID185','KEYOPT,1,2,0','MP,EX,1,3400','MP,PRXY,1,0.35','MP,MU,1,0','ET,2,TARGE170','ET,3,CONTA174',f'KEYOPT,3,2,{k2}',f'KEYOPT,3,4,{k4}','KEYOPT,3,5,0','KEYOPT,3,12,0','KEYOPT,3,15,1','R,1,,,1,-5e-10','MAT,1']
 lines += ['N,'+str(a)+','+','.join(f'{v:.17e}' for v in x) for a,x in nodes.items()]
 lines+=['TYPE,1']+['EN,'+str(e['id'])+','+','.join(map(str,e['nodes'])) for e in solids]
 lines+=['TYPE,2','REAL,1','TSHAP,QUAD']+['EN,'+str(e['id'])+','+','.join(map(str,e['nodes'])) for e in targets]
 lines+=['TYPE,3']+['EN,'+str(e['id'])+','+','.join(map(str,e['nodes'])) for e in surfaces]
 lines += ['D,'+str(a)+','+['UX','UY','UZ'][ax]+','+str(v) for a,ax,v in bc]
 lines += [f'F,{a},FY,{v/1e6:.17e}' for a,v in forces.items()]
 lines += ['ALLSEL,ALL','ETLIST,ALL','RLIST,ALL','CNCHECK,DETAIL','FINISH','/SOLU','ANTYPE,STATIC','NLGEOM,OFF','NROPT,FULL','EQSLV,SPARSE','OUTRES,ALL,ALL','OUTPR,VENG,ALL','AUTOTS,ON','NSUBST,5,100,1','NEQIT,50','TIME,1','SOLVE','FINISH','SAVE','/POST1','SET,LAST','PRRSOL','PRESOL,CONT','PRENERGY','FINISH','SAVE','/EXIT,NOSAVE']
 note(folder/'patch.inp','\n'.join(lines)+'\n')
 save(folder/'model.json',dict(name=name,n=n,k2=k2,k4=k4,rotated=rotate,nodes=nodes,solids=solids,faces=surfaces,targets=targets,bc=bc,force_N=forces,material=dict(E_Pa=E,nu=nu),L_m=L,H_m=H,pressure_reference_Pa=p,force_reference_N=p*L*L,native_force_to_N=1e6,reference_displacement='global rotated when applicable; no contact-normal essential constraints',source='NEW_SEPARATE_BENCHMARK_NOT_ORIGINAL_CYLINDER',input_sha256=sha(folder/'patch.inp')))
 return folder
if __name__=='__main__':
 import argparse
 a=argparse.ArgumentParser();a.add_argument('name');a.add_argument('--n',type=int,default=4);a.add_argument('--k2',type=int,default=0);a.add_argument('--k4',type=int,default=0);a.add_argument('--rotate',action='store_true');v=a.parse_args();print(build(v.name,v.n,v.k2,v.k4,v.rotate))
