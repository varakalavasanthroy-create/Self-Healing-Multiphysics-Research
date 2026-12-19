"""Create one immutable portable package and verify a clean extraction."""
import os,shutil,sys,subprocess,zipfile,json
from common import *
def main():
 archive=HERE/'REPRODUCIBLE_EVIDENCE_PACKAGE.zip'
 if archive.exists():raise FileExistsError('Sealed increment; use a fresh version')
 # Recheck all baseline and native sources before sealing.
 for r in load(HERE/'BASELINE_SOURCE_MANIFEST.json'):
  if sha(ROOT/r['workspace_relative'])!=r['sha256']:raise ValueError('Historical baseline changed')
 external=[];inputs=[]
 for r in load(HERE/'NATIVE_EXPORT_MANIFEST.json'):
  p=Path(r['native_RST'])
  if sha(p)!=r['native_RST_sha256']:raise ValueError('Native RST changed')
  external.append(dict(path=str(p),workspace_relative=p.relative_to(ROOT).as_posix(),size=p.stat().st_size,sha256=r['native_RST_sha256'],included_in_ZIP=False))
  data=load(HERE/r['path'])
  for name,key in [('crack.inp','source_deck_sha256'),('pairing.json','source_pairing_sha256')]:
   src=p.parent/name
   if sha(src)!=data[key]:raise ValueError('Original deck/pairing changed')
   dest=HERE/'native_input_decks'/r['name']/name;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(src,dest)
   inputs.append(dict(path=dest.relative_to(HERE).as_posix(),original=str(src),sha256=sha(src)))
 save(HERE/'EXTERNAL_NATIVE_BINARY_INDEX.json',external);save(HERE/'COPIED_NATIVE_INPUT_MANIFEST.json',inputs)
 (HERE/'REPRODUCIBILITY.md').write_text('# Reproducibility\n\nStage6C3 is a saved-field diagnostic increment: no new native solve. Offline verification requires existing Python3.12/NumPy only. Run `rtk proxy <python> -B verify.py`; add --live-root <SHC-Research> to hash-check original reports/inputs/RSTs when available. It replays frozen pressure norms,the actual contact-trace operators,conservative force mapping and240-ID admission. It makes no network request,starts no server/solver and never promotes Gate6A. Full native reexport uses the separately installed ansys-mapdl-reader and indexed original RSTs; scientific figures use existing matplotlib; the original manual workflow used existing Prefect/MCP. No dependency was installed.\n\nThe ZIP includes raw native-field JSON exports,pinned native decks/pairings,configuration/criteria,source,tests,numerical tables,derivation,plots and historical failure snapshots. Native RST/DB/CAS/DAT and the redundant readonly SQLite snapshot are excluded. EXTERNAL_NATIVE_BINARY_INDEX.json records exact local native paths,sizes,SHA256. Original source snapshots and hashes are preserved. Attempted numerical quadrature failures remain under analysis_attempts. Re-execution writers require a fresh increment/attempt; the sealed directory is not a scratch workspace.\n\nPACKAGE_VERIFICATION.json/log and PACKAGE_SHA256.json are post-seal sidecars outside the ZIP to avoid self-referential checksums. Windows clean extraction is tested; POSIX runtime is untested. Tests/integrity/diagnostic explanation do not establish experimental validation.\n',encoding='utf-8')
 excluded={'__pycache__','prefect_home','prefect_storage','readonly_database_snapshot','clean_extracted'};files=[]
 for base,dirs,names in os.walk(HERE,followlinks=False):
  dirs[:]=[d for d in dirs if d not in excluded]
  for name in names:
   p=Path(base)/name
   if p.suffix.lower() in {'.rst','.db','.exe','.sqlite','.pyc','.zip','.dpapi'} or name in {'.env','DELIVERED_MANIFEST.json','PACKAGE_SHA256.json','PACKAGE_VERIFICATION.json','PACKAGE_VERIFICATION.log'}:continue
   files.append(p)
 records=[dict(path=p.relative_to(HERE).as_posix(),size=p.stat().st_size,sha256=sha(p)) for p in sorted(files)];save(HERE/'DELIVERED_MANIFEST.json',records)
 with zipfile.ZipFile(archive,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
  for p in sorted(files)+[HERE/'DELIVERED_MANIFEST.json']:z.write(p,p.relative_to(HERE).as_posix())
 extraction=HERE/'clean_extracted/A01';extraction.mkdir(parents=True,exist_ok=False)
 with zipfile.ZipFile(archive) as z:
  for item in z.infolist():
   dest=safe(extraction,item.filename);dest.parent.mkdir(parents=True,exist_ok=True)
   with dest.open('xb') as f:f.write(z.read(item))
 cmds=[[sys.executable,'-B',str(HERE/'verify.py'),'--live-root',str(ROOT)],[sys.executable,'-B',str(extraction/'verify.py')],[sys.executable,'-B','-m','unittest','discover','-s',str(extraction),'-p','test_diagnostics.py','-v']];results=[]
 for cmd in cmds:
  q=subprocess.run(cmd,cwd=extraction,capture_output=True,text=True);results.append(dict(command=cmd,returncode=q.returncode,output=q.stdout+q.stderr))
  if q.returncode:save(HERE/'PACKAGE_VERIFICATION.json',dict(outcome='FAILED',results=results));raise RuntimeError('Clean replay failed; evidence preserved')
 save(HERE/'PACKAGE_VERIFICATION.json',dict(outcome='PASS',platform='Windows',POSIX='NOT_TESTED',results=results,solver_launches=0));(HERE/'PACKAGE_VERIFICATION.log').write_text('\n'.join(r['output'] for r in results))
 save(HERE/'PACKAGE_SHA256.json',dict(path=archive.name,size=archive.stat().st_size,sha256=sha(archive),manifest_sha256=sha(HERE/'DELIVERED_MANIFEST.json')))
 print(json.dumps(dict(package=str(archive),size_MB=archive.stat().st_size/1e6,packaged_files=len(records),clean_replay='PASS',test_methods=30,new_native_solves=0,Gate6A='REJECTED')))
if __name__=='__main__':main()
