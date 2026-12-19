"""Fresh native reruns for corrected print instrumentation; no gate changes."""
import json,time,shutil
from run import HERE,solve,save,sha
def family_run(family):
 for level in range(3):
  src=HERE/'HOMOGENEOUS_BENCHMARK'/f'{family}_L{level}';out=src.parent/f'{family}_L{level}_A02';out.mkdir(exist_ok=False)
  for n in ['manifest.json','input.json']:shutil.copy2(src/n,out/n)
  s=(src/'crack.inp').read_text().replace('/OUTPUT,contour_domains,txt','/GOPR\n/OUTPUT,contour_domains,txt').replace('/OUTPUT\nFINISH','/OUTPUT\n/NOPR\nFINISH')
  (out/'crack.inp').write_text(s);d=json.loads((out/'input.json').read_text());d['deck_sha256']=sha(out/'crack.inp');d['source_attempt']=src.name;save(out/'input.json',d)
  print(out.name,solve(out)['status'],flush=True)
def main():
 for family in ['I','II','III','I_II_III']:family_run(family)
if __name__=='__main__':main()
