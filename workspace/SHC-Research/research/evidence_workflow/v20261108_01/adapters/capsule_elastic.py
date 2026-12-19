"""Fixed, conditional intact-capsule benchmark using preserved model/generator.

The caller must hold Prefect's strict shc-heavy-solver concurrency slot and the
existing logs/heavy-solver.lock. No scheduling, retries, cloud calls, arbitrary
APDL, material calibration or rupture inference is accepted by this adapter.
All quantities are SI. The cell is axisymmetric, perfectly bonded and intact;
it is not a periodic multi-capsule RVE or experimental validation.
"""
from __future__ import annotations

import csv
import datetime as dt
import hashlib
import importlib
import json
import math
from pathlib import Path
import shutil
import sys
import subprocess
import time

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
LEGACY = ROOT / 'research/engineering/v20261106_01/ansys'
EXE = Path(r'C:\Program Files\ANSYS Inc\v261\ansys\bin\winx64\ANSYS261.exe')
REQUIRED = ['liquid_closure.csv', 'liquid_residual.csv', 'hydro_stress.csv',
            'deviator_stress.csv', 'hydro_displacement.csv', 'deviator_displacement.csv']


def _legacy_module(name):
    """Use only the already inspected project generator; reject name shadowing."""
    existing = sys.modules.get(name)
    if existing is not None and Path(existing.__file__).resolve().parent != LEGACY:
        raise RuntimeError('Legacy generator module name is shadowed: ' + name)
    sys.path.insert(0, str(LEGACY))
    try:
        module = importlib.import_module(name)
    finally:
        sys.path.pop(0)
    if Path(module.__file__).resolve().parent != LEGACY:
        raise RuntimeError('Unexpected generator source')
    return module


def fixture_configuration():
    c = json.loads((LEGACY / 'verification_parameters.json').read_text())
    _legacy_module('generate_cases_v3').validate(c)
    return c


def prepare_mesh(output, level):
    """Generate one new fixed-domain 40b case. Never alter existing evidence."""
    if isinstance(level, bool) or not isinstance(level, int) or level not in (0, 1, 2):
        raise ValueError('Reviewed mesh levels are integer 0, 1, 2')
    folder = Path(output).resolve()
    if folder.exists():
        raise FileExistsError('Refusing to replace an existing case: ' + str(folder))
    folder.mkdir(parents=True, exist_ok=False)
    c = fixture_configuration()
    _legacy_module('generate_cases_v3').capsule_deck(
        c, folder, 40, c['shell_layers'][level], c['matrix_layers'][level], c['angular_cells'][level])
    sources = [LEGACY / name for name in ['generate_cases.py', 'generate_cases_v2.py',
               'generate_cases_v3.py', 'prepare_comparison.py', 'verification_parameters.json']]
    sources += list((ROOT / 'models/analytical-v1/engineering_enhancement/framework/+shm/+mechanics').glob('*.m'))
    sources += list((ROOT / 'models/analytical-v1/engineering_enhancement/corrected_model').rglob('*.m'))
    metadata = {
        'adapter_version': 'evidence_workflow_20261108_01', 'kind': 'capsule',
        'mesh_level': level, 'domain_factor': 40, 'generator_version': 'v3',
        'status': 'PREPARED_NOT_SOLVED', 'configuration': c,
        'created_utc': dt.datetime.now(dt.timezone.utc).isoformat(),
        'units': 'SI: m, Pa, N', 'physical_validation': 'NOT_COMPLETED',
        'source_sha256': {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in sources},
        'input_sha256': hashlib.sha256((folder / 'capsule.inp').read_bytes()).hexdigest(),
        'scope': 'Conditional perfectly bonded intact axisymmetric representative cell; no explicit crack, damage, debonding or rupture.'}
    _save(folder / 'execution.json', metadata)
    return metadata


def _save(path, value):
    temporary = path.with_suffix('.tmp')
    temporary.write_text(json.dumps(value, indent=2), encoding='utf-8')
    temporary.replace(path)


def _finite_csv(path):
    with path.open(newline='') as stream:
        rows = list(csv.DictReader(stream))
    if not rows or any(not math.isfinite(float(value)) for row in rows for value in row.values()):
        raise ValueError('Missing/nonfinite solver table: ' + path.name)
    return rows


def extract_dpf(folder):
    """Read the final deviatoric RST only; hydro+deviator totals use raw CSVs."""
    import numpy as np
    from ansys.dpf import core as dpf
    result = folder / 'capsule.rst'
    if not result.is_file() or not result.stat().st_size:
        raise RuntimeError('Missing actual solver RST; DPF extraction cannot pass')
    server = dpf.start_local_server(ansys_path=EXE.parents[3], as_global=False,
        config=dpf.server_factory.AvailableServerConfigs.InProcessServer)
    try:
        model = dpf.Model(str(result), server=server)
        fields = model.results.displacement().eval()
        if len(fields) < 1:
            raise RuntimeError('DPF returned no displacement fields')
        field = fields[-1]
        values = np.asarray(field.data)
        if values.ndim != 2 or values.shape[1] != 3 or values.shape[0] == 0 or not np.isfinite(values).all():
            raise RuntimeError('DPF displacement is empty, malformed or nonfinite')
        ids = list(field.scoping.ids)
        if len(ids) != len(values):
            raise RuntimeError('DPF node/data count mismatch')
        with (folder / 'dpf_final_deviator_displacement.csv').open('w', newline='') as stream:
            writer = csv.writer(stream);writer.writerow(['node', 'ux_m', 'uy_m', 'uz_m'])
            writer.writerows([int(node), *map(float, row)] for node, row in zip(ids, values))
        report = {'status': 'EXTRACTED', 'scope': 'Final deviatoric solve only; not total combined field',
            'nodes': len(ids), 'unit_reported_by_dpf': str(field.unit), 'declared_model_length_unit': 'm',
            'max_displacement_norm_m': float(np.linalg.norm(values, axis=1).max()),
            'result_sha256': hashlib.sha256(result.read_bytes()).hexdigest()}
        _save(folder / 'dpf_extraction.json', report)
        return report
    finally:
        server.shutdown()


def resource_preflight():
    """Fail before creating a case or starting a process if reserves are absent."""
    import psutil
    if (psutil.cpu_count(logical=True) or 0) < 2:
        raise RuntimeError('Two CPU threads unavailable')
    if psutil.virtual_memory().available < 8 * 1024**3:
        raise RuntimeError('8 GiB free RAM reserve unavailable')
    if shutil.disk_usage(ROOT).free < 20 * 1024**3:
        raise RuntimeError('20 GiB free disk reserve unavailable')
    active = [p.info for p in psutil.process_iter(['pid', 'name'])
        if (p.info['name'] or '').lower() in {'ansys261.exe', 'ansys251.exe', 'fl2610.exe', 'fl2510.exe', 'fluent.exe'}]
    if active:
        raise RuntimeError('Existing ANSYS solve must finish before this adapter: ' + str(active))


def run_mesh(output, level):
    """Run exactly one reviewed mesh; caller owns Prefect/OS concurrency gates.

    Own MAPDL process is native batch with NO gRPC listener, 2 cores and
    1024 MiB initial allocation, 900 s deadline. PyMAPDL launcher does not prove
    loopback server binding on this version; PyDPF remains in-process.
    A failed run is never auto-retried.
    """
    import psutil
    if not EXE.is_file():
        raise FileNotFoundError(EXE)
    resource_preflight()
    state = prepare_mesh(output, level)
    folder = Path(output).resolve(); process = None
    start = time.monotonic()
    try:
        deck=folder/'batch.inp'
        deck.write_bytes((folder/'capsule.inp').read_bytes()+b'/EXIT,NOSAVE\n')
        command=[str(EXE),'-b','-smp','-np','2','-m','1024','-j','capsule','-i','batch.inp','-o','solver.out']
        state.update(status='RUNNING', interface='Native MAPDL batch; PyDPF in-process extraction; no gRPC server',
            python_version=sys.version, command=command,
            effective_input_sha256=hashlib.sha256(deck.read_bytes()).hexdigest(),
            interface_limitation='PyMAPDL client IP is not proven server binding; native batch avoids exposing a new port')
        with (folder/'launcher.log').open('wb') as stream:
            process=subprocess.Popen(command,cwd=folder,stdout=stream,stderr=subprocess.STDOUT,
                creationflags=subprocess.CREATE_NO_WINDOW)
            state['launcher_pid']=process.pid;_save(folder/'execution.json',state)
            try:code=process.wait(timeout=900)
            except subprocess.TimeoutExpired:
                own=psutil.Process(process.pid);children=own.children(recursive=True)
                for child in children:child.terminate()
                own.terminate();psutil.wait_procs(children+[own],timeout=10)
                raise TimeoutError('Owned MAPDL invocation exceeded 900 s; no retry')
        state['exit_code']=code
        if code:raise RuntimeError('Actual MAPDL batch returned nonzero exit code')
        text = (folder / 'solver.out').read_text(errors='replace') if (folder / 'solver.out').exists() else ''
        combined = text
        state['solver_error_markers'] = combined.count('*** ERROR ***')
        state['solver_warning_markers'] = combined.count('*** WARNING ***')
        if state['solver_error_markers']:
            raise RuntimeError('Actual MAPDL error marker; inspect preserved logs')
        for name in REQUIRED:
            _finite_csv(folder / name)
        state['status'] = 'SOLVED_NOT_YET_NUMERICALLY_VERIFIED'
        _save(folder / 'execution.json', state)
        count = _legacy_module('prepare_comparison').prepare(folder)
        if not count:
            raise RuntimeError('No matched analytic query locations')
        state['dpf'] = extract_dpf(folder)
        state['matched_queries'] = count
        state['output_sha256'] = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in folder.iterdir()
            if p.is_file() and p.suffix in {'.csv', '.rst', '.inp'}}
        state['status'] = 'SOLVED_AND_EXTRACTED_AWAITING_MATLAB_COMPARISON'
    except Exception as error:
        state.update(status='FAILED_NO_RETRY', error_type=type(error).__name__, error=str(error)[:1800])
        raise
    finally:
        state.update(finished_utc=dt.datetime.now(dt.timezone.utc).isoformat(), elapsed_seconds=time.monotonic() - start)
        _save(folder / 'execution.json', state)
    return {'folder': str(folder), **state}
