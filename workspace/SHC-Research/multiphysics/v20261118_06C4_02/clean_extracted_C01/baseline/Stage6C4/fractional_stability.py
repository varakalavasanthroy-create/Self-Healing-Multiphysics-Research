"""Additional trace-dual norm diagnostic, no fitted Schur norm or native solve."""
from common import *
from constraint_analysis import mixed
import numpy as np
from scipy.linalg import eigh,solve
def main():
 rows=[]
 for n in [2,3,4]:
  model=load(HERE/f'NATIVE_CONTACT_ATTEMPTS/OPERATOR_ONLY_N{n}/model.json');s,d=mixed(model,True);Mp=d['Mp'];Sp=d['Sp'];H=d['H'];C=d['C'];lam,V=eigh(Sp,Mp)
  if min(lam)<-1e-9:raise ValueError('Invalid surface Laplacian')
  lam=np.maximum(lam,0.);Qminus=Mp@(V*(1+lam)**(-.5))@V.T@Mp
  evals=eigh(C@solve(H,C.T,assume_a='pos'),Qminus,eigvals_only=True)
  rows.append(dict(n=n,H1_L2_pressure_beta=s['H1_mass_normalized_beta'],H1_spectral_Hminus_half_beta=float(np.sqrt(evals[0])),spectral_Hminus_half_max_beta=float(np.sqrt(evals[-1])),surface_Laplacian_min_eigenvalue=float(min(lam)),surface_Laplacian_max_eigenvalue=float(max(lam)),pressure_norm='Independent Neumann spectral (I+Laplacian)^(-1/2) on unit flat patch',native_operator=False,proof_of_mesh_independent_bound=False))
 csvout(HERE/'FRACTIONAL_MULTIPLIER_STABILITY.csv',rows)
 save(HERE/'FRACTIONAL_MULTIPLIER_STABILITY.json',rows)
 note(HERE/'STABILITY_NORM_ADDENDUM.md','Execution '+HERE.name+'; '+now()+'''\n\nThe earlier H1/L2-pressure indicator in CONTACT_PRESSURE_SPACE_RANK.csv is an algebraic finite-mesh diagnostic. L2 pressure is a stronger multiplier norm than the natural trace dual H^-1/2; its decreasing beta must not be interpreted as proof of an unstable contact method.\n\nA second independently assembled surface-Laplacian norm is evaluated here. For Sp V=Mp V Lambda,V^T Mp V=I, define Qminus=Mp V (I+Lambda)^(-1/2) V^T Mp. After x/L,u/L,lambda/E scaling, beta^2=lambda_min(C H^-1 C^T,Qminus). Sp is assembled from tangential derivatives on the actual flat mesh, with natural Neumann edges. It is not fitted from the contact Schur complement, so this comparison is not tautologically beta1. This finite spectral norm approximates a trace-dual norm; it does not prove equivalence for arbitrary nonmatching/curved/open contact spaces.\n\n'''+ '\n'.join(f"n{r['n']}: H1/L2 beta={r['H1_L2_pressure_beta']:.9f}; H1/spectral-Hminus-half beta={r['H1_spectral_Hminus_half_beta']:.9f}." for r in rows)+'''\n\nThe appropriate spectral indicator has now been calculated, not guessed. Neither finite sequence establishes native inf-sup stability, native multiplier uniqueness or a uniform theorem. Pressure-space stability remains CONDITIONAL and original Gate6A REJECTED. Source: fractional_stability.py and operator model hashes in delivered manifest. No native input, reference or threshold changed.\n''')
 print(json.dumps(rows))
if __name__=='__main__':main()
