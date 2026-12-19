
"""Dispatch one pinned native Mechanical solve under the existing shared solver lock."""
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
    with open(path,"rb") as stream:
        return hashlib.sha256(stream.read()).hexdigest()

def physical(path):
    with open(path) as stream:
        return [line.split("!")[0].strip().lower() for line in stream
                if line.strip() and not line.startswith("!") and not line.lower().startswith("/title,")]

here=os.path.abspath(v10)
root=r"C:/Users/Admin/Desktop/vasanth_25mem4r27/SHC-Research"
analysis=ExtAPI.DataModel.Project.Model.Analyses[0]
check_dir=os.path.abspath(str(analysis.WorkingDir))
assert os.path.normcase(check_dir).startswith(os.path.normcase(here)+os.sep)
receipt=json.load(open(os.path.join(here,"MECHANICAL_V10_PRE_SOLVE_RECEIPT.json")))
prep=os.path.join(here,receipt["deck"])
assert digest(prep)==receipt["mechanical_deck_sha256"]
assert not any(name.lower().endswith(".rst") for name in os.listdir(check_dir))
logfile=os.path.join(here,"MECHANICAL_NATIVE_SOLVE.log")
assert not os.path.exists(logfile)
lock=File.Open(os.path.join(root,"logs","heavy-solver.lock"),
               FileMode.OpenOrCreate,FileAccess.ReadWrite,FileShare.ReadWrite)
with open(logfile,"w") as log:
    try:
        lock.Lock(0,1)
        workers=[p.ProcessName for p in Process.GetProcesses()
                 if re.match(r"^(ansys([0-9]|$)|mapdl|matlab|fluent|cortex|cx2610|fl2610)",p.ProcessName,re.I)]
        memory=ManagementObjectSearcher("SELECT FreePhysicalMemory FROM Win32_OperatingSystem").Get()
        ram=int(next(iter(memory))["FreePhysicalMemory"])*1024
        disk=DriveInfo(os.path.splitdrive(here)[0]).AvailableFreeSpace
        config=next(c for c in ExtAPI.Application.SolveConfigurations if c.Default)
        log.write("Lock held. Existing solvers=%s; free RAM=%d; free disk=%d; solve configuration=%s\n" % (workers,ram,disk,config.Name))
        log.flush()
        if workers or ram<12*2**30 or disk<20*2**30 or not config.Name.startswith("My Computer"):
            raise RuntimeError("Shared resource guard stopped execution")
        actual=os.path.join(here,"MECHANICAL_V10_FINAL_PREVIEW.dat")
        assert not os.path.exists(actual)
        analysis.WriteInputFile(actual)
        p0,p1=physical(prep),physical(actual)
        if p0!=p1:
            for index,(old,new) in enumerate(zip(p0,p1)):
                if old!=new:
                    log.write("First difference %d: %r / %r\n"%(index,old,new))
                    break
            raise RuntimeError("The opened analysis differs from the pinned deck")
        settings=config.SolveProcessSettings
        original=settings.MaxNumberOfCores
        try:
            settings.MaxNumberOfCores=2
            log.write("Mechanical Solution.Solve(True) with two cores. Workdir %s\n" % check_dir)
            log.flush()
            analysis.Solution.Solve(True)
            state=str(analysis.Solution.ObjectState)
            log.write("Mechanical completion state: "+state+"\n")
            log.flush()
            if state!="Solved":
                raise RuntimeError("Native Mechanical did not reach solved state")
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
            obj.Activate()
            Graphics.Camera.SetFit()
            Graphics.ExportImage(os.path.join(here,"G01_V10_"+name+".png"),GraphicsImageExportFormat.PNG,
                                 Ansys.Mechanical.Graphics.GraphicsImageExportSettings())
