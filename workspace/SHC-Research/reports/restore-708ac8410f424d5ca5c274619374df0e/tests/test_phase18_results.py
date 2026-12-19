"""Synthetic metadata fixtures test rejection gates, not actual MATLAB output."""
import json
from pathlib import Path
import pytest
from shc.phase18_results import validate


def fixture(root):
    def write(path,value):
        path.parent.mkdir(parents=True,exist_ok=True);path.write_text(json.dumps(value))
    checks={n:dict(total=1,passed=1,failed=0,incomplete=0) for n in
            ('framework','independent_mechanics','weibull_inference','phase12_18','portable_kernel_checks')}
    checks['optionalExcludedTests']=[]
    report=dict(status='ALL_18_SOFTWARE_PHASES_EXECUTED',scientificValidation='NOT_ESTABLISHED',
        matlabVersion='TEST_FIXTURE',verification=checks,orchestrationTests=dict(total=1,passed=1,failed=0,incomplete=0),phases=[])
    for number in range(1,19):
        folder=root/f'phase_{number:02d}';folder.mkdir()
        (folder/'phase_results.mat').write_bytes(b'SYNTHETIC_OPAQUE_FILE_STUB')
        write(folder/'execution.json',dict(phase=number,scientificValidation='NOT_ESTABLISHED'))
        report['phases'].append(dict(phase=number,outputDirectory=str(folder),softwareStatus='EXECUTED'))
    write(root/'phase18_report.json',report)
    write(root/'phase_13/phase_summary.json',dict(propagationEffective_s_inv=.001,networkEffective_s_inv=.0005,provenance='SYNTHETIC_TEST_ONLY'))
    write(root/'phase_15/phase_summary.json',dict(failureFraction=0,outputUnit='s^-1'))
    write(root/'phase_17/phase_summary.json',dict(manufacturingRecommendation=False,targetOptimization='BLOCKED_MISSING_CALIBRATION'))
    (root/'phase_17/conditional_candidates.csv').write_text('diameter_m,thickness_m\n'+('0.00004,0.000002\n'*27))
    write(root/'phase_18/phase_summary.json',dict(RMSE=1e-12,unit='dimensionless',physicalHeldOutStatus='BLOCKED_NO_LOCKED_INDEPENDENT_MEASUREMENTS'))
    return report,write


def test_complete_metadata_and_duplicate_phase_rejection(tmp_path):
    report,write=fixture(tmp_path)
    assert validate(tmp_path)['software_phases_executed']==18
    report['phases'][-1]['phase']=17;write(tmp_path/'phase18_report.json',report)
    with pytest.raises(ValueError,match='identities'):validate(tmp_path)


def test_invalid_effective_rate_and_false_validation_rejected(tmp_path):
    report,write=fixture(tmp_path)
    write(tmp_path/'phase_13/phase_summary.json',dict(propagationEffective_s_inv=-1,networkEffective_s_inv=.0005,provenance='SYNTHETIC_TEST_ONLY'))
    with pytest.raises(ValueError,match='rate'):validate(tmp_path)
    report['scientificValidation']='VALIDATED';write(tmp_path/'phase18_report.json',report)
    with pytest.raises(ValueError,match='physical'):validate(tmp_path)
