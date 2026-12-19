"""Limited native homogeneous contact diagnostic. No capsule or CFD execution."""
from pathlib import Path
import sys,json,hashlib,subprocess,os,msvcrt,shutil,datetime
import numpy as np,psutil
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];OLD=ROOT/'multiphysics/v20261116_05'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def save(p,d):Path(p).write_text(json.dumps(d,indent=2,default=str))
def generate(kind,scale=1,fkn=1):
    sys.path.insert(0,str(HERE/'native_source'));import generate_cases_v2 as g
    cfg=json.loads((HERE/'native_source/verification_parameters.json').read_text())
    folder=HERE/'CORRECTED_NATIVE_CONTACT_ATTEMPTS'/f'{kind}_s{scale}_fkn{fkn}';folder.mkdir(parents=True,exist_ok=False)
    g.crack_deck(cfg,folder,[421300,0,0],8*scale,24*scale,4*scale,.001,2)
    m=json.loads((folder/'manifest.json').read_text());nodes={int(n):v for n,v in m['nodes'].items()}
    def node(z,r,t):return next(n for n,v in nodes.items() if abs(v[2]-z)<1e-14 and abs(v[3]-r)<1e-14 and (r==0 or abs(v[4]-t)<1e-12))
    rr=sorted({v[3] for v in nodes.values()});zz=sorted({v[2] for v in nodes.values()});nsolid=len(m['elements']);contact=[];pairs=[];addition=['ET,2,TARGE170','ET,3,CONTA174','KEYOPT,3,2,0','KEYOPT,3,4,0','KEYOPT,3,12,0',f'R,1,,,{fkn},.001','REAL,1','MAT,1']
    for iz in range(len(zz)-1):
        for ir in range(len(rr)-1):
            lo=[node(zz[iz],rr[ir],-np.pi),node(zz[iz],rr[ir+1],-np.pi),node(zz[iz+1],rr[ir+1],-np.pi),node(zz[iz+1],rr[ir],-np.pi)]
            hi=[node(zz[iz],rr[ir],np.pi),node(zz[iz+1],rr[ir],np.pi),node(zz[iz+1],rr[ir+1],np.pi),node(zz[iz],rr[ir+1],np.pi)]
            c=nsolid+2*len(contact)+2;t=c-1;contact.append(c)
            addition+=['TYPE,2',f'EN,{t},'+','.join(map(str,hi)),'TYPE,3',f'EN,{c},'+','.join(map(str,lo))]
            pairs.append(dict(contact_element=c,target_element=t,lower=lo,upper=[hi[i] for i in [0,3,2,1]],normal=[0,1,0]))
    original=(folder/'crack.inp').read_text().splitlines();lines=[];inserted=False
    for line in original:
        if line.startswith('*CFOPEN,fracture'):break
        if line.startswith('CINT,') or line.startswith('D,'):continue
        if line=='FINISH' and not inserted:lines+=addition;inserted=True
        if line=='OUTRES,ALL,ALL':
            for n in m['boundary_nodes']:
                x,y,z,*_=nodes[int(n)];u=[0,(.001 if kind=='opening' else -.001)*y,0]
                if kind=='shear':u[0]=.001*y;u[2]=.001*y
                lines.extend(f'D,{n},{axis},{val:.16e}' for axis,val in zip(['UX','UY','UZ'],u))
            lines+=['NROPT,FULL','AUTOTS,ON','NSUBST,10,100,1','NEQIT,50']
        lines.append(line)
    lines+=['ALLSEL,ALL','ETABLE,ERAS']
    labels=['STAT','PRES','GAP','PENE','SLIDE','SFRIC']
    for j,key in enumerate(labels):lines.append(f'ETABLE,c{j},CONT,{key}')
    lines+=['*CFOPEN,contact,csv',"*VWRITE,'eid,stat,pres,gap,pene,slide,sfric'","(A)"]
    for c in contact:
        lines +=[f'*GET,v{j},ELEM,{c},ETAB,c{j}' for j in range(6)]
        lines +=[f'*VWRITE,{c},'+','.join(f'v{j}' for j in range(6)),"(F10.0,6(',',E22.14))"]
    lines+=['*CFCLOS','SAVE','/EXIT,NOSAVE']
    (folder/'crack.inp').write_text('\n'.join(lines)+'\n');save(folder/'pairing.json',pairs)
    save(folder/'input.json',dict(kind=kind,scale=scale,FKN_factor=fkn,E_Pa=3.4e9,nu=.35,contact='CONTA174/TARGE170 frictionless Augmented Lagrangian; normals lower+Y upper-Y',deck_sha256=sha(folder/'crack.inp'),provenance='CONDITIONAL_HOMOGENEOUS_REFERENCE_NOT_CAPSULE',criteria_sha256=sha(HERE/'criteria.json')))
    return folder
def solve(folder):
    with (ROOT/'logs/heavy-solver.lock').open('a+b') as lock:
        lock.seek(0);msvcrt.locking(lock.fileno(),msvcrt.LK_NBLCK,1)
        try:
            heavy=[p.info for p in psutil.process_iter(['pid','name']) if any(s in (p.info['name'] or '').lower() for s in ['ansys','fluent','matlab'])]
            if heavy:raise RuntimeError('BLOCKED_EXISTING_PROCESS:'+str(heavy))
            if psutil.virtual_memory().available<8*1024**3:raise RuntimeError('BLOCKED_RAM')
            cmd=['C:/Program Files/ANSYS Inc/v261/ansys/bin/winx64/ANSYS261.exe','-b','-smp','-np','2','-m','1024','-j','crack','-i','crack.inp','-o','solver.out']
            state=dict(command=cmd,cwd=str(folder),input_sha256=sha(folder/'crack.inp'),utc=datetime.datetime.now(datetime.timezone.utc).isoformat())
            with (folder/'launcher.log').open('xb') as f:
                p=subprocess.Popen(cmd,cwd=folder,stdout=f,stderr=subprocess.STDOUT,creationflags=subprocess.CREATE_NO_WINDOW);state['pid']=p.pid;save(folder/'execution.json',state)
                try:rc=p.wait(timeout=180)
                except subprocess.TimeoutExpired:state['status']='DEADLINE_NO_PROCESS_TERMINATED';save(folder/'execution.json',state);raise
            text=(folder/'crack.err').read_text(errors='replace') if (folder/'crack.err').exists() else ''
            state.update(exit_code=rc,errors=text.count('*** ERROR ***'),warnings=text.count('*** WARNING ***'),status='SOLVED_NOT_QUALIFIED')
            save(folder/'execution.json',state)
            if rc or state['errors']:raise RuntimeError('NATIVE_FAILURE_STOP_EXPANSION')
        finally:lock.seek(0);msvcrt.locking(lock.fileno(),msvcrt.LK_UNLCK,1)
def main():
    if (HERE/'criteria.json').exists():raise RuntimeError('Immutable initialized increment; use a fresh version')
    save(HERE/'criteria.json',dict(recorded_before_native_results=True,penetration_max_over_min_radial_cell=1e-4,pressure_tolerance_over_E=1e-8,reaction_balance_relative_max=1e-5,pressure_jump_agreement_relative_max=.02,mesh_and_FKN_change_max=.05,required='Native convergence,positive Jacobians,proper pairing,complementarity,3 meshes and FKN sensitivity before PASS',scope='Homogeneous contact only; no K/J/contact overlap or rupture admission'))
    folder=generate('opening');solve(folder);print(folder,'SOLVED_NOT_QUALIFIED')
if __name__=='__main__':main()
