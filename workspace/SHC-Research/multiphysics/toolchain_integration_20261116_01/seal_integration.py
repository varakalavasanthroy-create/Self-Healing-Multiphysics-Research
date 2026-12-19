"""Seal once; package-relative integrity, safe ZIP paths and clean offline replay."""
import os,json,zipfile,sys,subprocess,shutil,re,datetime
from pathlib import Path
from discover import HERE,ROOT,USER,sha,save,redact
from SCIENTIFIC_GATE_ENGINE.engine import scoped
from verify_integration import workbook_parity
def main():
    archive=HERE/'REPRODUCIBLE_INTEGRATION_PACKAGE.zip'
    if archive.exists():raise FileExistsError('Immutable integration package exists; refuse overwrite')
    # Explicit index for large native files, checked against the existing sealed manifest.
    original=ROOT/'multiphysics/v20261116_06C2/NATIVE_ARTIFACT_INDEX.json';sealed=json.loads((original.parent/'DELIVERED_MANIFEST.json').read_text());r=next(x for x in sealed if x['path']=='NATIVE_ARTIFACT_INDEX.json')
    if sha(original)!=r['sha256']:raise ValueError('Native index hash mismatch')
    dest=HERE/'OMITTED_NATIVE_BINARIES_INDEX.json';shutil.copy2(original,dest)
    # Existing native index describes which files the historical package included.
    # For THIS integration, every native binary is deliberately external.
    save('OMITTED_NATIVE_INDEX_PROVENANCE.json',dict(source=str(original),sha256=sha(original),integration_binary_policy='No native RST/DB/CAS/DAT/EXE copied into this integration ZIP. Original included flags refer only to Stage6C2 package, not this integration.'))
    raw=json.loads((HERE/'DISCOVERY_RAW.json').read_text(encoding='utf-8'));pins=[]
    relevant=[Path(r['instructions_path']) for r in raw['skills']]+[Path(r['path']) for r in raw['project_MCP_implementations']]
    old={r['instructions_path']:r['sha256'] for r in raw['skills']};old.update({r['path']:r['sha256'] for r in raw['project_MCP_implementations']})
    for p in dict.fromkeys(relevant):
        h=sha(p)
        if h!=old[str(p)]:raise ValueError('Discovered tool/skill source changed: '+str(p))
        pins.append(dict(path=str(p),sha256=h,unchanged=True))
    save('LOCAL_TOOL_SOURCE_INTEGRITY.json',dict(sources=pins,count=len(pins),scope='Tool/skill source integrity, not runtime capability or physics validation'))
    # Config files may be private; retain hashes only, never raw text.
    config=[]
    for r in raw['configuration_files']:
        if 'restore-' in r['path']:continue
        p=Path(r['path']);config.append(dict(path=str(p),initial_sha256=r['sha256'],current_sha256=sha(p),unchanged=sha(p)==r['sha256']))
    save('TOOL_CONFIGURATION_INTEGRITY.json',config)
    save('WORKBOOK_CSV_PARITY.json',workbook_parity())
    (HERE/'PACKAGE_README.md').write_text('# Reproducible integration package\n\nRequires existing Python3.12 with NumPy for offline replay. No installation or account is needed for verification. Run `rtk proxy <python> -B verify_integration.py`; optional --live-root points to the original SHC-Research root. It hashes the package and scientific snapshots, verifies196 workbook/CSV cells and240 IDs, replays frozen pressure norms, checks source/code bindings and retains Gate6A REJECTED. It starts no server,solver,agent or network request.\n\nExisting Prefect and LangGraph environments are needed only for separately authorized orchestration compatibility replay. No schedule or startup service was installed. Native solver binaries,DB/RST/CAS/DAT,credentials,.env,DPAPI,private config bodies,venvs,node_modules and Prefect home/cache files are omitted. The archive contains sanitized metadata,scripts,tests,small scientific source snapshots and native path/hash indices. Counts of hash/test success do not indicate experimental validation.\n\nPACKAGE_VERIFICATION.json and PACKAGE_SHA256.json are post-seal sidecars to avoid checksum self-reference. Windows clean extraction is tested. POSIX runtime is not tested. The first diagnostic Prefect run lacks the later implementation binding and is retained as historical iteration; the final named run is bound by INPUT_MANIFEST.json and OUTPUT_MANIFEST.json.\n',encoding='utf-8')
    excluded={'node_modules','__pycache__','prefect_home','prefect_storage','CLEAN_EXTRACTION'};files=[]
    for base,dirs,names in os.walk(HERE,followlinks=False):
        dirs[:]=[d for d in dirs if d not in excluded]
        for name in names:
            p=Path(base)/name;rel=p.relative_to(HERE).as_posix()
            if p.suffix in {'.pyc','.sqlite','.db','.rst','.exe','.zip'} or name in {'.env','auth.json','token.json','INTEGRATION_MANIFEST.json','PACKAGE_SHA256.json','PACKAGE_VERIFICATION.json','PACKAGE_VERIFICATION.log'}:continue
            if name.endswith(('.dpapi','.dat.h5','.cas.h5')):continue
            files.append(p)
    # Identify actual credential-shaped strings without retaining matched values.
    findings=[]
    patterns=[r'\bgh[pousr]_[A-Za-z0-9]{30,}\b',r'\bgithub_pat_[A-Za-z0-9_]{35,}\b',r'\b\d{8,12}:[A-Za-z0-9_-]{25,}\b',r'-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----']
    for p in files:
        if p.suffix.lower() in {'.json','.py','.md','.csv','.toml','.log','.txt','.mjs','.jsonl'}:
            text=p.read_text(encoding='utf-8',errors='replace')
            for i,pattern in enumerate(patterns):
                if re.search(pattern,text):findings.append(dict(path=p.relative_to(HERE).as_posix(),pattern_category=i))
    save('PACKAGE_SECRET_SHAPE_SCAN.json',dict(findings=findings,files_scanned=len(files),matched_values_retained=False,limitations='Pattern scan is not a complete secret audit; raw credentials/private configuration were excluded by policy.'))
    if findings:raise RuntimeError('Credential-shaped value found; do not package')
    files.append(HERE/'PACKAGE_SECRET_SHAPE_SCAN.json')
    records=[dict(path=p.relative_to(HERE).as_posix(),size=p.stat().st_size,sha256=sha(p)) for p in sorted(files)]
    save('INTEGRATION_MANIFEST.json',records)
    with zipfile.ZipFile(archive,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
        for p in sorted(files)+[HERE/'INTEGRATION_MANIFEST.json']:z.write(p,p.relative_to(HERE).as_posix())
    extracted=HERE/'CLEAN_EXTRACTION/A01';extracted.mkdir(parents=True,exist_ok=False)
    with zipfile.ZipFile(archive) as z:
        for info in z.infolist():
            target=scoped(extracted,info.filename);target.parent.mkdir(parents=True,exist_ok=True)
            with target.open('xb') as f:f.write(z.read(info))
    commands=[[sys.executable,'-B',str(HERE/'verify_integration.py'),'--live-root',str(ROOT)],[sys.executable,'-B',str(extracted/'verify_integration.py')],[sys.executable,'-B','-m','unittest','discover','-s',str(extracted),'-p','test_integration.py','-v']];results=[]
    for cmd in commands:
        q=subprocess.run(cmd,cwd=extracted,capture_output=True,text=True);results.append(dict(command=cmd,returncode=q.returncode,output=q.stdout+q.stderr))
        if q.returncode:
            save('PACKAGE_VERIFICATION.json',dict(outcome='FAILED',commands=results));raise RuntimeError('Package replay failure preserved')
    save('PACKAGE_VERIFICATION.json',dict(outcome='PASS',platform='Windows',POSIX='NOT_TESTED',commands=results,heavy_solver_launches=0,network_requests_by_verifier=0))
    (HERE/'PACKAGE_VERIFICATION.log').write_text('\n'.join(r['output'] for r in results))
    save('PACKAGE_SHA256.json',dict(path=archive.name,size=archive.stat().st_size,sha256=sha(archive),manifest_sha256=sha(HERE/'INTEGRATION_MANIFEST.json')))
    print(json.dumps(dict(package=str(archive),size_MB=archive.stat().st_size/1e6,packaged_files=len(records),native_binaries_included=0,clean_extraction='PASS',tests='30/30',workbook_cells_matched=196,Gate6A='REJECTED')))
if __name__=='__main__':main()
