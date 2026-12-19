"""Read-only replay of representative saved native solution states."""
from pathlib import Path
import hashlib, json, shutil, subprocess, msvcrt, traceback
import psutil

OUT=Path(__file__).resolve().parent
W=OUT.parent/'SHC-Research'
CAP=OUT/'captures'
AWP=Path('C:/Program Files/ANSYS Inc/v261')

def digest(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()

def pinned(paths):
    return {str(p):digest(p) for p in paths}

def mapdl(records):
    for case in ['capsule_50536ff0','capsule_71f845b5']:
        src=W/'research/validation_images/v20261106_01/raw_solver'/case
        inputs=[src/'combined.db',src/'capsule.rst']
        pins=pinned(inputs)
        cwd=CAP/'MAPDL'/case
        cwd.mkdir(parents=True,exist_ok=True)
        for path in inputs:
            shutil.copy2(path,cwd/path.name)
        deck=cwd/'read_only_post1.inp'
        deck.write_text('''/BATCH
/FILNAME,atlas
RESUME,combined,db
/PREP7
ALLSEL,ALL
/OUTPUT,element_material_listing,txt
ETLIST
MPLIST,ALL
RLIST,ALL
CPLIST,ALL
CELIST,ALL
DLIST,ALL
FLIST,ALL
/OUTPUT
/SHOW,PNG
/GFILE,1920
/TITLE,Saved database mesh
/PNUM,MAT,1
EPLOT
/POST1
FILE,capsule,rst
SET,LAST
/OUTPUT,saved_result_set_listing,txt
SET,LIST
PRNSOL,U,COMP
/OUTPUT
/TITLE,Total displacement from saved result set
PLNSOL,U,SUM
/TITLE,Maximum principal stress from saved result set
PLNSOL,S,1
/SHOW,CLOSE
FINISH
/EXIT,NOSAV
''',encoding='ascii')
        args=[str(AWP/'ansys/bin/winx64/ANSYS261.exe'),'-b','-np','2','-j','atlas','-i',str(deck),'-o',str(cwd/'native_replay.out')]
        kwargs={'creationflags':subprocess.CREATE_NO_WINDOW}
        result=subprocess.run(args,cwd=cwd,timeout=130,**kwargs)
        figures=sorted(p.name for p in cwd.glob('*.png'))
        log=cwd/'native_replay.out'
        rel=log.read_text(errors='replace') if log.exists() else ''
        records.append({'case':case,'tool':'MAPDL batch POST1','return_code':result.returncode,'figures':figures,
                        'possible_error_lines':[x.strip() for x in rel.splitlines() if '*** ERROR ***' in x][:15],
                        'pinned_originals_unchanged':pinned(inputs)==pins,'source':list(pins),'log':str(log)})
        print(records[-1],flush=True)

def fluent(records):
    import ansys.fluent.core as pyfluent
    root=CAP/'FLUENT'
    root.mkdir(parents=True,exist_ok=True)
    pyfluent.config.launch_fluent_ip='127.0.0.1'
    solver=pyfluent.launch_fluent(product_version='26.1',dimension=2,precision='double',processor_count=2,
        ui_mode='gui',mode='solver',cwd=str(root),start_timeout=70,cleanup_on_exit=True,start_watchdog=False,
        start_transcript=False,env={'REMOTING_SERVER_ADDRESS':'127.0.0.1'})
    try:
        cfg=solver.settings
        solver.tui.display.set.picture.driver.png()
        solver.tui.display.set.picture.x_resolution(1920)
        solver.tui.display.set.picture.y_resolution(1080)
        for case in ['CFD01_L0_A07','CFD01_L1_A01','CFD01_L1_A02']:
            src=W/'MICROCAPSULE_REAL_ANSYS_SIMULATION/08_fluent_cases'/case
            files=[src/'final.cas.h5',src/'final.dat.h5']
            dst=root/case
            dst.mkdir(exist_ok=True)
            record={'case':case,'tool':'Fluent GUI native graphics export','source':[str(p) for p in files],
                    'figures':[],'errors':[]}
            records.append(record)
            try:
                pins=pinned(files)
                cfg.file.read_case_data(file_name=str(files[0]))
                for name,query in [('general',lambda:cfg.setup.general.get_state()),
                    ('models',lambda:cfg.setup.models.get_state()),('materials',lambda:cfg.setup.materials.get_state()),
                    ('zones',lambda:cfg.setup.cell_zone_conditions.get_state()),
                    ('boundaries',lambda:cfg.setup.boundary_conditions.get_state()),('solution',lambda:cfg.solution.methods.get_state())]:
                    try:
                        (dst/(name+'.json')).write_text(json.dumps(query(),indent=2,default=str),encoding='utf8')
                    except Exception as e:
                        record['errors'].append(f'{name}: {e}')
                graphics=cfg.results.graphics
                for tag,var in [('liquid_fraction','phase-2-vof'),('pressure','pressure'),('speed','velocity-magnitude')]:
                    try:
                        name='atlas_'+tag
                        graphics.contour.create(name=name)
                        c=graphics.contour[name]
                        c.field=var
                        c.surfaces_list=[]
                        c.filled=True
                        c.node_values=False
                        c.display()
                        graphics.views.restore_view(view_name='front')
                        graphics.views.auto_scale()
                        path=dst/(tag+'.png')
                        graphics.picture.save_picture(file_name=path.as_posix())
                        if path.is_file() and path.stat().st_size>0:
                            record['figures'].append(path.name)
                    except Exception as e:
                        record['errors'].append(f'{tag}: {e}')
                record['pinned_originals_unchanged']=pinned(files)==pins
            except Exception as e:
                record['errors'].append(str(e))
            print(record,flush=True)
    finally:
        solver.exit()

def mechanical(records):
    from ansys.mechanical.core import launch_mechanical
    v=W/'multiphysics/WORKBENCH_MULTIPHYSICS_CAMPAIGN_v11'
    out=CAP/'MECHANICAL'
    out.mkdir(exist_ok=True)
    session=launch_mechanical(exec_file=str(AWP/'aisol/bin/winx64/AnsysWBU.exe'),
                             batch=False,start_timeout=75,allow_input=False,cleanup_on_exit=True)
    try:
        for parent,project in [('INTER204_VERIFICATION_02','INTER204_Mode_I_Verification'),
                               ('G01_COHESIVE_WORKBENCH','G01_Cohesive_V11')]:
            src=v/parent/(project+'_files')/'dp0/global/MECH/SYS-1.mechdb'
            dst=out/project
            dst.mkdir(exist_ok=True)
            db=dst/(project+'.mechdb')
            shutil.copy2(src,db)
            record={'case':project,'tool':'Mechanical GUI graphics API','source':str(src),'errors':[],'figures':[]}
            records.append(record)
            pin=digest(src)
            try:
                command=f'''
import os
DataModel.Project.Open(r"{db}")
root = r"{dst}"
settings = Ansys.Mechanical.Graphics.GraphicsImageExportSettings()
settings.CurrentGraphicsDisplay = False
settings.Width = 1920
settings.Height = 1080
for label, obj in [("geometry", Model.Geometry), ("mesh", Model.Mesh)]:
    obj.Activate()
    Graphics.Camera.SetFit()
    Graphics.ExportImage(os.path.join(root, label + ".png"), GraphicsImageExportFormat.PNG, settings)
str([str(a.Solution.ObjectState) for a in Model.Analyses])
'''
                record['readback_status']=session.run_python_script(command)
            except Exception as e:
                record['errors'].append(str(e))
            record['figures']=sorted(p.name for p in dst.glob('*.png'))
            record['pinned_originals_unchanged']=digest(src)==pin
            print(record,flush=True)
    finally:
        session.exit()

def run(which):
    CAP.mkdir(exist_ok=True)
    records=[]
    receipt=CAP/f'{which}_replay_receipt.json'
    lock=W/'logs/heavy-solver.lock'
    with lock.open('a+b') as f:
        f.seek(0)
        try:
            msvcrt.locking(f.fileno(),msvcrt.LK_NBLCK,1)
        except OSError as e:
            receipt.write_text(json.dumps({'status':'Solver lock held','detail':str(e)}))
            raise
        try:
            active=[p.info['name'] for p in psutil.process_iter(['name']) if (p.info['name'] or '').lower().startswith(('ansys','fluent','mapdl'))]
            if active:
                raise RuntimeError(f'Existing solver processes: {active}')
            if psutil.virtual_memory().available < 8*1024**3:
                raise RuntimeError('Less than 8 GiB free RAM at dispatch')
            {'mapdl':mapdl,'fluent':fluent,'mechanical':mechanical}[which](records)
            status='Finished replay attempts'
        except Exception as e:
            status=f'{type(e).__name__}: {e}'
            traceback.print_exc()
        finally:
            f.seek(0);msvcrt.locking(f.fileno(),msvcrt.LK_UNLCK,1)
            receipt.write_text(json.dumps({'status':status,'records':records},indent=2),encoding='utf8')

if __name__=='__main__':
    import sys
    run(sys.argv[1])
