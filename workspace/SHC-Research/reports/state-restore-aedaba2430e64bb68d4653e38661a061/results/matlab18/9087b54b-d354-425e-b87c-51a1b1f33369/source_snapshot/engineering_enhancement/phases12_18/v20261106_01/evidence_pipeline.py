"""Versioned provenance, uncertainty, design and held-out validation utilities.

No function authenticates an experimental claim merely from a status string.
Document/hash checks establish traceability; scientific review stays separate.
"""
import hashlib
import math
import random
import statistics
from pathlib import Path

CATEGORIES=('CALCULATED_MEASURED_INPUTS','CALCULATED_LITERATURE_INPUTS',
            'CONDITIONAL_ASSUMED_INPUTS','SYNTHETIC_DEMONSTRATION','NOT_IDENTIFIABLE')

def finite(value):
    if isinstance(value,bool) or not isinstance(value,(int,float)) or not math.isfinite(value):
        raise ValueError('Finite numerical value required')
    return value

def evidence_category(records,required,formulation_id,temperature_K):
    if not required:raise ValueError('A stage must declare nonempty required inputs')
    finite(temperature_K)
    missing=sorted(set(required)-set(records))
    if missing:return {'category':CATEGORIES[4],'missing':missing,'scientificValidation':'NOT_ESTABLISHED'}
    kinds=[]
    for name in required:
        r=records[name];finite(r['value'])
        if not isinstance(r['unit'],str) or not r['unit']:raise ValueError('Explicit unit required')
        if r['formulation_id']!=formulation_id:raise ValueError('Formulation mismatch')
        if not r['temperature_min_K']<=temperature_K<=r['temperature_max_K']:raise ValueError('Outside temperature applicability')
        kind=r['provenance'];kinds.append(kind)
        if kind in ('MEASURED','PUBLISHED'):
            p=Path(r['evidence_path'])
            if not p.is_file() or hashlib.sha256(p.read_bytes()).hexdigest()!=r['evidence_sha256']:
                raise ValueError('Missing or changed evidence file')
        if kind=='PUBLISHED' and not r.get('source_locator'):raise ValueError('Primary source/page/condition locator required')
        if kind not in ('MEASURED','PUBLISHED','ASSUMED','SYNTHETIC'):raise ValueError('Unknown provenance')
    index=3 if 'SYNTHETIC' in kinds else 2 if 'ASSUMED' in kinds else 1 if 'PUBLISHED' in kinds else 0
    return {'category':CATEGORIES[index],'missing':[],
            'scientificValidation':'NOT_ESTABLISHED','note':'Input provenance does not establish parameter identification or model validity.'}

def validation_metrics(rows,fit_batches,unit):
    if not rows:return {'status':'NOT_IDENTIFIABLE','reason':'No held-out observations'}
    if not fit_batches:raise ValueError('Explicit nonempty fit-batch set required')
    errors=[];relative=[];coverage=[]
    for r in rows:
        if r['role']!='held_out' or r['batch_id'] in fit_batches:raise ValueError('Held-out batch leakage')
        if r['unit']!=unit:raise ValueError('Validation units differ')
        o=finite(r['observed']);p=finite(r['predicted']);errors.append(p-o)
        if o!=0:relative.append(abs((p-o)/o))
        if ('lower' in r)!=('upper' in r):raise ValueError('Both prediction bounds required')
        if 'lower' in r:
            lo=finite(r['lower']);hi=finite(r['upper'])
            if lo>hi:raise ValueError('Reversed interval')
            coverage.append(lo<=o<=hi)
    return {'status':'METRICS_COMPUTED_AWAITING_REVIEW','N':len(errors),
        'independentBatches':len({r['batch_id'] for r in rows}),
        'MAE':statistics.mean(map(abs,errors)),'RMSE':math.sqrt(statistics.mean(e*e for e in errors)),
        'bias':statistics.mean(errors),'meanAbsoluteRelativeError':statistics.mean(relative) if relative else None,
        'relativeErrorDenominatorCount':len(relative),'zeroObservedCount':len(errors)-len(relative),
        'intervalCoverage':statistics.mean(coverage) if coverage else None,'intervalCount':len(coverage),
        'unit':unit,'scientificValidation':'NOT_ESTABLISHED'}

def percentile(values,p):
    a=sorted(values);x=(len(a)-1)*p;lo=int(x);hi=min(lo+1,len(a)-1)
    return a[lo]*(hi-x)+a[hi]*(x-lo) if hi>lo else a[lo]

def batch_bootstrap(rows,statistic,repeats,seed):
    groups={}
    for row in rows:
        if row['role']!='calibration':raise ValueError('Bootstrap fit data must exclude held-out rows')
        groups.setdefault(row['batch_id'],[]).append(row)
    if len(groups)<2 or repeats<20:raise ValueError('At least two batches and 20 trial resamples needed; adequacy is not guaranteed')
    rng=random.Random(seed);keys=list(groups);estimates=[];failures=[]
    for _ in range(repeats):
        sample=[r for _ in keys for r in groups[rng.choice(keys)]]
        try:estimates.append(finite(statistic(sample)))
        except (ValueError,ArithmeticError) as e:failures.append(str(e))
    return {'status':'BATCH_RESAMPLING_NOT_AUTOMATIC_TARGET_INFERENCE','repeats':repeats,'seed':seed,
            'failedResamples':len(failures),'interval95':None if failures else [percentile(estimates,.025),percentile(estimates,.975)],
            'estimates':estimates,'failures':failures}

def sobol_independent(model,bounds,N,seed,independence_declared):
    if not independence_declared:raise ValueError('Independent-prior Sobol estimator cannot accept correlated parameters')
    if N<256 or not bounds or any(not math.isfinite(a+b) or a>=b for a,b in bounds):raise ValueError('Invalid sampling domain')
    rng=random.Random(seed)
    A=[[rng.uniform(a,b) for a,b in bounds] for _ in range(N)]
    B=[[rng.uniform(a,b) for a,b in bounds] for _ in range(N)]
    ya=[finite(model(x)) for x in A];yb=[finite(model(x)) for x in B]
    variance=statistics.variance(ya+yb)
    if variance==0:raise ValueError('Sensitivity undefined for zero output variance')
    center=statistics.mean(ya+yb);first=[];total=[]
    for j in range(len(bounds)):
        yab=[]
        for x,z in zip(A,B):
            c=x.copy();c[j]=z[j];yab.append(finite(model(c)))
        first.append(statistics.mean((b-center)*(c-a) for a,b,c in zip(ya,yb,yab))/variance)
        total.append(statistics.mean((a-c)**2 for a,c in zip(ya,yab))/(2*variance))
    return {'firstOrder':first,'totalOrder':total,'N':N,'seed':seed,'prior':'ASSIGNED_INDEPENDENT_UNIFORM',
            'status':'CONDITIONAL_GLOBAL_SENSITIVITY_NOT_POSTERIOR','rawEstimatesNotClipped':True}

def gated_pareto(candidates,calibration_evidence,demo=False):
    required={'processing','matrix_retention','activation','transport','cure','recovery'}
    if not demo and (set(calibration_evidence)!=required or not all(calibration_evidence.values())):
        return {'status':'BLOCKED_MISSING_CALIBRATION','front':[],'manufacturingRecommendation':False}
    if not demo:
        # Boolean assertions are insufficient evidence; each item must be a
        # reviewed calibration record with an independently checked file hash.
        for value in calibration_evidence.values():
            if not isinstance(value,dict) or value.get('status')!='REVIEWED_CALIBRATION':raise ValueError('Reviewed calibration record required')
            p=Path(value['path'])
            if not p.is_file() or hashlib.sha256(p.read_bytes()).hexdigest()!=value['sha256']:raise ValueError('Calibration evidence changed')
    rows=[]
    for r in candidates:
        recovery=finite(r['recovery']);loading=finite(r['loading'])
        if recovery<0 or loading<0 or not isinstance(r['feasible'],bool):raise ValueError('Invalid candidate metrics')
        if r['feasible']:rows.append(r)
    front=[r for r in rows if not any(s['recovery']>=r['recovery'] and s['loading']<=r['loading'] and
           (s['recovery']>r['recovery'] or s['loading']<r['loading']) for s in rows)]
    return {'status':'SYNTHETIC_DESIGN_DEMO' if demo else 'CALIBRATION_CONDITIONAL_PARETO_REQUIRES_VALIDITY_REVIEW',
            'front':front,'manufacturingRecommendation':False}
