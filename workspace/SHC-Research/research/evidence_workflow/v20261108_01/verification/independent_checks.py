"""Independent radial elasticity and scalar reductions; never launches a solver.

Hydrostatic derivation (tension-positive solid stress, compression-positive pc):
u_s=As*r+Bs/r**2, u_m=H*r/(3Km)+Bm/r**2.
sigma_rr,s=3Ks*As-4Gs*Bs/r**3; sigma_rr,m=H-4Gm*Bm/r**3.
Liquid closure pc=-3Kc*(As+Bs/a**3). At r=a, sigma_rr,s=-pc;
at r=b, radial displacement and radial traction are continuous.

With xs=Bs/b**3, xm=Bm/b**3, these are three linear equations:
  3(Ks-Kc)As-(4Gs+3Kc)(b/a)**3 xs = 0
  As+xs-xm = H/(3Km)
  3Ks As-4Gs xs+4Gm xm = H.
Stress rows are scaled by Em before NumPy solution. This file does not import
MATLAB code, the legacy Python oracle, solver generators or result reducers.
The nonuniform incident crack field, cavitation and failure are not solved.
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import hashlib
import json
import math
from pathlib import Path
import sys
from uuid import UUID

import numpy as np

PACKAGE = Path(__file__).resolve().parents[1]
ROOT = PACKAGE.parents[2]


def sha256(path):
    h=hashlib.sha256()
    with Path(path).open('rb') as stream:
        for block in iter(lambda:stream.read(1024*1024),b''):h.update(block)
    return h.hexdigest()


def hydrostatic_pressure(config, remote_mean_stress_Pa):
    """Independently solve the intact liquid-core/shell/matrix radial problem."""
    a=float(config['inner_radius_m']);b=float(config['outer_radius_m'])
    Em=float(config['matrix_E_Pa']);Es=float(config['shell_E_Pa'])
    nm=float(config['matrix_nu']);ns=float(config['shell_nu']);Kc=float(config['core_bulk_Pa'])
    H=float(remote_mean_stress_Pa)
    if not all(math.isfinite(v) for v in [a,b,Em,Es,nm,ns,Kc,H]):raise ValueError('Finite SI inputs required')
    if not 0<a<b or min(Em,Es,Kc)<=0 or not(-1<nm<.5 and -1<ns<.5):raise ValueError('Invalid geometry/elasticity')
    Km=Em/(3*(1-2*nm));Ks=Es/(3*(1-2*ns));Gm=Em/(2*(1+nm));Gs=Es/(2*(1+ns))
    ratio=(b/a)**3
    matrix=np.asarray([[3*(Ks-Kc)/Em,-(4*Gs+3*Kc)*ratio/Em,0],
                       [1,1,-1],[3*Ks/Em,-4*Gs/Em,4*Gm/Em]],dtype=float)
    rhs=np.asarray([0,H/(3*Km),H/Em])
    condition=float(np.linalg.cond(matrix))
    if not math.isfinite(condition) or condition>1e10:raise ValueError('Radial system poorly conditioned')
    As,xs,xm=np.linalg.solve(matrix,rhs)
    pressure=-3*Kc*(As+ratio*xs)
    residuals={
        'inner_traction_normalized':abs(3*Ks*As-4*Gs*ratio*xs+pressure)/max(abs(H),1.),
        'outer_displacement_coefficient_normalized':abs(As+xs-H/(3*Km)-xm)/max(abs(H/Em),1e-300),
        'outer_traction_normalized':abs(3*Ks*As-4*Gs*xs-H+4*Gm*xm)/max(abs(H),1.)}
    return {'core_gauge_pressure_Pa':float(pressure),'matrix_condition_number':condition,
            'As':float(As),'Bs_over_b3':float(xs),'Bm_over_b3':float(xm),'residuals':residuals}


def self_checks():
    """Synthetic limiting cases establish implementation, not physical validity."""
    c={'inner_radius_m':17e-6,'outer_radius_m':20e-6,'matrix_E_Pa':3.4e9,
       'shell_E_Pa':3.4e9,'matrix_nu':.35,'shell_nu':.35,'core_bulk_Pa':1.5e9}
    H=1.1e6;K=c['matrix_E_Pa']/(3*(1-2*c['matrix_nu']));G=c['matrix_E_Pa']/(2*(1+c['matrix_nu']))
    exact=-c['core_bulk_Pa']*H*(4*G+3*K)/(K*(4*G+3*c['core_bulk_Pa']))
    p=hydrostatic_pressure(c,H)['core_gauge_pressure_Pa']
    assert math.isclose(p,exact,rel_tol=2e-14)
    assert math.isclose(hydrostatic_pressure(c,-2*H)['core_gauge_pressure_Pa'],-2*p,rel_tol=2e-14)
    altered={**c,'inner_radius_m':10e-6,'outer_radius_m':30e-6}
    assert math.isclose(hydrostatic_pressure(altered,H)['core_gauge_pressure_Pa'],p,rel_tol=2e-14)
    assert hydrostatic_pressure(c,0)['core_gauge_pressure_Pa']==0
    try:hydrostatic_pressure({**c,'inner_radius_m':c['outer_radius_m']},H)
    except ValueError:pass
    else:raise AssertionError('Zero wall accepted')
    return {'synthetic_checks_passed':5,'checks':['homogeneous shell/matrix closed-form pressure',
        'signed load linearity','homogeneous radius independence','zero load','invalid geometry rejection'],
        'classification':'CODE VERIFICATION ONLY'}


def read_csv(path):
    with Path(path).open(newline='',encoding='utf-8-sig') as stream:rows=list(csv.DictReader(stream))
    if not rows:raise ValueError('Empty actual result table: '+str(path))
    return [{k:float(v) for k,v in row.items()} for row in rows]


def squared_norm(rows, columns):
    return math.fsum(weight*row[name]**2 for row in rows for name,weight in columns)


def relative_error(observed, expected):
    if not math.isfinite(observed) or not math.isfinite(expected) or expected==0:raise ValueError('Finite nonzero reference required')
    return abs(observed-expected)/abs(expected)


def normalized_configuration(config):
    """MATLAB round-trips JSON null to []; normalize only the two OPEN fields."""
    result=dict(config)
    for key in ['core_initial_absolute_pressure_Pa','core_cavitation_pressure_Pa']:
        if result.get(key) is None or result.get(key)==[]:result[key]=None
    return result


def verify_actual_run(run_folder):
    run=Path(run_folder).resolve()
    UUID(run.name)
    if run.parent!=(PACKAGE/'runs').resolve():raise ValueError('Only this package actual run directories accepted')
    comparison_path=run/'comparison/analytical_comparison.json'
    baseline_path=run/'analytical/analytical_baseline.json'
    if not comparison_path.is_file() or not baseline_path.is_file():raise FileNotFoundError('Actual MATLAB baseline/comparison is not ready')
    compared=json.loads(comparison_path.read_text());baseline=json.loads(baseline_path.read_text());config=normalized_configuration(baseline['configuration'])
    p=config['KI_reference_Pa_sqrt_m']/math.sqrt(2*math.pi*config['standoff_m'])
    H=(2*p+2*config['matrix_nu']*p)/3
    independent=hydrostatic_pressure(config,H)
    pressure=independent['core_gauge_pressure_Pa']
    assert relative_error(baseline['core_gauge_pressure_Pa'],pressure)<1e-12
    assert max(independent['residuals'].values())<1e-12
    inputs=[comparison_path,baseline_path];summaries=[]
    for level in range(3):
        folder=run/f'mesh_{level}';state_path=folder/'execution.json'
        state=json.loads(state_path.read_text())
        if state['status']!='SOLVED_AND_EXTRACTED_AWAITING_MATLAB_COMPARISON':raise ValueError('Actual solved/extracted case required')
        if normalized_configuration(state['configuration'])!=config or state['mesh_level']!=level or state['domain_factor']!=40:raise ValueError('Incompatible actual case')
        table_path=run/f'comparison/mesh_{level}_matched_comparison.csv'
        rows=read_csv(table_path)
        if any(not math.isfinite(v) for row in rows for v in row.values()):raise ValueError('Nonfinite comparison table')
        u=[row for row in rows if row['kind']==1];s=[row for row in rows if row['kind']==2]
        if not u or not s:raise ValueError('Both shell node and shell element queries required')
        uerror=math.fsum((row[o]-row[a])**2 for row in u for o,a in [('ux_m','analytic_ux_m'),('uz_m','analytic_uz_m')])
        unorm=squared_norm(u,[('analytic_ux_m',1),('analytic_uz_m',1)])
        serror=math.fsum(weight*(row[o]-row[a])**2 for row in s for o,a,weight in [
            ('sxx_Pa','analytic_sxx_Pa',1),('syy_Pa','analytic_syy_Pa',1),('szz_Pa','analytic_szz_Pa',1),('sxz_Pa','analytic_sxz_Pa',2)])
        snorm=squared_norm(s,[('analytic_sxx_Pa',1),('analytic_syy_Pa',1),('analytic_szz_Pa',1),('analytic_sxz_Pa',2)])
        observed_s=squared_norm(s,[('sxx_Pa',1),('syy_Pa',1),('szz_Pa',1),('sxz_Pa',2)])
        observed_u=squared_norm(u,[('ux_m',1),('uz_m',1)])
        closure_path=folder/'liquid_closure.csv';closure=read_csv(closure_path)[0]
        residual_path=folder/'liquid_residual.csv';residual=read_csv(residual_path)[0]
        actual_pressure=closure['pfluid_gauge_Pa']
        summary={'level':level,'shell_node_queries':len(u),'shell_element_queries':len(s),
            'FECoreGaugePressure_Pa':actual_pressure,'pressureRelativeError':relative_error(actual_pressure,pressure),
            'closureNormalizedResidual':abs(residual['pfluid_Pa']+config['core_bulk_Pa']*residual['volume_strain'])/abs(p),
            'displacementRelativeL2':math.sqrt(uerror/unorm),'stressCentroidRelativeRMS':math.sqrt(serror/snorm),
            'FEStressTensorRMS_Pa':math.sqrt(observed_s/len(s)),
            'FEShellDisplacementRMS_m':math.sqrt(observed_u/len(u))}
        matlab=compared['capsuleComparisons'][level]
        if matlab['meshLevel']!=level:raise ValueError('MATLAB mesh order mismatch')
        differences={key:relative_error(summary[key],matlab[key]) for key in [
            'FECoreGaugePressure_Pa','pressureRelativeError','displacementRelativeL2',
            'stressCentroidRelativeRMS','FEStressTensorRMS_Pa','FEShellDisplacementRMS_m']}
        if max(differences.values())>1e-7:raise AssertionError('Independent raw scalar reductions differ from MATLAB')
        if abs(summary['closureNormalizedResidual']-matlab['closureNormalizedResidual'])>1e-12:
            raise AssertionError('Independent raw core-volume closure differs from MATLAB')
        summary['matlab_reduction_relative_disagreements']=differences
        if relative_error(matlab['analyticCoreGaugePressure_Pa'],pressure)>1e-12:raise AssertionError('Independent radial pressure disagrees with MATLAB')
        summaries.append(summary);inputs += [state_path,table_path,closure_path,residual_path]
    changes=[]
    for before,after in zip(summaries,summaries[1:]):
        changes.append({'before_level':before['level'],'after_level':after['level'],
            **{key:relative_error(before[key],after[key]) for key in ['FECoreGaugePressure_Pa','FEStressTensorRMS_Pa','FEShellDisplacementRMS_m']}})
    fine=summaries[-1];latest=changes[-1]
    mesh_gate=all(latest[key]<=.02 for key in ['FECoreGaugePressure_Pa','FEStressTensorRMS_Pa','FEShellDisplacementRMS_m'])
    comparison_gate=fine['pressureRelativeError']<=.005 and fine['displacementRelativeL2']<=.01 and fine['stressCentroidRelativeRMS']<=.02 and fine['closureNormalizedResidual']<=1e-8
    if mesh_gate is not compared['mesh_convergence_gate'] or comparison_gate is not compared['analytical_comparison_gate']:
        raise AssertionError('Independent acceptance differs from MATLAB')
    snapshot_path=PACKAGE/'BASELINE_SNAPSHOT.json';snapshot=json.loads(snapshot_path.read_text());inputs+=[snapshot_path]
    changed=[name for name,expected in snapshot['files'].items() if not(ROOT/name).is_file() or sha256(ROOT/name)!=expected]
    if changed:raise AssertionError('Frozen scientific baseline changed: '+str(changed[:8]))
    return {'execution_id':run.name,'checked_at_utc':dt.datetime.now(dt.timezone.utc).isoformat(),
        'software':{'python':sys.version,'numpy':np.__version__},'self_checks':self_checks(),
        'input_configuration':config,'independent_hydrostatic_solution':independent,
        'matlab_baseline_pressure_relative_disagreement':relative_error(baseline['core_gauge_pressure_Pa'],pressure),
        'meshes':summaries,'mesh_changes':changes,'comparison_gate':comparison_gate,'mesh_gate':mesh_gate,
        'baseline_files_checked':len(snapshot['files']),'baseline_files_changed':changed,
        'source_sha256':sha256(Path(__file__)),'input_sha256':{str(p.relative_to(ROOT)):sha256(p) for p in inputs},
        'classification':'VERIFIED NUMERICALLY' if comparison_gate and mesh_gate else 'REQUIRES REVIEW',
        'physical_validation':'INSUFFICIENT EVIDENCE',
        'limits':['Conditional uncalibrated intact bonded axisymmetric fixture; no rupture inference',
            'Gauge pressure/cavitation context unresolved','RMS uses unweighted changing query sets; no asymptotic order claim',
            'Only OPEN initial/cavitation pressure null fields normalized across MATLAB JSON null-to-empty-array serialization',
            'Raw scalar reduction is independent; deviatoric analytical field is reused from MATLAB, not a second full PDE implementation']}


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--run',type=Path);parser.add_argument('--self-check',action='store_true')
    parser.add_argument('--output',type=Path,help='Unused report path within verification/; completed cases are never modified')
    args=parser.parse_args()
    if args.self_check:
        print(json.dumps(self_checks(),indent=2));return
    if args.run is None:parser.error('--run or --self-check required')
    result=verify_actual_run(args.run)
    target=(args.output or PACKAGE/'verification/reports'/f'{args.run.resolve().name}_independent_v1.json').resolve()
    if not target.is_relative_to((PACKAGE/'verification').resolve()):parser.error('Output must remain under verification/')
    target.parent.mkdir(parents=True,exist_ok=True)
    with target.open('x',encoding='utf-8') as stream:json.dump(result,stream,indent=2,allow_nan=False)
    print(json.dumps({k:result[k] for k in ['execution_id','classification','comparison_gate','mesh_gate','baseline_files_checked']},indent=2))


if __name__=='__main__':main()
