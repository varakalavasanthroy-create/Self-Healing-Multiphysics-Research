"""Advance only the independent vent fixture to test explicit VOF transport."""
import json
import msvcrt
import time

import numpy as np

from fluent_meniscus_v07 import (CONTINUITY_LIMIT, DT, FOLDER, LIQUID_BALANCE_LIMIT,
                                  PRESSURE_LIMIT, ROOT, VELOCITY_LIMIT, PhaseFields, balance,
                                  boundary_quadrature, digest, export_contours, measure, preflight,
                                  pyfluent, route_native_outputs, selected_controls, source_checkpoint,
                                  terminal_step, verify_baseline, write_json)


def main():
    folder=FOLDER/"FIXTURE_TRANSPORT_01"
    first=FOLDER/"CASE"
    data=json.loads((first/"EXECUTION.json").read_text(encoding="utf-8"))
    assert not data["A03_time_advanced_s"] and data["production_checkpoint_unchanged"]
    assert data["terminal"]["passed"] and data["checks"]["pressure_jump"]
    case=first/"endpoint.cas.h5"
    paths, checkpoint=source_checkpoint()
    a03_hashes={name:digest(path) for name,path in paths.items()}
    native_hashes={str(first/name):pin for name,pin in data["native_file_sha256"].items()}
    from pathlib import Path
    assert all(digest(Path(path))==pin for path,pin in native_hashes.items())
    solver=None
    guard_path=ROOT/"logs/heavy-solver.lock"
    with guard_path.open("a+b") as guard:
        guard.seek(0)
        msvcrt.locking(guard.fileno(),msvcrt.LK_NBLCK,1)
        try:
            ram=preflight()
            folder.mkdir(exist_ok=False)
            plan={"scope":"Independent fixture transport diagnostic, not production A03.",
                  "initial_fixture_time_s":DT,"accepted_A03_source_time_s":checkpoint["time_s"],
                  "dt_s":DT,"steps":1,"iteration_limit":400,"ram_free_at_launch_bytes":ram,
                  "native_predecessor_sha256":data["native_file_sha256"],
                  "qualified_checkpoint_sha256":a03_hashes,
                  "reason":"First explicit phase field and recorded face fluxes were unchanged although the computed velocity was nonzero.",
                  "frozen_reference":{"continuity":CONTINUITY_LIMIT,"bulk_pressure_relative":PRESSURE_LIMIT,
                                      "liquid_global_inventory_relative":LIQUID_BALANCE_LIMIT,"velocity_m_s":VELOCITY_LIMIT}}
            write_json(folder/"PLAN.json",plan)
            pyfluent.config.launch_fluent_ip="127.0.0.1"
            solver=pyfluent.launch_fluent(product_version="26.1",dimension=2,precision="double",
                        processor_count=2,ui_mode="gui",mode="solver",cwd=str(folder),
                        start_timeout=60,cleanup_on_exit=False,start_watchdog=False,start_transcript=False,
                        env={"REMOTING_SERVER_ADDRESS":"127.0.0.1"})
            transcript=folder/"native.trn"
            solver.transcript.start(file_name=str(transcript))
            config=solver.settings
            config.file.read_case_data(file_name=str(case))
            controls=selected_controls(config)
            verify_baseline(controls)
            actual=PhaseFields(solver)
            old,_,_,faces0,_=actual.sample(controls)
            with np.load(first/"endpoint.npz") as pinned:
                assert all(np.array_equal(old[k],pinned[k]) for k in
                    ("time_s","xy_m","alpha","pressure_Pa","velocity_m_s","volume_per_depth_m2"))
            route_native_outputs(config,folder)
            config.solution.run_calculation.dual_time_iterate(time_step_count=1,max_iter_per_step=400)
            config.file.write_case_data(file_name=str(folder/"endpoint.cas.h5"))
            field,outlets,curvature,faces1,metadata=actual.sample(controls)
            np.savez_compressed(folder/"endpoint.npz",**field)
            for _ in range(10):
                try:
                    native=terminal_step(transcript.read_text(errors="replace"),2*DT,CONTINUITY_LIMIT)
                    break
                except ValueError:
                    time.sleep(.5)
            else:
                raise RuntimeError("Second fixture-step convergence record is unavailable")
            assert native["step"]==2 and abs(float(field["time_s"])-2*DT)<1e-15
            report=measure(field)
            phased,residuals=balance(old,field)
            face_integrals=boundary_quadrature(folder,faces0,faces1,old,field)
            np.savez_compressed(folder/"LOCAL_PHASE_RESIDUALS.npz",xy_m=field["xy_m"],**residuals)
            write_json(folder/"PHASE_FLUX_EVIDENCE.json",{
                "boundary":face_integrals,"cell_balance":phased,"svar_flux_metadata":metadata,
                "scope":"Native instantaneous samples and two-endpoint quadrature.",
                "exact_native_time_integrated_solver_flux_recovered":False})
            assert all(digest(path)==a03_hashes[name] for name,path in paths.items())
            assert all(digest(Path(path))==pin for path,pin in native_hashes.items())
            alpha=field["alpha"]-old["alpha"]
            old_net=np.load(first/"endpoint.npz")["net_mass_flux"]
            results={"terminal":native,"endpoint":report,"native_curvature_metadata":curvature,
                     "end_native_outlets_kg_s_m":outlets,"production_checkpoint_unchanged":True,
                     "A03_time_advanced_s":0.0,"max_vol_fraction_change":float(abs(alpha).max()),
                     "cells_with_vol_fraction_change_above_1e_12":int((abs(alpha)>1e-12).sum()),
                     "max_native_mixture_flux_change_kg_s_m":float(abs(field["net_mass_flux"]-old_net).max()),
                     "qualifies_native_substep_conservation":False,
                     "native_file_sha256":{name:digest(folder/name) for name in
                                           ("endpoint.cas.h5","endpoint.dat.h5","endpoint.npz")}}
            write_json(folder/"EXECUTION.json",results)
            try:
                export_contours(solver,folder)
            except Exception as issue:
                (folder/"CONTOUR_EXPORT_ERROR.txt").write_text(repr(issue)+"\n",encoding="utf-8")
            solver.transcript.stop()
            print(json.dumps(results,indent=2),flush=True)
        finally:
            try:
                if solver is not None:
                    solver.exit()
            finally:
                guard.seek(0)
                msvcrt.locking(guard.fileno(),msvcrt.LK_UNLCK,1)


if __name__=="__main__":
    main()
