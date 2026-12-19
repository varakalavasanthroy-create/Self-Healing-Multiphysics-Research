from common import *
def main():
 dest=HERE/'FAILED_PACKAGE_A01';dest.mkdir(exist_ok=False);rows=[]
 for name in ['DELIVERED_MANIFEST.json','REPRODUCIBLE_EVIDENCE_PACKAGE.zip','PACKAGE_SHA256.json','CLEAN_VERIFICATION.log','CLEAN_VERIFICATION.json']:
  p=safe(HERE,name);out=safe(HERE,'FAILED_PACKAGE_A01/'+name)
  if not p.is_file() or out.exists():raise ValueError('Unsafe/unexpected archive paths')
  digest=sha(p);size=p.stat().st_size;p.rename(out);rows.append(dict(path=out.relative_to(HERE).as_posix(),sha256=digest,size=size,packaged_binary=False if name.endswith('.zip') else True))
 save(HERE/'FAILED_PACKAGE_INDEX.json',dict(reason='Root-name exclusion also omitted nested baseline DELIVERED_MANIFEST.json; clean extraction correctly failed closed. Native/source files unchanged. Repaired selection excludes only root manifest names.',files=rows,old_clean_extraction_preserved=True))
 with (HERE/'FAILURE_REGISTER.csv').open('a',newline='',encoding='utf-8') as f:
  csv.DictWriter(f,fieldnames=['id','status','reason','evidence']).writerow(dict(id='PACKAGE_A01',status='FAILED_CLEAN_REPLAY_RETAINED',reason='Nested baseline manifest omitted. Selection corrected before B01; no numeric thresholds or native fields changed.',evidence='FAILED_PACKAGE_INDEX.json'))
 print('Failed package and clean-extraction evidence retained without deleting/moving any native artifact.')
if __name__=='__main__':main()
