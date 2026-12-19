import json
import pytest
from shc import local_scientific_team as team

@pytest.fixture
def isolated_profiles(tmp_path,monkeypatch):
    monkeypatch.setattr(team,'BASE',tmp_path)
    team.create_manifest()
    return tmp_path

def test_four_local_profiles_have_no_execution_or_cloud_rights(isolated_profiles):
    data=team.load_manifest()
    assert set(data['profiles'])=={'science','matlab','structural','fluent'}
    assert all(not p['may_execute_code'] and not p['cloud_fallback'] for p in data['profiles'].values())

def test_tampered_skill_digest_fails_closed(isolated_profiles):
    f=isolated_profiles/'AGENT_PROFILES.json';d=json.loads(f.read_text());d['profiles']['science']['skills'][0]['sha256']='0'*64;f.write_text(json.dumps(d))
    with pytest.raises(ValueError,match='Pinned skill changed'):team.load_manifest()

def test_external_route_or_added_execution_right_is_rejected(isolated_profiles):
    f=isolated_profiles/'AGENT_PROFILES.json';d=json.loads(f.read_text());d['profiles']['fluent']['model_endpoint']='https://example.com';f.write_text(json.dumps(d))
    with pytest.raises(PermissionError):team.load_manifest()

def test_unknown_role_and_path_traversal_rejected():
    with pytest.raises(ValueError):team.role_context('../private')
    with pytest.raises(ValueError):team.run_status('../../openclaw.json')
    with pytest.raises(ValueError):team.evidence_search('x',True)

def test_evidence_is_source_bound_and_unapproved(isolated_profiles):
    d=team.role_context('science')
    assert len(d['evidence'])==3
    assert all('SHA256 ' in r['source_location'] and r['fact'].startswith('TARGET TRANSFER NOT APPROVED.') for r in d['evidence'])
    assert all(len(r['guidance_excerpt'])<=650 for r in d['skills'])

def test_existing_manifest_is_not_silently_overwritten(isolated_profiles):
    with pytest.raises(FileExistsError):team.create_manifest()
