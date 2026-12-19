"""Run only the inspected analytical model in a fresh desktop MATLAB process."""
import argparse
import datetime
import hashlib
import json
import msvcrt
import os
from pathlib import Path
import shutil
import subprocess
import uuid
import psutil

ROOT = Path(__file__).resolve().parents[1]


def run(study=False, portable=False):
    exe = shutil.which('matlab')
    if not exe:
        raise RuntimeError('MATLAB executable unavailable')
    if psutil.virtual_memory().available < 8 * 1024**3 or shutil.disk_usage(ROOT).free < 20 * 1024**3:
        raise RuntimeError('Resource reserve not met: 8 GiB RAM and 20 GiB disk')
    lock = (ROOT / 'logs' / 'analytical-import.lock').open('a+b')
    lock.seek(0); lock.write(b'0'); lock.flush(); lock.seek(0)
    try:
        msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
    except OSError:
        lock.close()
        raise RuntimeError('Another analytical verification is running')
    output = ROOT / 'results' / 'analytical-import' / str(uuid.uuid4())
    output.mkdir(parents=True, exist_ok=False)
    state = dict(run_id=output.name, status='RUNNING', operation='conditional-study' if study else 'verification',
                 started_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
                 pid=os.getpid(), matlab_executable=exe, portable=portable, scientific_validation='NOT_ESTABLISHED')

    def persist():
        temp = output / 'state.tmp'
        temp.write_text(json.dumps(state, indent=2), encoding='utf-8')
        temp.replace(output / 'state.json')

    def quote(path):
        return str(path).replace('\\', '/').replace("'", "''")

    try:
        sources = list((ROOT / 'imports' / 'analytical-9e20085dd0f6').rglob('*.m')) + [ROOT / 'matlab' / 'runImportedVerification.m']
        if portable:
            sources += list((ROOT / 'models' / 'analytical-v1').rglob('*.m'))
            sources += list((ROOT / 'matlab' / 'tests').glob('*.m'))
        hashes = {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in sources}
        (output / 'source_hashes.json').write_text(json.dumps(hashes, indent=2), encoding='utf-8')
        persist()
        expression = f"addpath('{quote(ROOT / 'matlab')}'); runImportedVerification('{quote(ROOT)}','{quote(output)}',{str(study).lower()},{str(portable).lower()});"
        with (output / 'matlab.log').open('wb') as log:
            proc = subprocess.Popen([exe, '-wait', '-batch', expression], cwd=output, stdout=log, stderr=subprocess.STDOUT,
                                    creationflags=subprocess.CREATE_NO_WINDOW)
            state['matlab_launcher_pid'] = proc.pid; persist()
            # Preserve a timed-out process for inspection rather than retrying a live job.
            try:
                code = proc.wait(timeout=3600)
            except subprocess.TimeoutExpired:
                state['status'] = 'AWAITING_REVIEW_TIMEOUT'
                raise
        state['exit_code'] = code
        if code:
            raise RuntimeError(f'MATLAB failed with exit code {code}; inspect {output}')
        report = json.loads((output / 'desktop_verification.json').read_text(encoding='utf-8'))
        expected = 'CONDITIONAL_STUDY_EXECUTED' if study else 'VERIFICATION_PASSED'
        if report['status'] != expected:
            raise RuntimeError('Missing successful verification gate')
        for label in ('framework', 'independent_mechanics', 'weibull_inference', 'phase12_18'):
            result = report[label]
            if result['total'] <= 0 or result['passed'] != result['total'] or result['failed'] or result['incomplete']:
                raise RuntimeError('Invalid test result record')
        if portable and report['portable_kernel_checks']['passed'] != report['portable_kernel_checks']['total']:
            raise RuntimeError('Portable numerical equilibrium checks failed')
        changed = [p for p, digest in hashes.items() if hashlib.sha256((ROOT / p).read_bytes()).hexdigest() != digest]
        if changed:
            raise RuntimeError('Source preservation check failed')
        state['source_preservation'] = True
        state['status'] = 'COMPLETED'
    except Exception as error:
        if state['status'] != 'AWAITING_REVIEW_TIMEOUT':
            state['status'] = 'FAILED'
        state['error_type'] = type(error).__name__
        raise
    finally:
        state['finished_utc'] = datetime.datetime.now(datetime.timezone.utc).isoformat()
        persist()
        lock.seek(0); msvcrt.locking(lock.fileno(), msvcrt.LK_UNLCK, 1); lock.close()
        print(json.dumps(dict(output=str(output), **state), indent=2))
    return output


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--study', action='store_true', help='Execute conditional study only after all verification suites pass')
    parser.add_argument('--portable', action='store_true', help='Use distinct working copy with evaluated kernels; exclude unavailable optimizer tests explicitly')
    args=parser.parse_args()
    run(args.study, args.portable)
