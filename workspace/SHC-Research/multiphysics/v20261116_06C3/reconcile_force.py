"""Independent actual-native elemental ENF accounting and field-transfer check."""
import numpy as np
from common import *
from export_native import PTS,shape,deriv
def main():
 totals=[];elements=[]
 for item in load(HERE/'NATIVE_EXPORT_MANIFEST.json'):
  d=load(HERE/item['path']);pressure=merged=shared=restored=0.;maxres=action=0.
  for f in d['faces']:
   X=np.array(f['coordinates_m']);pred=np.zeros((4,3));force=np.zeros(3)
   for p,(a,b) in zip(f['pressure_Pa'],PTS):
    J=X.T@deriv(a,b);av=np.cross(J[:,0],J[:,1]);force+=p*av;pred-=shape(a,b)[:,None]*p*av
   mask=np.array([n in f['upper_nodes'] for n in f['lower_nodes']]);native=np.array(f['native_contact_ENF_N']).reshape(-1,3);cancel=float(-pred[mask,1].sum());modified=pred.copy();modified[mask]=0
   pressure+=force[1];merged+=-native[:4,1].sum();shared+=cancel;res=float(np.max(abs(native[:4]-modified)));pair=float(np.linalg.norm(native.sum(axis=0)));maxres=max(maxres,res);action=max(action,pair)
   elements.append(dict(case=d['name'],element=f['element'],raw_pressure_integral_Fy_N=float(force[1]),native_merged_side_Fy_N=float(-native[:4,1].sum()),derived_shared_DOF_cancellation_N=cancel,nodal_vector_residual_N=res,paired_native_action_reaction_residual_N=pair,source=item['path']))
  restored=merged+shared;totals.append(dict(case=d['name'],native_Gauss_pressure_integral_N=pressure,native_merged_contact_side_N=float(merged),derived_shared_cancellation_N=float(shared),derived_restored_one_sided_N=float(restored),accounting_relative_error=float(abs(restored/pressure-1)),max_native_nodal_force_residual_N=maxres,max_native_pair_residual_N=action,analytical_affine_contact_force_N=d['reference_pressure_Pa']*2e-6,provenance='Native ENF plus labelled derived shared-DOF restoration; not a new native unmerged-force export',source=item['path']))
 csvout('CONTACT_FORCE_ACCOUNTING.csv',totals);csvout('CONTACT_FORCE_ELEMENT_ACCOUNTING.csv',elements);print(totals)
if __name__=='__main__':main()
