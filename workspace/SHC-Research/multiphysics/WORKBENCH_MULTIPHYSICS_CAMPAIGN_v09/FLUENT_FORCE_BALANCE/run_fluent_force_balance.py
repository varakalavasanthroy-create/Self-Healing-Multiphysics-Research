
"""One wall-adjacent Fluent pressure-force correction fixture, with native field inventory."""
import argparse
from copy import deepcopy
import msvcrt
from pathlib import Path
import sys
import time
import traceback

import numpy as np
from scipy.spatial import cKDTree

from fluent_force_balance import HERE, V07, V08, ROOT, CASES, digest, read, write
sys.path.insert(0,str(V07))
sys.path.insert(0,str(V08))
from fluent_curvature_v08 import cff_controls,FV_PARAMETER,FIELD_KEYS
from fluent_meniscus_v07 import (CONTINUITY_LIMIT, DT, LIQUID_BALANCE_LIMIT, PRESSURE_LIMIT,
    VELOCITY_LIMIT, PhaseFields, balance, boundary_quadrature, export_contours,
    measure, preflight, pyfluent, route_native_outputs, selected_controls,
    source_checkpoint, terminal_step, verify_baseline)
from fluent_circle_v05 import set_modified_body_force_weighted

VECTORS={
    "mixture":("SV_P_G","SV_P_RG","SV_BF_V","SV_BFP_V","SV_BF_SURF_TENS","SV_BF_MARANGONI","SV_U_G","SV_V_G"),
    "phase-1":("SV_VOF_G","SV_VOF_RG","SV_VOF_SMOOTHED_GRAD","SV_BF_SURF_TENS"),
    "phase-2":("SV_VOF_G","SV_VOF_RG","SV_VOF_SMOOTHED_GRAD","SV_BF_SURF_TENS"),
}
SCALARS=("SV_VOF_CURVATURE","SV_C_VOF_RG_MAG","SV_SM_VOF")
CASE=CASES["V07_TWO"]

def capture_vectors(solver, natives, cell):
    registration=cKDTree(natives.values("SV_CENTROID").reshape(-1,2)).query(cell["xy_m"])[1]
    assert len(np.unique(registration))==len(cell["xy_m"])
    info=solver.fields.solution_variable_info
    fields={}
    metadata={}
    for domain in VECTORS:
        variables=info.get_variables_info(zone_names=["fluid"],domain_name=domain).solution_variables
        stats={"listed":[str(v) for v in variables if any(
            token in str(v) for token in ("_G","VOF","BFP","BF_V","BF_SURF","CURVAT"))]}
        metadata[domain]=stats
        for key in VECTORS[domain]+SCALARS:
            if key not in variables:
                continue
            try:
                value=natives.values(key,domain=domain).reshape(len(registration),-1)[registration]
                assert value.shape[1] in (1,2,3)
                assert np.isfinite(value).all()
                local=domain+"_"+key
                fields[local]=value
                stats[key]={"components":int(value.shape[1]),"finite":True,"nonzero":int(np.count_nonzero(value)),
                            "min":float(value.min()),"max":float(value.max())}
            except Exception as exc:
                stats[key]={"error":repr(exc)}
    try:
        wall=info.get_variables_info(zone_names=["solid_wall"],domain_name="mixture").solution_variables
        metadata["wall_backend"]=[str(v) for v in wall if any(t in str(v) for t in ("SURF","PRESS","BF","ANGLE","AREA"))]
        for key in ("SV_WALL_SURF_TENSION","SV_AREA","SV_CENTROID"):
            if key in wall:
                fields["wall_"+key]=natives.values(key,"solid_wall")
    except Exception as exc:
        metadata["wall_backend"]={"error":repr(exc)}
    return fields,metadata

def run(attempt):
    prior=read(HERE/"ARCHIVED_FORCE_BALANCE.json")
    wall0=prior["V07_TWO"]["regions"]["wall"]["net_capillary_pressure_N_m3_rms"]
    wall4=prior["V08_FOUR"]["regions"]["wall"]["net_capillary_pressure_N_m3_rms"]
    assert wall4>wall0>0
    archive=read(CASE/"EXECUTION.json")
    pins={name:archive["native_file_sha256"][name]
          for name in ("initial.cas.h5","initial.dat.h5","initial.npz",
                       "endpoint.cas.h5","endpoint.dat.h5","endpoint.npz")}
    assert all(digest(CASE/name)==value for name,value in pins.items())
    reference_settings=cff_controls(CASE/"initial.cas.h5")
    assert reference_settings[FV_PARAMETER]=="2"
    a03,a03proof=source_checkpoint()
    a03_pins={name:digest(path) for name,path in a03.items()}
    folder=HERE/f"MODIFIED_PRESSURE_{attempt:02d}"
    solver=None
    with (ROOT/"logs/heavy-solver.lock").open("a+b") as lock:
        lock.seek(0)
        msvcrt.locking(lock.fileno(),msvcrt.LK_NBLCK,1)
        try:
            free=preflight()
            folder.mkdir(exist_ok=False)
            write(folder/"PLAN.json",{
                "test": "One 1.5 ns native static vent step using Modified Body Force Weighted face-pressure interpolation instead of PRESTO!",
                "scientific_basis": "V08 smoothing worsened wall force mismatch. A pressure-interpolation alternative tests compensation of pressure and capillary body force while keeping the CSF curvature calculation fixed.",
                "official_reference": "https://ansyshelp.ansys.com/public/views/secured/corp/v261/en/flu_ug/flu_ug_sec_solve_choose_disc.html",
                "physical_initial_phase_pressures_velocity_and_mesh_unchanged":True,
                "original_continuity_momentum_limit":CONTINUITY_LIMIT,
                "original_pressure_jump_relative_limit":PRESSURE_LIMIT,
                "original_liquid_inventory_limit":LIQUID_BALANCE_LIMIT,
                "original_maximum_speed_limit_m_s":VELOCITY_LIMIT,
                "additional_diagnostics": ["smaller pressure/body force RMS at both wall bands",
                    "no increase in RMS interior balance mismatch or peak vent speed", "record curvature and phase flux"],
                "under_test_source_pins":pins,"a03_source_pins":a03_pins,
                "a03_last_accepted_time_s":a03proof["time_s"],"ram_bytes":free})
            pyfluent.config.launch_fluent_ip="127.0.0.1"
            solver=pyfluent.launch_fluent(product_version="26.1",dimension=2,precision="double",processor_count=2,
                        ui_mode="gui",mode="solver",cwd=str(folder),start_timeout=60,
                        cleanup_on_exit=False,start_watchdog=False,start_transcript=False,
                        env={"REMOTING_SERVER_ADDRESS":"127.0.0.1"})
            transcript=folder/"native.trn"
            solver.transcript.start(file_name=str(transcript))
            s=solver.settings
            s.file.read_case_data(file_name=str(CASE/"initial.cas.h5"))
            controls=selected_controls(s)
            verify_baseline(controls)
            boundary=s.setup.boundary_conditions.get_state()
            monitor=s.solution.monitor.residual.get_state()
            route_native_outputs(s,folder)
            natives=PhaseFields(solver)
            start,_,_,faces0,_=natives.sample(controls)
            with np.load(CASE/"initial.npz") as original:
                assert all(np.array_equal(start[key],original[key]) for key in FIELD_KEYS)
            switch=set_modified_body_force_weighted(s)
            changed=selected_controls(s)
            expected=deepcopy(controls)
            expected["spatial_discretization"]["discretization_scheme"]["pressure"]=switch["new_token"]
            assert expected==changed and s.setup.boundary_conditions.get_state()==boundary
            assert monitor==s.solution.monitor.residual.get_state()
            solver.execute_tui("/solve/set/advanced/retain-temporary-solver-mem yes")
            again,_,_,_,_=natives.sample(changed)
            assert all(np.array_equal(start[k],again[k]) for k in FIELD_KEYS)
            s.file.write_case_data(file_name=str(folder/"initial.cas.h5"))
            assert reference_settings==cff_controls(folder/"initial.cas.h5")
            write(folder/"PRESSURE_SCHEME_READBACK.json",{"old":controls,"new":changed,"scheme_choices":switch,
                "all_native_initial_fields_unchanged":list(FIELD_KEYS),"original_CSF_controls_unchanged":reference_settings,
                "retained_temporary_solver_memory":True})
            s.solution.run_calculation.dual_time_iterate(time_step_count=1,max_iter_per_step=400)
            fields,outlets,curvature,faces1,flux_metadata=natives.sample(changed)
            assert abs(fields["time_s"]-DT)<1e-15
            np.savez_compressed(folder/"endpoint.npz",**fields)
            variables,metadata=capture_vectors(solver,natives,fields)
            np.savez_compressed(folder/"NATIVE_GRADIENTS_AND_FORCES.npz",xy_m=fields["xy_m"],**variables)
            write(folder/"NATIVE_GRADIENT_AVAILABILITY.json",metadata)
            s.file.write_case_data(file_name=str(folder/"endpoint.cas.h5"))
            for _ in range(10):
                try:
                    terminal=terminal_step(transcript.read_text(errors="replace"),DT,CONTINUITY_LIMIT)
                    break
                except ValueError:
                    time.sleep(.5)
            else:
                raise ValueError("No native terminal evidence at diagnostic time")
            measurements=measure(fields)
            bd,fields_bd=balance(start,fields)
            np.savez_compressed(folder/"LOCAL_PHASE_RESIDUALS.npz",xy_m=fields["xy_m"],**fields_bd)
            flux=boundary_quadrature(folder,faces0,faces1,start,fields)
            write(folder/"PHASE_FLUX_EVIDENCE.json",{"boundary":flux,"cell_balance":bd,"native_flux_metadata":flux_metadata,
                "scope":"Native signed face samples and independent endpoint quadrature. No exact solver-integrated time flux."})
            error=max(measurements["absolute_relative_jump_errors"])
            checks={"continuity_and_momentum":bool(terminal["passed"]),"bulk_pressure_jump":bool(error<=PRESSURE_LIMIT),
                    "historically_admitted_speed_ceiling":bool(measurements["peak_native_velocity_m_per_s"]<=VELOCITY_LIMIT),
                    "no_increase_in_peak_vent_speed":bool(measurements["peak_vent_velocity_m_per_s"]<=archive["endpoint"]["peak_vent_velocity_m_per_s"]),
                    "liquid_phase_closure":bool(abs(bd["phases"]["liquid"]["quadrature"]["trapezoid"]["global_net_relative_to_initial_inventory"])<=LIQUID_BALANCE_LIMIT)}
            assert all(digest(CASE/name)==value for name,value in pins.items())
            assert all(digest(path)==a03_pins[number] for number,path in a03.items())
            files={name:digest(folder/name) for name in ("initial.cas.h5","initial.dat.h5","endpoint.cas.h5","endpoint.dat.h5","endpoint.npz")}
            write(folder/"EXECUTION.json",{"qualifications":"Static force-balance diagnostic only",
                "provisional_screen":"CHECK_FORCE_BALANCE" if all(checks.values()) else "REJECTED_AS_CORRECTION",
                "checks":checks,"endpoint":measurements,"terminal":terminal,"native_file_sha256":files,
                "endpoint_outlets_kg_s_m":outlets,"release":str(solver.get_fluent_version()),"a03_file_hashes_unchanged":True,
                "a03_time_advanced_s":0.0,"native_curvature_metadata":curvature})
            try:
                export_contours(solver,folder)
            except Exception as exc:
                (folder/"CONTOUR_EXPORT_ERROR.txt").write_text(repr(exc),encoding="utf8")
            solver.transcript.stop()
            print(checks,flush=True)
        except Exception:
            if folder.exists():
                (folder/"SCRIPT_ERROR.txt").write_text(traceback.format_exc(),encoding="utf8")
            raise
        finally:
            try:
                if solver is not None:
                    solver.exit()
            finally:
                lock.seek(0)
                msvcrt.locking(lock.fileno(),msvcrt.LK_UNLCK,1)

if __name__=="__main__":
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument("--attempt",type=int,default=1)
    run(a.parse_args().attempt)
