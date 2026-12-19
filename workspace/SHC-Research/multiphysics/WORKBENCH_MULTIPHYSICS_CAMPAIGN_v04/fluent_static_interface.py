"""Run a separate, one-step 2D capillary balance diagnostic away from the A03 vent."""
import argparse
import json
import msvcrt

import numpy as np

from fluent_css_restart import (HERE, ROOT, STEM, DT, FieldReader, digest, export_contours,
                                load_inputs, preflight, pyfluent, selected_controls,
                                source_checkpoint, terminal_step, verify_baseline)

RADIUS = 30e-6
CAP = 400


def metrics(fields, sigma):
    radius = np.linalg.norm(fields["xy_m"], axis=1)
    pressure = fields["pressure_Pa"]
    liquid = (radius < .6*RADIUS) & (fields["alpha"] > .99)
    gas = (radius > 1.4*RADIUS) & (radius < 2*RADIUS) & (fields["alpha"] < .01)
    assert liquid.sum() > 10 and gas.sum() > 10
    jump = float(np.median(pressure[liquid]) - np.median(pressure[gas]))
    rate = np.linalg.norm(fields["velocity_m_s"], axis=1)
    effective_radius = float(np.sqrt((fields["alpha"] @ fields["volume_per_depth_m2"]) / np.pi))
    return {"liquid_median_pressure_Pa": float(np.median(pressure[liquid])),
            "gas_median_pressure_Pa": float(np.median(pressure[gas])), "pressure_jump_Pa": jump,
            "peak_speed_m_s": float(rate.max()), "liquid_equivalent_radius_m": effective_radius,
            "relative_pressure_difference": abs(jump / (sigma/RADIUS) - 1)}


def run(attempt, pressure_variable):
    paths, _ = source_checkpoint()
    case = paths[STEM + ".cas.h5"]
    pin = digest(case)
    sigma, _ = load_inputs()
    target = sigma / RADIUS
    folder = HERE / f"A03_STATIC_INTERFACE_{attempt:02d}"
    with (ROOT / "logs/heavy-solver.lock").open("a+b") as lock:
        lock.seek(0)
        msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
        solver = None
        try:
            ram = preflight()
            folder.mkdir()
            plan = {"benchmark": "2D circular liquid at rest away from both outlets, initialized with the continuum pressure jump",
                    "radius_m": RADIUS, "native_mesh_cells": 14981, "pressure_jump_ref_Pa": target,
                    "viscocapillary_speed_ref_m_s": sigma/.004, "pressure_jump_relative_limit": .05,
                    "parasitic_speed_limit_m_s": .01*sigma/.004, "continuity_limit": 1e-5,
                    "max_iterations": CAP, "dt_s": DT, "ram_at_launch_bytes": ram,
                    "source_case_sha256": pin}
            (folder / "PLAN.json").write_text(json.dumps(plan,indent=2))
            pyfluent.config.launch_fluent_ip = "127.0.0.1"
            solver = pyfluent.launch_fluent(product_version="26.1", dimension=2, precision="double",
                    processor_count=2, ui_mode="gui", mode="solver", cwd=str(folder),
                    start_timeout=60, cleanup_on_exit=False, start_watchdog=False, start_transcript=False,
                    env={"REMOTING_SERVER_ADDRESS": "127.0.0.1"})
            trn = folder / "native.trn"
            solver.transcript.start(file_name=str(trn))
            s = solver.settings
            s.file.read_case(file_name=str(case))
            controls = selected_controls(s)
            verify_baseline(controls)
            activity = s.solution.calculation_activity
            activity.auto_save.root_name = str(folder / "automatic_static")
            for name in activity.solution_animations.get_object_names():
                activity.solution_animations[name].storage_dir = str(folder)
            for name in s.solution.monitor.report_files.get_object_names():
                s.solution.monitor.report_files[name].file_name = str(folder / "diagnostic_monitor.out")
            init = s.solution.initialization
            init.standard_initialize()
            name = "v04_isolated_circle"
            reg = s.solution.cell_registers.create(name=name)
            reg.type.option = "sphere"
            reg.type.sphere.center = [0.,0.,0.]
            reg.type.sphere.radius = RADIUS
            reg.type.sphere.inside = True
            init.patch.vof_smooth_options.use_volumetric_smoothing = False
            init.patch.calculate_patch(domain="phase-2", cell_zones=[], registers=[name],
                                       variable="mp", value=1.)
            init.patch.calculate_patch(domain="mixture", cell_zones=[], registers=[name],
                                       variable=pressure_variable, value=target)
            field_reader = FieldReader(solver)
            state0, _, _ = field_reader.capture(controls)
            screen0 = metrics(state0, sigma)
            assert abs(float(state0["time_s"])) < 1e-15 and screen0["peak_speed_m_s"] < 1e-12
            assert screen0["relative_pressure_difference"] < 1e-10
            assert abs(screen0["liquid_equivalent_radius_m"] / RADIUS - 1) < .1
            s.file.write_case_data(file_name=str(folder / "circle_initial.cas.h5"))
            np.savez_compressed(folder / "circle_initial.npz", **state0)
            s.solution.run_calculation.dual_time_iterate(time_step_count=1, max_iter_per_step=CAP)
            state1, flux, _ = field_reader.capture(controls)
            native = terminal_step(trn.read_text(errors="replace"), DT)
            assert abs(float(state1["time_s"])-DT) < 1e-15
            result = metrics(state1, sigma)
            screened = (native["passed"] and result["relative_pressure_difference"] <= .05
                        and result["peak_speed_m_s"] <= .01*sigma/.004)
            s.file.write_case_data(file_name=str(folder / "circle_step01.cas.h5"))
            np.savez_compressed(folder / "circle_step01.npz", **state1)
            assert digest(case) == pin
            receipt = {"initial": screen0, "terminal": result, "native": native, "native_fluid_boundary_flux": flux,
                       "scope": "Single projected circular patch and time increment, using the A03 mesh. This is a separate static-interface numerical check.",
                       "diagnostic_passed": bool(screened)}
            (folder / "EXECUTION.json").write_text(json.dumps(receipt,indent=2))
            try:
                export_contours(solver, folder)
            except Exception as trouble:
                (folder / "CONTOUR_EXPORT_ERROR.txt").write_text(repr(trouble))
            print(json.dumps(receipt,indent=2),flush=True)
        except Exception as trouble:
            if folder.is_dir():
                (folder / "EXECUTION_ERROR.txt").write_text(repr(trouble))
            if solver is not None and not (folder / "circle_initial.dat.h5").exists():
                solver.exit()
            raise
        finally:
            lock.seek(0)
            msvcrt.locking(lock.fileno(), msvcrt.LK_UNLCK, 1)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--attempt", type=int, default=1)
    parser.add_argument("--pressure-variable", default="pressure")
    args = parser.parse_args()
    run(args.attempt, args.pressure_variable)
