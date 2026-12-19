"""Independent quadrature and adaptive-ODE checks of saved MATLAB numbers."""
import json
import math
from pathlib import Path
import platform
import sys
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
import scipy
from scipy.integrate import quad,solve_ivp
from shc.literature_inventory import file_hash
BASE=ROOT/'research/literature/v20261108_corpus_01'
execution=json.loads((BASE/'MATLAB_EXECUTION.json').read_text())
path=Path(execution['result']);mat=json.loads(path.read_text());p=mat['inputs'];r=mat['result']
checks=[]
def check(name,actual,expected,tolerance):
    error=abs(actual-expected)/max(abs(expected),1e-300)
    checks.append({'name':name,'actual':actual,'expected':expected,'relative_error':error,'prespecified_relative_tolerance':tolerance,'passed':error<=tolerance})
R=p['D']/2;Ri=R-p['t']
outer=quad(lambda z:math.pi*(R*R-z*z),-R,R,epsabs=1e-30,epsrel=1e-13)[0]
inner=quad(lambda z:math.pi*(Ri*Ri-z*z),-Ri,Ri,epsabs=1e-30,epsrel=1e-13)[0]
check('outer_volume_by_cross_section_quadrature',r['capsule_volume'],outer,1e-12)
check('core_volume_by_cross_section_quadrature',r['core_volume'],inner,1e-12)
check('cube_volume_fraction',outer/r['cube_side']**3,p['vf'],1e-12)
check('planar_encounter_mean_by_slab_integration',r['ideal_intersections_per_area'],quad(lambda z:r['number_density'],-R,R,epsabs=1e-5)[0],1e-12)
check('ideal_supply_dimensions_volume_per_area',r['ideal_supply_per_area'],r['number_density']*p['D']*inner,1e-12)
# Direct force-balance ODE, independently integrated in x (not x-squared).
dp=2*p['gamma']*math.cos(p['theta'])/p['h']
speed=lambda t,x:[p['h']**2*dp/(12*p['mu']*x[0])]
xmax=p['x0']+p['reservoir']/(p['w']*p['h'])
def supply_event(t,x):return xmax-x[0]
supply_event.terminal=True;supply_event.direction=-1
ode=solve_ivp(speed,(0,100),[p['x0']],events=supply_event,rtol=1e-10,atol=1e-15,dense_output=True,max_step=.001)
assert ode.success and len(ode.t_events[0])==1
te=float(ode.t_events[0][0])
for i,t in enumerate(p['time']):
    independent=float(ode.sol(min(t,te))[0])
    check('finite_supply_front_t_'+str(t),r['front'][i],independent,2e-9)
    volume=p['w']*p['h']*(independent-p['x0'])
    check('delivered_volume_t_'+str(t),r['delivered_volume'][i]+1e-30,volume+1e-30,2e-9)
check('finite_supply_stop_time',te,(xmax*xmax-p['x0']**2)/r['front_square_rate'],2e-9)
for t in [.001,.005,.01]:
    x=float(ode.sol(t)[0]);analytic=math.sqrt(p['x0']**2+r['front_square_rate']*t)
    check('uncapped_front_ODE_t_'+str(t),x,analytic,2e-9)
assert r['physical_validation']=='NOT_ESTABLISHED'
output={'execution_id':'literature_independent_20261108_corpus_01','case_id':execution['case_id'],
    'software':{'python':platform.python_version(),'scipy':scipy.__version__},'input_result_sha256':file_hash(path),
    'checker_sha256':file_hash(Path(__file__)),'checks':checks,'all_passed':all(c['passed'] for c in checks),
    'classification':'VERIFIED_CODE_ONLY','physical_validation':'NOT_ESTABLISHED',
    'scope':'Independent numerical quadrature and adaptive ODE; synthetic ideal geometry/transport; no experimental calibration or CFD execution'}
(BASE/'INDEPENDENT_CHECKS.json').write_text(json.dumps(output,indent=2),encoding='utf-8')
print(json.dumps({'checks':len(checks),'passed':output['all_passed'],'case_id':execution['case_id']}))
assert output['all_passed']
