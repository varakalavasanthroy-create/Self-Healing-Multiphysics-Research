"""One controlled axial-edge refinement diagnostic. No case campaign."""
import json,re,math,shutil
from common import *
def main():
 src=B/'CORRECTED_NATIVE_CONTACT_ATTEMPTS/compression_s3_fkn1';out=HERE/'TARGETED_NATIVE_REFINEMENT/AXIAL_EDGE_COSINE_A01';out.mkdir(parents=True,exist_ok=False)
 plan=dict(before_native_solve=True,diagnosis='END band20%area carries49.87%middle-fine squared error; measured shared-node force cancellation is separately reconciled',only_numerical_change='Axial z planes from uniform12cells to cosine-graded12cells. Radial24 and angular72 cells unchanged; same20736solid elements.',physical_geometry='Cylinder radius1mm,depth2mm; same crack/ligament/node pairing; endpoints fixed +/-1mm',loads='Same physical affine uy=-0.001y; uX=uZ0 on original boundary surfaces; node groups unchanged',materials='E3400MN/m2,nu.35; force unitMN, lengthm',contact='FKN1,FTOLN absolute0.5nm,AugmentedLagrangian,Gauss detection,NLGEOM OFF unchanged',expected_edge_dz_m=.001*(1-math.cos(math.pi/12)),original_dz_m=.002/12,expected_max_center_dz_m=.001*math.sin(math.pi/12),quality_tradeoff='End layer axial resolution improves4.89x; center layers lengthen1.55x and aspect warnings may worsen. No claim of global quality improvement; positive Jacobians/native solve required.',resources='2CPU,1024MBstartup,8GBfreeRAM,shared lock,noexistingheavyprocess,180s own-child deadline without termination',comparisons='Original full patch 81/161 grids and both means/bilinear methods. L1/L2/Linf<=0.05 unchanged; no claim one revised mesh proves convergence.',stop_rule='Invalid Jacobian or nativeerror/deadline ->stop. A nonconverged full-patch field remains REJECTED; no unplanned follow-on sweep.',frozen_criteria_sha256=sha(HERE/'FROZEN_STAGE6C_CRITERIA.json'))
 save(out/'PLAN.json',plan)
 (HERE/'CONTACT_EDGE_MESH_DESIGN.md').write_text('# Targeted axial-edge diagnostic\n\n'+json.dumps(plan,indent=2)+'\n\nAll radial/contact-patch boundaries remain in the comparison. The crack-front shared nodes are retained. This trial tests end-layer resolution, not a contact singularity or different geometry.\n')
 text=(src/'crack.inp').read_text();lines=[];changed=0
 for line in text.splitlines():
  if line.startswith('N,'):
   q=line.split(',');z=float(q[4]);znew=-.001*math.cos(math.pi*(z+.001)/.002);q[4]=f'{znew:.16e}';line=','.join(q);changed+=1
  lines.append(line)
 (out/'crack.inp').write_text('\n'.join(lines)+'\n');shutil.copy2(src/'pairing.json',out/'pairing.json')
 save(out/'INPUT_MANIFEST.json',dict(parent_deck=str(src/'crack.inp'),parent_deck_sha256=sha(src/'crack.inp'),actual_deck_sha256=sha(out/'crack.inp'),changed_node_z_records=changed,altered_parameters=['nodal_z_positions_only'],native_solve=True,physical_input_units='MN,m'))
 from native_driver import solve
 solve(out);print('Single targeted axial-edge solve completed; unqualified until independent assessment')
if __name__=='__main__':main()
