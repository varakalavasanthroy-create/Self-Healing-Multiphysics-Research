"""Finalize only this new Stage4 increment. No new native solver launches.

Creates logs, admission evidence and a portable archive. Do not rerun after
sealing the delivery; use a fresh version for subsequent changes.
"""
from pathlib import Path
import os,json,csv,sys,subprocess,zipfile,datetime,platform,collections
import xml.etree.ElementTree as ET
import importlib.metadata as metadata
from run import HERE,ROOT,save
from integrity import sha,verify
from qualify import check_reference

def main():
    stamp=datetime.datetime.now(datetime.timezone.utc).isoformat()
    env={**os.environ,'PYTHONDONTWRITEBYTECODE':'1'}
    runs=[]
    for label,cwd,args,count in [
        ('stage4_paths',HERE,['-m','unittest','test_portability','-v'],6),
        ('stage4_numerical_gate',HERE,['-m','unittest','test_qualification','-v'],4),
        ('stage3_portable_original',ROOT/'multiphysics/v20261116_03/portable',['-m','unittest','test_workflow','-v'],4),
        ('stage3_adverse_geometry',ROOT/'multiphysics/v20261116_03',['-m','unittest','test_evidence','-v'],4)]:
        cmd=[sys.executable,*args]
        r=subprocess.run(cmd,cwd=cwd,env=env,capture_output=True,text=True)
        (HERE/(label+'.log')).write_text(r.stdout+r.stderr,encoding='utf-8')
        runs.append({'label':label,'command':cmd,'cwd':str(cwd),'exit_code':r.returncode,'tests':count})
        assert r.returncode==0,label
    assert verify(HERE,ROOT)=={'backups_verified':255,'live_originals_verified':255}
    for row in json.loads((HERE/'SOURCE_PINS.json').read_text()):
        assert sha(ROOT/row['path'])==row['sha256']

    # Workbook read-only extraction: preserve its historical Summary label.
    ns={'s':'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}
    with zipfile.ZipFile(HERE/'CORRECTED_240_CASE_REGISTRY.xlsx') as z:
        tree=ET.fromstring(z.read('xl/worksheets/sheet2.xml'))
        bookrows=[]
        for row in tree.findall('.//s:sheetData/s:row',ns):
            cells=[]
            for cell in row.findall('s:c',ns):
                value=cell.findtext('s:v',default='',namespaces=ns)
                if cell.attrib.get('t')=='b':value={'1':'True','0':'False'}[value]
                cells.append(value)
            bookrows.append(cells)
    with (HERE/'CORRECTED_240_CASE_REGISTRY.csv').open(newline='') as f:
        csvrows=list(csv.reader(f))
    assert bookrows==csvrows,'Actual workbook/CSV cell parity failed'
    registry=list(csv.DictReader((HERE/'CORRECTED_240_CASE_REGISTRY.csv').open()))
    assert len(registry)==240
    assert {r['case_id'] for r in registry}=={f'G{g:02d}_C{c:02d}_M{m}' for g in range(1,13) for c in range(1,6) for m in range(1,5)}
    for r in registry:
        if r['artifact'] and r['sha256']:
            assert sha(ROOT/r['artifact'])==r['sha256']
    save(HERE/'REGISTRY_PARITY.json',{'utc':stamp,'canonical_unique_ids':240,'workbook_csv_all_cells_equal':True,
        'csv_sha256':sha(HERE/'CORRECTED_240_CASE_REGISTRY.csv'),
        'xlsx_sha256':sha(HERE/'CORRECTED_240_CASE_REGISTRY.xlsx'),
        'status_counts':dict(collections.Counter(r['status'] for r in registry)),
        'capsule_definition_hashes':len({r['capsule_hash'] for r in registry}),
        'solved_capsule_ids':sum(r['solved']=='True' for r in registry),
        'fracture_admitted':sum(r['fracture_admitted']=='True' for r in registry),
        'CFD_admitted':sum(r['CFD_admitted']=='True' for r in registry),
        'historical_summary_label':'v20261116_03 preserved because no capsule case status changed',
        'optimizer_tests':'EXCLUDED: testNormalizedMapAndPhysicalFeasibility; testGridIncumbentAndObjectiveArePreserved'})
    comparisons=json.loads((HERE/'HOMOGENEOUS_COMPARISONS.json').read_text())
    changes=[json.loads(p.read_text()) for p in sorted(HERE.glob('*_mesh_change.json'))]
    criteria=json.loads((HERE/'CRITERIA.json').read_text())
    assert check_reference(comparisons,changes,criteria)
    save(HERE/'NUMERICAL_GATE_CHECK.json',{'utc':stamp,'reference_and_mesh_change_screen':'PASS','per_family_mesh_changes':changes,
        'definition':'Unchanged prospective criteria; native domain membership remains separately BLOCKED'})
    executions=[]
    for p in sorted((HERE/'HOMOGENEOUS_BENCHMARK').glob('*/execution.json')):
        data=json.loads(p.read_text());folder=p.parent
        for name,digest in data['hashes'].items():assert sha(folder/name)==digest
        assert data['status']=='SOLVED_NOT_QUALIFIED' and data['exit_code']==0 and data['errors']==0
        executions.append({'attempt':folder.name,**data})
    assert len(executions)==26
    save(HERE/'NATIVE_EXECUTIONS.json',executions)
    packages={}
    for name in ['numpy','scipy','psutil','ansys-mapdl-reader']:
        try:packages[name]=metadata.version(name)
        except metadata.PackageNotFoundError:packages[name]='NOT FOUND'
    save(HERE/'ENVIRONMENT.json',{'utc':stamp,'python':sys.version,'platform':platform.platform(),'packages':packages,
        'MAPDL':'2026R1 Build26.1; Ansys Mechanical Enterprise Academic Research, evidenced by native solver.out',
        'resources':'2 SMP CPUs; 1024MB startup; 180s deadline per own child run; shared byte-range lock; no pre-existing heavy process allowed',
        'native_RST_unit_flag':'User Defined; all decks/manifests explicitly SI','new_MATLAB_runs':0,'new_Fluent_runs':0})
    save(HERE/'PYTHON_STAGE4_RESULTS.json',{'utc':stamp,'runs':runs,'new_tests':10,'reproduced_prior_tests':8,
        'MATLAB':'NOT RERUN in Stage4; historical 99 passing and two optimizer EXCLUDED retained as historical evidence'})
    admission=json.loads((HERE/'FRACTURE_ADMISSION.json').read_text())
    admission.update(utc=stamp,reference_criteria='PASS',mesh_change_criteria='PASS',native_benchmark_attempts=26,
        distinct_homogeneous_mode_mesh_conditions=12,distinct_homogeneous_loading_families=4,
        newly_executed_capsule_cases=0,previously_executed_capsule_case_ids=4,
        activated_domain_identity='BLOCKED',overall='BLOCKED',
        warning_qualification='High-aspect tip prism/shape warnings retained. Reference agreement is not a general mesh-quality or singular-field admission.',
        domain_diagnostic_variants=['A02 print-restored','UMM_A03 explicit UMM','ALL_A04 all-node/all-contour before and after solve'],
        reason='Native CINT element lists remain empty under all three instruments. Reconstructed radial sets agree with actual RST connectivity/bounds/materials but are not proved to be native activated integration domains.')
    save(HERE/'FRACTURE_ADMISSION.json',admission)

    audit=(HERE/'STAGE4_EXECUTION_AUDIT.md').read_text()
    audit=audit.replace('It is not yet executed or admitted.','Executed as a diagnostic with exit 0; native lists remained empty and admission stayed BLOCKED.')
    audit+='\n\n## Final evidence reconciliation\n\nUTC '+stamp+'. Native attempts:26; twelve homogeneous mode/mesh conditions plus diagnostic/repeat attempts. All exit0/error0; warnings retained in native outputs. These are four benchmark loading families, not new capsule production cases. NATIVE_EXECUTIONS.json holds exact native command arrays and input/output hashes.\n\nExplicit UMM and all-node/all-contour listings before/after SOLVE still contain headers only. The twelve actual RST meshes were independently read using PyMAPDL Reader: node/front coordinates, material IDs, element IDs and reconstructed-set radial/axial bounds passed. These checks do not recover CINT integration weights or prove native domain identity. The maximum finest-middle change is0.116394% for SIF and0.254536% for J; both lie within the unchanged prospective thresholds. Fine-mesh maximum reference errors over the four families are0.4162% SIF and0.5198% J. ModeII/III SIF errors are not monotonic, and no asymptotic convergence order is claimed.\n\nCommands additionally completed: `rtk proxy .venv\\Scripts\\python.exe multiphysics\\v20261116_04\\probe_umm.py`; `... probe_all_domains.py`; `... verify_native_geometry.py`; `... finalize_stage4.py`. Test commands/cwd and exit codes: PYTHON_STAGE4_RESULTS.json. Six new path/security tests and four numerical-gate regression tests passed; four original Stage3 portable tests and four adverse geometry tests were reproduced unchanged with bytecode writes disabled. No new MATLAB solve was performed:99 prior passes and two optimizer exclusions remain historical evidence. No contact, near-capsule or Fluent execution was admitted.\n\nAll255 backup and255 live-original hashes, source pins, twelve RST topology exports, all recorded native output hashes, four capsule result references,240 canonical IDs and every workbook/CSV cell were checked. The workbook is a faithful unchanged status snapshot: its Summary still identifies Stage3; no new capsule statuses justify an edit. POSIX runtime execution is UNTESTED because WSL is absent.\n'
    (HERE/'STAGE4_EXECUTION_AUDIT.md').write_text(audit,encoding='utf-8')
    (HERE/'CURRENT_STATE_AUDIT.md').write_text('''# Current state — Stage4

| Evidence category | Audited outcome |
|---|---|
| Registered production candidates | 240 unique canonical IDs; CSV and XLSX cells identical |
| Capsule definition hashes | 7; not proof of 12 independent shapes or CAD equivalence |
| Previously run capsule structural IDs | 4 G01_C01 nominal loading labels; parameter variants remain separate |
| New native homogeneous attempts | 26; 12 mode/mesh conditions, 4 loading families; no new capsule case |
| Native homogeneous numerical-reference screens | PASS for all 12; fixed contour/front exclusions and error thresholds |
| Activated CINT domains | BLOCKED: member lists remain empty; reconstruction identity unproved |
| Native topology cross-check | 12 RST meshes/fronts/materials and radial reconstruction bounds checked |
| Contact-qualified capsule cases | 0; no Stage4 contact expansion |
| Physically fracture-qualified capsule cases | 0 |
| Capsule-release CFD admitted | 0 |
| New Python tests | 10 passed; 8 previous methods reproduced |
| MATLAB | No Stage4 rerun; Stage3 99 passes and 2 optimizer EXCLUDED remain historical |
| Backup/live integrity | 255/255 each; not physical-field validation |
| POSIX host execution | UNTESTED; WSL unavailable |
| Experimental validation | NONE |

Execution v20261116_04; date2026-11-16. Environment and exact commands in ENVIRONMENT.json and NATIVE_EXECUTIONS.json. The historical 6.00008um intact ligament is not new rupture evidence. No prescribed-open historical CFD was relabelled.
''',encoding='utf-8')
    (HERE/'NEXT_EXECUTABLE_ACTIONS.md').write_text('''# Next scientifically permitted steps

Stage4 v20261116_04;2026-11-16. The homogeneous reference and mesh-change screens pass, but full fracture admission is BLOCKED. Do not rerun native scripts in populated attempt directories.

1. Read-only package verification from SHC-Research:
   `rtk proxy .venv\\Scripts\\python.exe multiphysics\\v20261116_04\\verify_package.py`
2. Smallest physics-gate implementation: in a fresh version, implement an independent domain-integral J calculation on ONE exported I_L0_A02 native mesh using its element connectivity, displacement gradients, constitutive tensor and documented radial weighting. Persist integration elements and weights, check units/sign/orientation, and validate against the analytical reference AND native per-contour J before any domain-admission decision. The existing radial-set CSV is not that calculation. Alternatively obtain a supported native activated-set export from ANSYS; empty CINT LIST is not evidence.
3. Resolve element-shape/aspect qualification for the intended near-tip quantities; reference agreement alone does not approve arbitrary crack meshes.
4. Only after the complete homogeneous fracture gate passes, qualify frictionless II/III/mixed contact at a common1.5GPa core, retaining old2GPa variants separately. Respect the documented restriction on contact elements inside CINT domains unless their pressure is negligible and justified.
5. Obtain target shell/matrix/interface fracture or approved conditional damage data, demonstrate native breach, map physical aperture and prove core-to-crack connectivity before production Fluent admission.

No shear/contact, rupture, cure, recovery or production Fluent expansion is currently permitted by the scientific gates. No target experimental validation exists. All240 registry statuses are preserved.
''',encoding='utf-8')
    (HERE/'MATLAB_PYTHON_TEST_RESULTS.md').write_text('''# Stage4 test outcomes

v20261116_04;2026-11-16. Python and native solver versions: ENVIRONMENT.json.

New: six portability/path-security methods + four fail-closed numerical-gate methods passed. Reproduced: four unchanged Stage3 portable workflow methods and four adverse3D topology methods passed. Commands, cwd, exits and logs are recorded in PYTHON_STAGE4_RESULTS.json. Synthetic tests are not native fracture or experimental evidence.

255 backup hashes,255 optional live-original hashes and a true clean ZIP extraction passed. Both Windows- and POSIX-form manifest separators were tested on Windows. POSIX execution remains UNTESTED; WSL is unavailable.

No new MATLAB execution in Stage4. The Stage3 record of99 passed MATLAB tests is historical; two optimizer tests remain EXCLUDED, not passed: testNormalizedMapAndPhysicalFeasibility and testGridIncumbentAndObjectiveArePreserved.
''',encoding='utf-8')
    save(HERE/'FIGURE_EVIDENCE_INDEX.json',{'figures':[
        {'path':'FRACTURE_DOMAIN_DIAGNOSTICS/reference_errors.png','meaning':'Native homogeneous numerical reference errors only','visually_checked':True},
        {'path':'FRACTURE_DOMAIN_DIAGNOSTICS/reconstructed_domains.png','meaning':'Independent radial rings; NOT native activated domains','visually_checked':True}],
        'topology':'FRACTURE_DOMAIN_DIAGNOSTICS/NATIVE_TOPOLOGY_CHECK.json',
        'native_outputs':'NATIVE_EXECUTIONS.json','per_front_results':'HOMOGENEOUS_BENCHMARK/*_A02/fracture.csv'})
    native=[]
    for folder in sorted((HERE/'HOMOGENEOUS_BENCHMARK').iterdir()):
        if not (folder/'execution.json').exists():continue
        for p in sorted(folder.iterdir()):
            if p.is_file():native.append({'path':str(p.relative_to(HERE)).replace('\\','/'),
                'local_path':str(p.resolve()),'bytes':p.stat().st_size,'sha256':sha(p),
                'provenance':'NATIVE_DIRECT_SOLVER_BINARY' if p.suffix=='.rst' else 'NATIVE_ATTEMPT_INPUT_OUTPUT_OR_DERIVED_EXPORT; see execution.json and input.json'})
    save(HERE/'NATIVE_EVIDENCE_MANIFEST.json',{'utc':stamp,'files':native,
        'scope':'Native direct homogeneous benchmark runs only; no derived condensed capsule NPZ relabelled native'})
    (HERE/'MANIFEST_README.md').write_text('FINAL_MANIFEST.json is the authoritative sealed-package integrity manifest. NATIVE_EVIDENCE_MANIFEST.json indexes all per-attempt files, including large regenerable factors not packaged. EVIDENCE_MANIFEST.json is an earlier inventory snapshot and is not the final integrity contract; it is preserved locally and omitted from the final ZIP. Hashes do not establish physical validation.\n')
    skip={'__pycache__','clean_zip_extracted','clean_extracted','node_modules'}
    files=[]
    for base,dirs,names in os.walk(HERE):
        dirs[:]=[d for d in dirs if d not in skip]
        for name in names:
            p=Path(base,name)
            if p.suffix.lower() in ['.py','.m','.json','.csv','.md','.log','.out','.err','.txt','.inp','.rst','.xlsx','.png'] and name not in ['FINAL_MANIFEST.json','EVIDENCE_MANIFEST.json']:
                files.append(p)
    save(HERE/'FINAL_MANIFEST.json',[{'path':str(p.relative_to(HERE)).replace('\\','/'),'bytes':p.stat().st_size,'sha256':sha(p)} for p in files])
    archive=HERE/'REPRODUCIBLE_EVIDENCE_PACKAGE.zip'
    with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED) as z:
        for p in files+[HERE/'FINAL_MANIFEST.json']:z.write(p,p.relative_to(HERE))
    with zipfile.ZipFile(archive) as z:assert z.testzip() is None
    r=subprocess.run([sys.executable,str(HERE/'verify_package.py')],env=env,capture_output=True,text=True)
    assert r.returncode==0,r.stderr
    print(r.stdout.strip());print('Archive SHA256',sha(archive));print('26 native attempts; domain gate BLOCKED; production capsule fracture/CFD admitted:0/0')
if __name__=='__main__':main()
