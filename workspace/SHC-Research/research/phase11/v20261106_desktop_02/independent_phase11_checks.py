"""Independent direct likelihood, complete-data MLE and planning quadrature."""
import json
import math
from pathlib import Path

PACKAGE=Path(__file__).resolve().parent


def main():
    attempts=sorted((PACKAGE/'executions').glob('exec_*'),key=lambda p:p.stat().st_mtime)
    if not attempts:raise RuntimeError('No MATLAB attempt')
    output=attempts[-1]
    state=json.loads((output/'state.json').read_text())
    if state['status']!='COMPLETED_PREPARATION_ONLY':raise ValueError('Latest MATLAB attempt is not successful')
    oracle=json.loads((output/'likelihood_oracle.json').read_text())
    checks=[]

    def close(name,actual,expected,relative=1e-7,absolute=1e-10):
        passed=math.isfinite(actual) and abs(actual-expected)<=absolute+relative*abs(expected)
        checks.append(dict(name=name,actual=actual,expected=expected,passed=passed))
        if not passed:raise ValueError('Independent check failed: '+name)

    for i,row in enumerate(oracle['input']):
        def H(force):
            return sum(weight/oracle['fixedV0_m3']*(stress*force/(oracle['sigma0_Pa']*row['referenceLoad_N']))**oracle['m']
                       for stress,weight in zip(row['referenceStress_Pa'],row['volumeWeights_m3']))
        lower=row['loadLower_N']
        if row['event']=='exact':expected=math.log(oracle['m']*H(lower)/lower)-H(lower)
        elif row['event']=='right':expected=-H(lower)
        else:expected=math.log(math.exp(-H(lower))-math.exp(-H(row['loadUpper_N'])))
        close(row['event']+' nonuniform-field likelihood',oracle['logContributions'][i],expected)

    fit=json.loads((output/'synthetic_fit_oracle.json').read_text())
    logs=[math.log(v) for v in fit['syntheticLoad_N']]
    average=sum(logs)/len(logs);maximum=max(logs)

    def score(shape):
        weights=[math.exp(shape*(x-maximum)) for x in logs]
        return 1/shape+average-sum(w*x for w,x in zip(weights,logs))/sum(weights)

    lower,upper=.1,20.
    if not score(lower)>0>score(upper):raise ValueError('Independent MLE root not bracketed')
    for _ in range(100):
        middle=(lower+upper)/2
        if score(middle)>0:lower=middle
        else:upper=middle
    shape=(lower+upper)/2
    scale=math.exp(maximum+math.log(sum(math.exp(shape*(x-maximum)) for x in logs)/len(logs))/shape)
    close('complete-data MLE shape via monotone score bisection',fit['m'],shape)
    close('complete-data MLE scale Pa via analytical profile',fit['sigma0_Pa'],scale*1e6)

    # Independently integrate outer products of likelihood scores against the
    # Exp(1) transformed variable. This does not call the MATLAB Fisher formula.
    left,right,panels=-35.,5.,20000;step=(right-left)/panels
    sums=[0.,0.,0.]
    for j in range(panels+1):
        t=left+j*step;z=math.exp(t);density=z*math.exp(-z)
        s_eta=4*(z-1);s_kappa=1+t*(1-z)
        factor=1 if j in (0,panels) else (4 if j%2 else 2)
        for k,value in enumerate((s_eta*s_eta,s_eta*s_kappa,s_kappa*s_kappa)):
            sums[k]+=factor*density*value*step/3
    planning=json.loads((output/'sample_planning.json').read_text())
    information=planning['informationPerIndependentFailure']
    for label,actual,expected in [('I_eta_eta',information[0][0],sums[0]),
                                  ('I_eta_kappa',information[0][1],sums[1]),
                                  ('I_kappa_kappa',information[1][1],sums[2])]:
        close('score-integral '+label,actual,expected,relative=1e-7)
    a,b,d=sums;determinant=a*d-b*b
    for row in planning['table']:
        n=row['capsulesPerGroup'];var_eta=d/(determinant*n);var_kappa=a/(determinant*n)
        z95=1.959963984540054
        close(f'N={n} shape interval illustration',row['shapeUpper95RelativeWidth'],math.expm1(z95*math.sqrt(var_kappa)))
        close(f'N={n} scale interval illustration',row['scaleUpper95RelativeWidth'],math.expm1(z95*math.sqrt(var_eta)))
        delta=math.log(1.2)/math.sqrt(2*var_eta);cdf=lambda x:.5*math.erfc(-x/math.sqrt(2))
        power=1-cdf(z95-delta)+cdf(-z95-delta)
        close(f'N={n} hypothetical two-group power',row['twoGroup20pctScaleEffectApproxPower'],power)
    if planning['selectedCapsuleCount']!=[]:raise ValueError('No target sample count may be selected without a pilot')
    result=dict(status='PASSED',count=len(checks),checks=checks,
                execution_id=state['execution_id'],configuration=state['input_configuration'],
                software='Python standard library; independent of MATLAB optimizer',
                provenance='SYNTHETIC_INFERENCE_AND_IDEAL_PLANNING_ONLY',target_calibration='OPEN')
    (output/'independent_phase11_checks.json').write_text(json.dumps(result,indent=2))
    print(json.dumps(dict(status=result['status'],checks=len(checks),output=str(output)),indent=2))


if __name__=='__main__':main()
