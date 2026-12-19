"""Direct Boolean equivalence checks for two legacy volume-sum discrepancies."""
import sys,json
from pathlib import Path
BASE=Path(__file__).resolve().parents[1];sys.path.insert(0,str(BASE/'vendor'))
import gmsh

def run(cid,kind):
    gmsh.initialize();gmsh.option.setNumber('General.Terminal',0);gmsh.option.setNumber('General.NumThreads',1);gmsh.option.setString('Geometry.OCCTargetUnit','MM')
    result={'case':cid,'kind':kind,'volume_abs_tolerance_mm3':1e-13,'status':'FAILED','scope':'OCC Boolean differences at native CAD tolerances, not a cross-kernel certificate'}
    try:
        o=gmsh.model.occ;old=o.importShapes(str(BASE/'cad/v6'/cid/f'{cid}_{kind}.brep'));o.synchronize()
        new=o.importShapes(str(BASE/'cad/step_repair_octants_01'/cid/f'{cid}_{kind}.brep'));o.synchronize()
        if kind=='Mechanical':
            old=sorted([v for v in old if v[0]==3],key=lambda v:o.getMass(*v),reverse=True)[:2]
            new=sorted([v for v in new if v[0]==3],key=lambda v:o.getMass(*v),reverse=True)[:2]
            result['scope']+='; compare the two largest matrix partition solids'
        volumes=[]
        for a,b in [(old,new),(new,old)]:
            diff,_=o.cut(o.copy(a),o.copy(b));volumes.append(sum(o.getMass(dim,t) for dim,t in diff if dim==3));o.remove(diff,recursive=True)
        result['old_minus_new_mm3']=volumes[0];result['new_minus_old_mm3']=volumes[1]
        result['status']='BOOLEAN_EQUIVALENCE_PASS' if max(volumes)<=1e-13 else 'FAILED_SYMMETRIC_DIFFERENCE'
    except Exception as e:result['reason']=str(e)
    finally:gmsh.finalize()
    print(result,flush=True);return result

if __name__=='__main__':
    rows=[run('G06','Mechanical'),run('G11','Fluent')]
    (BASE/'validation/step_repair_legacy_boolean_equivalence.json').write_text(json.dumps(rows,indent=2))
