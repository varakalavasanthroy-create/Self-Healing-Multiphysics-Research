"""Fixed smoke operation and validated result envelope; no remote code input."""
import hashlib
import json
import math
import subprocess
import sys
from uuid import UUID


def validate(payload):
    if set(payload) != {'case_id', 'operation', 'units', 'value'}:
        raise ValueError('Unexpected result fields')
    UUID(payload['case_id'])
    if payload['operation'] != 'sum-squares-v1' or payload['units'] != 'dimensionless':
        raise ValueError('Unapproved operation or units')
    value = payload['value']
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) or value != 385:
        raise ValueError('Numerical validation failed')
    return payload


def encode(payload):
    return json.dumps(validate(payload), sort_keys=True, separators=(',', ':')).encode()


def receive(blob, expected_sha256, expected_case):
    if len(blob) > 4096 or hashlib.sha256(blob).hexdigest() != expected_sha256:
        raise ValueError('Transfer integrity failed')
    result = validate(json.loads(blob))
    if result['case_id'] != expected_case:
        raise ValueError('Case identity mismatch')
    return result


def simulated_worker(case_id, fail=False):
    UUID(case_id)
    # A separate Python process models the computation boundary, not a network.
    code = 'import json; print(json.dumps(sum(i*i for i in range(1,11))))'
    if fail:
        code = 'raise SystemExit(7)'
    proc = subprocess.run([sys.executable, '-c', code], capture_output=True, text=True, timeout=20, check=True)
    return encode(dict(case_id=case_id, operation='sum-squares-v1', units='dimensionless', value=json.loads(proc.stdout)))
