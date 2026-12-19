"""Read-only native energy-schema and warning audit. Never launches a solver."""
import json,re,platform,importlib.metadata
import numpy as np
from ansys.mapdl import reader
from common import *

def main():
    energy=[];warnings=[];damping=[]
    folders=[B/'CORRECTED_NATIVE_CONTACT_ATTEMPTS'/n for n in ['compression_s1_fkn1','compression_s2_fkn1','compression_s3_fkn1']]
    folders += [HERE/'TARGETED_NATIVE_REFINEMENT/AXIAL_EDGE_COSINE_A01']
    for folder in folders:
        r=reader.read_binary(folder/'crack.rst')
        pairids=[p['contact_element'] for p in json.loads((folder/'pairing.json').read_text())]
        for i,t in enumerate(r.time_values):
            mi,mv,_=r.element_solution_data(i,'EMN');md=dict(zip(map(int,mi),mv))
            damping.append(dict(case=folder.name,time=float(t),max_saved_SDAMP=max(float(abs(md[e][159:163]).max()) for e in pairids),closed_samples=sum(int(np.sum(np.isin(md[e][:4],[2,3]))) for e in pairids),total_samples=len(pairids)*4))
            _,data,_=r.element_solution_data(i,'ENG');a=[np.asarray(v,float) for v in data if v is not None]
            lengths=sorted(set(map(len,a)))
            # ANSYS v261 binary ENG schema: positions 1..3 are VOLU,SENE,AENE.
            # AENE = hourglass energy. DENE is position 12 in the 21-entry schema.
            energy.append(dict(case=folder.name,result_index=i,time=float(t),record_lengths=str(lengths),records=len(a),summed_SENE_J=sum(v[1] for v in a)*1e6,summed_AENE_hourglass_J=sum(v[2] for v in a)*1e6,summed_KENE_J=sum(v[3] for v in a)*1e6,DENE_record_present=all(len(v)>=12 for v in a),DENE_J=sum(v[11] for v in a)*1e6 if all(len(v)>=12 for v in a) else '',provenance='DIRECT_NATIVE_ENG_RECORD_SCHEMA'))
        err=(folder/'crack.err').read_text(errors='replace');out=(folder/'solver.out').read_text(errors='replace')
        warnings.append(dict(case=folder.name,native_error_count=err.count('*** ERROR ***'),warning_message_count=err.count('*** WARNING ***'),aspect_max=max(map(float,re.findall(r'aspect ratio of\s+([\d.]+)',err)),default=None),wedge_warning='SOLID185 wedges' in err,shared_node_warning='connects both contact' in err,initial_open_warning='initially open' in err,force_reference_warning='reference FORCE CONVERGENCE' in err,iteration_penetration_warning='too much penetration' in err,CHECK_ESEL_warning='ESEL option on check' in err,stiffness_warning='too big' in err,converged_substeps=len(re.findall('SOLUTION CONVERGED AFTER',out)),final_time=float(r.time_values[-1]),minimum_pivots=re.findall(r'minimum pivot[^\n]*',out,re.I)[-8:]))
    csvout('NATIVE_ENERGY_SCHEMA_AUDIT.csv',energy);csvout('ALL_NATIVE_STABILIZATION_SAMPLES.csv',damping);save(HERE/'NATIVE_WARNING_AUDIT.json',warnings)
    save(HERE/'ENVIRONMENT.json',dict(python=platform.python_version(),platform=platform.platform(),numpy=np.__version__,packages={k:importlib.metadata.version(k) for k in ['ansys-mapdl-reader','psutil','matplotlib']},MAPDL='ANSYS Mechanical APDL 2026 R1 / executable261; native headers and execution.json',MATLAB='NOT_EXECUTED',Fluent='NOT_EXECUTED',POSIX='NOT_TESTED_NO_POSIX_RUNTIME_USED'))
    print(json.dumps(dict(energy_rows=len(energy),record_lengths=sorted(set(r['record_lengths'] for r in energy)),DENE_available=all(r['DENE_record_present'] for r in energy),warning_summary=warnings),indent=2))
if __name__=='__main__':main()
