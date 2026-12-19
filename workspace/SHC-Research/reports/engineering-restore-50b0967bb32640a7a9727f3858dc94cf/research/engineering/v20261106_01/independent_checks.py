"""Independent Python arithmetic / linear-system / paper-reproduction checks."""
import json
import math
from pathlib import Path
import numpy as np

HERE=Path(__file__).resolve().parent

def main():
    files=sorted((HERE/'analytical_checks').glob('exec_*/engineering_checks.json'),key=lambda p:p.stat().st_mtime)
    matlab=json.loads(files[-1].read_text());oracle=matlab['independentOracle'];checks=[]
    def check(name,actual,expected,rel=1e-11,absolute=1e-25):
        actual=float(actual);expected=float(expected)
        passed=math.isfinite(actual) and math.isclose(actual,expected,rel_tol=rel,abs_tol=absolute)
        checks.append(dict(name=name,observed=actual,independent_expected=expected,passed=passed,relative_tolerance=rel,absolute_tolerance=absolute))
    for key,value in dict(Re=970*.01*2e-6/.004,Ca=.004*.01/.032,We=970*.01**2*2e-6/.032,Bo=969*9.81*(2e-6)**2/.032).items():
        check('MATLAB_'+key,oracle['regime'][key],value)
    for key,value in dict(unreleased_m3=2e-15,lostBeforeDelivery_m3=2e-15,lostAfterDelivery_m3=1e-15,retainedUnreacted_m3=4e-15,reactedReference_m3=1e-15).items():
        check('MATLAB_ledger_'+key,oracle['delivery'][key],value)
    exact=math.sqrt(2e-6*.032*1e-8/(3*.004));check('MATLAB_viscous_slit_front',oracle['front']['front_m'][1],exact)
    check('MATLAB_finite_supply',oracle['front']['delivered_m3'][-1],1e-14)
    c=json.loads((HERE/'ansys/verification_parameters.json').read_text());E=c['matrix_E_Pa'];nu=c['matrix_nu'];Es=c['shell_E_Pa'];nus=c['shell_nu']
    Km=E/(3*(1-2*nu));Gm=E/(2*(1+nu));Ks=Es/(3*(1-2*nus));Gs=Es/(2*(1+nus));Kc=c['core_bulk_Pa'];q=c['inner_radius_m']/c['outer_radius_m']
    p=c['KI_reference_Pa_sqrt_m']/math.sqrt(2*math.pi*c['standoff_m']);H=(2*p+2*nu*p)/3
    # Independent nondimensional boundary system. Unknowns: normalized shell A,
    # shell B/b^3, matrix B/b^3 and core pressure/H. No MATLAB kernels imported.
    M=np.array([[3*Ks/E,-4*Gs/(E*q**3),0,1],[3*Ks/E,-4*Gs/E,4*Gm/E,0],
                [1,1,-1,0],[3,3/q**3,0,E/Kc]])
    rhs=np.array([0,1,E/(3*Km),0]);sol=np.linalg.solve(M,rhs);pressure=H*sol[3]
    check('hydrostatic_linear_system_residual',np.linalg.norm(M@sol-rhs),0,absolute=2e-14)
    for row in matlab['capsuleComparisons']:
        check('independent_core_pressure_'+row['caseName'],row['analyticCoreGaugePressure_Pa'],pressure,rel=1e-12,absolute=1e-6)
    # New paper: Table4 rounded means, Table2 L4 assignments; replicate only
    # the published ANOVA arithmetic, never a target PMMA/DCPD calibration.
    y=np.array([3.495,2.682,3.282,2.386]);grand=float(y.mean())
    groups={'core':([0,1],[2,3]),'PMMA_Mw':([0,2],[1,3]),'mixing':([0,3],[1,2])}
    ss={name:sum(2*(float(y[ix].mean())-grand)**2 for ix in sets) for name,sets in groups.items()}
    F=ss['PMMA_Mw']/ss['mixing'];check('published_Mw_F_rounded_means',F,424.657,rel=.01,absolute=0)
    check('ANOVA_partition',sum(ss.values()),float(sum((y-grand)**2)),rel=1e-12)
    paper=dict(doi='10.1016/j.polymertesting.2017.10.014',source_location='printed p333 Table4/Table5; PDF p5; factors from p331 Table2',
       modulus_means_GPa=y.tolist(),reported_plus_minus_GPa=[.525,1.318,1.593,.715],sum_squares_GPa2=ss,
       reconstructed_F_from_rounded_means=F,published_F=424.657,relative_difference=abs(F-424.657)/424.657,
       meaning='Reproduces rounding-limited statistical arithmetic only; no raw indentation curves or target strength statistics',target_transfer=False)
    report=dict(**json.loads((HERE/'RUN_CONTEXT.json').read_text()),software_version='Python '+__import__('sys').version,
      matlab_input=str(files[-1].relative_to(HERE)),checks=checks,passed=sum(x['passed'] for x in checks),total=len(checks),
      paper_reproduction=paper,core_pressure_Pa=pressure,hydrostatic_matrix_condition_number=float(np.linalg.cond(M)))
    (HERE/'INDEPENDENT_CHECKS.json').write_text(json.dumps(report,indent=2))
    print(json.dumps(dict(passed=report['passed'],total=len(checks),independent_core_pressure_Pa=pressure,paper_F=F),indent=2))
    if not all(x['passed'] for x in checks):raise AssertionError('Independent verification failed')

if __name__=='__main__':main()
