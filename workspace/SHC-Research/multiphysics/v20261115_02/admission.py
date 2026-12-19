"""Scientific gates read preserved evidence; no numerical result rewriting."""
import json
from campaign import HERE,save,sha
def main():
 folder=HERE/'runs/G01_C01_M1/L0_A03_pressure_equivalent'
 native=(folder/'model.err').read_text(errors='replace');equiv=json.loads((folder/'equivalence.json').read_text())
 reasons=[]
 if 'two material models' in native:reasons.append('MULTIPLE_MATERIALS_IN_DOMAIN_UNSUPPORTED')
 if 'beyond the FE model' in native:reasons.append('CONTOURS_MODIFIED_AT_DOMAIN_BOUNDARY')
 if not equiv['equivalence_pass']:reasons.append('PRESSURE_EQUIVALENCE_FAILED')
 save(HERE/'FRACTURE_ADMISSION.json',{'status':'REJECTED' if reasons else 'PENDING_MESH_CONVERGENCE','reasons':reasons,'native_error_file_sha256':sha(folder/'model.err'),'raw_results_preserved':True,'raw_J_or_SIF_used_for_rupture':False,'production_expansion_authorized':False})
if __name__=='__main__':main()
