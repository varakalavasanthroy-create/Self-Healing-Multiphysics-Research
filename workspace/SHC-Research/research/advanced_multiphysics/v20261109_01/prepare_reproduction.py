"""Prepare a fresh sibling package; never launch a solver or reuse run IDs."""
import argparse,json,re,subprocess,sys
from pathlib import Path
BASE=Path(__file__).resolve().parent;ROOT=BASE.parents[2]
sys.path.insert(0,str(BASE))
from audit import sha
FILES=['audit.py','guards.py','grid_mapping.py','test_guards.py','test_grid_mapping.py','runAdvancedChecks.m','run_structural.py','run_fluid_probe.py','fluent_restart_probe.py','make_figures.py','mesh_bc_figures.py']
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--version',required=True);p.add_argument('--check',action='store_true');a=p.parse_args()
    if not re.fullmatch(r'v\d{8}_\d{2}',a.version) or a.version==BASE.name:raise ValueError('Use a NEW vYYYYMMDD_NN identifier')
    target=(BASE.parent/a.version).resolve()
    if target.parent!=BASE.parent.resolve() or target.exists():raise ValueError('Destination must be a new sibling package')
    if not all((BASE/n).is_file() for n in FILES):raise FileNotFoundError('Required source missing')
    plan={'source_package':str(BASE),'destination':str(target),'source_sha256':{n:sha(BASE/n) for n in FILES},'solver_launched':False,'scope':'Same conditional benchmarks; no new material approval or fracture/CFD advancement','metadata_substitution':'MATLAB execution label changes to new package ID; equations unchanged'}
    if a.check:print(json.dumps(plan,indent=2));return
    target.mkdir()
    for name in FILES:
        content=(BASE/name).read_bytes()
        if name=='runAdvancedChecks.m':content=content.replace(('advanced_multiphysics_'+BASE.name).encode(),('advanced_multiphysics_'+a.version).encode())
        with (target/name).open('xb') as f:f.write(content)
    plan['copied_sha256']={n:sha(target/n) for n in FILES}
    (target/'REPRODUCTION_PREPARED.json').write_text(json.dumps(plan,indent=2),encoding='utf-8')
    # Records the current source baseline only; no license or solver invocation.
    subprocess.run([sys.executable,str(target/'audit.py')],cwd=ROOT,check=True)
    print(json.dumps({'prepared':str(target),'status':'PREPARED_NOT_EXECUTED','solver_launched':False},indent=2))
if __name__=='__main__':main()
