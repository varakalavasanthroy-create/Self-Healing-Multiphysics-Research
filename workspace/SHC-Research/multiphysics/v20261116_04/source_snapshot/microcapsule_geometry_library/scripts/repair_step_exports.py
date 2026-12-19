"""Try separate NURBS STEP representations, retaining original failed exports."""
import argparse,json,sys,math
from pathlib import Path
BASE=Path(__file__).resolve().parents[1];sys.path.insert(0,str(BASE/'vendor'))
import gmsh

def run(cid):
    rows=[]
    for kind in ['Mechanical','Fluent']:
        gmsh.initialize();gmsh.option.setNumber('General.Terminal',0);gmsh.option.setNumber('General.NumThreads',1);gmsh.option.setString('Geometry.OCCTargetUnit','MM')
        result={'case':cid,'kind':kind,'status':'FAILED'}
        try:
            o=gmsh.model.occ;o.importShapes(str(BASE/'cad/v6'/cid/f'{cid}_{kind}.brep'));o.synchronize();vs=gmsh.model.getEntities(3);before=sum(o.getMass(3,t) for dim,t in vs)
            o.convertToNURBS(vs);o.synchronize();converted=sum(o.getMass(3,t) for dim,t in gmsh.model.getEntities(3))
            dest=BASE/('mechanical' if kind=='Mechanical' else 'fluent')/cid/f'{cid}_{kind}_NURBS.step';gmsh.write(str(dest));gmsh.clear();o.importShapes(str(dest));o.synchronize();after=sum(o.getMass(3,t) for dim,t in gmsh.model.getEntities(3))
            passed=bool(math.isclose(before,converted,rel_tol=2e-6) and math.isclose(before,after,rel_tol=2e-6) and len(vs)==len(gmsh.model.getEntities(3)))
            result.update(status='REIMPORT_PASS' if passed else 'FAILED_VOLUME_CHECK',before_mm3=before,nurbs_mm3=converted,after_mm3=after,step_reimport_pass=passed,path=str(dest.relative_to(BASE)))
        except Exception as e:result['reason']=str(e)
        finally:gmsh.finalize()
        rows.append(result)
    (BASE/'validation'/f'{cid}_NURBS_STEP.json').write_text(json.dumps(rows,indent=2));print(rows,flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--case',default='G05');a=p.parse_args()
    for cid in (['G05','G06','G07','G10','G11'] if a.case=='failed' else [a.case]):run(cid)
