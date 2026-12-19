"""Check postprocessor syntax and independent whole-face counterexamples."""
import ast
import json
from pathlib import Path
import numpy as np
from certify_whole_face_vector_gap import certify,control
from ce_quadrature_coupon import shape

HERE=Path(__file__).resolve().parent
for name in ('read_composite64_native.py','certify_whole_face_vector_gap.py',
             'assemble_stage7_evidence.py','write_stage7_report.py',
             'verify_evidence_package.py','finish_native_readback.py','package_stage7.py'):
    ast.parse((HERE/name).read_text(encoding='utf8'),filename=name)
constant=np.zeros((6,3));constant[:,1]=.5
assert certify(constant,1.,1e-12)['certified']
oscillatory=np.zeros((6,3));oscillatory[3:,1]=.9
assert np.max(np.linalg.norm(oscillatory,axis=1))<1
assert np.linalg.norm(shape(np.ones(3)/3)@oscillatory)>1
assert not certify(oscillatory,1.,1e-12)['certified']
rotated=np.zeros((6,3));rotated[:,0]=rotated[:,1]=.8
assert not certify(rotated,1.,1e-12)['certified']
rng=np.random.default_rng(3759)
values=rng.normal(size=(6,3));bary=rng.dirichlet([1,1,1],size=300)
actual=np.array([shape(x) for x in bary])@values
assert np.linalg.norm(actual,axis=1).max()<=np.linalg.norm(control(values),axis=1).max()+1e-12
receipt={'status':'PASS','checks':['worker_syntax','constant_below_threshold',
 'interior_excursion_with_all_nodal_values_below_threshold_rejected',
 'orientation_change_sufficient_bound_rejected','Bernstein_convex_hull_samples'],
 'native_solver_launched':False,'native_measurements_added':False}
with (HERE/'POSTPROCESSOR_PREFLIGHT_TESTS.json').open('x',encoding='utf8') as f:json.dump(receipt,f,indent=2)
print(json.dumps(receipt,indent=2))
