"""Screen one Fluent capillary-force smoothing change using the pinned V07 vent fixture."""

import argparse
import json
import msvcrt
from pathlib import Path
import re
import sys
import time

import numpy as np


HERE = Path(__file__).resolve().parent
V07 = HERE.with_name("WORKBENCH_MULTIPHYSICS_CAMPAIGN_v07")
FIXTURE = V07 / "FLUENT_STATIC_VENT_MENISCUS"
ARCHIVED = {"l1": "CASE", "l2": "L2_CASE_02"}
FV_PARAMETER = "vof/surf-tens/smooth/num"
CFF_RECORD = re.compile(
    rb"(?m)^\((vof/[^ \r\n()]+|curvature-correction\?|mp/dynamic-contact-angle\?) ([^\r\n]+)\)\r?$"
)
NEXT_SMOOTHING = "4"
FIELD_KEYS = (
    "time_s", "xy_m", "alpha", "pressure_Pa", "velocity_m_s", "volume_per_depth_m2"
)
WALL_BANDS = ("left_wall_1p5um", "right_wall_1p5um")

sys.path.insert(0, str(V07))


def cff_controls(path):
    """Read native persisted settings without depending on this Fluent build's HDF API."""
    controls = {}
    for key, value in CFF_RECORD.findall(path.read_bytes()):
        if b"surf-tens/" not in key and not any(
            fragment in key for fragment in (b"gradients", b"node-based", b"curvature", b"contact-angle")
        ):
            continue
        name, setting = key.decode(), value.decode()
        if name in controls:
            raise ValueError(f"Nonunique CFF control {name}")
        controls[name] = setting
    if not {FV_PARAMETER, "vof/surf-tens/smooth/factor", "vof/node-based-gradients?"} <= controls.keys():
        raise ValueError(f"Expected smoothing controls absent in {path}")
    return controls


def change_record(before, after):
    """Require exactly one numerical change in the persisted capillary operator controls."""
    changed = {
        key: [before.get(key), after.get(key)]
        for key in sorted(before.keys() | after.keys())
        if before.get(key) != after.get(key)
    }
    if changed != {FV_PARAMETER: ["2", NEXT_SMOOTHING]}:
        raise ValueError(f"Unexpected persisted capillary settings change {changed}")
    return changed


def improved_fields(previous, current):
    wall_old = previous["contact_line_and_interior_bins"]
    wall_new = current["contact_line_and_interior_bins"]
    return {
        "same_mixed_cell_count": current["mixed_voltage_fraction_cell_count"]
        == previous["mixed_voltage_fraction_cell_count"],
        "mixed_curvature_RMS_decreased": current["mixed_cell_curvature_abs_rms_relative"]
        < previous["mixed_cell_curvature_abs_rms_relative"],
        "each_wall_band_curvature_RMS_decreased": all(
            wall_new[band]["samples"] == wall_old[band]["samples"]
            and wall_new[band]["relative_abs_curvature_rms"] < wall_old[band]["relative_abs_curvature_rms"]
            for band in WALL_BANDS
        ),
        "peak_vent_speed_decreased": current["peak_vent_velocity_m_per_s"]
        < previous["peak_vent_velocity_m_per_s"],
    }


def main(mesh, attempt):
    from fluent_meniscus_v07 import (
        CONTINUITY_LIMIT, DT, LIQUID_BALANCE_LIMIT, PRESSURE_LIMIT, ROOT, VELOCITY_LIMIT,
        STEM, L2Fields, PhaseFields, balance, boundary_quadrature, digest, export_contours,
        measure, preflight, pyfluent, route_native_outputs, selected_controls,
        source_checkpoint, terminal_step, verify_baseline, write_json,
    )

    baseline = FIXTURE / ARCHIVED[mesh]
    source = baseline / "initial.cas.h5"
    historical = json.loads((baseline / "EXECUTION.json").read_text(encoding="utf-8"))
    fixture_pins = historical["native_file_sha256"]
    assert all(digest(baseline / name) == pin for name, pin in fixture_pins.items())
    original_controls = cff_controls(source)
    assert original_controls[FV_PARAMETER] == "2"
    assert float(original_controls["vof/surf-tens/smooth/factor"]) == 1.0
    assert original_controls["vof/node-based-gradients?"] == "#t"
    a03, checkpoint = source_checkpoint()
    a03_pins = {key: digest(path) for key, path in a03.items()}
    a03_count = cff_controls(a03[f"{STEM}.cas.h5"])[FV_PARAMETER]
    folder = HERE / "FLUENT_WALL_CURVATURE" / f"{mesh.upper()}_SMOOTH4_{attempt:02d}"

    with (ROOT / "logs/heavy-solver.lock").open("a+b") as guard:
        guard.seek(0)
        msvcrt.locking(guard.fileno(), msvcrt.LK_NBLCK, 1)
        solver = None
        try:
            free_ram = preflight()
            folder.mkdir(parents=True, exist_ok=False)
            write_json(folder / "PLAN.json", {
                "scope": "One native 1.5 ns static vent step from the unchanged V07 initialized fixture.",
                "mesh": mesh, "initial_time_s": 0., "time_step_s": DT, "iteration_limit": 400,
                "frozen_original_screens": {"scaled_continuity_and_momentum_max": CONTINUITY_LIMIT,
                                            "relative_pressure_jump_max": PRESSURE_LIMIT,
                                            "relative_liquid_inventory_max": LIQUID_BALANCE_LIMIT,
                                            "prior_speed_ceiling_m_s": VELOCITY_LIMIT},
                "additional_diagnostic_screens": ["same interface cell set and count",
                                                 "lower global and both wall-band curvature RMS errors",
                                                 "lower peak vent speed"],
                "hypothesis": "Extra volume-fraction smoothings alter the wall-adjacent CSF numerical curvature input and may reduce pressure-force imbalance. Over-smoothing may degrade the resolved meniscus.",
                "native_parameter_change": {FV_PARAMETER: [2, int(NEXT_SMOOTHING)]},
                "changed_initial_file_audit": "Require unchanged native BC, selected controls, residual monitor, initial arrays, and persisted surface-tension settings except the nominated count.",
                "fixture_source": source.relative_to(ROOT).as_posix(),
                "fixture_native_pins": fixture_pins, "fixture_original_controls": original_controls,
                "A03_checkpoint_time_s": checkpoint["time_s"], "A03_pins": a03_pins,
                "A03_original_smoothing_count": int(a03_count), "available_RAM_bytes": free_ram,
                "v261_command_reference": "https://ansyshelp.ansys.com/public/Views/Secured/corp/v261/en/flu_tcl/x1-1000010.html",
                "command_options_reference": "https://ansyshelp.ansys.com/public/Views/Secured/corp/v251/en/flu_ug/flu_ug_sec_mphase_using_steps_vof.html",
            })
            pyfluent.config.launch_fluent_ip = "127.0.0.1"
            solver = pyfluent.launch_fluent(
                product_version="26.1", dimension=2, precision="double", processor_count=2,
                ui_mode="gui", mode="solver", cwd=str(folder), start_timeout=60,
                cleanup_on_exit=False, start_watchdog=False, start_transcript=False,
                env={"REMOTING_SERVER_ADDRESS": "127.0.0.1"},
            )
            transcript = folder / "native.trn"
            solver.transcript.start(file_name=str(transcript))
            config = solver.settings
            config.file.read_case_data(file_name=str(source))
            baseline_controls = selected_controls(config)
            verify_baseline(baseline_controls)
            boundaries = config.setup.boundary_conditions.get_state()
            residuals = config.solution.monitor.residual.get_state()
            native = L2Fields(solver) if mesh == "l2" else PhaseFields(solver)
            start, _, _, faces0, _ = native.sample(baseline_controls)
            with np.load(baseline / "initial.npz") as pinned:
                assert all(np.array_equal(start[key], pinned[key]) for key in FIELD_KEYS)
            assert float(start["time_s"]) == 0.

            route_native_outputs(config, folder)
            solver.execute_tui(f"/solve/set/surface-tension yes {NEXT_SMOOTHING} 1 yes")
            assert selected_controls(config) == baseline_controls
            assert config.setup.boundary_conditions.get_state() == boundaries
            assert config.solution.monitor.residual.get_state() == residuals
            start_after, _, _, _, _ = native.sample(baseline_controls)
            assert all(np.array_equal(start_after[key], start[key]) for key in FIELD_KEYS)
            changed_initial = folder / "initial.cas.h5"
            config.file.write_case_data(file_name=str(changed_initial))
            changes = change_record(original_controls, cff_controls(changed_initial))
            write_json(folder / "NATIVE_CONTROL_READBACK.json", {
                "native_release": str(solver.get_fluent_version()), "changed_CFF_controls": changes,
                "unchanged_comparable_fields": list(FIELD_KEYS), "unchanged_controls": baseline_controls,
                "unchanged_boundaries": boundaries, "unchanged_residual_settings": residuals,
            })

            config.solution.run_calculation.dual_time_iterate(time_step_count=1, max_iter_per_step=400)
            config.file.write_case_data(file_name=str(folder / "endpoint.cas.h5"))
            endpoint, outlets, curvature, faces1, variables = native.sample(baseline_controls)
            assert abs(float(endpoint["time_s"]) - DT) < 1e-15
            np.savez_compressed(folder / "endpoint.npz", **endpoint)
            for _ in range(10):
                try:
                    terminal = terminal_step(transcript.read_text(errors="replace"), DT, CONTINUITY_LIMIT)
                    break
                except ValueError:
                    time.sleep(.5)
            else:
                raise ValueError("No native terminal record for the diagnostic step")

            candidate = measure(endpoint)
            previous = historical["endpoint"]
            balance_report, balance_fields = balance(start, endpoint)
            boundary = boundary_quadrature(folder, faces0, faces1, start, endpoint)
            np.savez_compressed(folder / "LOCAL_PHASE_RESIDUALS.npz", xy_m=endpoint["xy_m"], **balance_fields)
            write_json(folder / "PHASE_FLUX_EVIDENCE.json", {
                "boundary": boundary, "cell_balance": balance_report, "native_flux_metadata": variables,
                "exact_native_solver_integrated_time_flux_recovered": False,
                "phase_flux_scope": "Native signed face samples and independent endpoint quadrature.",
            })
            liquid = balance_report["phases"]["liquid"]["quadrature"]["trapezoid"]
            checks = {
                "continuity_and_momentum": bool(terminal["passed"]),
                "both_pressure_jumps": max(candidate["absolute_relative_jump_errors"]) <= PRESSURE_LIMIT,
                "earlier_interface_speed_ceiling": candidate["peak_native_velocity_m_per_s"] <= VELOCITY_LIMIT,
                "liquid_inventory": abs(liquid["global_net_relative_to_initial_inventory"]) <= LIQUID_BALANCE_LIMIT,
                "unchanged_fixture_alpha": bool(np.array_equal(endpoint["alpha"], start["alpha"])),
                **improved_fields(previous, candidate),
            }
            assert all(digest(path) == a03_pins[key] for key, path in a03.items())
            assert all(digest(baseline / name) == pin for name, pin in fixture_pins.items())
            result = {
                "screen": "IMPROVED_INITIAL_FIXTURE_ONLY" if all(checks.values()) else "REJECTED_AS_CORRECTION",
                "native_terminal_record": terminal, "checks": checks,
                "baseline": previous, "baseline_terminal": historical["terminal"], "endpoint": candidate,
                "native_curvature_metadata": curvature, "endpoint_outlets_kg_s_m": outlets,
                "archived_baseline_relative": baseline.relative_to(ROOT).as_posix(),
                "archived_A03_checkpoint_unchanged": True, "A03_time_advanced_s": 0.,
                "qualification_scope": "Matched first static fixture step. A transport continuation requires separate evidence.",
                "native_file_sha256": {name: digest(folder / name) for name in (
                    "initial.cas.h5", "initial.dat.h5", "endpoint.cas.h5", "endpoint.dat.h5", "endpoint.npz"
                )},
            }
            write_json(folder / "EXECUTION.json", result)
            try:
                export_contours(solver, folder)
            except Exception as error:
                (folder / "CONTOUR_EXPORT_ERROR.txt").write_text(repr(error) + "\n", encoding="utf-8")
            solver.transcript.stop()
            print(json.dumps({"screen": result["screen"], "mesh": mesh, "checks": checks}, indent=2, default=lambda value: value.item()), flush=True)
        except Exception as error:
            if folder.exists() and not (folder / "ERROR.txt").exists():
                (folder / "ERROR.txt").write_text(repr(error) + "\n", encoding="utf-8")
            raise
        finally:
            try:
                if solver is not None:
                    solver.exit()
            finally:
                guard.seek(0)
                msvcrt.locking(guard.fileno(), msvcrt.LK_UNLCK, 1)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mesh", choices=ARCHIVED, default="l1")
    parser.add_argument("--attempt", type=int, default=1, help="Use a new native output directory after incomplete startup.")
    parser.add_argument("--read-controls", type=Path, help="Inspect saved CFF controls without launching Fluent.")
    args = parser.parse_args()
    if args.read_controls:
        print(json.dumps(cff_controls(args.read_controls), indent=2))
    else:
        main(args.mesh, args.attempt)
