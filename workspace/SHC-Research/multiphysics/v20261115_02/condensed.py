"""Exact small-strain hydrostatic condensation of two native solid solves.

K_s u = f_D + b p; dV=b^T u; p=-Kf*dV/V.
u=uD+(p/P)uP, p=-(Kf/V)b^T uD/[1+(Kf/V)b^T uP/P].
The native HSFLD liquid model is checked separately for small-strain equivalence.
No condensed field is described as a single native HSFLD242 result file.
"""
import json,sys
import numpy as np
from scipy.io import loadmat
from campaign import HERE,save,sha,solve
def solid_attempt(level,kind):
 source=HERE/'runs/G01_C01_M1'/('L0_A03' if level==0 else f'L{level}_A01')
 folder=HERE/'condensed_native'/f'L{level}_{kind}_A01'
 if folder.exists():
  state=folder/'execution.json'
  if state.exists() and json.loads(state.read_text())['status']=='SOLVED_NOT_VERIFIED':return folder
  raise RuntimeError('Existing failed/unknown condensed attempt: preserve and diagnose')
 folder.mkdir(parents=True);inp=json.loads((source/'input.json').read_text());m=np.load(HERE/'meshes'/f'L{level}'/'mesh.npz')
 lines=(source/'model.inp').read_text().splitlines();start=lines.index('ESEL,S,MAT,,2');end=lines.index('ALLSEL,ALL',start);lines[start:end+1]=[]
 lines=[s for s in lines if not s.startswith(('ET,2,','TB,FLUID','TBDATA,1,','N,'+str(inp['pressure_node'])+',')) and not s.startswith('DSPOPTION')]
 lines=[('EQSLV,PCG,1e-10' if s.startswith('EQSLV,') else 'NROPT,AUTO' if s.startswith('NROPT,') else s) for s in lines]
 if kind=='pressure':
  lines=[','.join(s.split(',')[:3])+',0' if s.startswith('D,') else s for s in lines]
  keys={tuple(sorted(f)) for f in m['cavity_faces'][:,:3]};loads=[]
  for e,t in enumerate(m['tet'][:,:4]):
   for face,loc in enumerate([(0,1,2),(0,1,3),(1,2,3),(2,0,3)],1):
    if tuple(sorted(t[list(loc)])) in keys:loads.append(f'SFE,{e+1},{face},PRES,,1e5')
  assert len(loads)==len(keys);j=lines.index('SOLVE');lines[j:j]=loads
 j=lines.index('*CFOPEN,pressure,csv');end=lines.index('*CFCLOS',j);lines[j:end+1]=[]
 (folder/'model.inp').write_text('\n'.join(lines)+'\n');save(folder/'input.json',{**inp,'case_id':'G01_C01_M1','basis':kind,'basis_pressure_Pa':1e5 if kind=='pressure' else 0,'deck_sha256':sha(folder/'model.inp'),'method':'NATIVE_SOLID187_PCG_BASIS_NO_HSFLD'})
 solve(folder)
 if json.loads((folder/'execution.json').read_text())['status']!='SOLVED_NOT_VERIFIED':raise RuntimeError('Native PCG basis failed')
 return folder
def tensor_energy(m,U):
 X=m['xyz'];tet=m['tet'].astype(int)-1;energy=0.;principal=np.zeros(len(tet));dvs=np.zeros(len(tet));centroid_stress=np.zeros((len(tet),6))
 edge=[(0,1),(1,2),(2,0),(0,3),(2,3),(1,3)];q=np.full((4,4),.1381966011250105);np.fill_diagonal(q,.5854101966249685)
 def gradient(G,L):
  out=np.empty((len(G),10,3));out[:,:4]=(4*L[None,:,None]-1)*G
  for a,(i,j) in enumerate(edge,4):out[:,a]=4*(L[i]*G[:,j]+L[j]*G[:,i])
  return out
 for start in range(0,len(tet),8000):
  sl=slice(start,start+8000);ts=tet[sl];x=X[ts[:,:4]];A=np.ones((len(ts),4,4));A[:,:,1:]=x;G=np.linalg.inv(A)[:,1:,:].transpose(0,2,1)
  vol=abs(np.linalg.det((x[:,1:]-x[:,0,None]).transpose(0,2,1)))/6;dvs[sl]=vol
  E=np.where(m['material'][sl]==1,3.4e9,3.12e9);nu=np.where(m['material'][sl]==1,.35,.37);mu=E/(2*(1+nu));lam=E*nu/((1+nu)*(1-2*nu))
  for L in q:
   du=np.einsum('eai,eaj->eij',U[ts],gradient(G,L));eps=(du+du.transpose(0,2,1))/2;tr=np.trace(eps,axis1=1,axis2=2)
   energy+=float(np.sum((.5*lam*tr**2+mu*np.sum(eps**2,axis=(1,2)))*vol/4))
  du=np.einsum('eai,eaj->eij',U[ts],gradient(G,np.full(4,.25)));eps=(du+du.transpose(0,2,1))/2;tr=np.trace(eps,axis1=1,axis2=2)
  stress=2*mu[:,None,None]*eps+lam[:,None,None]*tr[:,None,None]*np.eye(3);principal[sl]=np.linalg.eigvalsh(stress)[:,-1]
  centroid_stress[sl]=stress[:,[0,1,2,0,1,0],[0,1,2,1,2,2]]
 return energy,principal,centroid_stress
def run(level):
 d=solid_attempt(level,'displacement');p=solid_attempt(level,'pressure');m=np.load(HERE/'meshes'/f'L{level}'/'mesh.npz');bulk=1.5e9;V=float(m['volume_core']);b=m['cavity_b']
 ud=np.loadtxt(d/'displacement.csv',delimiter=',',skiprows=1)[:,1:];up=np.loadtxt(p/'displacement.csv',delimiter=',',skiprows=1)[:,1:];assert ud.shape==m['xyz'].shape
 dvD=float(np.sum(b*ud));dvP=float(np.sum(b*up))/1e5;pressure=-(bulk/V)*dvD/(1+bulk/V*dvP);u=ud+pressure/1e5*up;dv=float(np.sum(b*u));closure=abs(pressure+bulk/V*dv)/max(abs(pressure),1)
 rd=np.loadtxt(d/'reactions.csv',delimiter=',',skiprows=1);rp=np.loadtxt(p/'reactions.csv',delimiter=',',skiprows=1);assert np.array_equal(rd[:,0],rp[:,0]);rf=rd[:,1:]+pressure/1e5*rp[:,1:];nodes=rd[:,0].astype(int)-1
 energy,principal,stress=tensor_energy(m,u);energy+=.5*bulk/V*dv**2;work=float(np.sum(rf*u[nodes])/2)
 out=HERE/'condensed_results'/f'L{level}_A01';out.mkdir(parents=True,exist_ok=False)
 np.savez_compressed(out/'solution.npz',u_m=u,stress_centroid_Pa=stress,source_native_pressure_rst_sha256=sha(p/'model.rst'),source_native_displacement_rst_sha256=sha(d/'model.rst'))
 ref=loadmat(HERE/'matlab'/f'L{level}_K1500000000'/'reference.mat');active=ref['active'].ravel().astype(int)-1;v=ref['U'][:-1,0].reshape(-1,3)
 pairs=m['crack_pairs'].astype(int)-1;jump=u[pairs[:,1]]-u[pairs[:,0]]
 metric={'case_id':'G01_C01_M1','level':level,'core_bulk_Pa':bulk,'method':'TWO_ACTUAL_SOLID187_PCG_BASIS_SOLVES_PLUS_SMALL_STRAIN_HYDROSTATIC_CLOSURE','core_pressure_Pa':pressure,'pressure_closure_relative_residual':closure,'energy_J':energy,'half_reaction_work_J':work,'energy_relative_error':abs(energy/work-1),'reaction_balance_normalized':float(np.linalg.norm(rf.sum(axis=0))/np.linalg.norm(abs(rf).sum(axis=0))),'COD_max_m':float(jump[:,1].max()),'shell_centroid_principal_max_Pa':float(principal[m['material']==2].max()),'MATLAB_linear_vs_native_quadratic_U_relative_L2':float(np.linalg.norm(u[active]-v)/np.linalg.norm(v)),'status':'EQUILIBRIUM_CHECKED_NOT_FRACTURE_VALIDATED'}
 if level==0:
  native=np.loadtxt(HERE/'runs/G01_C01_M1/L0_A03/displacement.csv',delimiter=',',skiprows=1)[:len(u),1:]
  metric['HSFLD242_native_displacement_equivalence_relative_L2']=float(np.linalg.norm(u-native)/np.linalg.norm(native));assert metric['HSFLD242_native_displacement_equivalence_relative_L2']<1e-4
 assert closure<1e-10 and metric['energy_relative_error']<1e-3 and metric['reaction_balance_normalized']<1e-6
 save(out/'metrics.json',metric);print(json.dumps(metric,indent=2),flush=True)
if __name__=='__main__':run(int(sys.argv[1]))
