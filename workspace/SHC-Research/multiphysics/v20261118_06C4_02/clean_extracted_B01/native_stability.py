"""Finite trace-norm diagnostics from actual native bulk/contact tangent blocks.
Independent consistent mass and surface Laplacian define the norm; no fitted
Schur norm, native solve, uniform stability theorem or physical admission.
"""
from common import *
from hb import read,mapping
from analyze_native import model
import numpy as np
from scipy.sparse import coo_matrix,diags
from scipy.sparse.linalg import splu
from scipy.linalg import eigh
S3=np.array([[-1,-1,-1],[1,-1,-1],[1,1,-1],[-1,1,-1],[-1,-1,1],[1,-1,1],[1,1,1],[-1,1,1]])
def mass_local(volume):return volume/216*np.prod(np.where(S3[:,None,:]==S3[None,:,:],2.,1.),axis=2)
def one(name):
 res=load(HERE/'OPERATOR_RESULTS'/name/'RESULTS.json');batch=res['batch'];A,_,_=read(HERE/'NATIVE_MATRIX_EXPORTS'/batch/(name+'.hb'));mp=mapping(HERE/'NATIVE_MATRIX_EXPORTS'/batch/(name+'.mapping'),A.shape[0]);m=model(name);nmax=max(map(int,m['nodes']));phys=[i for i,n,a in mp if n<=nmax];mult=[i for i,n,a in mp if n>nmax];idx={(mp[i][1],mp[i][2]):j for j,i in enumerate(phys)};params=load(HERE/'OPERATOR_RESULTS'/name/'MULTIPLIER_COORDINATES.json');L=m['L_m'];E=m['material']['E_Pa']/1e6;sg=np.array([E/r['pressure_scale_MN_per_m3'] for r in params]);K=A[phys,:][:,phys]/(E*L);C=diags(sg)@A[mult,:][:,phys]/(E*L**2)
 # Geometry-based consistent vector mass, independent of native stiffness.
 rows=[];cols=[];values=[]
 for elem in m['solids']:
  Me=mass_local(1/m['n']**3)
  for i,a in enumerate(elem['nodes']):
   for j,b in enumerate(elem['nodes']):
    for axis in range(3):
     if (a,axis) in idx and (b,axis) in idx:rows.append(idx[a,axis]);cols.append(idx[b,axis]);values.append(Me[i,j])
 H=(K+coo_matrix((values,(rows,cols)),shape=K.shape).tocsc()).tocsc();lu=splu(H,permc_spec='MMD_AT_PLUS_A',diag_pivot_thresh=0.,options={'SymmetricMode':True});D=lu.U.diagonal();remainder=lu.U-diags(D)@lu.L.T
 factor_res=float(np.linalg.norm(remainder.data)/np.linalg.norm(lu.U.data))
 if not np.array_equal(lu.perm_r,lu.perm_c) or min(D)<=0 or factor_res>1e-10:raise ValueError('H1 norm SPD factorization not established')
 pi={p['lower_physical_node']:i for i,p in enumerate(params)};Mp=np.zeros((len(pi),len(pi)));Sp=np.zeros_like(Mp);G=1/np.sqrt(3)
 for face in m['faces']:
  ii=[pi[a] for a in face['nodes']];xx=np.array([m['nodes'][str(a)] for a in face['nodes']])/L
  for a in [-G,G]:
   for b in [-G,G]:
    N=.25*np.array([(1-a)*(1-b),(1+a)*(1-b),(1+a)*(1+b),(1-a)*(1+b)]);d=.25*np.array([[-(1-b),-(1-a)],[(1-b),-(1+a)],[(1+b),(1+a)],[-(1+b),(1-a)]]);J=xx.T@d;w=np.linalg.norm(np.cross(J[:,0],J[:,1]));Mp[np.ix_(ii,ii)]+=np.outer(N,N)*w;Sp[np.ix_(ii,ii)]+=d@np.linalg.inv(J.T@J)@d.T*w
 lam,V=eigh(Sp,Mp);Q=Mp@(V*(1+np.maximum(lam,0))**(-.5))@V.T@Mp;C=C.tocsc();S=np.asarray(C@lu.solve(C.T.toarray()));ev=eigh((S+S.T)/2,Q,eigvals_only=True)
 result=dict(name=name,n=m['n'],native_pressure_constraints=len(mult),H_SPD_LDL_residual=factor_res,H_SPD_min_pivot=float(min(D)),trace_dual_beta_min=float(np.sqrt(ev[0])),trace_dual_beta_max=float(np.sqrt(ev[-1])),surface_laplacian_max=float(max(lam)),source_native_matrix_sha256=sha(HERE/'NATIVE_MATRIX_EXPORTS'/batch/(name+'.hb')),source_conversion_sha256=sha(HERE/'OPERATOR_RESULTS'/name/'MULTIPLIER_COORDINATES.json'),norm='H=native_Kuu/(E L)+consistent_vector_mass/L^3; Qminus independent spectral surface Laplacian norm on piecewise Q1 reported-pressure coefficient field',scope='FINITE_NORM_DIAGNOSTIC_FROM_NATIVE_REDUCED_BLOCKS_AND_DERIVED_VARIABLE_CHANGE',native_multiplier_continuum_basis_identity='NOT_PROVEN; coefficient pressure mapping checked only on saved constant-pressure states',mesh_independent_inf_sup_proof=False,Gate6A='REJECTED')
 print(json.dumps(result),flush=True);return result
def main():
 rows=[one(n) for n in ['PURE_LM_NODAL','PURE_LM_N8','PURE_LM_N12']];save(HERE/'NATIVE_BLOCK_STABILITY_DIAGNOSTICS.json',rows);csvout(HERE/'NATIVE_BLOCK_STABILITY_DIAGNOSTICS.csv',rows)
if __name__=='__main__':main()
