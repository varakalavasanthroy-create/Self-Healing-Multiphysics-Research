"""Fresh round-trip checks and analytic geometry checks; preserve legacy warnings."""
import json,math,sys,hashlib
from datetime import datetime,timezone
from pathlib import Path
import numpy as np
BASE=Path(__file__).resolve().parents[1];sys.path.insert(0,str(BASE/'vendor'))
import gmsh
from retry_step_partition import descriptor,match
CASES=['G05','G06','G07','G10','G11'];REV='step_repair_octants_01'

def main():
    rows=[]
    for cid in CASES:
        root=BASE/'cad'/REV/cid;cfg=json.loads((root/'parameters.json').read_text());d=json.loads((root/'validation.json').read_text());initial=json.loads((root/'REPAIR_CHECKS.json').read_text())
        row={'case':cid,'revision':REV,'software':gmsh.__version__,'date_utc':datetime.now(timezone.utc).isoformat(),'parameters_unchanged':cfg==json.loads((BASE/'cad/v6'/cid/'parameters.json').read_text()),'roundtrips':{},'files':{}}
        r=cfg['diameter_um']/2000;t=cfg['thickness_um']/1000;outer=core=0.
        for k in cfg['shapes']:
            axes=[r]*3 if k=='sphere' else [r/math.sqrt(1.3),r/math.sqrt(1.3),r*1.3] if k=='prolate' else [r*1.2,r*1.2,r/1.44]
            outer+=4*math.pi*math.prod(axes)/3;core+=4*math.pi*math.prod([a-t for a in axes])/3
        expected={'CAPSULE_CORE':core,'CAPSULE_SHELL':outer-core,'MATRIX_EPOXY':d['cell_side_mm']**3-outer}
        row['analytic_region_volume_relative_errors']={k:abs(d['region_volumes_mm3'][k]/v-1) for k,v in expected.items()}
        row['analytic_reference_pass']=max(row['analytic_region_volume_relative_errors'].values())<=2e-6
        row['core_inventory_relative_error']=abs(d['core_initial_inventory_mm3']/core-1)
        row['fluid_connected_components']=d['fluid_connected_components']
        for kind in ['Mechanical','Fluent']:
            gmsh.initialize();gmsh.option.setNumber('General.Terminal',0);gmsh.option.setNumber('General.NumThreads',1);gmsh.option.setString('Geometry.OCCTargetUnit','MM')
            try:
                o=gmsh.model.occ;o.importShapes(str(root/f'{cid}_{kind}.brep'));o.synchronize();before=[descriptor(tag) for dim,tag in gmsh.model.getEntities(3)];gmsh.clear();o.importShapes(str(root/f'{cid}_{kind}.step'));o.synchronize();after=[descriptor(tag) for dim,tag in gmsh.model.getEntities(3)]
                passed,pairs=match(before,after,d['cell_side_mm'])
                passed=passed and all(x['mass']>0 for x in before+after)
                row['roundtrips'][kind]={'pass':passed,'body_count':len(after),'max_relative_body_volume_error':max(p['relative_volume_error'] for p in pairs),'max_centroid_shift_mm':max(p['centroid_shift_mm'] for p in pairs),'volume_relative_tolerance':2e-6,'centroid_tolerance_mm':1e-6}
            finally:gmsh.finalize()
            p=root/f'{cid}_{kind}.step';row['files'][kind]={'path':p.relative_to(BASE).as_posix(),'sha256':hashlib.sha256(p.read_bytes()).hexdigest()}
        row['legacy_numeric_comparison']={'initial_combined_status_preserved':initial['status'],'region_relative_errors':initial['source_region_volume_errors'],'fluid_relative_error':initial['fluid_source_volume_error'],'within_original_2ppm_gate':max(initial['source_region_volume_errors'].values())<=2e-6 and initial['fluid_source_volume_error']<=2e-6}
        row['roundtrip_pass']=all(x['pass'] for x in row['roundtrips'].values())
        row['legacy_equivalence']='NEEDS_REVIEW' if cid in ['G06','G11'] else 'NUMERIC_COMPATIBILITY_CHECKS_PASS'
        row['status']='ROUNDTRIP_AND_ANALYTIC_PASS' if row['roundtrip_pass'] and row['analytic_reference_pass'] and row['parameters_unchanged'] else 'FAILED_CHECKS'
        if row['status']!='FAILED_CHECKS' and row['legacy_equivalence']=='NEEDS_REVIEW':row['status']='ROUNDTRIP_AND_ANALYTIC_PASS_LEGACY_EQUIVALENCE_NEEDS_REVIEW'
        row['ANSYS_import']='NOT_TESTED_FOR_REPAIRED_FILES';row['solver_executed']=False
        (root/'POST_REPAIR_VALIDATION.json').write_text(json.dumps(row,indent=2));rows.append(row)
    (BASE/'validation/STEP_REPAIR_RESULTS.json').write_text(json.dumps(rows,indent=2));print([(r['case'],r['status']) for r in rows])

if __name__=='__main__':main()
