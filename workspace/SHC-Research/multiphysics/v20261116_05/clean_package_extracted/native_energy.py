"""Controlled displacement-held crack-length perturbations, not capsule growth.

Plane-strain cylinder extruded in3D, UZ=0 everywhere as in the official VM256
3D strategy. Outer-cylinder Dirichlet values fixed across perturbations; no
nonzero end UX/UY constraints. All files new; shared heavy lock; no job killing.
"""
import json,sys,shutil,subprocess,os,msvcrt,math,uuid
import numpy as np
import psutil
from common import HERE,ROOT,PRIOR,sha,save,utc

EXE='C:/Program Files/ANSYS Inc/v261/ansys/bin/winx64/ANSYS261.exe'
def solve(folder):
    with (ROOT/'logs/heavy-solver.lock').open('a+b') as lock:
        lock.seek(0);msvcrt.locking(lock.fileno(),msvcrt.LK_NBLCK,1)
        try:
            heavy=[p.info for p in psutil.process_iter(['pid','name']) if (p.info['name'] or '').lower() in ['ansys.exe','ansys261.exe','fluent.exe','ansyswbu.exe']]
            if heavy:
                save(HERE/('RESOURCE_BLOCK_'+uuid.uuid4().hex+'.json'),dict(utc=utc(),status='BLOCKED_EXISTING_HEAVY_PROCESS',processes=heavy,attempt=str(folder),native_launched=False))
                raise RuntimeError('BLOCKED_EXISTING_HEAVY_PROCESS:'+str(heavy))
            if psutil.virtual_memory().available<8*1024**3:raise RuntimeError('BLOCKED_RAM')
            cmd=[EXE,'-b','-smp','-np','2','-m','1024','-j','crack','-i','crack.inp','-o','solver.out']
            state=dict(utc=utc(),command=cmd,cwd=str(folder),deck_sha256=sha(folder/'crack.inp'),available_ram_bytes=psutil.virtual_memory().available,status='RUNNING')
            save(folder/'execution.json',state)
            with (folder/'launcher.log').open('xb') as stream:
                process=subprocess.Popen(cmd,cwd=folder,stdout=stream,stderr=subprocess.STDOUT,creationflags=subprocess.CREATE_NO_WINDOW)
                state['pid']=process.pid;save(folder/'execution.json',state)
                try:code=process.wait(timeout=180)
                except subprocess.TimeoutExpired:
                    state['status']='BLOCKED_DEADLINE_PROCESS_NOT_TERMINATED';save(folder/'execution.json',state)
                    raise RuntimeError('Own child exceeds deadline. No termination authorized; stop sequence and inspect PID.')
            text=(folder/'solver.out').read_text(errors='replace')
            state.update(exit_code=code,errors=text.count('*** ERROR ***'),warnings=text.count('*** WARNING ***'),status='SOLVED_NOT_QUALIFIED')
            state['hashes']={p.name:sha(p) for p in folder.iterdir() if p.suffix in ['.inp','.out','.err','.rst','.db','.csv','.txt']}
            save(folder/'execution.json',state)
            if code or state['errors'] or not (folder/'crack.rst').exists():raise RuntimeError('Native failure; preserve and stop')
            return state
        finally:lock.seek(0);msvcrt.locking(lock.fileno(),msvcrt.LK_UNLCK,1)
def generate(level,shift):
    snap=HERE/'native_source';sys.path.insert(0,str(snap));import generate_cases_v2 as g
    cfg=json.loads((snap/'verification_parameters.json').read_text());scale=level+1
    label=f'L{level}_shift{shift*1e6:+.1f}um'.replace('+','p').replace('-','m').replace('.','d')
    folder=HERE/'energy_native'/label;folder.mkdir(parents=True,exist_ok=False)
    g.crack_deck(cfg,folder,[cfg['KI_reference_Pa_sqrt_m'],0,0],8*scale,24*scale,4,cfg['crack_radius_m'],.04)
    m=json.loads((folder/'manifest.json').read_text());R=m['radius_m'];nodes={}
    for n,(x,y,z,r,t) in m['nodes'].items():
        newr=math.sqrt(r/R)*R
        weight=max(0,1-newr/(.8*R))
        nodes[int(n)]=[newr*math.cos(t)+shift*weight,newr*math.sin(t),z,newr,t]
    lines=(folder/'crack.inp').read_text().splitlines();out=[]
    for line in lines:
        if line.startswith('N,'):
            n=int(line.split(',')[1]);line='N,'+str(n)+','+','.join(f'{v:.15e}' for v in nodes[n][:3])
        if line.startswith('D,'):continue
        if line=='ET,1,SOLID185':out.append('/NOPR')
        if line=='OUTRES,ALL,ALL':
            for n,(x,y,z,r,t) in nodes.items():
                out.append(f'D,{n},UZ,0')
                if abs(r-R)<1e-12:
                    ux,uy,_=g.baseline.crack_displacement(r,t,m['E_Pa'],m['nu'],m['K_Pa_sqrt_m']) if hasattr(g,'baseline') else (None,None,None)
                    out.extend([f'D,{n},UX,{ux:.15e}',f'D,{n},UY,{uy:.15e}'])
            out+=['SAVE','/GOPR','/OUTPUT,domains_before,txt','CINT,LIST,1,ELEM','/OUTPUT','/NOPR']
        out.append(line)
        if line=='SOLVE':out+=['/GOPR','/OUTPUT,domains_after,txt','CINT,LIST,1,ELEM','/OUTPUT','SAVE','/NOPR']
    # Append a native SENE/VOLU ETABLE export to verify the binary ENG schema.
    out+=['/POST1','SET,LAST','ALLSEL,ALL','ETABLE,ERAS','ETABLE,es,SENE','ETABLE,ev,VOLU',
          '*CFOPEN,native_energy,csv',"*VWRITE,'element,SENE_J,VOLU_m3'",'%C',f'*DO,ee,1,{len(m["elements"])}',
          '*GET,esv,ELEM,ee,ETAB,es','*GET,evv,ELEM,ee,ETAB,ev','*VWRITE,ee,esv,evv',"(F10.0,2(',',E22.14))",'*ENDDO','*CFCLOS','/EXIT,NOSAVE']
    (folder/'crack.inp').write_text('\n'.join(out)+'\n')
    m.update(nodes=nodes,radial_spacing='uniform; modified mathematical benchmark',shift_m=shift,depth_m=.00004,front_cells=4,
        end_condition='UZ=0 every node; outer UX/UY fixed and unchanged with crack shift; no applied forces',
        provenance='NEW_CONDITIONAL_HOMOGENEOUS_NUMERICAL_BENCHMARK_NOT_CAPSULE')
    save(folder/'manifest.json',m)
    save(folder/'perturbation.json',dict(level=level,shift_m=shift,outer_bc='fixed physical cylinder with identical prescribed displacements',crack_area_change_m2=shift*.00004,reference='Same K scale/material; mathematical plane-strain reference, not measured target formulation'))
    return folder
def main():
    snap=HERE/'native_source';snap.mkdir(exist_ok=True)
    for name in ['generate_cases.py','generate_cases_v2.py','verification_parameters.json']:
        src=PRIOR/'HOMOGENEOUS_BENCHMARK/source'/name
        if (snap/name).exists():assert sha(snap/name)==sha(src)
        else:shutil.copy2(src,snap/name)
    if not (HERE/'ENERGY_STUDY_PLAN.json').exists():
        save(HERE/'ENERGY_STUDY_PLAN.json',dict(utc=utc(),created_before_solves=True,mesh_levels=[0,1,2],shifts_m=[-2e-6,0,2e-6],fine_half_shifts_m=[-1e-6,1e-6],loading='fixed outer displacements; no applied traction/force; Pi=U and external applied work=0; reaction work checked as 2U, not subtracted from Pi',criterion_file_sha256=sha(HERE/'criteria.json')))
    for level,shift in [(level,shift) for level in range(3) for shift in [0,-2e-6,2e-6]]+[(2,-1e-6),(2,1e-6)]:
        label=f'L{level}_shift{shift*1e6:+.1f}um'.replace('+','p').replace('-','m').replace('.','d')
        folder=HERE/'energy_native'/label
        if folder.exists():
            plan=json.loads((folder/'perturbation.json').read_text());assert plan['level']==level and plan['shift_m']==shift
            if (folder/'execution.json').exists():
                state=json.loads((folder/'execution.json').read_text())
                assert state['status']=='SOLVED_NOT_QUALIFIED','Existing incomplete attempt: inspect; never relaunch over it'
                for name,digest in state['hashes'].items():assert sha(folder/name)==digest
                print(label,'SKIP_HASH_VERIFIED',flush=True);continue
        else:folder=generate(level,shift)
        state=solve(folder);print(folder.name,state['status'],state['warnings'],flush=True)
if __name__=='__main__':main()
