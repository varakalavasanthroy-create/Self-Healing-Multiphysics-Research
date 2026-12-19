import unittest,json,hashlib,tempfile,sys,math
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE/'MECHANICAL_FLUENT_COUPLING'))
from validate_transfer import validate
class WorkflowTests(unittest.TestCase):
 def test_all_candidates(self):
  files=list((HERE/'project/01_case_registry/cases').glob('*.json'))
  self.assertEqual(len(files),240)
  ids=[json.loads(p.read_text())['case_id'] for p in files]
  self.assertEqual(len(set(ids)),240)
  self.assertEqual({f'G{g:02d}_C{c:02d}_M{m}' for g in range(1,13) for c in range(1,6) for m in range(1,5)},set(ids))
 def test_baseline_preserved(self):
  for r in json.loads((HERE/'project/00_original_workspace/BASELINE.json').read_text()):
   self.assertEqual(hashlib.sha256(Path(r['source']).read_bytes()).hexdigest(),r['sha256'])
   self.assertEqual(hashlib.sha256(Path(r['backup']).read_bytes()).hexdigest(),r['sha256'])
 def test_transfer_guards(self):
  with tempfile.TemporaryDirectory() as d:
   p=Path(d)/'source.rst';p.write_bytes(b'SYNTHETIC_CONTRACT_TEST_NOT_SOLVER_DATA')
   m=dict(case_id='G01_C01_M1',source_file=p.name,source_sha256=hashlib.sha256(p.read_bytes()).hexdigest(),mechanical_verified=True,units='SI',frame='GLOBAL_CARTESIAN',normal=[0,1,0],lower_m=[[0,0,0]],upper_m=[[0,1e-6,0]],face_area_m2=[1e-6],fluid_volume_m3=1e-12,connectivity_verified=True,topology_change_supported=True)
   self.assertAlmostEqual(validate(m,d)['mapped_volume_m3'],1e-12)
   for key,bad in [('units','mm'),('mechanical_verified',False),('source_sha256','bad'),('fluid_volume_m3',1e-9),('upper_m',[[0,0,0]]),('source_file','../outside.rst')]:
    with self.subTest(key=key),self.assertRaises(ValueError):validate({**m,key:bad},d)
 def test_python_integral_crosscheck(self):
  # Independent quadrature of dt/dx rather than MATLAB quadratic inversion.
  result=HERE/'project/08_results/matlab/execution.json'
  r=json.loads(result.read_text());self.assertNotEqual(r['status'],'FAILED')
  out=r['finite_slit_fixture'];times=[0,1e-6,1e-4,1,1e6]
  for t,x,v in zip(times,out['front_m'],out['filled_m3']):
   dt_dx=lambda s:(1e-4*2e-6)*(1e12+12*.004*s/(1e-4*(2e-6)**3))/16000
   integral=x*(dt_dx(0)+dt_dx(x))/2
   self.assertAlmostEqual(integral,min(t,out['stopTime_s']),delta=max(1e-15,integral*1e-12))
   self.assertAlmostEqual(v,x*1e-4*2e-6,delta=1e-27)
if __name__=='__main__':unittest.main(verbosity=2)
