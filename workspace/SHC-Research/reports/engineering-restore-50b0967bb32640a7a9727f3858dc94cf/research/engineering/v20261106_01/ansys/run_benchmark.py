"""Bounded local MAPDL batch execution; no listening gRPC port or scheduling."""
from __future__ import annotations
import argparse
import datetime as dt
import hashlib
import json
import msvcrt
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time
import uuid
import psutil
from generate_cases_v2 import capsule_deck, crack_deck, validate, FAMILIES

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[3]
EXE=Path(r'C:\Program Files\ANSYS Inc\v261\ansys\bin\winx64\ANSYS261.exe')


def run(kind, factor, level, family='I', depth=2, generator_version='v2'):
    os.environ['PREFECT_API_URL']='http://127.0.0.1:4200/api'
    os.environ['PREFECT_SERVER_ANALYTICS_ENABLED']='false'
    from prefect.concurrency.sync import concurrency
    if not EXE.is_file(): raise FileNotFoundError(EXE)
    if psutil.virtual_memory().available < 8*1024**3: raise RuntimeError('8 GiB free RAM reserve unavailable')
    if shutil.disk_usage(ROOT).free < 20*1024**3: raise RuntimeError('20 GiB free disk reserve unavailable')
    active=[p.info for p in psutil.process_iter(['pid','name']) if (p.info['name'] or '').lower() in {'ansys261.exe','fl2610.exe','fluent.exe'}]
    if active: raise RuntimeError('Another ANSYS solver is already active: '+str(active))
    c=json.loads((HERE/'verification_parameters.json').read_text());validate(c)
    if factor not in (20,40,80) or level not in (0,1,2): raise ValueError('Only reviewed mesh/domain fixtures accepted')
    if family not in FAMILIES or depth not in (2,4): raise ValueError('Unreviewed fracture benchmark')
    folder=HERE.parent/'raw_solver'/f'{kind[:3]}_{factor}_{level}_{family}_{uuid.uuid4().hex[:8]}'
    folder.mkdir(parents=True,exist_ok=False)
    stamp=json.loads((HERE.parent/'RUN_CONTEXT.json').read_text())
    state=dict(status='PREPARING',kind=kind,domain_factor=factor,mesh_level=level,family=family,depth_ratio=depth,
               started_utc=dt.datetime.now(dt.timezone.utc).isoformat(),configuration=c,
               generator_version=generator_version,**stamp)
    def save(): (folder/'execution.json').write_text(json.dumps(state,indent=2),encoding='utf-8')
    save()
    if kind=='capsule':
        builder=capsule_deck
        if generator_version=='v3':
            from generate_cases_v3 import capsule_deck as builder
        builder(c,folder,factor,c['shell_layers'][level],c['matrix_layers'][level],c['angular_cells'][level]); inp='capsule.inp'
    else:
        scale=level+1
        crack_deck(c,folder,[x*c['KI_reference_Pa_sqrt_m'] for x in FAMILIES[family]],8*scale,24*scale,4*scale,
                   c['crack_radius_m']*(1 if factor==20 else 2),depth)
        inp='crack.inp'
    with (folder/inp).open('a',encoding='ascii') as f:f.write('/EXIT,NOSAVE\n')
    state['input_sha256']=hashlib.sha256((folder/inp).read_bytes()).hexdigest()
    command=[str(EXE),'-b','-smp','-np','2','-m','1024','-j','bench','-i',inp,'-o','solver.out']
    state['command']=command
    lock=(ROOT/'logs/heavy-solver.lock').open('a+b');lock.seek(0);lock.write(b'0');lock.flush();lock.seek(0)
    proc=None
    try:
        msvcrt.locking(lock.fileno(),msvcrt.LK_NBLCK,1)
        with concurrency('shc-heavy-solver',occupy=1,strict=True):
            state['status']='RUNNING';save()
            with (folder/'launcher.log').open('wb') as log:
                start=time.monotonic()
                proc=subprocess.Popen(command,cwd=folder,stdout=log,stderr=subprocess.STDOUT,creationflags=subprocess.CREATE_NO_WINDOW)
                state['launcher_pid']=proc.pid;save()
                try: code=proc.wait(timeout=900)
                except subprocess.TimeoutExpired:
                    # Terminate only this invocation's process tree; never an unrelated application.
                    parent=psutil.Process(proc.pid)
                    own=parent.children(recursive=True)
                    for child in own: child.terminate()
                    parent.terminate();psutil.wait_procs(own+[parent],timeout=10)
                    state['status']='FAILED_TIMEOUT';raise
            state.update(exit_code=code,elapsed_seconds=time.monotonic()-start)
            out=(folder/'solver.out').read_text(errors='replace') if (folder/'solver.out').exists() else ''
            errors=out.count('*** ERROR ***')
            state.update(solver_error_markers=errors,solver_warning_markers=out.count('*** WARNING ***'))
            expected=['liquid_closure.csv','liquid_residual.csv','hydro_stress.csv','deviator_stress.csv','hydro_displacement.csv','deviator_displacement.csv'] if kind=='capsule' else ['displacement.csv','stress.csv','fracture.csv']
            state['required_exports_present']=all((folder/x).is_file() and (folder/x).stat().st_size>0 for x in expected)
            if code or errors or not state['required_exports_present']:
                raise RuntimeError('MAPDL execution failed or exports incomplete; retain solver.out for diagnosis')
            state['status']='SOLVED_NOT_YET_NUMERICALLY_VERIFIED'
    except Exception as e:
        if state['status']!='FAILED_TIMEOUT':state['status']='FAILED'
        state['error_type']=type(e).__name__;state['error']=str(e)
        raise
    finally:
        state['finished_utc']=dt.datetime.now(dt.timezone.utc).isoformat()
        state['output_checksums']={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in folder.glob('*.csv')}
        save()
        try:lock.seek(0);msvcrt.locking(lock.fileno(),msvcrt.LK_UNLCK,1)
        except OSError: pass
        lock.close()
        print(json.dumps(dict(folder=str(folder),**state),indent=2))
    return folder

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--kind',choices=['capsule','crack'],default='capsule');p.add_argument('--factor',type=int,default=40)
    p.add_argument('--level',type=int,default=0);p.add_argument('--family',choices=list(FAMILIES),default='I')
    p.add_argument('--depth',type=int,choices=[2,4],default=2)
    p.add_argument('--generator-version',choices=['v2','v3'],default='v2')
    a=p.parse_args();run(a.kind,a.factor,a.level,a.family,a.depth,a.generator_version)
