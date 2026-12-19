"""One preflight-pinned homogeneous solve in the current Mechanical editor."""
import clr
import hashlib
import json
import os
import re
from traceback import format_exc
clr.AddReference("System.Management")
from System.Diagnostics import Process
from System.IO import DriveInfo, File, FileAccess, FileMode, FileShare
from System.Management import ManagementObjectSearcher

def digest(path):
    with open(path,"rb") as f:
        return hashlib.sha256(f.read()).hexdigest()

def physical(path):
    with open(path) as f:
        return [line.split("!")[0].rstrip().lower() for line in f
                if not line.startswith("!") and not line.lower().startswith("/title,")]

base = os.path.abspath(stage_path)
model=ExtAPI.DataModel.Project.Model
analysis=next(a for a in model.Analyses if str(a.Name)=="H3 positive-opening load variant") if case_label=="PRISM" else model.Analyses[0]
check_dir=os.path.abspath(str(analysis.WorkingDir))
if not os.path.normcase(check_dir).startswith(os.path.normcase(base)+os.sep):
    raise RuntimeError("Unsafe working-directory layout")
with open(os.path.join(base,"MECHANICAL_PRE_SOLVE_RECEIPT.json")) as r:
    receipt=json.load(r)[case_label]
if not os.path.exists(os.path.join(base,"MATLAB_REFERENCE_RESULTS.json")):
    raise RuntimeError("MATLAB phase is incomplete")
prep=os.path.join(base,case_label+"_MECHANICAL_PREPARED.dat")
if digest(prep)!=receipt["deck_sha256"]:
    raise RuntimeError("Prepared deck hash changed")
logfile=os.path.join(base,case_label+"_NATIVE_SOLVE.log")
if os.path.exists(logfile) or os.path.exists(os.path.join(check_dir,"file.rst")):
    raise RuntimeError("This native working directory already has an attempt")
root=os.path.dirname(os.path.dirname(base))
lock=File.Open(os.path.join(root,"logs","heavy-solver.lock"),
              FileMode.OpenOrCreate,FileAccess.ReadWrite,FileShare.ReadWrite)
with open(logfile,"w") as log:
    try:
        lock.Lock(0,1)
        workers=[p.ProcessName for p in Process.GetProcesses()
                 if re.match(r"^(ansys([0-9]|$)|mapdl|matlab|fluent|cortex|cx2610)",p.ProcessName,re.I)]
        memory=ManagementObjectSearcher("SELECT FreePhysicalMemory FROM Win32_OperatingSystem").Get()
        ram=int(next(iter(memory))["FreePhysicalMemory"])*1024
        disk=DriveInfo(os.path.splitdrive(base)[0]).AvailableFreeSpace
        config=next(c for c in ExtAPI.Application.SolveConfigurations if c.Default)
        log.write("lock held; active=%s; RAM=%d; disk=%d; configuration=%s\n" % (workers,ram,disk,config.Name))
        if workers or ram<8*2**30 or disk<4*2**30 or not config.Name.startswith("My Computer"):
            raise RuntimeError("Resource guard blocked execution")
        actual=os.path.join(base,case_label+"_MECHANICAL_FINAL_DECK.dat")
        analysis.WriteInputFile(actual)
        if physical(actual)!=physical(prep):
            raise RuntimeError("Live model differs from its checked deck")
        settings=config.SolveProcessSettings
        original=settings.MaxNumberOfCores
        try:
            settings.MaxNumberOfCores=2
            log.write("Mechanical Solution.Solve(True); 2 cores; workdir=%s\n" % check_dir)
            log.flush()
            analysis.Solution.Solve(True)
            state=str(analysis.Solution.ObjectState)
            log.write("Mechanical completion state: "+state+"\n")
            if state!="Solved":
                raise RuntimeError("Mechanical did not complete")
        finally:
            settings.MaxNumberOfCores=original
    except Exception:
        log.write(format_exc())
    finally:
        lock.Close()

if str(analysis.Solution.ObjectState)=="Solved":
    for obj in analysis.Solution.Children:
        if hasattr(obj,"Maximum"):
            name=re.sub(r"[^a-zA-Z0-9]+","_",obj.Name)
            img=os.path.join(base,case_label+"_"+name+".png")
            if not os.path.exists(img):
                obj.Activate()
                Graphics.Camera.SetFit()
                Graphics.ExportImage(img,GraphicsImageExportFormat.PNG,
                                     Ansys.Mechanical.Graphics.GraphicsImageExportSettings())
