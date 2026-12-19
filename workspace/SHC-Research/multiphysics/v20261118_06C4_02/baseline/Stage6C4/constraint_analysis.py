"""Independent Q1 displacement/Q1 pressure weak-contact operator, SI scaling.
Not a recovered native tangent, dual multiplier operator or inf-sup theorem.
"""
import os
os.environ.setdefault('OPENBLAS_NUM_THREADS','2');os.environ.setdefault('OMP_NUM_THREADS','2')
from common import *
import numpy as np
from scipy.linalg import eigh
from model import build
SGN=np.array([[-1,-1,-1],[1,-1,-1],[1,1,-1],[-1,1,-1],[-1,-1,1],[1,-1,1],[1,1,1],[-1,1,1]])
G=1/np.sqrt(3)
def shape3(q):
 q=np.asarray(q);a=1+SGN*q
 N=np.prod(a,axis=1)/8
 d=np.array([SGN[:,j]*np.prod(a[:,[k for k in range(3) if k!=j]],axis=1)/8 for j in range(3)]).T
 return N,d
def shape2(a,b):return .25*np.array([(1-a)*(1-b),(1+a)*(1-b),(1+a)*(1+b),(1-a)*(1+b)])
def elasticity(nu):
 mu=1/(2*(1+nu));la=nu/((1+nu)*(1-2*nu));D=np.zeros((6,6));D[:3,:3]=la;D[:3,:3]+=2*mu*np.eye(3);D[3:,3:]=mu*np.eye(3);return D
def mixed(model,return_details=False):
 X={int(k):np.array(v)/model['L_m'] for k,v in model['nodes'].items()};nd=3*len(X);K=np.zeros((nd,nd));M=np.zeros_like(K);D=elasticity(model['material']['nu']);jmin=1.
 for e in model['solids']:
  ids=np.array(e['nodes']);xx=np.array([X[a] for a in ids]);ke=np.zeros((24,24));me=np.zeros_like(ke)
  for a in [-G,G]:
   for b in [-G,G]:
    for c in [-G,G]:
     N,d=shape3([a,b,c]);J=xx.T@d;det=np.linalg.det(J)
     if det<=0:raise ValueError('Inverted element')
     jmin=min(jmin,det/np.prod(np.linalg.norm(J,axis=0)));g=d@np.linalg.inv(J);B=np.zeros((6,24))
     for i,(gx,gy,gz) in enumerate(g):B[:,3*i:3*i+3]=[[gx,0,0],[0,gy,0],[0,0,gz],[gy,gx,0],[0,gz,gy],[gz,0,gx]]
     ke+=B.T@D@B*det;me+=np.kron(np.outer(N,N),np.eye(3))*det
  dof=((ids[:,None]-1)*3+np.arange(3)).ravel();K[np.ix_(dof,dof)]+=ke;M[np.ix_(dof,dof)]+=me
 constrained={3*(a-1)+axis for a,axis,v in model['bc']};free=np.array([i for i in range(nd) if i not in constrained]);lookup={d:i for i,d in enumerate(free)}
 pnodes=sorted({a for f in model['faces'] for a in f['nodes']});pi={a:i for i,a in enumerate(pnodes)};C=np.zeros((len(pnodes),len(free)));Mp=np.zeros((len(pnodes),len(pnodes)));Sp=np.zeros_like(Mp);sample=[];ws=[]
 for f in model['faces']:
  ii=[pi[a] for a in f['nodes']];area=f['area_m2']/model['L_m']**2
  for a,b in [(-G,-G),(G,-G),(G,G),(-G,G)]:
   N=shape2(a,b);w=area/4;Mp[np.ix_(ii,ii)]+=np.outer(N,N)*w;gap=np.zeros(len(free))
   d=.25*np.array([[-(1-b),-(1-a)],[(1-b),-(1+a)],[(1+b),(1+a)],[-(1+b),(1-a)]])
   xx=np.array([X[n] for n in f['nodes']]);J=xx.T@d
   Sp[np.ix_(ii,ii)]+=d@np.linalg.inv(J.T@J)@d.T*w
   for lo,hi,v in zip(f['nodes'],f['upper'],N):
    for node,sgn in [(lo,-1),(hi,1)]:
     d=3*(node-1)+1
     if d not in lookup:raise ValueError('Patch interface normal DOF is constrained')
     gap[lookup[d]]+=sgn*v
   C[ii,:]+=N[:,None]*gap[None,:]*w;sample.append(N@np.ones(4));ws.append(w)
 Kr=K[np.ix_(free,free)];Mr=M[np.ix_(free,free)];H=Kr+Mr
 he,hv=eigh(H);pe,pv=eigh(Mp)
 if he[0]<=0 or pe[0]<=0:raise ValueError('Invalid norm matrix')
 Hi=(hv/he)@hv.T;Pm=(pv/np.sqrt(pe))@pv.T;S=Pm@C@Hi@C.T@Pm;se=eigh(S,eigvals_only=True);sv=np.linalg.svd(C,compute_uv=False);ke=eigh(Kr,eigvals_only=True)
 A=np.block([[Kr,C.T],[C,np.zeros((len(pnodes),len(pnodes)))]])
 ae=eigh(A,eigvals_only=True);abs_e=np.abs(ae);tol=1e-10*max(abs_e)
 result=dict(n=model['n'],free_structural_DOFs=len(free),pressure_Q1_DOFs=len(pnodes),constraint_rank=int(sum(sv>sv[0]*1e-11)),redundant_multiplier_modes=len(pnodes)-int(sum(sv>sv[0]*1e-11)),free_K_rigid_modes=int(sum(abs(ke)<max(ke)*1e-10)),mixed_rank=int(sum(abs_e>tol)),mixed_dimension=len(ae),dimensionless_mixed_spectral_condition=float(max(abs_e)/min(abs_e)),H1_mass_normalized_beta=float(np.sqrt(max(0,se[0]))),max_beta=float(np.sqrt(se[-1])),constant_trace_residual=float(max(abs(np.array(sample)-1))),min_scaled_Jacobian=float(jmin),provenance='INDEPENDENT_STANDARD_Q1_WEAK_CONTACT_RECONSTRUCTION; not native enhanced/contact tangent; beta finite-mesh diagnostic only')
 if return_details:return result,dict(H=H,C=C,Mp=Mp,Sp=Sp)
 return result
def historical():
 sys.path.insert(0,str(PRIOR));from projection_diagnostic import operator
 rows=[]
 for m in load(PRIOR/'NATIVE_EXPORT_MANIFEST.json'):
  d=load(PRIOR/m['path']);s,p,t=operator(d,True);alln=len(d['nodes']);s['nodal_multiplier_count']=alln;s['nodal_multiplier_unidentifiable_boundary_modes']=alln-s['free_normal_gap_nodes'];rows.append(s)
 save(HERE/'REPRODUCED_STAGE6C3_OPERATOR.json',rows)
 print('Stage6C3 native-projection max area-L2 error %',100*max(s['native_pressure_vs_projection_relative_area_L2'] for s in rows))
 return rows
def main():
 historical();rows=[]
 for n in [2,3,4]:
  path=HERE/'CONSTANT_PRESSURE_PATCH_TEST'/f'operator_n{n}.json'
  # Generate an independent mathematical model without launching any native solver.
  folder=build(f'OPERATOR_ONLY_N{n}',n,0,0);m=load(folder/'model.json');r=mixed(m);save(path,r);rows.append(r);print(json.dumps(r),flush=True)
 csvout(HERE/'CONTACT_PRESSURE_SPACE_RANK.csv',rows)
if __name__=='__main__':main()
