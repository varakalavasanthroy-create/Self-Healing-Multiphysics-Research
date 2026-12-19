"""Check execution coverage and numerical contracts, never physical validation."""
import csv
import json
import math
from pathlib import Path


def validate(output):
    output=Path(output).resolve()
    report=json.loads((output/'phase18_report.json').read_text())
    if report['status']!='ALL_18_SOFTWARE_PHASES_EXECUTED':
        raise ValueError('Incomplete phase manager')
    if [r['phase'] for r in report['phases']]!=list(range(1,19)):
        raise ValueError('Missing, duplicate or reordered phase identities')
    if report['scientificValidation']!='NOT_ESTABLISHED':
        raise ValueError('Software execution cannot establish physical validation')
    for record in report['phases']:
        number=record['phase']
        folder=(output/f'phase_{number:02d}').resolve()
        if Path(record['outputDirectory']).resolve()!=folder or record['softwareStatus']!='EXECUTED':
            raise ValueError('Phase output identity mismatch')
        if (folder/'phase_results.mat').stat().st_size==0:
            raise ValueError('Empty phase result')
        metadata=json.loads((folder/'execution.json').read_text())
        if metadata['phase']!=number or metadata['scientificValidation']!='NOT_ESTABLISHED':
            raise ValueError('Incorrect phase metadata')
    counts={}
    for name in ('framework','independent_mechanics','weibull_inference','phase12_18','portable_kernel_checks'):
        check=report['verification'][name]
        if check['total']<=0 or check['passed']!=check['total'] or check['failed'] or check['incomplete']:
            raise ValueError('Required verification gate failed')
        counts[name]=check['passed']
    check=report['orchestrationTests']
    if check['total']<=0 or check['passed']!=check['total'] or check['failed'] or check['incomplete']:
        raise ValueError('Orchestration gate failed')
    counts['orchestration']=check['passed']

    def summary(number):
        return json.loads((output/f'phase_{number:02d}'/'phase_summary.json').read_text())

    fit=summary(13)
    for key in ('propagationEffective_s_inv','networkEffective_s_inv'):
        if not math.isfinite(fit[key]) or fit[key]<=0:raise ValueError('Invalid SI effective rate')
    if fit['provenance']!='SYNTHETIC_TEST_ONLY':raise ValueError('Unexpected calibration provenance')
    uncertainty=summary(15)
    if uncertainty['failureFraction']!=0 or uncertainty['outputUnit']!='s^-1':
        raise ValueError('Uncertainty failure/unit mismatch')
    grid=summary(17)
    if grid['manufacturingRecommendation'] is not False or grid['targetOptimization']!='BLOCKED_MISSING_CALIBRATION':
        raise ValueError('Uncalibrated ranking promoted into design recommendation')
    with (output/'phase_17/conditional_candidates.csv').open(newline='') as stream:
        rows=list(csv.DictReader(stream))
    if len(rows)!=27:raise ValueError('Grid coverage mismatch')
    for row in rows:
        if not all(math.isfinite(float(value)) for value in row.values()):raise ValueError('Nonfinite grid result')
        if float(row['diameter_m'])<=0 or not 0<float(row['thickness_m'])<float(row['diameter_m'])/2:
            raise ValueError('Invalid SI capsule geometry')
    heldout=summary(18)
    if not math.isfinite(heldout['RMSE']) or heldout['RMSE']>1e-5 or heldout['unit']!='dimensionless':
        raise ValueError('Held-out-time numerical contract failed')
    if heldout['physicalHeldOutStatus']!='BLOCKED_NO_LOCKED_INDEPENDENT_MEASUREMENTS':
        raise ValueError('Synthetic check promoted to physical validation')
    return dict(software_phases_executed=18,required_tests=counts,total_required_tests=sum(counts.values()),
                optional_excluded_tests=report['verification']['optionalExcludedTests'],
                scientific_validation='NOT_ESTABLISHED',matlab_version=report['matlabVersion'])
