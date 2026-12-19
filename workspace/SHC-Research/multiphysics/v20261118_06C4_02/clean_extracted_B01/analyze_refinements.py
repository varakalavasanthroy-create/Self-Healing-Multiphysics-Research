from common import *
from analyze_native import one
import msvcrt,psutil
def main():
 if load(HERE/'NATIVE_MATRIX_EXPORTS/A02/EXECUTION.json')['errors']:raise ValueError('Native export errors')
 with (ROOT/'logs/heavy-solver.lock').open('a+b') as lock:
  lock.seek(0);msvcrt.locking(lock.fileno(),msvcrt.LK_NBLCK,1)
  try:
   if psutil.virtual_memory().available<8*2**30 or any(any(n in (p.info['name'] or '').lower() for n in ['ansys','fluent','matlab']) for p in psutil.process_iter(['name'])):raise RuntimeError('Resource gate blocked')
   rows=[one(n,'A02') for n in ['PURE_LM_N8','PURE_LM_N12','ORIGINAL_CYLINDER_PURE_LM']];save(HERE/'REFINED_NATIVE_OPERATOR_RESULTS.json',rows)
  finally:lock.seek(0);msvcrt.locking(lock.fileno(),msvcrt.LK_UNLCK,1)
if __name__=='__main__':main()
