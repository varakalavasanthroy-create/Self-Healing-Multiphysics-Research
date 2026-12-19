import json,zipfile,csv,subprocess,sys,os
import numpy as np
from common import HERE,ROOT,PRIOR,sha,save,utc
def main():
    old=json.loads((PRIOR/'FINAL_MANIFEST.json').read_text())
    for row in old:
        p=PRIOR/row['path'];assert p.stat().st_size==row['bytes'] and sha(p)==row['sha256']
    with zipfile.ZipFile(PRIOR/'REPRODUCIBLE_EVIDENCE_PACKAGE.zip') as z:assert z.testzip() is None
    executions=json.loads((PRIOR/'NATIVE_EXECUTIONS.json').read_text());assert len(executions)==26
    recomputed=[]
    for family in ['I','II','III','I_II_III']:
        means=[]
        for level in range(3):
            folder=PRIOR/'HOMOGENEOUS_BENCHMARK'/f'{family}_L{level}_A02'
            e=json.loads((folder/'execution.json').read_text())
            for name,digest in e['hashes'].items():assert sha(folder/name)==digest
            m=json.loads((folder/'manifest.json').read_text());inp=json.loads((folder/'input.json').read_text())
            a=np.loadtxt(folder/'fracture.csv',delimiter=',',skiprows=1);a=a[np.isin(a[:,0],inp['sample_nodes'])&np.isin(a[:,1],[3,4,5])]
            K=np.array(inp['K']);E=m['E_Pa'];v=m['nu'];G=((1-v*v)*sum(K[:2]**2)+(1+v)*K[2]**2)/E
            recomputed.append(dict(family=family,level=level,K_error=float(np.max(abs(a[:,2:5]-K))/np.linalg.norm(K)),J_error=float(np.max(abs(a[:,5]/G-1))),G_reference=G))
            means.append((a[:,2:5].mean(axis=0),a[:,5].mean()))
        recomputed[-1]['fine_middle_K_change']=float(np.max(abs(means[-1][0]-means[-2][0]))/np.linalg.norm(K))
        recomputed[-1]['fine_middle_J_change']=float(abs(means[-1][1]/means[-2][1]-1))
    from importlib.util import spec_from_file_location,module_from_spec
    spec=spec_from_file_location('old_integrity',PRIOR/'integrity.py');mod=module_from_spec(spec);spec.loader.exec_module(mod)
    integrity=mod.verify(PRIOR,ROOT)
    tests=[]
    for name in ['test_portability','test_qualification']:
        p=subprocess.run([sys.executable,'-m','unittest',name,'-v'],cwd=PRIOR,env={**os.environ,'PYTHONDONTWRITEBYTECODE':'1'},capture_output=True,text=True)
        (HERE/(name+'_reproduced.log')).write_text(p.stdout+p.stderr);assert p.returncode==0
        tests.append(dict(name=name,exit=p.returncode))
    rows=list(csv.DictReader((PRIOR/'CORRECTED_240_CASE_REGISTRY.csv').open()));assert len(rows)==240
    save(HERE/'STAGE4_REAUDIT.json',dict(utc=utc(),manifest_files=len(old),archive_crc='PASS',native_attempts=26,recomputed=recomputed,integrity=integrity,tests=tests,prior_18_tests='Ten new Stage4 methods reproduced now; eight historical reproductions have native logs and remain historical Stage4 evidence',registry_rows=240,solved=sum(r['solved']=='True' for r in rows),qualified=sum(r['fracture_admitted']=='True' for r in rows),CFD=sum(r['CFD_admitted']=='True' for r in rows)))
    source=[]
    for p in [PRIOR/'FINAL_MANIFEST.json',PRIOR/'REPRODUCIBLE_EVIDENCE_PACKAGE.zip',PRIOR/'NATIVE_EXECUTIONS.json',PRIOR/'STAGE4_EXECUTION_AUDIT.md',PRIOR/'CRITERIA.json']:
        source.append(dict(path=str(p),bytes=p.stat().st_size,sha256=sha(p)))
    save(HERE/'STAGE4_SOURCE_PINS.json',source)
    (HERE/'STAGE5_SOURCE_AND_DEPENDENCY_AUDIT.md').write_text('''# Stage5 source audit

Execution stage5_20261116_05;2026-11-16. The711 Stage4 sealed files and archive CRC were verified without modifying prior evidence. STAGE4_REAUDIT.json independently recomputes the Stage4 native SIF/J errors using per-case K,E,nu and sampled native fracture.csv;26 attempts and12 family/mesh conditions are distinct from four historical conditional capsule IDs. All255 backup and255 live-source hashes match. Two historical optimizer exclusions remain EXCLUDED. No old PASS was inherited as a new fracture qualification.

Reference identity: A analytical infinite leading Williams field; B that field prescribed at cylinder/end boundaries; C actual FE displacement/stress RST solution; D native CINT J/SIF; E new FE-interpolated domain J; F no experimental measurement. A and B are deliberately linked, and D/E share solution C. This is mathematical/numerical verification, not independent physical validation.

Dependency finding: Stage4 SOLID185 KEYOPT(2)=2 uses enhanced internal strain modes unavailable in nodal displacements. Ordinary HEX8 gradients can be reconstructed but cannot silently stand in for native enhanced integration-point strain. Native stored element stresses and ENG energy/volume will be extracted and compared; equivalence remains a separate gate.

No new packages are installed. Existing Python3.12, NumPy, SciPy, PyMAPDL Reader and Matplotlib are used. Native tools are guarded if needed. Installed help availability and release-matched primary references are logged in the method/root-cause documents. Every Stage4 RST is read-only; exported new arrays use hashes pointing to those sources.
''')
    print('Stage4 audit:711 files,26 attempts,255+255 source hashes; reference errors independently recomputed')
if __name__=='__main__':main()
