"""Export real MAPDL graphics and archive their solver/result provenance."""
from __future__ import annotations
import argparse
import datetime as dt
import hashlib
import json
import math
import msvcrt
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time
import uuid
import psutil

PACKAGE=Path(__file__).resolve().parents[1]
ROOT=PACKAGE.parents[2]
PRIOR=ROOT/'research/engineering/v20261106_01'
sys.path.insert(0,str(PRIOR/'ansys'))
import generate_cases as base
from generate_cases_v3 import capsule_deck,fixed_inner_mesh
from generate_cases_v2 import repair_headers
EXE=Path(r'C:\Program Files\ANSYS Inc\v261\ansys\bin\winx64\ANSYS261.exe')

def graphics():
    return ['/SHOW,PNG','/GFILE,1600','/GRAPHICS,POWER','/EFACET,2',
      '/RGB,INDEX,100,100,100,0','/RGB,INDEX,0,0,0,15','/PLOPTS,DATE,0','/PLOPTS,LOGO,1',
      '/VIEW,1,0,0,1','/VUP,1,Y','/AUTO,1','/EDGE,1,0','/NUMBER,1','/DSCALE,1,OFF']

def select_elements(ids):
    return ['ESEL,NONE']+[f'ESEL,A,ELEM,,{n}' for n in ids]+['NSLE,S','/AUTO,1']

def capsule(folder):
    c=json.loads((PRIOR/'ansys/verification_parameters.json').read_text())
    capsule_deck(c,folder,40,12,24,32)
    nodes,elems,outer,weights=fixed_inner_mesh(c['inner_radius_m'],c['outer_radius_m'],40*c['outer_radius_m'],12,24,32)
    text=(folder/'capsule.inp').read_text();lines=text.splitlines();end=lines.index('FINISH')
    # Plot the actual solver elements; there is no fabricated CAD or solid core.
    near=[i for i,(_,ids) in enumerate(elems,1) if math.hypot(*(sum(nodes[n][k] for n in ids[:4])/4 for k in [0,1]))<=3*c['outer_radius_m']]
    pre=graphics()+['/PNUM,MAT,1','/TITLE,Capsule FE domain by material - SI m - pressure-only cavity','EPLOT',
      'ESEL,S,MAT,,2','NSLE,S','/AUTO,1','/TITLE,PMMA shell quadratic mesh - quarter meridian - SI m','EPLOT']
    pre+=select_elements(near)+['/TITLE,Shell and near-matrix mesh - actual PLANE183 elements','EPLOT','ALLSEL,ALL','/PNUM,MAT,0','/SHOW,CLOSE']
    lines[end:end]=pre
    # A final independent combined load solve prevents plotting deviator-only RST
    # as the total shell field. Close the actual discrete total cavity volume.
    p=c['KI_reference_Pa_sqrt_m']/math.sqrt(2*math.pi*c['standoff_m']);H=(2*p+2*c['matrix_nu']*p)/3
    S=2*c['matrix_nu']*p-H;K=c['matrix_E_Pa']/(3*(1-2*c['matrix_nu']));G=c['matrix_E_Pa']/(2*(1+c['matrix_nu']))
    er=H/(3*K)-S/(4*G);ez=H/(3*K)+S/(2*G)
    lines+=['pfluid=-Kcore*(epsA+epsD)/(1+Kcore*epsB)','/SOLU','ANTYPE,STATIC','NLGEOM,OFF','ALLSEL,ALL','DDELE,ALL,ALL','FDELE,ALL,ALL']
    for n,(x,y) in nodes.items():
        if abs(x)<c['outer_radius_m']*1e-12:lines.append(f'D,{n},UX,0')
        if abs(y)<c['outer_radius_m']*1e-12:lines.append(f'D,{n},UY,0')
    for n in outer:
        x,y=nodes[n];lines.extend([f'D,{n},UX,{er*x:.15e}',f'D,{n},UY,{ez*y:.15e}'])
    for n,(fx,fy) in weights.items():lines.extend([f'F,{n},FX,pfluid*({fx:.15e})',f'F,{n},FY,pfluid*({fy:.15e})'])
    lines+=['OUTRES,ALL,ALL','SOLVE','FINISH','/POST1','SET,LAST']
    lines+=base.stresses_export('combined_stress',len(elems))+base.nodes_export('combined_displacement',nodes)
    lines+=['*CFOPEN,combined_pressure,csv',"*VWRITE,'core_gauge_pressure_Pa'",'%C','*VWRITE,pfluid','(E22.14)','*CFCLOS']
    lines+=graphics()+['/EDGE,1,1','/DSCALE,1,1','ESEL,S,MAT,,2','NSLE,S','/AUTO,1','/TITLE,Total shell S1 Pa - conditional intact elastic capsule','PLESOL,S,1',
      '/TITLE,Total shell equivalent stress Pa - diagnostic only','PLESOL,S,EQV',
      '/TITLE,Total shell displacement m - true displacement scale','PLNSOL,U,SUM']
    lines+=select_elements(near)+['/TITLE,Total near-field S1 Pa - perfectly bonded intact capsule','PLESOL,S,1',
      'ALLSEL,ALL','/AUTO,1','/TITLE,Total matrix and shell displacement m - uniform remote field','PLNSOL,U,SUM',
      '/SHOW,CLOSE','FINISH','SAVE,combined,db','/EXIT,NOSAVE']
    (folder/'render.inp').write_text('\n'.join(lines)+'\n',encoding='ascii');repair_headers(folder/'render.inp')
    (folder/'input_configuration.json').write_text(json.dumps(c,indent=2))
    return ['capsule_domain_materials','capsule_shell_mesh','capsule_nearfield_mesh','capsule_total_principal_stress',
      'capsule_total_equivalent_stress','capsule_total_displacement','capsule_nearfield_principal_stress','capsule_domain_displacement']

def crack(folder):
    source=PRIOR/'raw_solver/cra_20_2_I_fab845d6'
    m=json.loads((source/'manifest.json').read_text());shutil.copy2(source/'crack.rst',folder/'crack.rst')
    (folder/'SOURCE_RESULT.json').write_text(json.dumps(dict(source=str(source.relative_to(ROOT)),sha256=hashlib.sha256((source/'crack.rst').read_bytes()).hexdigest(),scope='Postprocess existing solved Mode-I result; no new solve'),indent=2))
    nodes={int(n):v for n,v in m['nodes'].items()};lines=['/CLEAR','/FILNAME,crack','/PREP7','ET,1,SOLID185','KEYOPT,1,2,2',f"MP,EX,1,{m['E_Pa']:.15e}",f"MP,PRXY,1,{m['nu']:.15e}",'MAT,1']
    for n,(x,y,z,_,_) in nodes.items():lines.append(f'N,{n},{x:.15e},{y:.15e},{z:.15e}')
    lines+=['E,'+','.join(map(str,e)) for e in m['elements']]
    lines+=['FINISH','/POST1','FILE,crack,rst','SET,LAST']+graphics()+['/VIEW,1,1,1,1','/TITLE,Cracked-matrix actual FE domain - zero-thickness duplicated faces','/EDGE,1,1','EPLOT',
      '/EDGE,1,0','/TITLE,Cracked-matrix SOLID185 mesh - original solved benchmark','EPLOT']
    centres={i:tuple(sum(nodes[n][k] for n in ids)/8 for k in [0,1,2]) for i,ids in enumerate(m['elements'],1)}
    central=[i for i,(x,y,z) in centres.items() if abs(z)<=m['depth_m']/m['front_cells']/2*(1+1e-8)]
    tip=[i for i in central if math.hypot(*centres[i][:2])<.25*m['radius_m']]
    lines+=select_elements(tip)+['/VIEW,1,0,0,1','/TITLE,Crack-tip actual mesh slice - singular peak not a failure criterion','EPLOT']
    lines+=select_elements(central)+['/VIEW,1,0,0,1','/EDGE,1,1','/DSCALE,1,1','/TITLE,Mode I matrix Syy Pa - mesh-dependent tip peak','PLNSOL,S,Y',
      '/TITLE,Mode I displacement magnitude m - actual solved data','PLNSOL,U,SUM',
      '/DSCALE,1,20','/TITLE,Mode I crack opening - deformation magnified 20x','PLDISP,2',
      '/SHOW,CLOSE','FINISH','/EXIT,NOSAVE']
    (folder/'render.inp').write_text('\n'.join(lines)+'\n',encoding='ascii')
    return ['crack_geometry','crack_mesh_3d','crack_tip_mesh','crack_opening_stress','crack_displacement','crack_deformation_20x']

def run(kind):
    os.environ['PREFECT_API_URL']='http://127.0.0.1:4200/api';os.environ['PREFECT_SERVER_ANALYTICS_ENABLED']='false'
    from prefect.concurrency.sync import concurrency
    if psutil.virtual_memory().available<8*1024**3 or shutil.disk_usage(ROOT).free<20*1024**3:raise RuntimeError('Resource reserve unavailable')
    if any((p.info['name'] or '').lower() in {'ansys261.exe','fl2610.exe','fluent.exe'} for p in psutil.process_iter(['name'])):raise RuntimeError('Another solver is active')
    folder=PACKAGE/'raw_solver'/(kind+'_'+uuid.uuid4().hex[:8]);folder.mkdir()
    scenes=capsule(folder) if kind=='capsule' else crack(folder)
    ctx=json.loads((PACKAGE/'RUN_CONTEXT.json').read_text());state=dict(ctx,kind=kind,graphics_revision='v2_explicit_edges_and_scale',status='PREPARED',scenes=scenes,source_input_sha256=hashlib.sha256((folder/'render.inp').read_bytes()).hexdigest())
    def save():(folder/'execution.json').write_text(json.dumps(state,indent=2))
    lock=(ROOT/'logs/heavy-solver.lock').open('a+b');lock.seek(0);lock.write(b'0');lock.flush();lock.seek(0)
    try:
        msvcrt.locking(lock.fileno(),msvcrt.LK_NBLCK,1)
        with concurrency('shc-heavy-solver',occupy=1,strict=True):
            state['status']='RUNNING';save();start=time.monotonic()
            command=[str(EXE),'-b','-smp','-np','2','-m','1024','-j','render','-i','render.inp','-o','solver.out']
            state['command']=command
            with (folder/'launcher.log').open('wb') as log:
                code=subprocess.run(command,cwd=folder,stdout=log,stderr=subprocess.STDOUT,timeout=600,creationflags=subprocess.CREATE_NO_WINDOW).returncode
            out=(folder/'solver.out').read_text(errors='replace');pngs=sorted(folder.glob('*.png'))
            state.update(exit_code=code,elapsed_seconds=time.monotonic()-start,error_markers=out.count('*** ERROR ***'),warning_markers=out.count('*** WARNING ***'),png_files=[p.name for p in pngs])
            if code or state['error_markers'] or len(pngs)!=len(scenes):raise RuntimeError('Native graphics incomplete or solver error; inspect solver.out')
            state['images']=[]
            for name,p in zip(scenes,pngs):
                target=PACKAGE/'images'/('ansys_v2_'+name+'.png');shutil.copy2(p,target)
                state['images'].append(dict(file=str(target.relative_to(PACKAGE)),native_file=p.name,sha256=hashlib.sha256(p.read_bytes()).hexdigest(),source='Native ANSYS MAPDL PNG export'))
            state['status']='ACTUAL_SOLVER_GRAPHICS_EXPORTED_NOT_PHYSICAL_VALIDATION'
    except Exception as error:
        state.update(status='FAILED',error_type=type(error).__name__,error=str(error));raise
    finally:
        state['finished_utc']=dt.datetime.now(dt.timezone.utc).isoformat();save()
        try:lock.seek(0);msvcrt.locking(lock.fileno(),msvcrt.LK_UNLCK,1)
        except OSError:pass
        lock.close();print(json.dumps(dict(folder=str(folder),**state),indent=2))
    return folder

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('kind',choices=['capsule','crack']);run(p.parse_args().kind)
