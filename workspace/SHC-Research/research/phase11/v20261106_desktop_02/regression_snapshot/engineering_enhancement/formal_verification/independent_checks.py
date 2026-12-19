"""Independent scalar/closed-form audit of MATLAB outputs, standard library only.

Does not call production functions. Tensor solutions are separately checked by
the independently authored MATLAB mechanics suite, not reverse-certified here.
"""
import csv
import hashlib
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parent
run = max((ROOT/'runs').glob('run_*'), key=lambda p:p.stat().st_mtime)
summary = json.loads((run/'summary.json').read_text())
assert summary['status']=='VERIFIED_CONDITIONAL_DESIGN_SCREEN_COMPLETED'
connectedFolder=run/('connected_consistent' if (run/'connected_consistent').is_dir() else 'connected')
data=json.loads((connectedFolder/'connected_results.json').read_text())
m=data['mechanics']; checks=[]

def close(name,actual,expected,rtol=1e-6,atol=0):
    passed=abs(actual-expected)<=atol+rtol*abs(expected)
    checks.append(dict(name=name,actual=actual,expected=expected,relativeTolerance=rtol,passed=passed))
    if not passed:
        (run/'independent_failed_checks.json').write_text(json.dumps(checks,indent=2))
    assert passed, checks[-1]

def require(name,condition):
    checks.append(dict(name=name,passed=bool(condition)))
    if not condition:
        (run/'independent_failed_checks.json').write_text(json.dumps(checks,indent=2))
    assert condition,name

E=3.4e9; nu=.35; Ep=E/(1-nu*nu); K=421300; b=40.28e-6
x0=201e-6; L=.005; k=8*K/(Ep*math.sqrt(2*math.pi))
Ri=40.28e-6/2-2.38e-6; V=4*math.pi*Ri**3/3
Vs=4*math.pi*((40.28e-6/2)**3-Ri**3)/3
close('Applied G',m['G_PlaneStrain_J_m2'],K*K/Ep)
close('Critical GI plane strain',m['GIc_PlaneStrain_J_m2'],550000**2/Ep)
close('Critical GI plane stress',m['GIc_PlaneStress_J_m2'],550000**2/E)
require('Transport domain stays within declared near-tip extent',.005/m['specimenHalfCrack_m']<=.05)
close('Remote stress from specimen law',m['remoteStress_Pa'],K/math.sqrt(math.pi*.1))
close('Force from gross area',m['illustrativeForce_N'],m['remoteStress_Pa']*1e-5)
close('Reference shell volume',m['V0_m3'],Vs)
close('Stress amplification arithmetic',m['stressAmplification'],m['sampledShellPeak_Pa']/m['remoteStress_Pa'])
close('Weibull probability from volume hazard',m['assumedWeibullPf'],-math.expm1(-m['hazard']))
factor=(-math.log(.5)/m['hazard'])**.25
close('50 percent KI quantile',m['formalKAtPfTarget'],factor*K)
close('50 percent remote load quantile',m['formalRemoteStressAtPfTarget_Pa'],factor*m['remoteStress_Pa'])
require('Invalid fixed-crack threshold explicitly flagged',m['formalThresholdExceedsMatrixKIc'] and m['formalKAtPfTarget']>550000)

front=(x0**1.5+3*V/(2*b*k))**(2/3)
domain=2*b*k*(L**1.5-x0**1.5)/3
wet=(front-x0)/(L-x0)
gamma=.032;theta=math.radians(25);Rn=8*2.38e-6/(math.pi*(2e-6)**4)
# Integral of Rgeom/dp over V: exact for h=k sqrt(x), finite neck.
potential=12/(gamma*math.cos(theta)*k)*(x0**(-.5)*(front**2-x0**2)/2-2*(front**1.5-x0**1.5)/3)
potential+=b*k*k*Rn*(front**2-x0**2)/(4*gamma*math.cos(theta))
def beta(t):return (1-math.exp(-.0005*t))**2
def fluidity(t,mu0,reacting):
    count=400;dt=t/count
    def rate(z):return (max(1-beta(z)/.7,0)**2 if reacting else 1)/mu0
    return dt/3*(rate(0)+rate(t)+sum((4 if j%2 else 2)*rate(j*dt) for j in range(1,count)))
def arrival(mu0,reacting):
    lo=0.;hi=1.
    for _ in range(70):
        mid=(lo+hi)/2
        if fluidity(mid,mu0,reacting)<potential:lo=mid
        else:hi=mid
    return (lo+hi)/2
gel=-math.log(1-math.sqrt(.7))/.0005
for j,s in enumerate(data['scenarios']):
    require(f'{j} calibrated label remains false',s['calibrationStatus']=='NOT_CALIBRATED')
    if j in (0,2):
        close(f'{j} zero delivery',s['deliveredVolume_m3'],0,atol=1e-30)
        require(f'{j} no interface conversion invented',s['alpha'] is None)
        require(f'{j} zero candidate recovery',all(x==0 for x in s['etaG']))
        continue
    close(f'{j} finite available core',s['availableVolume_m3'],V)
    close(f'{j} available core delivered',s['deliveredVolume_m3'],V)
    close(f'{j} crack volume integral',s['domainVolume_m3'],domain,rtol=5e-6)
    close(f'{j} filled volume fraction',s['filledFraction'],V/domain,rtol=5e-6)
    close(f'{j} wetted area from front',s['wettedAreaFraction'],wet,rtol=5e-5)
    close(f'{j} independent hydraulic arrival',s['flowStop_s'],arrival(s['viscosity_Pa_s'],j==1),rtol=1e-4)
    close(f'{j} initial capillary neck flux',s['peakFlow_m3_s'],2*gamma*math.cos(theta)/(k*math.sqrt(x0)*s['viscosity_Pa_s']*Rn))
    if j==1:
        close('Exact alpha at 10000 s',s['alpha'],1-math.exp(-10),rtol=1e-7)
        close('Exact independent network at 10000 s',s['beta'],beta(10000),rtol=1e-7)
        close('Exact network gel event',s['gel_s'],gel,rtol=1e-6)
        for i in range(3):
            progress=max(beta(10000)-.2,0)/.8
            gc=wet*[100,150,200][i]*progress**[1,1.5,2][i]
            close(f'Healed Gc {i}',s['healedGc_J_m2'][i],gc,rtol=5e-5)
            close(f'Recovery ratio {i}',s['etaG'][i],gc/[550000**2/Ep,200,300][i],rtol=5e-5)
        for frame,t in enumerate(s['cureTime_s']):
            close(f'Conversion history frame {frame}',s['conversion'][frame],1-math.exp(-.001*t),rtol=1e-6,atol=1e-8)
            close(f'Network history frame {frame}',s['network'][frame],beta(t),rtol=1e-6,atol=1e-8)
            for mode in range(3):
                gc=wet*[100,150,200][mode]*(max(beta(t)-.2,0)/.8)**[1,1.5,2][mode]
                close(f'Recovery history frame {frame} mode {mode}',s['etaGHistory'][frame][mode],gc/[550000**2/Ep,200,300][mode],rtol=5e-5,atol=1e-8)
    else:require('Nonreacting reference has no healed bonds',all(x==0 for x in s['etaG']))

# Dimension vectors: mass, length, time, amount of substance, temperature.
Z=(0,0,0,0,0);Pa=(1,-1,-2,0,0);metre=(0,1,0,0,0);sec=(0,0,1,0,0)
def mul(a,b):return tuple(x+y for x,y in zip(a,b))
def powu(a,p):return tuple(x*p for x in a)
def div(a,b):return mul(a,powu(b,-1))
def dim(name,actual,expected):require('Dimensions: '+name,actual==expected)
Kunit=mul(Pa,powu(metre,.5));mu=(1,-1,-1,0,0);gammau=(1,0,-2,0,0)
dim('KI',mul(Pa,powu(metre,.5)),Kunit)
dim('G=K2/E',div(powu(Kunit,2),Pa),(1,0,-2,0,0))
dim('COD K/E sqrt(l)',mul(div(Kunit,Pa),powu(metre,.5)),metre)
dim('Weibull stress and volume ratios',mul(div(Pa,Pa),div(powu(metre,3),powu(metre,3))),Z)
dim('Capillary pressure gamma/h',div(gammau,metre),Pa)
dim('Neck geometric resistance l/r4',div(metre,powu(metre,4)),powu(metre,-3))
dim('Slit geometric resistance dx/(b h3)',div(metre,powu(metre,4)),powu(metre,-3))
dim('Q=dp/(mu Rgeom)',div(Pa,mul(mu,powu(metre,-3))),div(powu(metre,3),sec))
dim('Volume from Q dt',mul(div(powu(metre,3),sec),sec),powu(metre,3))
concentration=(0,-3,0,1,0);kp=(0,3,-1,-1,0)
dim('ROMP kp ca',mul(kp,concentration),powu(sec,-1))
dim('Catalyst activation ka cp',mul(powu(sec,-1),concentration),div(concentration,sec))
dim('Population supply n 2Ri V',mul(mul(powu(metre,-3),metre),powu(metre,3)),metre)
dim('Supply divided by mean gap',div(metre,metre),Z)
dim('Energy ratio etaG',div((1,0,-2,0,0),(1,0,-2,0,0)),Z)

with (run/'design_screen.csv').open() as f:
    designs=list(csv.DictReader(f))
for j,d in enumerate(designs):
    d={k:(v.lower() in ('1','true') if k=='pareto' else float(v)) for k,v in d.items()}
    D=d['D_m'];t=d['t_m'];n=d['n_m3'];a=D/2-t
    close(f'Design {j} phi',d['phi'],n*math.pi*D**3/6)
    require(f'Design {j} feasible',a>0 and d['phi']<=.1*(1+1e-12))
    close(f'Design {j} expected supply',d['supply_nominal_m'],n*2*a*(4*math.pi*a**3/3)*d['Pf_nominal'])
    h=-math.log1p(-d['Pf_nominal'])
    close(f'Design {j} stronger-shell endpoint',d['Pf_sigma400'],-math.expm1(-h*(120/400)**4),rtol=1e-6)
    close(f'Design {j} weaker-shell endpoint',d['Pf_sigma40'],-math.expm1(-h*(120/40)**4),rtol=1e-6)
    close(f'Design {j} capacity',d['capacity_nominal'],d['supply_nominal_m']/summary['optimization']['fixedMeanGap_m'])
    dominated=any(float(e['supply_sigma400_m'])>=d['supply_sigma400_m'] and float(e['phi'])<=d['phi'] and (float(e['supply_sigma400_m'])>d['supply_sigma400_m'] or float(e['phi'])<d['phi']) for e in designs)
    require(f'Design {j} Pareto membership',d['pareto']==(not dominated))
require('Worst unknown hydraulic access cannot promise healing',summary['optimization']['unconditionalWorstAccessSupply']==0)
result=dict(status='PASSED',count=len(checks),checks=checks,scope='Scalar arithmetic, dimensions and closed-form independent checks; not full tensor or experimental validation')
(run/'independent_scalar_checks.json').write_text(json.dumps(result,indent=2))
inputs=[]
base=ROOT.parent
for folder in [base/'framework',base/'corrected_model',base/'connected_assessment']:
    for p in sorted(folder.rglob('*.m')):
        inputs.append(dict(path=str(p.relative_to(base)),sha256=hashlib.sha256(p.read_bytes()).hexdigest()))
(run/'executed_source_snapshot.json').write_text(json.dumps(dict(scope='Post-execution source snapshot; historical generated MAT files excluded',files=inputs),indent=2))
o=summary['optimization'];best=o['bestGridDesign'];nominal=o['nominalBestGridDesign']
with (run/'local_sensitivity/conditional_sensitivity_elasticities.csv').open() as f:
    sensitivities=list(csv.DictReader(f))
ranking=sorted(sensitivities,key=lambda r:abs(float(r['assumedWeibullPf'])),reverse=True)
text=['# Formal verification and finite-grid design screen','',
    f"Run: `{run.name}`. MATLAB {data['matlabVersion']}. Target calibration OPEN.",'',
    f"Framework tests: {summary['framework']['passed']}/{summary['framework']['total']}; independent mechanics: {summary['independent']['passed']}/{summary['independent']['total']}; connected access groups: {summary['connected']['scenarioGroups']}; independent scalar/history/dimension/design assertions: {len(checks)} passed.",'',
    '## Consistent specimen fixture','',
    f"Formal connected result folder: `{connectedFolder.name}`. Assumed half-crack {m['specimenHalfCrack_m']*1000:.6g} mm, Y=1, area=10 mm2. Remote stress {m['remoteStress_Pa']/1e6:.6g} MPa; force {m['illustrativeForce_N']:.6g} N. Applied KI and local shell fields are unchanged. The formal Pf=50% matrix-stress quantile is {m['formalRemoteStressAtPfTarget_Pa']/1e6:.6g} MPa, above matrix initiation at {m['matrixCriticalRemoteStress_Pa']/1e6:.6g} MPa; it remains an inadmissible fixed-crack extrapolation.",'',
    'The earlier 1 mm half-crack illustration is preserved but cannot represent the same specimen as the 5 mm transport domain. The current formal fixture keeps the endpoint within 5% of half-crack length. This changes the illustrative force mapping; it does not establish experimental specimen geometry.', '',
    '## Design-screen result','',
    f"Evaluated {o['designCount']} feasible candidates across {o['geometryCount']} geometries. Pareto candidates: {o['paretoCount']}. Maximum finest-versus-middle hazard refinement difference: {o['maxHazardRefinementError']*100:.6g}% (acceptance 0.5%).",'',
    '| Parameter | Largest supply at sigma0=400 MPa endpoint |','|---|---:|',
    f"| Diameter | {best['D_m']*1e6:.6g} um |",f"| Thickness | {best['t_m']*1e6:.6g} um |",f"| Number density | {best['n_m3']:.6g} /m3 |",f"| Capsule volume fraction | {best['phi']*100:.6g}% |",f"| Nominal Pf | {best['Pf_nominal']:.6g} |",f"| Nominal volume-capacity ratio | {best['capacity_nominal']:.6g} |",f"| Strong-shell endpoint capacity ratio | {best['capacity_sigma400']:.6g} |",'',
    'The ratio compares ideal expected available liquid volume per crack area with mean gap. It is a supply-opportunity metric, not area coverage or recovered toughness. Unknown access/release in [0,1] makes the unconditional lower supply bound zero.', '',
    'This is a finite-grid optimum at fixed m=4 and assigned strength endpoints, not a global or experimentally calibrated optimum. Processing survival, matrix integrity, wetting/neck evolution and chemistry constraints are not characterized; the candidate is not a manufacturing recommendation.', '',
    '## Local sensitivity','',
    'Separate 20-input OAT with +/-5% perturbations. Largest absolute local elasticities of assumed rupture probability:', '',
    '| Input | Local Pf elasticity |','|---|---:|']
text += [f"| {r['parameter']} | {float(r['assumedWeibullPf']):.6g} |" for r in ranking[:6]]
text += ['', 'These are local assumed-input derivatives, not posterior uncertainty, Sobol indices or universal rankings. Synthetic cure and assigned bonded fraction remain separately labelled in the raw sensitivity report.', '',
    '## Audit conclusions','',
    '1. Mathematical/implementation verification passed within the stated tests and assumptions. No experimental validation is inferred.',
    '2. Existing peak-based optimizer and new volume-hazard fixed-position screen solve different approximation/design problems. Use the new screen for the declared volumetric-hazard comparison.',
    '3. Every currently reported connected history sample and every design-row scalar consistency relation were checked where an independent closed form exists. Tensor-field mathematics is covered separately by the independent mechanics suite.',
    '4. Target shell Weibull statistics, retained hydraulic access, ROMP activity/kinetics and mode-dependent adhesion/fracture remain calibration gaps. No new catalyst formulation is assumed.',
    '5. ANSYS remains deferred. Crack-path/neck/contact or spatial FSI may require resolved numerical models; target healing claims require matching experimental evidence.', '',
    'See VERIFICATION_PLAN.md, raw test records, independent_scalar_checks.json and finite_grid_pareto.csv.']
(ROOT/'RESULTS.md').write_text('\n'.join(text)+'\n',encoding='utf-8')
(ROOT/'LATEST_RUN.json').write_text(json.dumps(dict(run=str(run.relative_to(ROOT)),status=summary['status'],independentAssertions=len(checks)),indent=2))
manifest=[dict(path=str(p.relative_to(ROOT)),sha256=hashlib.sha256(p.read_bytes()).hexdigest()) for p in sorted(ROOT.rglob('*')) if p.is_file() and p.name!='MANIFEST.json']
(ROOT/'MANIFEST.json').write_text(json.dumps(manifest,indent=2))
print(json.dumps(dict(status='PASSED',count=len(checks),run=str(run),designs=len(designs))))
