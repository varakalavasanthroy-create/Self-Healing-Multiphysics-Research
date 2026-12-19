import json
from shc.local_team_status import snapshot
ID='11111111-1111-4111-8111-111111111111';JOB='22222222-2222-4222-8222-222222222222'
def setup(tmp_path):
    p=tmp_path/'status.json';p.write_text(json.dumps({'run_id':ID,'prefect_run_id':JOB}))
    d=tmp_path/'runs'/ID;d.mkdir(parents=True);(d/'result.json').write_text(json.dumps({'status':'COMPLETED_LOCAL_TEAM_VERIFICATION_ONLY','prefect_run_id':JOB,'observed_at':'2026-11-09T00:00:00Z'}))
    return p
def test_actual_api_state_is_required(tmp_path):
    p=setup(tmp_path)
    def unavailable(_):raise ConnectionError()
    r=snapshot(tmp_path,p,unavailable)
    assert r['recorded_status'].startswith('COMPLETED') and r['prefect_state']=='UNVERIFIED'
    assert r['physical_validation']=='NOT_ESTABLISHED'
def test_current_prefect_state_is_separate_from_recorded_roles(tmp_path):
    p=setup(tmp_path);r=snapshot(tmp_path,p,lambda _:{'state':{'type':'COMPLETED'}})
    assert r['prefect_state']=='COMPLETED' and r['roles'][0]['recorded_state']=='UNVERIFIED'
def test_projection_path_traversal_is_rejected(tmp_path):
    p=tmp_path/'status.json';p.write_text(json.dumps({'run_id':'../../private','prefect_run_id':JOB}))
    assert snapshot(tmp_path,p,lambda _:None)['status']=='UNVERIFIED'
