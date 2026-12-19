"""Fixed Mechanical APDL patch benchmark; called only by Prefect-owned tasks."""
import csv
import hashlib
import json
from pathlib import Path
import subprocess
import shutil
import time
import numpy as np
import psutil
from shc.architecture_state import ROOT,BASE,utc,file_sha
from shc.rve_geometry import CubicCapsule
from shc.cube_mesh import generate

EXE=Path('C:/Program Files/ANSYS Inc/v261/ansys/bin/winx64/ANSYS261.exe')
LEVELS=((8,3),(12,4),(16,6))


def fixture():
    return {'template_id':'cubic_homogeneous_patch_v1',
        'geometry':{'diameter_m':180e-6,'shell_thickness_m':1.8e-6,'capsule_volume_fraction':.1},
        'elastic':{'modulus_pa':3.4e9,'poisson_ratio':.35,'axial_strain':1e-4},
        'units':'SI: m, Pa, N, J','material_provenance':'SYNTHETIC_HOMOGENEOUS_LIMIT_NOT_TARGET_DCPD',
        'boundary_condition':'Affine uniform displacement; not heterogeneous periodic homogenization',
        'physical_validation':'UNVERIFIED'}


def save(path,data):Path(path).write_text(json.dumps(data,indent=2,allow_nan=False),encoding='utf-8')


def prepare(folder,level):
    if type(level) is not int or level not in range(3):raise ValueError('Fixed mesh level0/1/2 required')
    folder=Path(folder);folder.mkdir(parents=True,exist_ok=False)
    c=fixture();mesh=generate(CubicCapsule(**c['geometry']),*LEVELS[level]);nodes=mesh['nodes'];elements=mesh['elements']
    np.savetxt(folder/'nodes.csv',np.column_stack([np.arange(1,len(nodes)+1),nodes]),delimiter=',',header='node,x_m,y_m,z_m',comments='',fmt=['%d','%.17e','%.17e','%.17e'])
    np.savetxt(folder/'elements.csv',np.column_stack([np.arange(1,len(elements)+1),mesh['materials'],elements+1]),delimiter=',',header='element,region,n1,n2,n3,n4',comments='',fmt='%d')
    np.savez_compressed(folder/'mesh.npz',nodes=nodes,elements=elements,materials=mesh['materials'],boundary_nodes=mesh['boundary_nodes'],outer_triangles=mesh['outer_triangles'],capsule_triangles=mesh['capsule_triangles'])
    g=mesh['geometry'];E=c['elastic']['modulus_pa'];nu=c['elastic']['poisson_ratio'];eps=c['elastic']['axial_strain'];half=g['cell_side_m']/2
    deck=['/BATCH','/CLEAR,NOSTART','/FILNAME,cube','/UNITS,SI','/PREP7','ET,1,285','KEYOPT,1,1,1']
    for region in (1,2,3):deck.extend([f'MP,EX,{region},{E:.17e}',f'MP,PRXY,{region},{nu:.17e}'])
    for i,p in enumerate(nodes,1):deck.append(f'N,{i},'+','.join(f'{x:.17e}' for x in p))
    previous=None
    for i,(mat,tet) in enumerate(zip(mesh['materials'],elements),1):
        if mat!=previous:deck.append(f'MAT,{mat}');previous=mat
        deck.append(f'EN,{i},'+','.join(str(n+1) for n in tet))
    for node in mesh['boundary_nodes']:
        x,y,z=nodes[node];deck.extend([f'D,{node+1},UX,{eps*x:.17e}',f'D,{node+1},UY,{-nu*eps*y:.17e}',f'D,{node+1},UZ,{-nu*eps*z:.17e}'])
    deck.extend(['ALLSEL,ALL','FINISH','/SOLU','ANTYPE,STATIC','NLGEOM,OFF','EQSLV,SPARSE','OUTRES,ALL,ALL','SOLVE','FINISH','SAVE','/EXIT,NOSAVE'])
    (folder/'batch.inp').write_text('\n'.join(deck)+'\n',encoding='ascii')
    save(folder/'mesh_verification.json',mesh['verification']);save(folder/'configuration.json',c)
    return mesh['verification']


def read_numeric(path):
    data=np.genfromtxt(path,delimiter=',',names=True)
    if data.size==0 or not all(np.isfinite(data[n]).all() for n in data.dtype.names):raise ValueError('Empty/nonfinite native result')
    return np.atleast_1d(data)


def extract_dpf(folder):
    """Export bounded tables from actual RST; no APDL array-print loops."""
    from ansys.dpf import core as dpf
    folder=Path(folder);mesh=np.load(folder/'mesh.npz');n=len(mesh['nodes']);ne=len(mesh['elements'])
    server=dpf.start_local_server(ansys_path=EXE.parents[3],as_global=False,config=dpf.server_factory.AvailableServerConfigs.InProcessServer)
    try:
        model=dpf.Model(str(folder/'cube.rst'),server=server)
        disp=model.results.displacement().eval()[-1];di=np.asarray(disp.scoping.ids);du=np.asarray(disp.data);order=np.argsort(di)
        if not np.array_equal(di[order],np.arange(1,n+1)) or du.shape!=(n,3) or not np.isfinite(du).all():raise ValueError('Invalid actual DPF displacement field')
        np.savetxt(folder/'displacements.csv',np.column_stack([di[order],du[order]]),delimiter=',',header='node,ux_m,uy_m,uz_m',comments='',fmt=['%d','%.17e','%.17e','%.17e'])
        sf=model.results.stress().eval()[-1];ei=np.asarray(sf.scoping.ids);stress=np.asarray(sf.data)
        if stress.shape!=(ne*4,6):raise ValueError('Expected four nodal stress values per reviewed linear tetrahedron')
        stress=stress.reshape(ne,4,6).mean(axis=1);eo=np.argsort(ei)
        if not np.array_equal(ei[eo],np.arange(1,ne+1)):raise ValueError('Element result identity mismatch')
        vf=model.results.elemental_volume().eval()[-1];ef=model.results.stiffness_matrix_energy().eval()[-1]
        volumes=np.asarray(vf.data)[np.argsort(vf.scoping.ids)];energies=np.asarray(ef.data)[np.argsort(ef.scoping.ids)]
        table=np.column_stack([ei[eo],stress[eo],volumes,energies])
        if not np.isfinite(table).all() or np.any(volumes<=0):raise ValueError('Invalid native stress/volume/energy')
        np.savetxt(folder/'stress_energy.csv',table,delimiter=',',header='element,sx_pa,sy_pa,sz_pa,sxy_pa,syz_pa,sxz_pa,volume_m3,energy_j',comments='',fmt=['%d']+['%.17e']*8)
        rf=model.results.reaction_force().eval()[-1];ri=np.asarray(rf.scoping.ids,dtype=int);rd=np.asarray(rf.data);coords=mesh['nodes'][ri-1];half=fixture()['geometry']['diameter_m']*(np.pi/(6*.1))**(1/3)/2
        right=float(rd[np.isclose(coords[:,0],half,atol=half*1e-12,rtol=0),0].sum());left=float(rd[np.isclose(coords[:,0],-half,atol=half*1e-12,rtol=0),0].sum())
        np.savetxt(folder/'reactions.csv',[[right,left]],delimiter=',',header='right_x_n,left_x_n',comments='',fmt='%.17e')
        if (folder/'displacements.csv').stat().st_size>n*128+200 or (folder/'stress_energy.csv').stat().st_size>ne*256+200:raise ValueError('Unexpected export growth')
        return {'status':'EXTRACTED_ACTUAL_RST','nodes':n,'elements':ne,'unit':str(disp.unit),'stress_unit':str(sf.unit),'energy_source':'Native stiffness_matrix_energy field, J',
            'stress_reduction':'Arithmetic average of four elemental-nodal stresses for each reviewed linear tetrahedron; constant-strain patch only',
            'max_displacement_norm_m':float(np.linalg.norm(du,axis=1).max()),'rst_sha256':file_sha(folder/'cube.rst')}
    finally:server.shutdown()


def recover_mesh(folder,old_folder,level):
    old=Path(old_folder).resolve();folder=Path(folder).resolve()
    if level!=0 or not old.is_relative_to((BASE/'runs').resolve()) or old.name!='mesh_0' or not (old.parent/'OWNED_EXPORT_ABORT.json').is_file():
        raise ValueError('Only the explicitly identified completed-solve/export failure may be recovered')
    previous=json.loads((old/'execution.json').read_text(encoding='utf-8'))
    if file_sha(old/'batch.inp')!=previous['input_sha256']:raise ValueError('Original executed input changed')
    mesh=prepare(folder,level)
    if (old/'batch.inp').read_text(encoding='ascii').split('\nSOLVE\n',1)[0]!=(folder/'batch.inp').read_text(encoding='ascii').split('\nSOLVE\n',1)[0]:raise ValueError('Cannot reuse a solve with changed pre-solve input')
    for name in ['nodes.csv','elements.csv','configuration.json']:
        if file_sha(old/name)!=file_sha(folder/name):raise ValueError('Recovery geometry/material identity changed')
    shutil.copy2(old/'cube.rst',folder/'cube.rst');shutil.copy2(old/'solver.out',folder/'original_solver.out')
    result={'status':'RECOVERED_ACTUAL_COMPLETED_SOLVE','observed_at':utc(),'source_folder':str(old),'source_rst_sha256':file_sha(old/'cube.rst'),'new_solver_launched':False,'mesh':mesh,'dpf':extract_dpf(folder)}
    save(folder/'execution.json',result);return result


def solve(folder,level):
    folder=Path(folder);mesh=prepare(folder,level)
    from shc.core import resources
    resources(ROOT)
    if not EXE.is_file():raise FileNotFoundError('Installed ANSYS2026R1 MAPDL required')
    active=[p.info['pid'] for p in psutil.process_iter(['pid','name']) if (p.info['name'] or '').casefold() in {'ansys261.exe','fluent.exe','fl2610.exe'}]
    if active:raise RuntimeError('Existing engineering solver must finish first')
    record={'started_at':utc(),'status':'RUNNING','mesh':mesh,'interface':'Native Mechanical APDL batch; no new gRPC listener','initial_memory_mib':1024,'cores':2,'input_sha256':file_sha(folder/'batch.inp')}
    command=[str(EXE),'-b','-smp','-np','2','-m','1024','-j','cube','-i','batch.inp','-o','solver.out'];record['command']=command
    started=time.monotonic();peak=0;minimum=psutil.virtual_memory().available
    try:
        with (folder/'launcher.log').open('wb') as log:
            child=subprocess.Popen(command,cwd=folder,stdout=log,stderr=subprocess.STDOUT,creationflags=subprocess.CREATE_NO_WINDOW)
            record['launcher_pid']=child.pid;save(folder/'execution.json',record)
            while child.poll() is None:
                ram=psutil.virtual_memory().available;minimum=min(minimum,ram)
                try:owned=[psutil.Process(child.pid),*psutil.Process(child.pid).children(recursive=True)];peak=max(peak,sum(p.memory_info().rss for p in owned if p.is_running()))
                except psutil.Error:pass
                if time.monotonic()-started>900 or ram<3*1024**3:
                    parent=psutil.Process(child.pid);owned=parent.children(recursive=True)
                    for p in owned:p.terminate()
                    parent.terminate();psutil.wait_procs(owned+[parent],timeout=10)
                    raise TimeoutError('Owned solve stopped at time/OS-memory budget; no automatic replay')
                time.sleep(.25)
        record['exit_code']=child.returncode
        text=(folder/'solver.out').read_text(encoding='utf-8',errors='replace')
        record['solver_error_markers']=text.count('*** ERROR ***');record['solver_warning_markers']=text.count('*** WARNING ***')
        if child.returncode or record['solver_error_markers']:raise RuntimeError('Actual solver failed; inspect retained output')
        if not (folder/'cube.rst').is_file():raise RuntimeError('Native RST missing')
        record['dpf']=extract_dpf(folder)
        for name in ['displacements.csv','stress_energy.csv','reactions.csv']:read_numeric(folder/name)
        record['status']='SOLVED_AWAITING_COMPARISON'
    except Exception as error:
        record.update(status='FAILED_NO_RETRY',error_category=type(error).__name__,error=str(error)[:700]);raise
    finally:
        record.update(finished_at=utc(),elapsed_seconds=time.monotonic()-started,peak_owned_process_rss_bytes=peak,min_observed_free_ram_bytes=minimum)
        save(folder/'execution.json',record)
    return record


def compare(case_folder):
    parent=Path(case_folder);baseline=json.loads((parent/'matlab/matlab_baseline.json').read_text(encoding='utf-8'));c=fixture();g=CubicCapsule(**c['geometry']).calculate()
    E=c['elastic']['modulus_pa'];nu=c['elastic']['poisson_ratio'];eps=c['elastic']['axial_strain'];sigma=E*eps;rows=[]
    if not np.isclose(baseline['geometry']['cell_side_m'],g['cell_side_m'],rtol=2e-14,atol=0):raise ValueError('MATLAB/Python geometry mismatch')
    for level in range(3):
        folder=parent/('mesh_'+str(level));mesh=np.load(folder/'mesh.npz');nodes=mesh['nodes'];u=read_numeric(folder/'displacements.csv');stress=read_numeric(folder/'stress_energy.csv');rf=read_numeric(folder/'reactions.csv')
        expected=nodes*np.array([eps,-nu*eps,-nu*eps]);actual=np.column_stack([u[n] for n in ['ux_m','uy_m','uz_m']])
        if not np.array_equal(u['node'].astype(int),np.arange(1,len(nodes)+1)):raise ValueError('Native query ordering mismatch')
        measured=np.column_stack([stress[n] for n in ['sx_pa','sy_pa','sz_pa','sxy_pa','syz_pa','sxz_pa']]);target=np.zeros_like(measured);target[:,0]=sigma
        error_u=float(np.linalg.norm(actual-expected)/np.linalg.norm(expected));error_s=float(np.linalg.norm(measured-target)/np.linalg.norm(target))
        reaction=float(rf['right_x_n'][0]);energy=float(stress['energy_j'].sum());expected_reaction=sigma*g['cell_side_m']**2;expected_energy=.5*sigma*eps*g['cell_volume_m3']
        # Python scalar balances are independent of MATLAB's full tensor calculation.
        if not np.isclose(expected_energy,baseline['expected']['strain_energy_j'],rtol=2e-13):raise ValueError('Independent Hooke energy mismatch')
        mv=json.loads((folder/'mesh_verification.json').read_text(encoding='utf-8'))
        row={'level':level,'nodes':len(nodes),'elements':len(stress),'displacement_relative_error':error_u,'stress_relative_error':error_s,
            'right_reaction_n':reaction,'reaction_relative_error':abs(reaction/expected_reaction-1),'strain_energy_j':energy,'energy_relative_error':abs(energy/expected_energy-1),
            'reaction_balance_relative_error':abs(reaction+float(rf['left_x_n'][0]))/expected_reaction,'capsule_volume_geometry_relative_error':mv['capsule_surface_volume_relative_error'],'mesh_capsule_volume_fraction':mv['mesh_capsule_volume_fraction'],
            'native_volume_relative_error':abs(float(stress['volume_m3'].sum())/g['cell_volume_m3']-1)}
        row['passed']=all(row[k]<=2e-6 for k in ['displacement_relative_error','stress_relative_error','reaction_relative_error','energy_relative_error','reaction_balance_relative_error','native_volume_relative_error']);rows.append(row)
    geometric=rows[-1]['capsule_volume_geometry_relative_error']<=.005 and all(a['capsule_volume_geometry_relative_error']>b['capsule_volume_geometry_relative_error'] for a,b in zip(rows,rows[1:]))
    result={'case_id':parent.name,'observed_at':utc(),'configuration':c,'matlab_tests_passed':baseline['tests_passed'],'meshes':rows,'geometry_convergence_passed':geometric,'passed':geometric and all(r['passed'] for r in rows),
        'classification':'NUMERICAL_PATCH_VERIFICATION_ONLY','physical_validation':'UNVERIFIED','gci':'NOT_IDENTIFIABLE_FOR_EXACT_AFFINE_PATCH_LIMIT; no fabricated observed order',
        'scope':'Cubic capsule-partition geometry and homogeneous elastic solver limit; not a calibrated PMMA/DCPD heterogeneous RVE or Workbench Mechanical GUI proof'}
    save(parent/'comparison.json',result)
    if not result['passed']:raise ValueError('Declared numerical/geometry acceptance failed')
    return result
