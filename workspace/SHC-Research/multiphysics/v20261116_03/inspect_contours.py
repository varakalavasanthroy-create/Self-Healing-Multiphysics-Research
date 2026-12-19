"""Read-only native contour listing in a fresh directory; never solves."""
from pathlib import Path
import json,subprocess,os,psutil,msvcrt,argparse,re
from integrity import sha
HERE=Path(__file__).parent;ROOT=Path(os.environ.get('SHC_WORKSPACE',HERE.parents[1]));SOURCE=ROOT/'multiphysics/v20261115_02/runs/G01_C01_M1/L0_A03_pressure_equivalent'
def main():
 parser=argparse.ArgumentParser();parser.add_argument('--attempt',default='A02');args=parser.parse_args();assert re.fullmatch(r'A[0-9]+',args.attempt)
 out=HERE/f'native_contour_listing_{args.attempt}';out.mkdir(exist_ok=False);files=[SOURCE/'model.db',SOURCE/'model.rst'];result={'operation':'READ_ONLY_NO_SOLVE','status':'BLOCKED'}
 if not all(p.exists() for p in files):result['error']='Saved DB/RST unavailable';(out/'execution.json').write_text(json.dumps(result));return
 before={p.name:sha(p) for p in files};ct=json.loads((SOURCE/'input.json').read_text())['front_query_node'];exe=Path(os.environ.get('SHC_MAPDL','C:/Program Files/ANSYS Inc/v261/ansys/bin/winx64/ANSYS261.exe'))
 if any((p.info['name'] or '').lower() in ['ansys.exe','ansys261.exe','fluent.exe','ansyswbu.exe'] for p in psutil.process_iter(['name'])):result['error']='Existing native engineering process preserved';(out/'execution.json').write_text(json.dumps(result));return
 deck=f"RESUME,'{(SOURCE/'model').as_posix()}',db\n/FILNAME,contour_audit\n/PREP7\nCINT,LIST,1\n"
 for c in range(1,5):deck+=f'CINT,LIST,1,ELEM,{ct},{c}\n'
 deck+='FINISH\n/EXIT,NOSAVE\n';(out/'probe.inp').write_text(deck)
 with (ROOT/'logs/heavy-solver.lock').open('a+b') as lock:
  lock.seek(0);msvcrt.locking(lock.fileno(),msvcrt.LK_NBLCK,1)
  try:
   p=subprocess.run([str(exe),'-b','-smp','-np','1','-m','1024','-j','contour_audit','-i','probe.inp','-o','probe.out'],cwd=out,capture_output=True,timeout=180,creationflags=subprocess.CREATE_NO_WINDOW)
   (out/'launcher.log').write_bytes(p.stdout+p.stderr);text=(out/'probe.out').read_text(errors='replace');result.update(exit_code=p.returncode,errors=text.count('*** ERROR ***'),warnings=text.count('*** WARNING ***'),status='EXECUTED_LISTING_REVIEW_WARNINGS' if p.returncode==0 and '*** ERROR ***' not in text and 'not a recognized' not in text else 'FAILED')
  finally:lock.seek(0);msvcrt.locking(lock.fileno(),msvcrt.LK_UNLCK,1)
 result['sources_unchanged']=all(sha(p)==before[p.name] for p in files);result['source_sha256']=before;result['command']=[str(exe),'-b','-smp','-np','1','-m','1024','-j','contour_audit','-i','probe.inp','-o','probe.out'];(out/'execution.json').write_text(json.dumps(result,indent=2));print(result)
if __name__=='__main__':main()
