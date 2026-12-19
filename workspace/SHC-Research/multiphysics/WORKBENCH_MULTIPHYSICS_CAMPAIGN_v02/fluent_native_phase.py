"""Open a versioned copy of A02 in Fluent and export native fields and plots.

Run with the installed ANSYS-bundled CPython and PyFluent. No timesteps advance.
"""
import hashlib
import json
import msvcrt
import os
from pathlib import Path
import shutil
import subprocess
import tempfile

import numpy as np
import ansys.fluent.core as pyfluent

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent.parent
ORIGINAL=ROOT/"MICROCAPSULE_REAL_ANSYS_SIMULATION/08_fluent_cases/CFD01_L1_A02"
V01=HERE.parent/"WORKBENCH_MULTIPHYSICS_CAMPAIGN_v01"

def hash_file(p):
    h=hashlib.sha256()
    with p.open("rb") as f:
        for block in iter(lambda:f.read(2**20),b""):
            h.update(block)
    return h.hexdigest()

def main():
    if not (HERE/"Stage6_Workbench_V02_Final.wbpz").is_file():
        raise RuntimeError("Mechanical archive is not present")
    run=HERE/"FLUENT_A02_NATIVE_REOPEN"
    run.mkdir()
    with (ROOT/"logs/heavy-solver.lock").open("a+b") as lock:
        lock.seek(0)
        msvcrt.locking(lock.fileno(),msvcrt.LK_NBLCK,1)
        try:
            import ctypes
            class Mem(ctypes.Structure):
                _fields_=[("length",ctypes.c_ulong),("load",ctypes.c_ulong)]+[(s,ctypes.c_ulonglong) for s in
                    ("total_phys","avail_phys","total_page","avail_page","total_virtual","avail_virtual","extended")]
            ram=Mem(); ram.length=ctypes.sizeof(Mem)
            if not ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(ram)):
                raise OSError("Unable to check available RAM")
            engines=subprocess.check_output(["tasklist","/FO","CSV","/NH"],text=True,creationflags=subprocess.CREATE_NO_WINDOW)
            import csv
            import re
            active=[f[0] for f in csv.reader(engines.splitlines()) if f and
                    re.match(r"^(ansys(?:\d+)?|mapdl|matlab|fluent|cx2610|fl2610|cortex)\.exe$",f[0],re.I)]
            if active or ram.avail_phys<12*2**30 or shutil.disk_usage(run).free<20*2**30:
                raise RuntimeError("Existing CFD resource screen blocked this run: "+str(active))
            with (run/"launch_preflight.json").open("x") as f:
                json.dump(dict(ram_bytes=ram.avail_phys,free_disk_bytes=shutil.disk_usage(run).free,
                               active=active,lock="project heavy-solver.lock",cpus=1),f,indent=2)
            pins=json.loads((V01/"FLUENT_NATIVE_CHECKPOINT_READBACK.json").read_text())["native_files"]
            for suffix in ("cas","dat"):
                name=f"final.{suffix}.h5"
                if hash_file(ORIGINAL/name)!=pins[name]["sha256"]:
                    raise ValueError("Original checkpoint hash changed: "+name)
                shutil.copy2(ORIGINAL/name,run/("A02_reopened."+suffix+".h5"))
            pyfluent.config.launch_fluent_ip="127.0.0.1"
            solver=pyfluent.launch_fluent(product_version="26.1",dimension=2,precision="double",
               processor_count=1,ui_mode="gui",mode="solver",cwd=str(run),start_timeout=60,
               cleanup_on_exit=False,start_watchdog=False,env={"REMOTING_SERVER_ADDRESS":"127.0.0.1"})
            with (run/"session_started.json").open("x") as f:
                json.dump(dict(version=str(solver.get_fluent_version()),mode="GUI",loopback_requested=True),f)
            settings=solver.settings
            settings.file.read_case_data(file_name=str(run/"A02_reopened.cas.h5"))
            time=float(settings.solution.run_calculation.transient_controls.flow_time.get_state())
            if abs(time-9e-6)>1e-11:
                raise ValueError("Readback is not the approved 9 microsecond checkpoint")
            fs=solver.fields.solution_variable_data
            fields={}
            for key,var,domain in (("alpha","SV_VOF","phase-2"),("u","SV_U","mixture"),
                                   ("v","SV_V","mixture"),("p","SV_P","mixture")):
                fields[key]=np.asarray(fs.get_data(variable_name=var,zone_names=["fluid"],domain_name=domain)["fluid"])
                if fields[key].size!=14981 or not np.isfinite(fields[key]).all():
                    raise ValueError("Wrong native field dimensions: "+key)
            available=settings.results.graphics.contour
            plots={}
            for name,field in (("Liquid_VOF","phase-2-vof"),("Gauge_pressure","pressure"),
                               ("Velocity_magnitude","velocity-magnitude")):
                try:
                    cname="v02_"+name
                    available.create(name=cname)
                    c=available[cname];c.field=field;c.surfaces_list=[];c.filled=True;c.node_values=False
                    c.display()
                    settings.results.graphics.views.restore_view(view_name="front")
                    settings.results.graphics.views.auto_scale()
                    target=run/(name+".png")
                    settings.results.graphics.picture.save_picture(file_name=target.as_posix())
                    plots[name]=str(target.name)
                except Exception as exc:
                    plots[name]="ERROR "+type(exc).__name__+" "+str(exc)[:180]
            np.savez_compressed(run/"native_9us_fields.npz",**fields)
            receipt=dict(time_s=time,cells=14981,timesteps_advanced=0,native_figures=plots,source_sha256=pins,
                         phase2_min=float(fields["alpha"].min()),phase2_max=float(fields["alpha"].max()),
                         max_speed_m_s=float(np.hypot(fields["u"],fields["v"]).max()))
            with (run/"FLUENT_REOPEN_RESULT.json").open("x") as f:
                json.dump(receipt,f,indent=2)
            print(receipt,flush=True)
        finally:
            lock.seek(0)
            msvcrt.locking(lock.fileno(),msvcrt.LK_UNLCK,1)

if __name__=="__main__":
    main()
