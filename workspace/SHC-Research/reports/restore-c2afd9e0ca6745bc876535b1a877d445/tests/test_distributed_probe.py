import hashlib
import subprocess
from uuid import uuid4
import pytest
from shc.distributed_probe import receive, simulated_worker


def test_separate_process_transfer():
    case = str(uuid4())
    blob = simulated_worker(case)
    assert receive(blob, hashlib.sha256(blob).hexdigest(), case)['value'] == 385


def test_corruption_and_wrong_identity():
    case = str(uuid4())
    blob = simulated_worker(case)
    digest = hashlib.sha256(blob).hexdigest()
    with pytest.raises(ValueError):
        receive(blob + b' ', digest, case)
    with pytest.raises(ValueError):
        receive(blob, digest, str(uuid4()))


def test_worker_failure():
    with pytest.raises(subprocess.CalledProcessError):
        simulated_worker(str(uuid4()), fail=True)
