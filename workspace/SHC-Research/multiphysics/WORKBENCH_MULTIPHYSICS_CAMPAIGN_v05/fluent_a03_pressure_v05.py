"""Guarded A03 continuation with screened pressure interpolation and unchanged initial fields."""
import argparse
from copy import deepcopy
import json
import msvcrt
from pathlib import Path
import time

import numpy as np
from scipy.spatial import cKDTree

from fluent_circle_v05 import (CAP, CONTINUITY_LIMIT, DT, HERE, LIQUID_BALANCE_LIMIT,
                               ROOT, STEM, FieldReader, digest, export_contours,
                               preflight, pyfluent, route_native_outputs, selected_controls,
                               set_modified_body_force_weighted, source_checkpoint, terminal_step,
                               verify_baseline)

V04 = HERE.with_name("WORKBENCH_MULTIPHYSICS_CAMPAIGN_v04")
SOURCE = V04/"A03_ITERATION_PROBE_01"
BASELINE = 15e-9
LOCAL_BAND_M = 2e-6
VENT_X_M = -80e-6


def mass_screens(old, new, outlets):
    area = new["volume_per_depth_m2"]
    h = float(new["time_s"]-old["time_s"])
    assert np.array_equal(area,old["volume_per_depth_m2"]) and abs(h-DT) < 1e-15
    enclosed = float(np.dot(old["alpha"],area))
    updated = float(np.dot(new["alpha"],area))
    liquid_outlet = sum(outlet["liquid"] for outlet in outlets.values())
    liquid_density = float(new["constant_phase_densities"][1])
    mass_storage = area*(new["density"]-old["density"])/h
    local = mass_storage+new["net_mass_flux"]
    liquid_local = liquid_density*area*(new["alpha"]-old["alpha"])/h + new["liquid_net_flux"]
    mixed = (1e-8<new["alpha"]) & (new["alpha"]<1-1e-8)
    assert mixed.any()
    points = new["xy_m"]
    close = cKDTree(points[mixed]).query(points)[0] < LOCAL_BAND_M
    vent = close & (points[:,0]<VENT_X_M)
    crack = close & (points[:,0]>-VENT_X_M)
    l1 = float(abs(local).sum())
    vent_l1 = float(abs(local[vent]).sum())
    scale = float(abs(mass_storage[vent]).sum()+abs(new["net_mass_flux"][vent]).sum())
    return {
        "liquid_inventory_error_relative":(updated-enclosed+h*liquid_outlet/liquid_density)/enclosed,
        "global_net_mixture_mass_defect_kg_s_per_m":float(local.sum()),
        "global_l1_mixture_mass_defect_kg_s_per_m":l1,
        "vent_band_l1_mixture_mass_defect_kg_s_per_m":vent_l1,
        "vent_band_l1_liquid_mass_defect_kg_s_per_m":float(abs(liquid_local[vent]).sum()),
        "vent_band_net_liquid_mass_defect_kg_s_per_m":float(liquid_local[vent].sum()),
        "vent_band_relative_mixture_residual_to_storage_plus_net_flux":vent_l1/scale if scale else None,
        "mass_defect_fraction_in_2um_band":float(abs(local[close]).sum())/l1 if l1 else 0.,
        "area_per_depth_m2":updated, "liquid_outlet_net_flux_kg_s_per_m":liquid_outlet,
        "native_cellwise_finite_volume_residual_reconstructed":True,
        "pressure_min_max_Pa":[float(new["pressure_Pa"].min()),float(new["pressure_Pa"].max())],
        "vent_band_pressure_min_max_Pa":[float(new["pressure_Pa"][vent].min()),float(new["pressure_Pa"][vent].max())],
        "crack_band_pressure_min_max_Pa":[float(new["pressure_Pa"][crack].min()),float(new["pressure_Pa"][crack].max())],
        "phase_2_max_absolute_curvature_in_vent_band_m_inv":float(abs(new["phase2_SV_VOF_CURVATURE"][vent]).max()),
        "max_velocity_m_s":float(np.linalg.norm(new["velocity_m_s"],axis=1).max()),
        "outlets":outlets,
    }


def static_gate(path):
    p = path.resolve()
    assert HERE in p.parents and p.name == "EXECUTION.json" and "GEOMETRY_MBFW" in p.parent.parent.name
    outcome = json.loads(p.read_text())
    plan = json.loads((p.parent/"PLAN.json").read_text())
    swap = json.loads((p.parent/"PRESSURE_INTERPOLATION_SWITCH.json").read_text())
    assert plan["native_mesh_cells"] == 14981 and plan["pressure_jump_relative_limit"] == .05
    assert plan["solver_algorithm_change"] == "Modified Body Force Weighted pressure interpolation"
    if not (outcome["diagnostic_passed"] and all(outcome["admission_checks"].values())):
        raise ValueError("The same-mesh static pressure interpolation screen did not pass")
    assert all(digest(p.parent/name)==sha for name,sha in outcome["artifact_sha256"].items())
    return swap


def run(attempt, static, steps):
    transfer = static_gate(static)
    paths,prev = source_checkpoint()
    pins = {name:digest(path) for name,path in paths.items()}
    previous_failure = json.loads((SOURCE/"EXECUTION.json").read_text())["steps"][0]["outlets"]
    with np.load(SOURCE/"baseline.npz") as left, np.load(SOURCE/"step_11_failed.npz") as right:
        previous = mass_screens(left,right,previous_failure)
    folder = HERE/f"A03_CONTINUATION_MBFW_{attempt:02d}"
    folder.mkdir()
    with (ROOT/"logs/heavy-solver.lock").open("a+b") as lock:
        lock.seek(0)
        msvcrt.locking(lock.fileno(),msvcrt.LK_NBLCK,1)
        try:
            ram = preflight()
            plan = {
                "matched_static_pressure_screen":str(static.relative_to(HERE)),
                "static_screen_sha256":digest(static),
                "checkpoint":prev,"source_sha256":pins,"dt_s":DT,"max_iter_count":CAP,
                "cap_steps":steps,"continuity_and_momentum_thresholds":CONTINUITY_LIMIT,
                "liquid_closure_relative_threshold":LIQUID_BALANCE_LIMIT,
                "startup_SV_P_SV_U_SV_V_and_SV_VOF_must_be_unchanged":True,
                "local_diagnostic":("Require vent-band absolute mixture defect to improve on the saved "
                                    "16.5 ns failed reference, using the same 2 µm volume-fraction proximity band."),
                "failed_reference_local_defects":previous, "available_memory_at_launch_bytes":ram,
            }
            (folder/"PLAN.json").write_text(json.dumps(plan,indent=2,allow_nan=False),encoding="utf-8")
            pyfluent.config.launch_fluent_ip = "127.0.0.1"
            solver = pyfluent.launch_fluent(product_version="26.1",dimension=2,precision="double",
                    processor_count=2,ui_mode="gui",mode="solver",cwd=str(folder),
                    start_timeout=60,cleanup_on_exit=False,start_watchdog=False,start_transcript=False,
                    env={"REMOTING_SERVER_ADDRESS":"127.0.0.1"})
            transcript = folder/"native.trn"
            solver.transcript.start(file_name=str(transcript))
            s = solver.settings
            s.file.read_case_data(file_name=str(paths[STEM+".cas.h5"]))
            old_setup = selected_controls(s)
            verify_baseline(old_setup)
            old_bc = s.setup.boundary_conditions.pressure_outlet.get_state()
            reader = FieldReader(solver)
            old,_,_ = reader.capture(old_setup)
            assert abs(old["time_s"]-BASELINE)<1e-15
            switched = set_modified_body_force_weighted(s)
            assert switched["new_token"] == transfer["new_token"]
            controls = selected_controls(s)
            expected = deepcopy(old_setup)
            expected["spatial_discretization"]["discretization_scheme"]["pressure"] = switched["new_token"]
            assert expected == controls and old_bc == s.setup.boundary_conditions.pressure_outlet.get_state()
            reloaded,_,_ = reader.capture(controls)
            for key in ("alpha","pressure_Pa","velocity_m_s","time_s","xy_m","volume_per_depth_m2"):
                assert np.array_equal(old[key],reloaded[key]), key
            (folder/"MODEL_SWITCH_READBACK.json").write_text(json.dumps(switched,indent=2),encoding="utf-8")
            np.savez_compressed(folder/"checkpoint_15ns.npz",**reloaded)
            route_native_outputs(s,folder)
            outcomes = []
            last = BASELINE
            for index in range(1,steps+1):
                s.solution.run_calculation.dual_time_iterate(time_step_count=1,max_iter_per_step=CAP)
                target = BASELINE+index*DT
                new,outlets,_ = reader.capture(controls)
                assert np.isclose(new["time_s"],target,rtol=0.,atol=1e-15)
                for _ in range(10):
                    try:
                        native = terminal_step(transcript.read_text(errors="replace"),target,CONTINUITY_LIMIT)
                        break
                    except ValueError:
                        time.sleep(.2)
                else:
                    raise ValueError(f"Missing native terminal evidence at {target}")
                acc = mass_screens(old,new,outlets)
                checks = {
                    "continuity_and_momentum_and_terminal_marker":native["passed"],
                    "liquid_phase_closure":abs(acc["liquid_inventory_error_relative"]) <= LIQUID_BALANCE_LIMIT,
                    "finite_bounded_volume_fraction_and_fields":bool(np.isfinite(new["pressure_Pa"]).all()
                        and np.isfinite(new["velocity_m_s"]).all() and min(new["alpha"])>=-1e-8 and max(new["alpha"])<=1+1e-8),
                    "vent_defect_improved_relative_to_failed_reference":(
                        acc["vent_band_l1_mixture_mass_defect_kg_s_per_m"] < previous["vent_band_l1_mixture_mass_defect_kg_s_per_m"]),
                }
                accepted = bool(all(checks.values()))
                stem = f"step_{native['step']:02d}_{'qualified_diagnostic' if accepted else 'failed'}"
                s.file.write_case_data(file_name=str(folder/(stem+".cas.h5")))
                np.savez_compressed(folder/(stem+".npz"),**new)
                outcomes.append({"native":native,"mass_and_interface_checks":acc,"gate_screens":checks,
                                 "native_files":{stem+"."+ext:digest(folder/(stem+"."+ext)) for ext in ("cas.h5","dat.h5","npz")}})
                if not accepted:
                    break
                old = new
                last = target
            assert all(digest(path)==pins[name] for name,path in paths.items())
            record = {"solver":"Fluent 2026 R1 via native PyFluent","branch":"Prescribed-opening A03 benchmark",
                      "accepted_provisional_diagnostic_time_s":last,"steps":outcomes,
                      "source_unchanged":True,"case_specific_mesh_and_timestep_qualification":"PENDING"}
            (folder/"EXECUTION.json").write_text(json.dumps(record,indent=2,allow_nan=False),encoding="utf-8")
            try:
                export_contours(solver,folder)
            except Exception as trouble:
                (folder/"CONTOUR_EXPORT_ERROR.txt").write_text(repr(trouble),encoding="utf-8")
            print(json.dumps(record,indent=2),flush=True)
        except Exception as trouble:
            (folder/"EXECUTION_ERROR.txt").write_text(repr(trouble),encoding="utf-8")
            raise
        finally:
            lock.seek(0)
            msvcrt.locking(lock.fileno(),msvcrt.LK_UNLCK,1)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--static-proof",type=Path,required=True)
    parser.add_argument("--attempt",type=int,default=1)
    parser.add_argument("--steps",type=int,choices=(1,2),default=1)
    args = parser.parse_args()
    run(args.attempt,args.static_proof.resolve(),args.steps)
