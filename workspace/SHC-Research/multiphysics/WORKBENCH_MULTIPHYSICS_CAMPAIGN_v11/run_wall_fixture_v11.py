"""Run one guarded native Fluent step with the V07 physics and mixed-wall mesh."""

import argparse
import json
import msvcrt
from pathlib import Path
import sys
import time
import traceback

import numpy as np
from scipy.spatial import cKDTree

from mixed_fluent_force_v11 import build, export, verify_triangle_baseline

HERE = Path(__file__).resolve().parent
MOVES = HERE / "WALL_ALIGNED_FIXTURE"
V07 = HERE.with_name("WORKBENCH_MULTIPHYSICS_CAMPAIGN_v07")
V08 = HERE.with_name("WORKBENCH_MULTIPHYSICS_CAMPAIGN_v08")
sys.path[:0] = [str(V07), str(V08)]
from fluent_meniscus_v07 import (CONTINUITY_LIMIT, DT, GAP_PRESSURE, LIQUID_BALANCE_LIMIT,
    PRESSURE_LIMIT, ROOT, STEM, VELOCITY_LIMIT, V06, PhaseFields, balance, boundary_quadrature,
    digest, export_contours, measure, preflight, pyfluent, route_native_outputs, selected_controls,
    set_svar, source_checkpoint, terminal_step, verify_baseline, write_json)
from fluent_curvature_v08 import cff_controls, FV_PARAMETER
from fluent_refined_fields import RefinedFields


class MixedFields(PhaseFields):
    """Register the offline mesh, including owner and neighbor orientation, against live Fluent."""

    registration = staticmethod(RefinedFields.registration)
    capture = RefinedFields.capture

    def __init__(self, solver):
        self.solver = solver
        self.sv = solver.fields.solution_variable_data
        with np.load(MOVES / "MIXED_TOPOLOGY.npz") as geometry:
            self.points = geometry["points"]
            self.centers = self.centres = geometry["centres"]
            self.areas = geometry["areas"]
            faces = geometry["faces"]
            zones = geometry["face_zone_ids"]
        self.faces = self.geom = {index: faces[zones == index] for index in (3, 4, 6, 7)}
        assert all(self.faces[index].shape[1] == 4 for index in self.faces)
        native_xyz = self.values("SV_CENTROID").reshape(-1, 2)
        self.ordered = self.registration(self.centers, native_xyz)
        assert np.allclose(self.values("SV_VOLUME")[self.ordered], self.areas, rtol=1e-6, atol=1e-20)


def run(label):
    mesh = MOVES / "CFD01_wall_aligned.msh"
    geometry = MOVES / "MENISCUS_INITIAL_GEOMETRY.npz"
    reference = json.loads((MOVES / "REPORT.json").read_text(encoding="utf8"))
    assert digest(mesh) == reference["fluent_mesh_sha256"]
    assert digest(geometry) == reference["vof_sha256"]
    assert reference["unchanged_external_wall_and_outlet_edges"]
    assert abs(reference["relative_liquid_area_error"]) < 1e-10
    baseline = verify_triangle_baseline()
    archived_case = V07 / "FLUENT_STATIC_VENT_MENISCUS/CASE"
    archived_result = json.loads((archived_case / "EXECUTION.json").read_text(encoding="utf8"))
    for name, expected in archived_result["native_file_sha256"].items():
        assert digest(archived_case / name) == expected, name
    base_peak_speed = archived_result["endpoint"]["peak_vent_velocity_m_per_s"]
    paths, predecessor = source_checkpoint()
    assert abs(predecessor["time_s"] - 15e-9) < 1e-15
    pins = {name: digest(path) for name, path in paths.items()}
    out = MOVES / label
    solver = None
    with (ROOT / "logs/heavy-solver.lock").open("a+b") as lock:
        lock.seek(0)
        msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
        try:
            available = preflight()
            out.mkdir(exist_ok=False)
            write_json(out / "PLAN.json", {
                "scope": "Independent static vent fixture. No A03 solution data loaded or time advanced.",
                "changed": "24 wall-normal quads and conformal local triangle transition",
                "mesh_sha256": digest(mesh), "vof_sha256": digest(geometry),
                "baseline_endpoint_hashes": archived_result["native_file_sha256"],
                "A03_hashes": pins, "time_step_s": DT, "iteration_budget": 400,
                "continuity_momentum_limit": CONTINUITY_LIMIT, "absolute_relative_pressure_jump_limit": PRESSURE_LIMIT,
                "liquid_balance_relative_limit": LIQUID_BALANCE_LIMIT, "speed_ceiling_m_s": VELOCITY_LIMIT,
                "wall_force_screen": "Lower reconstructed absolute RMS at both arcs. Interior RMS and peak vent velocity cannot increase.",
                "baseline_force_regions": baseline["regions"], "baseline_peak_vent_speed_m_s": base_peak_speed,
                "free_ram_bytes": available,
            })
            pyfluent.config.launch_fluent_ip = "127.0.0.1"
            solver = pyfluent.launch_fluent(
                product_version="26.1", dimension=2, precision="double", processor_count=2,
                ui_mode="gui", mode="solver", cwd=str(out), start_timeout=60, cleanup_on_exit=False,
                start_watchdog=False, start_transcript=False, env={"REMOTING_SERVER_ADDRESS": "127.0.0.1"},
            )
            transcript = out / "native.trn"
            solver.transcript.start(file_name=str(transcript))
            config = solver.settings
            config.file.read_case(file_name=str(paths[STEM + ".cas.h5"]))
            config.file.replace_mesh(file_name=str(mesh))
            controls = selected_controls(config)
            verify_baseline(controls)
            saved = json.loads((V06 / "A03_VOF_EACH_ITERATION_01/BASELINE_SETTINGS.json").read_text(encoding="utf8"))
            assert controls == saved["controls"]
            assert config.setup.boundary_conditions.get_state() == saved["boundary"]
            route_native_outputs(config, out)
            config.solution.initialization.standard_initialize()
            native = MixedFields(solver)
            with np.load(geometry) as state:
                centroid = native.values("SV_CENTROID").reshape(-1, 2)
                distance, order = cKDTree(state["centres"]).query(centroid)
                assert distance.max() < 1e-13 and len(np.unique(order)) == reference["mesh_cells"]
                assert np.allclose(native.values("SV_VOLUME"), state["areas"][order], rtol=1e-6, atol=1e-20)
                alpha = state["alpha"][order]
            for name, array in (("phase-2", alpha), ("phase-1", 1 - alpha)):
                fields = solver.fields.solution_variable_info.get_variables_info(
                    zone_names=["fluid"], domain_name=name).solution_variables
                for key in ("SV_VOF", "SV_VOF_M1"):
                    if key in fields:
                        set_svar(native, name, key, array)
            set_svar(native, "mixture", "SV_P", -GAP_PRESSURE * alpha)
            old, _, _, faces0, _ = native.sample(controls)
            initial = measure(old)
            assert abs(initial["liquid_area_per_unit_depth_m2"] / reference["geometric_liquid_area_per_unit_depth_m2"] - 1) < 1e-9
            assert float(old["time_s"]) == 0 and initial["peak_native_velocity_m_per_s"] == 0
            assert max(initial["absolute_relative_jump_errors"]) < 1e-11
            config.file.write_case_data(file_name=str(out / "initial.cas.h5"))
            assert cff_controls(out / "initial.cas.h5") == cff_controls(archived_case / "initial.cas.h5")
            assert cff_controls(out / "initial.cas.h5")[FV_PARAMETER] == "2"
            np.savez_compressed(out / "initial.npz", **old)
            write_json(out / "INITIAL_NATIVE_READBACK.json", {
                "initial": initial, "native_cell_registration_max_m": float(distance.max()),
                "compiled_fv_controls_match_V07": True, "BC_and_baseline_controls_match": True,
                "native_version": str(solver.get_fluent_version()),
            })
            config.solution.run_calculation.dual_time_iterate(time_step_count=1, max_iter_per_step=400)
            config.file.write_case_data(file_name=str(out / "endpoint.cas.h5"))
            new, outlets, _, faces1, _ = native.sample(controls)
            np.savez_compressed(out / "endpoint.npz", **new)
            assert abs(float(new["time_s"]) - DT) < 1e-15
            for _ in range(10):
                try:
                    terminal = terminal_step(transcript.read_text(errors="replace"), DT, CONTINUITY_LIMIT)
                    break
                except ValueError:
                    time.sleep(.5)
            else:
                raise RuntimeError("Missing native terminal residuals")
            endpoint = measure(new)
            phase_balance, phase_arrays = balance(old, new)
            ports = boundary_quadrature(out, faces0, faces1, old, new)
            np.savez_compressed(out / "LOCAL_PHASE_RESIDUALS.npz", xy_m=new["xy_m"], **phase_arrays)
            write_json(out / "PHASE_FLUX_EVIDENCE.json", {
                "boundary": ports, "cell_balance": phase_balance,
                "exact_native_time_integrated_solver_flux_recovered": False,
            })
            recorded = build(out / "endpoint", out / "endpoint.npz")
            export(out, recorded)
            result = recorded[1]
            rms = "net_capillary_pressure_N_m3_rms"
            changes = {r: result["regions"][r][rms] / baseline["regions"][r][rms] - 1
                       for r in ("left_wall", "right_wall", "interior")}
            liq = phase_balance["phases"]["liquid"]["quadrature"]["trapezoid"]
            checks = dict(
                continuity_and_momentum=bool(terminal["passed"]),
                pressure_jump=max(endpoint["absolute_relative_jump_errors"]) <= PRESSURE_LIMIT,
                absolute_speed_ceiling=endpoint["peak_native_velocity_m_per_s"] <= VELOCITY_LIMIT,
                global_liquid_inventory=abs(liq["global_net_relative_to_initial_inventory"]) <= LIQUID_BALANCE_LIMIT,
                lower_left_wall_force_rms=changes["left_wall"] < 0,
                lower_right_wall_force_rms=changes["right_wall"] < 0,
                interior_force_rms_does_not_increase=changes["interior"] <= 0,
                peak_vent_velocity_does_not_increase=endpoint["peak_vent_velocity_m_per_s"] <= base_peak_speed,
            )
            assert all(digest(path) == pins[name] for name, path in paths.items())
            write_json(out / "EXECUTION.json", {
                "fixture_decision": "ONE_STEP_SCREEN_PASS" if all(checks.values()) else "REJECTED_ONE_STEP_SCREEN",
                "checks": checks, "terminal": terminal, "endpoint": endpoint, "regional_force": result,
                "relative_force_rms_changes": changes, "end_native_outlets_kg_s_m": outlets,
                "A03_checkpoint_s": predecessor["time_s"], "A03_time_advanced_s": 0,
                "native_file_sha256": {name: digest(out / name) for name in
                    ("initial.cas.h5", "initial.dat.h5", "initial.npz", "endpoint.cas.h5", "endpoint.dat.h5", "endpoint.npz")},
            })
            try:
                export_contours(solver, out)
            except Exception:
                (out / "CONTOUR_EXPORT_ERROR.txt").write_text(traceback.format_exc(), encoding="utf8")
            solver.transcript.stop()
            print(json.dumps({"checks": checks, "relative_force_rms_changes": changes, "terminal": terminal},
                             indent=2, default=lambda value: value.item()))
        except Exception:
            if out.is_dir():
                (out / "ERROR.txt").write_text(traceback.format_exc(), encoding="utf8")
            raise
        finally:
            try:
                if solver is not None:
                    solver.exit()
            finally:
                lock.seek(0)
                msvcrt.locking(lock.fileno(), msvcrt.LK_UNLCK, 1)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("attempt", choices=("NATIVE_01", "NATIVE_02", "NATIVE_03"))
    run(parser.parse_args().attempt)
