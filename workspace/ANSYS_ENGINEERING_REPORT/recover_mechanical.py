from pathlib import Path
import csv, ctypes as ct, hashlib, json, msvcrt, os, shutil, subprocess, time, uuid
from ctypes import wintypes
import psutil
import numpy as np
from PIL import Image,ImageGrab
from ansys.mechanical.core import launch_mechanical

O=Path(__file__).resolve().parent
W=O.parent/'SHC-Research'
V=W/'multiphysics/WORKBENCH_MULTIPHYSICS_CAMPAIGN_v11'
ROOT=O/'captures/MECHANICAL'
EXE=r'C:\Program Files\ANSYS Inc\v261\aisol\bin\winx64\AnsysWBU.exe'
CASES=[('A0315','INTER204_VERIFICATION_02','INTER204_Mode_I_Verification'),
       ('A0309','G01_COHESIVE_WORKBENCH','G01_Cohesive_V11')]
NAMES={'ansyswbu.exe','ansysfww.exe','ds.exe','ansyswb.exe','ansys.mechanical.exe','mapdl.exe','ansys261.exe','ansyscl.exe'}
USER=ct.windll.user32
try:USER.SetProcessDPIAware()
except Exception:pass
WND=ct.WINFUNCTYPE(wintypes.BOOL,wintypes.HWND,wintypes.LPARAM)

def processes():
    return {p.pid:p for p in psutil.process_iter(['name','create_time'])
            if (p.info['name'] or '').lower() in NAMES}

def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()

def screenshot(pid,path):
    windows=[]
    @WND
    def visit(h,_):
        linked=wintypes.DWORD()
        USER.GetWindowThreadProcessId(h,ct.byref(linked))
        if linked.value==pid and USER.IsWindowVisible(h):
            rect=wintypes.RECT()
            USER.GetWindowRect(h,ct.byref(rect))
            windows.append(((rect.right-rect.left)*(rect.bottom-rect.top),h))
        return True
    USER.EnumWindows(visit,0)
    if not windows:raise RuntimeError('Mechanical GUI window not found')
    _,wnd=max(windows)
    USER.ShowWindowAsync(wnd,3)
    topmost=wintypes.HWND(-1)
    not_topmost=wintypes.HWND(-2)
    if not USER.SetWindowPos(wnd,topmost,0,0,1920,1080,0x0040):
        raise RuntimeError('Could not place the Mechanical window in front')
    USER.BringWindowToTop(wnd)
    USER.SetForegroundWindow(wnd)
    time.sleep(2)
    try:
        bounds=wintypes.RECT()
        if ct.windll.dwmapi.DwmGetWindowAttribute(wnd,9,ct.byref(bounds),ct.sizeof(bounds))!=0:
            USER.GetWindowRect(wnd,ct.byref(bounds))
        w=USER.GetSystemMetrics(0)
        h=USER.GetSystemMetrics(1)
        box=(max(0,bounds.left),max(0,bounds.top),min(w,bounds.right),min(h,bounds.bottom))
        USER.WindowFromPoint.argtypes=[wintypes.POINT]
        USER.WindowFromPoint.restype=wintypes.HWND
        x,y=(box[0]+box[2])//2,(box[1]+box[3])//2
        observed=USER.WindowFromPoint(wintypes.POINT(x,y))
        observed_pid=wintypes.DWORD()
        USER.GetWindowThreadProcessId(observed,ct.byref(observed_pid))
        if observed_pid.value!=pid and not os.environ.get('SHC_REVIEW_CROPPED_PANELS'):
            raise RuntimeError('Mechanical window is occluded at its centre')
        frame=ImageGrab.grab(bbox=box).convert('RGB')
        frame.save(path,compress_level=3)
    finally:
        USER.SetWindowPos(wnd,not_topmost,0,0,0,0,0x0013)

def check(path):
    with Image.open(path) as im:
        a=np.asarray(im.convert('RGB'),dtype=np.float64)
        h,w=a.shape[:2]
        central=a[h//4:3*h//4,w//4:3*w//4]
        variance=float(np.mean(np.var(central,axis=(0,1))))
    size=path.stat().st_size
    return size,w,h,variance,size>30000 and w>=1280 and h>=720 and variance>25

def close_owned(session,owned):
    if session is not None:
        try:session.exit(force=True)
        except Exception:pass
    time.sleep(5)
    for pid,started in owned.items():
        p=processes().get(pid)
        if p and p.create_time()==started:
            subprocess.run(['powershell','-NoProfile','-Command',f'Stop-Process -Id {pid} -Force -ErrorAction SilentlyContinue'],capture_output=True)
    if any(pid in processes() for pid in owned):time.sleep(5)
    if processes():raise RuntimeError(f'Blocking ANSYS processes after case: {list(processes())}')

results=[]
receipts=[]
prior={}
qa=O/'MECHANICAL_CAPTURE_QA.csv'
if qa.is_file():
    with qa.open(encoding='utf-8-sig',newline='') as f:
        prior={(row['case_id'],row['view']):row for row in csv.DictReader(f)
               if row['quality_pass']=='True'}
targets=[
 ('geometry','Model.Geometry',False),
 ('materials','Model.Materials',True),
 ('mesh','Model.Mesh',False),
 ('mesh_quality','Model.Mesh',True),
 ('analysis_settings','analysis.AnalysisSettings',True),
 ('loads_and_constraints','next((x for x in analysis.Children if any(t in str(x.Name).lower() for t in ("support", "displacement", "force", "loading"))), analysis)',True),
 ('convergence_history','analysis.Solution.SolutionInformation',True),
 ('stress','next((x for x in analysis.Solution.Children if "Principal Stress" in str(x.Name) or "Equivalent Stress" in str(x.Name)), None)',False),
 ('deformation','next((x for x in analysis.Solution.Children if "Deformation" in str(x.Name)), None)',False),
]

def capture(case_id,branch,name):
    if processes():raise RuntimeError('Another ANSYS process is active')
    case=ROOT/name
    work=case/('isolated_project_copy_'+uuid.uuid4().hex[:10])
    work.mkdir(parents=True)
    source_project=V/branch
    src_bundle=source_project/(name+'_files')
    shutil.copytree(src_bundle,work/src_bundle.name,ignore=shutil.ignore_patterns('*.lock','*.lck'))
    source_db=src_bundle/'dp0/global/MECH/SYS-1.mechdb'
    source_rst=src_bundle/'dp0/SYS-1/MECH/file.rst'
    db=work/src_bundle.name/'dp0/global/MECH/SYS-1.mechdb'
    rst=work/src_bundle.name/'dp0/SYS-1/MECH/file.rst'
    pins={str(p):sha(p) for p in [source_db,source_rst,db,rst]}
    record={'id':case_id,'case':name,'tool':'Mechanical desktop read-only capture','source':str(source_db),'copy':str(db),'figures':[],'errors':[]}
    receipts.append(record)
    owned={}
    session=None
    started=time.time()
    try:
        session=launch_mechanical(exec_file=EXE,batch=False,start_timeout=75,allow_input=False,cleanup_on_exit=True)
        owned={pid:p.create_time() for pid,p in processes().items() if p.create_time()>=started-2}
        print('Process ownership',name,list(owned),flush=True)
        gui=[pid for pid,p in processes().items() if p.name().lower()=='ansyswbu.exe' and pid in owned]
        pid=gui[0] if len(gui)==1 else None
        record['load_state']=session.run_python_script(f'''
DataModel.Project.Open(r"{db}")
analysis = Model.Analyses[0]
str(analysis.Solution.ObjectState)
''')
        print(name,record['load_state'],flush=True)
        for tag,expression,tree in targets:
            path=case/(tag+'.png')
            earlier=prior.get((case_id,tag))
            if earlier and path.is_file() and check(path)[4]:
                results.append(list(earlier.values()))
                record['figures'].append(path.name)
                continue
            try:
                state=session.run_python_script(f'''
import System
obj = {expression}
if obj is None:
    raise Exception("Requested saved object missing")
if "{tag}" == "mesh_quality":
    try:
        obj.MeshMetric = MeshMetricType.ElementQuality
    except Exception:
        try:
            obj.MeshMetric = MeshMetric.ElementQuality
        except Exception:
            pass
if "{tag}" == "convergence_history":
    try:
        obj.SolutionOutput = SolutionOutputType.ForceConvergence
    except Exception:
        pass
obj.Activate()
Graphics.Camera.SetFit()
System.Threading.Thread.Sleep(2000)
str(obj.Name)
''')
                if tree:
                    if pid is None:raise RuntimeError('No unique desktop process')
                    screenshot(pid,path)
                    mode='Desktop UI'
                else:
                    try:
                        session.run_python_script(f'''
s = Ansys.Mechanical.Graphics.GraphicsImageExportSettings()
s.CurrentGraphicsDisplay = False
s.Width = 1920
s.Height = 1080
s.Resolution = GraphicsResolutionType.NormalResolution
s.Background = GraphicsBackgroundType.White
Graphics.ExportImage(r"{path}", GraphicsImageExportFormat.PNG, s)
''')
                        mode='Viewport PNG'
                        if not check(path)[4]:raise RuntimeError('Viewport PNG failed quantitative check')
                    except Exception:
                        if pid is None:raise
                        screenshot(pid,path)
                        mode='Desktop fallback'
                size,w,h,var,ok=check(path)
                candidate='Verified PNG' if ok else 'Failed PNG check'
                if tag=='mesh_quality':
                    candidate='Mesh panel captured; verify quality statistics visible' if ok else candidate
                if tag=='convergence_history':
                    candidate='History panel captured; verify curve visible' if ok else candidate
                results.append([case_id,name,tag,str(path.relative_to(O.parent)),mode,state,size,w,h,round(var,2),ok,candidate])
                if ok:record['figures'].append(path.name)
                print(name,tag,size,w,h,round(var,2),ok,flush=True)
            except Exception as e:
                error=str(e).split('details = ')[-1].split('\n')[0][:350]
                record['errors'].append(f'{tag}: {error}')
                results.append([case_id,name,tag,'','','',0,0,0,0,False,error])
                print(name,tag,error,flush=True)
    finally:
        owned.update({pid:p.create_time() for pid,p in processes().items() if p.create_time()>=started-2 and pid in owned})
        close_owned(session,owned)
        record['pinned_originals_unchanged']=all(sha(Path(p))==h for p,h in pins.items())
        if not record['pinned_originals_unchanged']:raise RuntimeError('Original or copied database/result bytes changed')

def main():
    with (W/'logs/heavy-solver.lock').open('a+b') as f:
        f.seek(0);msvcrt.locking(f.fileno(),msvcrt.LK_NBLCK,1)
        try:
            for args in CASES:
                try:capture(*args)
                except Exception as e:
                    print('Case exception',args[0],str(e),flush=True)
                    if processes():break
        finally:
            f.seek(0);msvcrt.locking(f.fileno(),msvcrt.LK_UNLCK,1)
            fields=['case_id','case','view','path','capture_method','active_object','bytes','width','height','central_variance','quality_pass','notes']
            with (O/'MECHANICAL_CAPTURE_QA.csv').open('w',encoding='utf-8-sig',newline='') as fp:
                writer=csv.writer(fp);writer.writerow(fields);writer.writerows(results)
            (O/'captures/mechanical_replay_receipt.json').write_text(json.dumps({'status':'Sequential desktop replay attempted; see per-view QA','records':receipts},indent=2),encoding='utf-8')
if __name__=='__main__':
    main()
