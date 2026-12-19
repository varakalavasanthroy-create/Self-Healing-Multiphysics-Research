"""Real Fluent constant-slit verification; never claims capsule release/VOF."""
from __future__ import annotations
import argparse
import csv
import datetime as dt
import hashlib
import json
import math
import msvcrt
import os
from pathlib import Path
import shutil
import sys
import time
import uuid
import psutil

PACKAGE=Path(__file__).resolve().parents[1];ROOT=PACKAGE.parents[2]
SOURCE=ROOT/'research/engineering/v20261106_01/raw_solver/cra_20_2_I_fab845d6'

def aperture():
    m=json.loads((SOURCE/'manifest.json').read_text());nodes={int(k):v for k,v in m['nodes'].items()}
    with (SOURCE/'displacement.csv').open() as f:u={int(float(r['node'])):float(r['uy_m']) for r in csv.DictReader(f)}
    groups={}
    for n,(x,y,z,r,t) in nodes.items():
        if r>0 and abs(z)<1e-12 and abs(abs(t)-math.pi)<1e-10:
            groups.setdefault(r,{})[1 if t>0 else -1]=n
    r=min(groups,key=lambda x:abs(x-201.4e-6));pair=groups[r];h=u[pair[1]]-u[pair[-1]]
    if not math.isfinite(h) or h<=0:raise ValueError('FE face separation must be positive')
    return dict(aperture_m=h,source_r_m=r,source_tip_distance_requested_m=201.4e-6,upper_node=pair[1],lower_node=pair[-1],
      source_result='research/engineering/v20261106_01/raw_solver/cra_20_2_I_fab845d6/displacement.csv',
      source_sha256=hashlib.sha256((SOURCE/'displacement.csv').read_bytes()).hexdigest(),
      mapping='Single mid-front face-pair gap reduced to a constant slit; no capsule or rupture-neck geometry is inferred')

def mesh(path,nx,ny,L,h):
    if nx<4 or ny<4 or L<=0 or h<=0:raise ValueError('Invalid positive SI channel mesh')
    nodes={j*(nx+1)+i+1:(L*i/nx,h*j/ny) for j in range(ny+1) for i in range(nx+1)}
    faces={}
    for j in range(ny):
        for i in range(nx):
            c=j*nx+i+1;n=j*(nx+1)+i+1;conn=[n,n+1,n+nx+2,n+nx+1]
            for a,b in zip(conn,conn[1:]+conn[:1]):
                key=tuple(sorted((a,b)))
                if key in faces:faces[key][3]=c
                else:faces[key]=[a,b,c,0]
    zones={3:[],4:[],5:[],6:[],7:[]}
    for a,b,c,d in faces.values():
        if d:zone=3
        else:
            x=(nodes[a][0]+nodes[b][0])/2;y=(nodes[a][1]+nodes[b][1])/2
            zone=4 if y==0 else 5 if y==h else 6 if x==0 else 7
        zones[zone].append([a,b,c,d])
    lines=['(0 "Finite-volume slit verification; SI metres; from reduced ANSYS gap")','(2 2)',f'(10 (0 1 {len(nodes):x} 0))',f'(10 (1 1 {len(nodes):x} 1 2)(']
    lines += [f'{x:.16e} {y:.16e}' for x,y in nodes.values()]+['))',f'(12 (0 1 {nx*ny:x} 0))',f'(12 (2 1 {nx*ny:x} 1 3))',f'(13 (0 1 {len(faces):x} 0))']
    first=1
    names={3:('interior','interior',2),4:('wall','bottom',3),5:('wall','top',3),6:('pressure-inlet','inlet',4),7:('pressure-outlet','outlet',5)}
    for z,rows in zones.items():
        last=first+len(rows)-1;lines.append(f'(13 ({z:x} {first:x} {last:x} {names[z][2]:x} 2)(')
        lines += [' '.join(f'{n:x}' for n in row) for row in rows]+['))'];first=last+1
    lines.append('(39 (2 fluid fluid)())')
    lines += [f'(39 ({z:x} {kind} {name})())' for z,(kind,name,_) in names.items()]
    path.write_text('\n'.join(lines)+'\n',encoding='ascii')
    return dict(nx=nx,ny=ny,nodes=len(nodes),cells=nx*ny,faces=len(faces),length_m=L,aperture_m=h,cell_area_m2=L*h/(nx*ny),
      boundary_faces={names[z][1]:len(rows) for z,rows in zones.items()},orientation='Cell boundary counterclockwise; c0 left of directed face',
      total_area_m2=L*h)

def run(ny,mu,resume_from=None,stable_controls=False):
    os.environ['PREFECT_API_URL']='http://127.0.0.1:4200/api';os.environ['PREFECT_SERVER_ANALYTICS_ENABLED']='false'
    from prefect.concurrency.sync import concurrency
    import ansys.fluent.core as pyfluent
    if ny not in [8,16,32] or mu not in [.004,.001]:raise ValueError('Unreviewed benchmark input')
    if psutil.virtual_memory().available<8*1024**3 or shutil.disk_usage(ROOT).free<20*1024**3:raise RuntimeError('Resource reserve unavailable')
    active=[p.info for p in psutil.process_iter(['pid','name']) if (p.info['name'] or '').lower() in {'ansys261.exe','fl2610.exe','fluent.exe'}]
    if active:raise RuntimeError('Heavy solver already active')
    folder=PACKAGE/'raw_solver'/f'fluent_slit_{ny}_{uuid.uuid4().hex[:8]}';folder.mkdir()
    a=aperture();h=a['aperture_m'];L=100*h;grid=mesh(folder/'slit.msh',240,ny,L,h)
    ctx=json.loads((PACKAGE/'RUN_CONTEXT.json').read_text());state=dict(ctx,status='PREPARED',kind='STEADY_SINGLE_PHASE_SLIT_VERIFICATION',
       mapping=a,mesh=grid,viscosity_Pa_s=mu,density_kg_m3=970,pressure_drop_Pa=1,operating_pressure_Pa=101325,
       provenance='mu=.004: Shell94 at20C; mu=.001: ACS2025 stated20C comparator; rho970 stated25C numerical scale. Mixed reference temperatures are not a calibrated common-temperature fluid.',
       physical_scope='Incompressible Newtonian mathematical transport check; no free surface, ROMP, finite release or capsule activation',
       solver_controls_revision='SIMPLE_STANDARD_INIT_v1' if stable_controls else 'DEFAULT_COUPLED_HYBRID_v1')
    if resume_from:
        resume_from=Path(resume_from).resolve()
        if (PACKAGE/'raw_solver').resolve() not in resume_from.parents:raise ValueError('Resume source outside reviewed package')
        previous=json.loads((resume_from/'execution.json').read_text())
        if previous['mesh']['ny']!=ny or previous['viscosity_Pa_s']!=mu or not (resume_from/'slit.dat.h5').is_file():raise ValueError('Resume data/config mismatch')
        state['resume_from']=str(resume_from.relative_to(PACKAGE));state['resume_data_sha256']=hashlib.sha256((resume_from/'slit.dat.h5').read_bytes()).hexdigest()
    def save():(folder/'execution.json').write_text(json.dumps(state,indent=2))
    (folder/'input.json').write_text(json.dumps(state,indent=2));save()
    solver=None;lock=(ROOT/'logs/heavy-solver.lock').open('a+b');lock.seek(0);lock.write(b'0');lock.flush();lock.seek(0)
    try:
        msvcrt.locking(lock.fileno(),msvcrt.LK_NBLCK,1)
        with concurrency('shc-heavy-solver',occupy=1,strict=True):
            pyfluent.config.hide_log_secrets=True
            pyfluent.config.launch_fluent_ip='127.0.0.1'
            state['status']='LAUNCHING';save();start=time.monotonic()
            solver=pyfluent.launch_fluent(product_version='26.1.0',dimension=2,precision='double',processor_count=2,
              ui_mode='no_gui',cwd=str(folder),fluent_path=r'C:\Program Files\ANSYS Inc\v261\fluent\ntbin\win64\fluent.exe',
              env={'REMOTING_SERVER_ADDRESS':'127.0.0.1'},start_timeout=120,cleanup_on_exit=True,insecure_mode=False)
            solver.transcript.start(file_name=str(folder/'fluent.trn'),write_to_stdout=False)
            state['fluent_version']=str(solver.get_fluent_version());state['status']='READING_MESH';save()
            s=solver.settings
            if resume_from:s.file.read_case_data(file_name=str(resume_from/'slit.cas.h5'))
            else:
                s.file.read_mesh(file_name=str(folder/'slit.msh'));solver.tui.mesh.check()
                s.setup.models.viscous.model='laminar'
                mat=s.setup.materials.fluid.create(name='benchmark-liquid')
                mat.density.option='constant';mat.density.value=970;mat.viscosity.option='constant';mat.viscosity.value=mu
                zones=s.setup.cell_zone_conditions.fluid.get_object_names();state['cell_zones']=zones
                s.setup.cell_zone_conditions.fluid[zones[0]].general.material='benchmark-liquid'
                s.setup.boundary_conditions.pressure_inlet['inlet'].momentum.gauge_total_pressure.value=1
                s.setup.boundary_conditions.pressure_outlet['outlet'].momentum.gauge_pressure.value=0
                for equation in ['continuity','x-velocity','y-velocity']:
                    s.solution.monitor.residual.equations[equation].absolute_criteria=1e-10
                if stable_controls:
                    s.solution.methods.p_v_coupling.flow_scheme='SIMPLE'
            (folder/'setup_state.json').write_text(json.dumps(s.setup.get_state(),indent=2))
            (folder/'solution_methods_controls.json').write_text(json.dumps(dict(methods=s.solution.methods.get_state(),controls=s.solution.controls.get_state()),indent=2))
            if not resume_from:
                if stable_controls:s.solution.initialization.standard_initialize()
                else:s.solution.initialization.hybrid_initialize()
                state['status']='SOLVING';save()
                s.solution.run_calculation.iterate(iter_count=1500 if stable_controls else 400)
                solver.transcript.stop()
                state['solver_convergence_reported']='solution is converged' in (folder/'fluent.trn').read_text(errors='replace')
                solver.transcript.start(file_name=str(folder/'postprocess.trn'),write_to_stdout=False)
            s.file.write_case_data(file_name=str(folder/'slit.cas.h5'))
            state['status']='SOLVED_EXPORTING';save()
            state['export_arguments']={k:str(v) for k,v in s.file.export.ascii.get_active_arguments().items()} if hasattr(s.file.export.ascii,'get_active_arguments') else {}
            s.file.export.ascii(file_name=str(folder/'field.csv'),surface_name_list=['interior','inlet','outlet','bottom','top'],
              delimiter='comma',quantities=['x-velocity','y-velocity','pressure'],location='cell-center')
            state['mass_flow_kg_s_per_1m_depth']={}
            for boundary in ['inlet','outlet']:
                value=solver.fields.reduction.mass_flow_integral(expression='1',locations=[boundary])
                state['mass_flow_kg_s_per_1m_depth'][boundary]=float(value.magnitude if hasattr(value,'magnitude') else value)
            f=state['mass_flow_kg_s_per_1m_depth'];imbalance=abs(f['inlet']+f['outlet'])/max(abs(f['inlet']),abs(f['outlet']),1e-300)
            state['mass_imbalance_before_graphics']=imbalance
            if imbalance>.001:raise RuntimeError('Numerical mass balance failed; exclude this field from accepted images')
            # Native Fluent contours from actual solver fields; aspect ratio is physical.
            for name,field in [('velocity','velocity-magnitude'),('pressure','pressure')]:
                contour=s.results.graphics.contour.create(name='verification-'+name)
                contour.field=field;contour.surfaces_list=[];contour.filled=True;contour.display()
                s.results.graphics.views.restore_view(view_name='front')
                s.results.graphics.views.auto_scale()
                solver.tui.display.set.picture.driver.png()
                solver.tui.display.set.picture.x_resolution(1600)
                solver.tui.display.set.picture.y_resolution(900)
                s.results.graphics.picture.save_picture(file_name=(folder/('native_'+name+'.png')).as_posix())
                if not (folder/('native_'+name+'.png')).is_file():raise RuntimeError('Native Fluent image not created')
            state.update(status='SOLVED_REQUIRES_NUMERICAL_COMPARISON',elapsed_seconds=time.monotonic()-start)
    except Exception as e:
        state.update(status='FAILED',error_type=type(e).__name__,error=str(e)[:1500]);raise
    finally:
        if solver is not None:
            try:solver.exit()
            except Exception as e:state['exit_error_type']=type(e).__name__
            # Fluent may return from exit before its host/launcher has closed.
            # Wait briefly without killing any process; the next preflight
            # still refuses a new solver if a previous one remains active.
            pending=[p for p in psutil.process_iter(['name']) if (p.info['name'] or '').lower() in {'fl2610.exe','fluent.exe'}]
            _,alive=psutil.wait_procs(pending,timeout=10)
            state['solver_processes_quiescent']=not alive
        state['finished_utc']=dt.datetime.now(dt.timezone.utc).isoformat();save()
        try:lock.seek(0);msvcrt.locking(lock.fileno(),msvcrt.LK_UNLCK,1)
        except OSError:pass
        lock.close();print(json.dumps(dict(folder=str(folder),**state),indent=2))
    return folder

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--ny',type=int,default=8);p.add_argument('--mu',type=float,default=.004);p.add_argument('--resume-from',type=Path);p.add_argument('--stable-controls',action='store_true')
    a=p.parse_args();run(a.ny,a.mu,a.resume_from,a.stable_controls)
