"""Independent deterministic-random-start spectral check of sparse extremes."""
from common import *
from hb import read,mapping
from analyze_native import model
import numpy as np
from scipy.sparse import diags
from scipy.sparse.linalg import eigsh
def main():
 rows=[]
 for name in ['PURE_LM_N8','PURE_LM_N12']:
  base=HERE/'NATIVE_MATRIX_EXPORTS/A02';A,_,_=read(base/(name+'.hb'));mp=mapping(base/(name+'.mapping'),A.shape[0]);m=model(name);params=load(HERE/'OPERATOR_RESULTS'/name/'MULTIPLIER_COORDINATES.json');s=np.full(A.shape[0],m['L_m']);E=m['material']['E_Pa']/1e6
  for r in params:s[r['matrix_equation']-1]=E/r['pressure_scale_MN_per_m3']
  A=(diags(s)@A@diags(s)/(E*m['L_m']**3)).tocsc();v=np.random.default_rng(60642).normal(size=A.shape[0]);v/=np.linalg.norm(v)
  hi,Vi=eigsh(A,k=1,which='LA',v0=v,ncv=64,tol=1e-10,maxiter=600);lo,Vo=eigsh(A,k=1,which='SA',v0=v,ncv=64,tol=1e-10,maxiter=600);near,Vn=eigsh(A,k=1,sigma=0,which='LM',v0=v,ncv=32,tol=1e-10,maxiter=600);mx=max(abs(hi[0]),abs(lo[0]));mn=abs(near[0]);rabs=max(np.linalg.norm(A@V[:,0]-z[0]*V[:,0]) for z,V in [(hi,Vi),(lo,Vo),(near,Vn)]);condition=mx/mn;old=load(HERE/'OPERATOR_RESULTS'/name/'RESULTS.json')['dimensionless_spectral_condition'];delta=abs(condition/old-1)
  if delta>1e-6 or rabs/mx>1e-8:raise ValueError('Independent spectral recheck discrepancy')
  rows.append(dict(name=name,seed=60642,condition_recheck=float(condition),previous_condition=old,relative_difference=float(delta),eigenpair_max_absolute_residual=float(rabs),eigenpair_max_relative_residual=float(rabs/mx),conservative_relative_condition_uncertainty_from_eigenpair_residual=float(rabs/mn+rabs/mx),scope='Numerical residual bound conditional on reported extremal Ritz values; no physical prediction interval',thresholds_changed=False))
 save(HERE/'INDEPENDENT_SPECTRAL_RECHECK.json',rows);print(json.dumps(rows))
if __name__=='__main__':main()
