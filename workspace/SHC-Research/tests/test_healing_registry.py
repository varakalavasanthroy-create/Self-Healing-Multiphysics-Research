import hashlib,pytest
from shc.healing_registry import register,retrieve
def test_immutable_evidence_and_tamper_detection(tmp_path):
    db=tmp_path/'research.sqlite';f=tmp_path/'native.txt';f.write_text('actual test fixture')
    data={'physical_validation':'NOT_ESTABLISHED','input_evidence_status':'ASSUMED_SYNTHETIC','artifacts':{'native.txt':hashlib.sha256(f.read_bytes()).hexdigest()}}
    assert register('unit_fixture','test-job',data,db)
    assert not register('unit_fixture','test-job',data,db)
    assert retrieve('unit_fixture',db,tmp_path)['artifacts_integrity_verified']
    f.write_text('modified')
    assert not retrieve('unit_fixture',db,tmp_path)['artifacts_integrity_verified']
    with pytest.raises(ValueError):register('unit_fixture','changed-job',data,db)
def test_cannot_promote_or_escape(tmp_path):
    db=tmp_path/'research.sqlite'
    with pytest.raises(ValueError):register('bad','job',{'physical_validation':'VALIDATED'},db)
    data={'physical_validation':'NOT_ESTABLISHED','input_evidence_status':'ASSUMED_SYNTHETIC','artifacts':{'../outside.txt':'no'}}
    register('unsafe','job',data,db)
    with pytest.raises(ValueError):retrieve('unsafe',db,tmp_path)
