"""Resume qualification in fixed order after four baseline loadings finish.
No production expansion while fracture/contact/convergence gates are open.
"""
import json,subprocess,time,os
from pathlib import Path
from campaign import HERE,ROOT,deck,solve,save
from reduce import reduce
from pressure_equivalent import run as pressure_run
def main():
 # A bounded wait for this campaign's known, already running baseline batch.
 deadline=time.monotonic()+1500
 while not (HERE/'runs/G01_C01_M4/L0_A01/metrics.json').exists():
  for mode in [2,3,4]:
   f=HERE/'runs'/f'G01_C01_M{mode}'/'L0_A01/execution.json'
   if f.exists() and json.loads(f.read_text())['status']=='FAILED':raise RuntimeError(f'Baseline mode{mode} failed; inspect preserved attempt')
  if time.monotonic()>deadline:raise RuntimeError('Baseline batch did not finish within25min; inspect logs')
  time.sleep(10)
 # Restore the preserved analytical fluid bulk modulus in a new attempt;
 # the earlier2GPa records remain an explicitly separate parameter variant.
 corrected=HERE/'runs/G01_C01_M1/L0_A03'
 if not corrected.exists():solve(deck(0,1,'A03',1.5e9))
 if not (corrected/'metrics.json').exists():reduce(corrected)
 source=corrected
 if not (source.parent/(source.name+'_pressure_equivalent')).exists():pressure_run(source)
 for level in [1,2]:
  mat=HERE/'matlab'/f'L{level}_K1500000000'/'execution.json'
  if not mat.exists():
   options=sorted(Path(os.environ.get('ProgramFiles','C:/Program Files')).glob('MATLAB/R*/bin/matlab.exe'),reverse=True)
   exe=Path(os.environ['SHC_MATLAB']) if os.environ.get('SHC_MATLAB') else options[0] if options else None
   if exe is None:raise RuntimeError('MATLAB executable unavailable; configure SHC_MATLAB')
   expression="addpath('"+str(HERE).replace('\\','/').replace("'","''")+f"');matlabBaseline({level},1.5e9)"
   log=HERE/f'MATLAB_L{level}.log'
   code=subprocess.run([str(exe),'-batch',expression,'-logfile',str(log)],cwd=ROOT,creationflags=subprocess.CREATE_NO_WINDOW,timeout=900).returncode
   if code or not mat.exists():raise RuntimeError('Independent MATLAB refinement failed; preserve attempt')
  folder=HERE/'runs/G01_C01_M1'/f'L{level}_A01'
  if not folder.exists():solve(deck(level,1,'A01',1.5e9))
  if not (folder/'metrics.json').exists():reduce(folder)
 save(HERE/'QUALIFICATION_SEQUENCE.json',{'status':'EXECUTED_BASELINE_MODES_AND_MODE_I_REFINEMENTS','remaining':'Inspect convergence; other crack/shape classes remain gated; mixed-mode and shear contact unresolved','production_expansion':False})
if __name__=='__main__':
 main()
