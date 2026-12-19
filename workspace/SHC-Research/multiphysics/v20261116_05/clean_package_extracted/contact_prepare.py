"""Read-only contact preparation; no contact solve or release admission."""
import json
import numpy as np
from common import HERE,ROOT,save,sha
def main():
    gate=json.loads((HERE/'FRACTURE_ADMISSION.json').read_text())
    if gate['homogeneous_benchmark']['outcome']!='PASS':raise ValueError('Homogeneous benchmark gate not passed')
    out=HERE/'CONTACT_PREPARATION';out.mkdir(exist_ok=False)
    mesh=ROOT/'multiphysics/v20261115_02/meshes/L0/mesh.npz';a=np.load(mesh);x=a['xyz'];shell=x[np.unique(a['tet'][a['material']==2])-1]
    ligament=float(shell[:,0].min()-a['tip_m'])
    rows=[]
    for mode in [2,3,4]:
        folder=ROOT/'multiphysics/v20261115_02/runs'/f'G01_C01_M{mode}'/'L0_A01'
        src=folder/'actual_aperture.npz';b=np.load(src)
        expected=str(b['source_rst_sha256']);rst=folder/'model.rst'
        assert sha(rst)==expected
        jump=b['upper_m']-b['lower_m']
        rows.append(dict(case_id=f'G01_C01_M{mode}',provenance='HISTORICAL_2GPa_CONDITIONAL_LINEAR_TRIAL_NOT_CONTACT_QUALIFIED',source_rst_sha256=sha(rst),source_aperture_sha256=sha(src),min_normal_gap_m=float(jump[:,:,1].min()),max_normal_gap_m=float(jump[:,:,1].max()),max_sliding_m=float(abs(jump[:,:,0]).max()),max_tearing_m=float(abs(jump[:,:,2]).max()),contact_pressure='MISSING',outcome='BLOCKED_INVALID_CONTACT_AND_NONCOMPARABLE_CORE_VARIANT'))
    save(out/'historical_gap_screen.json',rows)
    save(out/'workflow.json',dict(status='PREPARED_NOT_EXECUTED_OR_CONTACT_QUALIFIED',common_core_bulk_Pa=1.5e9,core_evidence='Preserved conditional1.5GPa comparison variant, not calibrated DCPD compressibility',friction='Frictionless conditional contact trial only; no fabricated target friction law',required=['Paired native crack faces and local normals','Native contact status, pressure and normal gap','Separate sliding and tearing jumps','Mesh and contact-penalty sensitivity','Reaction/energy equilibrium','Accepted homogeneous fracture extraction outside contact-loaded domains','Actual local mixity; no nominal-load-only mode proof'],native_material_provenance='Existing3.4GPa/.35 matrix and3.12GPa/.37 shell are ASSUMED_CONDITIONAL',source_mesh=str(mesh),source_mesh_sha256=sha(mesh),ligament_from_index_corrected_mesh_m=ligament,production_CFD_admitted=False))
    (out/'README.md').write_text('Only the homogeneous extraction method is admitted. This preparation does not qualify contact or create a contact solution. Historical2GPa linear shear trials have missing native contact pressures/status and cannot be merged with a1.5GPa trial. Reconstruct upper-minus-lower normal/sliding/tearing components separately; positive tangential slip is never positive hydraulic aperture. A native CONTA/TARGE formulation and penalty/mesh sensitivity remain implementation work. Conventional CINT domains must exclude loaded contact, or justify negligible contact pressure under the documented restriction. The intact approximately6um ligament still blocks capsule release.\n')
    print('Prepared contact requirements and historical native gap screens; no contact/rupture/CFD admission')
if __name__=='__main__':main()
