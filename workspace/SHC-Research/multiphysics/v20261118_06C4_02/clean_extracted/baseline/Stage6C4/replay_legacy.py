"""Self-contained replay of constrained-trace projection from copied native fields."""
import os
os.environ.setdefault('OPENBLAS_NUM_THREADS','2');os.environ.setdefault('OMP_NUM_THREADS','2')
from common import *
import numpy as np
from constraint_analysis import shape2,G
def reproduce(data):
 free=[n['key'] for n in data['nodes'] if not n['constrained_gap']];index={n:i for i,n in enumerate(free)};B=np.zeros((4*len(data['faces']),len(free)));w=[];k=[];p=[]
 for face in data['faces']:
  for j,(a,b) in enumerate([(-G,-G),(G,-G),(G,G),(-G,G)]):
   row=len(w)
   for node,N in zip(face['node_pair_keys'],shape2(a,b)):
    if node in index:B[row,index[node]]+=N
   w.append(face['area_weights_m2'][j]);k.append(face['stiffness_Pa_per_m'][j]);p.append(face['pressure_Pa'][j])
 w=np.array(w);k=np.array(k);p=np.array(p);k/=np.median(k);p0=data['reference_pressure_Pa'];M=B.T@((w*k)[:,None]*B);rhs=B.T@(w*p0);pred=k*(B@np.linalg.solve(M,rhs))
 return float(np.sqrt(np.sum(w*(p-pred)**2)/np.sum(w*pred**2)))
def verify():
 prior={r['case']:r['native_pressure_vs_projection_relative_area_L2'] for r in load(HERE/'REPRODUCED_STAGE6C3_OPERATOR.json')}
 for p in (HERE/'baseline/Stage6C3/native_exports').glob('*.json'):
  d=load(p);ans=reproduce(d)
  # Original denominator is projection field in both implementations.
  if abs(ans-prior[d['name']])>1e-11:raise ValueError('Legacy projection replay discrepancy')
 return dict(native_conditions=4,maximum_relative_area_L2=max(prior.values()),source='Copied actual native fields; no analytical stress substituted')
if __name__=='__main__':print(json.dumps(verify()))
