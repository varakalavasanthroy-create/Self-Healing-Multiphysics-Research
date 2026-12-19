"""Resume only missing read-only algebraic results; no completed FE rerun."""
from common import *
from analyze_native import one
import msvcrt,psutil
def main():
 save(HERE/'NUMERICAL_FAILURE_A01.json',dict(case='PURE_LM_N12',attempt='Default ARPACK whichLM,k2,ncv20,tol1e-10,maxiter2000',failure='ArpackNoConvergence:2001 iterations,0/2 eigenvectors converged at largest-magnitude step',native_matrix_sha256=sha(HERE/'NATIVE_MATRIX_EXPORTS/A02/PURE_LM_N12.hb'),acceptance_changed=False,new_attempt='Separate LA/SA k1,ncv64,maxiter600,tol1e-10; same eigenpair residual acceptance1e-8; no native model change',status='FAILED_ATTEMPT_RETAINED',native_SOLVE_commands=0))
 with (ROOT/'logs/heavy-solver.lock').open('a+b') as lock:
  lock.seek(0);msvcrt.locking(lock.fileno(),msvcrt.LK_NBLCK,1)
  try:
   if psutil.virtual_memory().available<8*2**30 or any(any(n in (p.info['name'] or '').lower() for n in ['ansys','fluent','matlab']) for p in psutil.process_iter(['name'])):raise RuntimeError('Resource blocked')
   original=one('ORIGINAL_CYLINDER_PURE_LM','A02');fine=one('PURE_LM_N12','A02');rows=[load(HERE/'OPERATOR_RESULTS/PURE_LM_N8/RESULTS.json'),fine,original];save(HERE/'REFINED_NATIVE_OPERATOR_RESULTS.json',rows)
  finally:lock.seek(0);msvcrt.locking(lock.fileno(),msvcrt.LK_UNLCK,1)
if __name__=='__main__':main()
