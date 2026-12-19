"""Native read-only POST1 FSUM; never SOLVE or SAVE previous databases."""
from common import *
import subprocess,time,psutil,msvcrt,re
NAMES=['AL_GAUSS','AL_PROJECTED','NORMAL_LM_DUAL','PURE_LM_NODAL']
def main(names=None,label='A01'):
 names=names or NAMES
 folder=HERE/'NATIVE_CONTACT_ATTEMPTS'/('READONLY_FORCE_PROBE_'+label);folder.mkdir(exist_ok=False)
 lines=[];pins={}
 for name in names:
  src=HERE/'NATIVE_CONTACT_ATTEMPTS'/name;m=load(src/'model.json');p=src/'patch';pins[str(p.with_suffix('.rst'))]=sha(p.with_suffix('.rst'));pins[str(p.with_suffix('.db'))]=sha(p.with_suffix('.db'))
  lines+=['/CLEAR',f"RESUME,'{p.as_posix()}',db",'/POST1',f"FILE,'{p.as_posix()}',rst",'SET,LAST','RSYS,0','ESEL,S,TYPE,,3']
  for side,key in [('LOWER','nodes'),('UPPER','upper')]:
   lines+=['NSEL,NONE']+[f'NSEL,A,NODE,,{a}' for a in sorted({a for f in m['faces'] for a in f[key]})]
   lines += [f'/COM,BEGIN_FSUM_{name}_{side}','FSUM,,CONT',f'/COM,END_FSUM_{name}_{side}']
  lines+=['ALLSEL,ALL']
 lines+=['FINISH','/EXIT,NOSAVE']
 note(folder/'probe.inp','\n'.join(lines)+'\n');save(folder/'SOURCE_PINS.json',pins)
 with (ROOT/'logs/heavy-solver.lock').open('a+b') as lock:
  lock.seek(0);msvcrt.locking(lock.fileno(),msvcrt.LK_NBLCK,1)
  try:
   heavy=[p.info for p in psutil.process_iter(['pid','name']) if any(s in (p.info['name'] or '').lower() for s in ['ansys','fluent','matlab'])]
   if heavy or psutil.virtual_memory().available<8*2**30:raise RuntimeError('Resource gate blocked')
   cmd=[str(EXE),'-b','-smp','-np','2','-m','1024','-j','probe','-i','probe.inp','-o','probe.out'];t=time.monotonic()
   with (folder/'launcher.log').open('xb') as f:
    child=subprocess.Popen(cmd,cwd=folder,stdout=f,stderr=subprocess.STDOUT,creationflags=subprocess.CREATE_NO_WINDOW)
    try:rc=child.wait(timeout=180)
    except subprocess.TimeoutExpired:save(folder/'EXECUTION.json',dict(command=cmd,exit_code=None,pid=child.pid,status='DEADLINE_NO_PROCESS_TERMINATED'));raise
   save(folder/'EXECUTION.json',dict(command=cmd,exit_code=rc,elapsed_s=time.monotonic()-t,mode='READ_ONLY_POST1_NO_SOLVE_NO_SAVE',input_sha256=sha(folder/'probe.inp')))
  finally:lock.seek(0);msvcrt.locking(lock.fileno(),msvcrt.LK_UNLCK,1)
 if any(sha(p)!=h for p,h in pins.items()):raise ValueError('Source changed during read-only probe')
 out=(folder/'probe.out').read_text(errors='replace');rows=[]
 for name in names:
  for side in ['LOWER','UPPER']:
   block=out.split(f'BEGIN_FSUM_{name}_{side}')[-1].split(f'END_FSUM_{name}_{side}')[0]
   vals={axis:float(value.replace('D','E'))*1e6 for axis,value in re.findall(r'\b(FX|FY|FZ)\s*=\s*([-+0-9.EeDd]+)',block)}
   rows.append(dict(name=name,side=side,**vals,source=str((folder/'probe.out').relative_to(HERE)),source_sha256=sha(folder/'probe.out')))
 if not all('FY' in r for r in rows):raise ValueError('Native FSUM output could not be parsed')
 csvout(HERE/('NATIVE_FSUM_FORCE_'+label+'.csv'),rows);print(json.dumps(rows))
if __name__=='__main__':
 import argparse
 p=argparse.ArgumentParser();p.add_argument('--names',nargs='+');p.add_argument('--label',default='A01');a=p.parse_args();main(a.names,a.label)
