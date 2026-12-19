from uuid import uuid4
import pytest
from shc.analytical_jobs import reserve,finish


def test_duplicate_after_restart_returns_same_result(tmp_path):
    db=tmp_path/'jobs.sqlite'; request=str(uuid4()); digest='a'*64
    assert reserve(db,request,digest) is None
    with pytest.raises(RuntimeError): reserve(db,request,digest)
    finish(db,request,'COMPLETED','preserved-result')
    assert reserve(db,request,digest)=='preserved-result'
    with pytest.raises(ValueError): reserve(db,request,'b'*64)


def test_interrupted_and_failed_jobs_never_replay(tmp_path):
    db=tmp_path/'jobs.sqlite'; request=str(uuid4()); digest='c'*64
    reserve(db,request,digest)
    with pytest.raises(RuntimeError): reserve(db,request,digest)
    finish(db,request,'FAILED',None)
    with pytest.raises(RuntimeError): reserve(db,request,digest)
    with pytest.raises(RuntimeError): finish(db,request,'COMPLETED','late-result')
