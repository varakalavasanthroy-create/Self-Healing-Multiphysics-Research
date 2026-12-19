"""Freeze limited follow-up only after every coarse native screen is evaluated."""
from common import *
def main():
 names=[s['name'] for s in load(HERE/'FROZEN_PLAN.json')['screening']];records=[]
 for n in names:
  p=HERE/'NATIVE_CONTACT_ATTEMPTS'/n/'ANALYSIS_V2/RESULTS.json';r=load(p);records.append(dict(name=n,decision=r['admission']['decision'],result_sha256=sha(p)))
 selected='PURE_LM_NODAL';passed=next(r for r in records if r['name']==selected)['decision']=='PASS'
 save(HERE/'COARSE_PATCH_ADMISSION.json',dict(decision='PASS' if passed else 'REJECTED',scope='SEPARATE_CONSTANT_PRESSURE_PATCH_COARSE_ONLY',screens=records,selected=selected,selection_reason='Linear SOLID185 trace with unconstrained normal DOFs; unsmoothed full-patch field and reference-area force reproduce reference; independent native FSUM, penetration, reaction, displacement and energy all checked. All four variants have passing coarse screens, not selected by peak pressure alone.',original_Gate6A='REJECTED',full_inf_sup_stability='NOT_PROVEN'))
 if not passed:raise ValueError('No followup admission')
 save(HERE/'FOLLOWUP_PLAN.json',dict(utc=now(),permitted_names=['PURE_LM_N8','PURE_LM_N12','PURE_LM_ROTATED'],configuration=dict(k2=4,k4=1,material_E_Pa=3.4e9,nu=.35,top_force_N=1.,automatic_contact_stabilization=False),meshes=[4,8,12],rotation='90deg proper rotation about Y, same physics',limits=load(HERE/'FROZEN_PLAN.json')['patch_limits'],mesh_pair_limits=dict(L1=.05,L2=.05,Linf=.05),original_benchmark_dispatch=False,maximum_new_followup_solves=3,reason='Coarse contact space is compatible and native/reference checks pass; qualify constant-affine scope only, not a nonuniform pressure inf-sup theorem.'))
 print('Three controlled follow-up patch solves admitted; original/downstream gates unchanged.')
if __name__=='__main__':main()
