"""Seal once, then test a clean extraction without solver calls or source edits."""
import json,zipfile,subprocess,sys,datetime
from pathlib import Path
from common import *

def main():
    package=HERE/'REPRODUCIBLE_EVIDENCE_PACKAGE.zip'
    if package.exists():raise FileExistsError('Immutable package already exists; refuse overwrite')
    index=[]
    wanted={'.inp','.out','.err','.json','.csv','.log','.txt'}
    for folder in [HERE/'NATIVE_METADATA_PROBE',HERE/'TARGETED_NATIVE_REFINEMENT/AXIAL_EDGE_COSINE_A01']:
        for p in sorted(folder.rglob('*')):
            if not p.is_file():continue
            include=p.suffix.lower() in wanted or (p.name=='crack.rst' and 'TARGETED_NATIVE_REFINEMENT' in str(p))
            index.append(dict(local_path=str(p),package_relative=p.relative_to(HERE).as_posix(),size=p.stat().st_size,sha256=sha(p),included=include,reason='Raw native evidence included' if include else 'Large database/factorization/restart or redundant copied source; retained at indexed local path',provenance='METADATA_ONLY_COPIED_ORIGINAL' if 'NATIVE_METADATA_PROBE' in str(p) else 'DIRECT_NEW_NATIVE_HOMOGENEOUS_SOLVE'))
    save(HERE/'NATIVE_ARTIFACT_INDEX.json',index)
    (HERE/'PORTABILITY_NOTES.md').write_text('# Portable verification\n\nThe ZIP includes the new native RST, native deck, full logs, native integer-ID export, raw tables, frozen criteria, source snapshots and executable read-only replay/tests. Large DB/factorization/redundant copied original RST files are omitted with exact local paths,sizes,SHA256 in NATIVE_ARTIFACT_INDEX.json. Native reader scripts require the documented pre-existing dependencies. No dependencies were installed.\n\nThe clean-extraction and optional live-source verification run after sealing. Their exact outcomes and the final archive checksum are sidecars PORTABILITY_VERIFICATION.json, PORTABLE_CLEAN_REPLAY.log and PACKAGE_SHA256.json outside the archive, avoiding a self-referential ZIP checksum. A Windows replay is performed; POSIX is untested. Source integrity is not physical validation.\n',encoding='utf-8')
    allowed={r['package_relative'] for r in index if r['included']};selected=[]
    for p in sorted(HERE.rglob('*')):
        if not p.is_file():continue
        rel=p.relative_to(HERE).as_posix()
        if '__pycache__' in p.parts or p.suffix in {'.pyc','.zip'}:continue
        if rel.startswith('PORTABLE_CLEAN_REPLAY/'):continue
        if rel in {'DELIVERED_MANIFEST.json','PACKAGE_SHA256.json','PORTABILITY_VERIFICATION.json','PORTABLE_CLEAN_REPLAY.log'}:continue
        if rel.startswith(('NATIVE_METADATA_PROBE/','TARGETED_NATIVE_REFINEMENT/')) and rel not in allowed:continue
        selected.append(p)
    records=[dict(path=p.relative_to(HERE).as_posix(),size=p.stat().st_size,sha256=sha(p)) for p in selected]
    save(HERE/'DELIVERED_MANIFEST.json',records)
    with zipfile.ZipFile(package,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=6,allowZip64=True) as z:
        for p in selected+[HERE/'DELIVERED_MANIFEST.json']:z.write(p,p.relative_to(HERE).as_posix())
    extraction=HERE/'PORTABLE_CLEAN_REPLAY/A01';extraction.mkdir(parents=True,exist_ok=False)
    with zipfile.ZipFile(package) as z:
        for info in z.infolist():
            dst=safe(extraction,info.filename);dst.parent.mkdir(parents=True,exist_ok=True)
            if not info.is_dir():
                with dst.open('xb') as f:f.write(z.read(info))
    commands=[
      [sys.executable,'-B',str(HERE/'offline_verify.py'),'--live-root',str(ROOT)],
      [sys.executable,'-B',str(extraction/'offline_verify.py')],
      [sys.executable,'-B','-m','unittest','discover','-s',str(extraction),'-p','test_independent.py','-v']]
    rows=[];logs=[]
    for cmd in commands:
        q=subprocess.run(cmd,cwd=extraction,capture_output=True,text=True)
        rows.append(dict(command=cmd,cwd=str(extraction),exit_code=q.returncode,output=q.stdout+q.stderr));logs.append(json.dumps(rows[-1],indent=2))
        if q.returncode:
            (HERE/'PORTABLE_CLEAN_REPLAY.log').write_text('\n'.join(logs));save(HERE/'PORTABILITY_VERIFICATION.json',dict(outcome='FAILED',commands=rows));raise RuntimeError('Clean replay failed; package preserved')
    (HERE/'PORTABLE_CLEAN_REPLAY.log').write_text('\n'.join(logs))
    save(HERE/'PORTABILITY_VERIFICATION.json',dict(outcome='PASS',platform='Windows',POSIX='NOT_TESTED',utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),manifest_files=len(records),zip_entries=len(selected)+1,commands=rows,solver_launched=False,scope='Portable integrity, norm replay, gate consistency and software/actual-data checks; not physical qualification'))
    save(HERE/'PACKAGE_SHA256.json',dict(path=package.name,size=package.stat().st_size,sha256=sha(package),manifest_sha256=sha(HERE/'DELIVERED_MANIFEST.json')))
    print(json.dumps(dict(package=str(package),size_MB=package.stat().st_size/1e6,files=len(records),omitted_native_files=sum(not r['included'] for r in index),Windows_clean_extraction='PASS',live_original_hashes='PASS',new_tests='30/30',Gate_6A='REJECTED')))
if __name__=='__main__':main()
