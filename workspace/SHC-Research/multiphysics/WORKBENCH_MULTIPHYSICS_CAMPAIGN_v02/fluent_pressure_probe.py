"""Run a bounded AMG diagnostic or halve the timestep from its accepted checkpoint."""
import argparse
import csv
import ctypes
import io
import json
import msvcrt
import os
from pathlib import Path
import re
import shutil
import subprocess
import time

from fluent_native_phase import HERE, ROOT, hash_file, np, pyfluent

STUDY=ROOT/"MICROCAPSULE_REAL_ANSYS_SIMULATION/remaining_stages_validation/v20261116_04/07_numerical_verification/three_grid_native_study"
SOURCE=STUDY/"08_fluent_cases/CFD01_L1_A03"
BASELINE_RUN=HERE/"FLUENT_PRESSURE_AMG_PROBE"
STEP=1.5e-9
LIMIT=20

def preflight():
    class Memory(ctypes.Structure):
        _fields_=[("length",ctypes.c_ulong),("load",ctypes.c_ulong)]+[(s,ctypes.c_ulonglong)
            for s in ("total","available","page","pagefree","virtual","virtualfree","extended")]
    mem=Memory()
    mem.length=ctypes.sizeof(mem)
    if not ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(mem)):
        raise OSError("Unable to check RAM")
    ps=subprocess.check_output(["tasklist","/FO","CSV","/NH"],text=True,creationflags=subprocess.CREATE_NO_WINDOW)
    names=[r[0] for r in csv.reader(ps.splitlines()) if r and
           re.fullmatch(r"(?i)(ansys\d*|matlab|fluent|cx2610|fl2610|cortex|mapdl)\.exe",r[0])]
    if names or mem.available<12*2**30 or shutil.disk_usage(HERE).free<20*2**30:
        raise RuntimeError("Existing solver guard blocked the probe: "+str(names))
    return mem.available

def run(restart_half_step=False):
    prior=json.loads((SOURCE/"execution.json").read_text())
    assert prior["configuration"]["dt"]==STEP and prior["geometry"]["cells"]==14981
    assert (STUDY/"09_fluent_transient_data/CFD01_L1_A03/state_000000.dat.h5").is_file()
    run_dir = HERE/"FLUENT_PRESSURE_HALF_STEP_RESTART" if restart_half_step else BASELINE_RUN
    if restart_half_step:
        base = json.loads((BASELINE_RUN/"PROBE_RESULT.json").read_text())
        assert base["decision"] == "STOPPED_AT_NATIVE_NONCONVERGENCE"
        start_time = base["accepted_time_s"]
        input_stem = BASELINE_RUN/("accepted_step_%02d" % base["accepted_steps"])
        step, prior_amg = STEP/2, .001
    else:
        start_time = 0.
        input_stem = SOURCE/"initialized"
        step, prior_amg = STEP, .01
    with (ROOT/"logs/heavy-solver.lock").open("a+b") as guard:
        guard.seek(0)
        msvcrt.locking(guard.fileno(),msvcrt.LK_NBLCK,1)
        try:
            available=preflight()
            run_dir.mkdir()
            pins={}
            for ext in ("cas","dat"):
                src=Path(str(input_stem)+"."+ext+".h5")
                dest=run_dir/("probe_initial."+ext+".h5")
                pins[src.name]=hash_file(src)
                shutil.copy2(src,dest)
                assert hash_file(dest)==pins[src.name]
            plan=dict(input_sha256=pins,start_time_s=start_time,dt_s=step,
                      physical_steps_at_most=LIMIT,ram_bytes=available,
                      nonlinear_iteration_limit=400,processes=2,continuity_limit=1e-5,
                      pressure_AMG_termination_before=prior_amg,pressure_AMG_termination_after=.001)
            (run_dir/"probe_plan.json").write_text(json.dumps(plan,indent=2))
            pyfluent.config.launch_fluent_ip="127.0.0.1"
            s=pyfluent.launch_fluent(product_version="26.1",dimension=2,precision="double",
                processor_count=2,ui_mode="gui",mode="solver",cwd=str(run_dir),start_timeout=60,
                cleanup_on_exit=False,start_watchdog=False,start_transcript=False,
                env={"REMOTING_SERVER_ADDRESS":"127.0.0.1"})
            trn=run_dir/"probe_native.trn"
            s.transcript.start(file_name=str(trn))
            settings=s.settings
            settings.file.read_case_data(file_name=str(run_dir/"probe_initial.cas.h5"))
            # Redirect any old case output paths before advancing. No prior case,
            # monitor, animation or autosave is written over.
            act=settings.solution.calculation_activity
            if "capsule_release_native" in act.solution_animations.get_object_names():
                act.solution_animations["capsule_release_native"].storage_dir=str(run_dir)
            act.auto_save.root_name=str(run_dir/"automatic_guarded")
            monitor=settings.solution.monitor
            for name in monitor.report_files.get_object_names():
                monitor.report_files[name].file_name=str(run_dir/(re.sub(r"[^A-Za-z0-9_-]","_",name)+".out"))
            calc=settings.solution.run_calculation
            get_time=lambda: float(calc.transient_controls.flow_time.get_state())
            if abs(get_time()-start_time)>1e-13 or abs(float(calc.parameters.time_step_size.get_state())-STEP)>1e-15:
                raise ValueError("Wrong retained checkpoint time or dt")
            calc.parameters.time_step_size=step
            assert abs(float(calc.parameters.time_step_size.get_state())-step)<=1e-15
            pressure=settings.solution.controls.advanced.multi_grid.mg_controls["pressure"]
            assert float(pressure.termination_criteria.get_state())==prior_amg
            for name in ("continuity","x-velocity","y-velocity"):
                assert float(monitor.residual.equations[name].absolute_criteria.get_state())==1e-5
            pressure.termination_criteria=.001
            assert float(pressure.termination_criteria.get_state())==.001
            fs=s.fields.solution_variable_data
            centres=np.asarray(fs.get_data(variable_name="SV_CENTROID",zone_names=["fluid"],domain_name="mixture")["fluid"]).reshape(14981,2)
            vol=np.asarray(fs.get_data(variable_name="SV_VOLUME",zone_names=["fluid"],domain_name="mixture")["fluid"])
            assert len(vol)==14981 and np.all(vol>0)
            crack=centres[:,0]>=prior["geometry"]["Ro_m"]
            core=np.sum(centres**2,axis=1)<prior["geometry"]["Ri_m"]**2
            depth=prior["geometry"]["equivalent_depth_m"]
            pattern=r"solution is converged"
            completed=0
            with (run_dir/"step_inventory.csv").open("x", newline="") as f:
                w=csv.writer(f)
                w.writerow(("step","actual_time_s","solver_converged","total_liquid_m3","crack_liquid_m3","core_liquid_m3"))
                for i in range(LIMIT+1):
                    ok=True
                    if i:
                        start=len(re.findall(pattern,trn.read_text(errors="replace"),re.I))
                        calc.dual_time_iterate(time_step_count=1,max_iter_per_step=400)
                        deadline=time.monotonic()+1.
                        while time.monotonic()<deadline and len(re.findall(pattern,trn.read_text(errors="replace"),re.I))<=start:
                            time.sleep(.1)
                        ok=(len(re.findall(pattern,trn.read_text(errors="replace"),re.I))>start
                               and abs(get_time()-(start_time+i*step))<=1e-13)
                    a=np.asarray(fs.get_data(variable_name="SV_VOF",zone_names=["fluid"],domain_name="phase-2")["fluid"])
                    w.writerow((i,get_time(),ok,float(a@vol*depth),float(a[crack]@vol[crack]*depth),
                                      float(a[core]@vol[core]*depth)))
                    f.flush()
                    if not ok:
                        settings.file.write_case_data(file_name=str(run_dir/"failed_trial.cas.h5"))
                        break
                    if i:
                        completed=i
                    if i in ((2,10,20) if restart_half_step else (10,20)):
                        settings.file.write_case_data(file_name=str(run_dir/("accepted_step_%02d.cas.h5"%i)))
            receipt=dict(accepted_steps=completed,accepted_time_s=start_time+completed*step,
                         decision="BOUNDED_DIAGNOSTIC_ACCEPTED" if completed==LIMIT else "STOPPED_AT_NATIVE_NONCONVERGENCE",
                         mesh_convergence="NOT_EVALUATED", time_step_convergence="NOT_EVALUATED")
            (run_dir/"PROBE_RESULT.json").write_text(json.dumps(receipt,indent=2))
            print(receipt,flush=True)
        finally:
            guard.seek(0)
            msvcrt.locking(guard.fileno(),msvcrt.LK_UNLCK,1)

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--restart-half-step", action="store_true")
    run(parser.parse_args().restart_half_step)
