"""Run controlled initialized-circle experiments through native Fluent 2026 R1."""
import argparse
from copy import deepcopy
import json
import msvcrt
import sys
import time

import numpy as np
from scipy.spatial import cKDTree

from circle_cell_geometry import HERE, ROOT, RADIUS

V04 = HERE.with_name("WORKBENCH_MULTIPHYSICS_CAMPAIGN_v04")
sys.path.insert(0, str(V04))
from fluent_css_restart import (DT, STEM, FieldReader, digest, export_contours,
                                load_inputs, preflight, pyfluent, selected_controls,
                                source_checkpoint, terminal_step, verify_baseline)
from fluent_static_interface import metrics
from fluent_refined_fields import RefinedFields

GEO = HERE / "FLUENT_CIRCLE_INITIALIZATION/circle_cell_fractions.npz"
QUALIFIED = V04 / "A03_STATIC_INTERFACE_02"
CAP = 400
PRESSURE_LIMIT = .05
CONTINUITY_LIMIT = 1e-5
LIQUID_BALANCE_LIMIT = .001


def set_svar(reader, domain, variable, values):
    values = np.asarray(values, dtype=np.float64)
    reader.sv.set_data(variable_name=variable, domain_name=domain, zone_names_to_data={"fluid": values})
    match = float(np.max(abs(reader.values(variable, domain=domain)-values)))
    assert match < 1e-10, (variable, domain, match)
    return match


def initialize(solver, controls, initial_pressure, grid=None):
    calc = solver.settings.solution.initialization
    calc.standard_initialize()
    native = RefinedFields(solver,grid) if grid else FieldReader(solver)
    with np.load(grid/"circle_cell_fractions.npz" if grid else GEO) as geom:
        center = geom["centers"]
        alpha = geom["alpha"]
        centers_native = native.values("SV_CENTROID").reshape(-1,2)
        distance, order = cKDTree(center).query(centers_native)
        assert distance.max() < 1e-13 and len(np.unique(order)) == len(center) == len(centers_native)
        assert np.allclose(native.values("SV_VOLUME"), geom["areas"][order], rtol=1e-6, atol=1e-20)
    listed = {}
    transfers = {}
    for domain, fractions in (("phase-2", alpha[order]), ("phase-1", 1-alpha[order])):
        variables = solver.fields.solution_variable_info.get_variables_info(
            zone_names=["fluid"], domain_name=domain).solution_variables
        listed[domain] = [v for v in variables if "VOF" in v]
        if "SV_VOF" in variables:
            transfers[domain + ":SV_VOF"] = set_svar(native, domain, "SV_VOF", fractions)
        else:
            raise ValueError(f"Native volume fraction unavailable in {domain}")
        # First-order history is synchronized where exposed. A native snapshot
        # and phase inventories are also preserved for independent verification.
        if "SV_VOF_M1" in variables:
            transfers[domain + ":SV_VOF_M1"] = set_svar(native, domain, "SV_VOF_M1", fractions)
    # Recheck current fractions after setting the complementary phase.
    for domain, fractions in (("phase-2", alpha[order]), ("phase-1", 1-alpha[order])):
        assert np.max(abs(native.values("SV_VOF", domain=domain)-fractions)) < 1e-12
    transfers["mixture:SV_P"] = set_svar(native, "mixture", "SV_P", alpha[order]*initial_pressure)
    field, flux, curvature = native.capture(controls)
    assert np.max(abs(field["alpha"]-alpha)) < 1e-12
    return native, field, dict(api="solution_variable_data.set_data", native_zone_cell_count=len(order),
                    max_centroid_match_m=float(distance.max()), exposed_phase_vof_variables=listed,
                    maximum_readback_error=transfers, outlet_flux=flux, initial_curvature=curvature)


def phase_checks(old, field, outlets):
    a0 = float(old["alpha"] @ old["volume_per_depth_m2"])
    a1 = float(field["alpha"] @ field["volume_per_depth_m2"])
    bound_liq = float(sum(row["liquid"] for row in outlets.values()))
    liquid_rho = float(field["constant_phase_densities"][1])
    volume_closure = (a1-a0 + DT*bound_liq/liquid_rho) / a0
    mix = (field["density"]-old["density"])*field["volume_per_depth_m2"]/DT + field["net_mass_flux"]
    phase = (field["alpha"]-old["alpha"])*field["volume_per_depth_m2"]*liquid_rho/DT + field["liquid_net_flux"]
    c = field["phase2_SV_VOF_CURVATURE"]
    mixed = (field["alpha"] > .01) & (field["alpha"] < .99)
    reference = 1 / RADIUS
    abs_c = abs(c[mixed])
    xy = field["xy_m"]
    azimuth = np.rad2deg(np.arctan2(xy[mixed,1], xy[mixed,0]))
    return {
        "liquid_area_initial_m2": a0, "liquid_area_terminal_m2": a1,
        "liquid_conservation_relative_error": volume_closure,
        "mixture_defect_L1_kg_s_per_m": float(abs(mix).sum()), "mixture_defect_net_kg_s_per_m": float(mix.sum()),
        "liquid_defect_L1_kg_s_per_m": float(abs(phase).sum()), "liquid_defect_net_kg_s_per_m": float(phase.sum()),
        "native_curvature": {
            "sample_count": int(mixed.sum()), "reference_magnitude_m_inv": reference,
            "absolute_curvature_percentile_values_m_inv": np.percentile(abs_c, [0, 10, 50, 90, 100]).tolist(),
            "rms_relative_magnitude_error": float(np.sqrt(np.mean((abs_c/reference - 1.)**2))),
            "median_signed_curvature_m_inv": float(np.median(c[mixed])),
            "interface_azimuth_min_max_deg": [float(azimuth.min()), float(azimuth.max())],
        }
    }


def route_native_outputs(settings, folder):
    activity = settings.solution.calculation_activity
    activity.auto_save.root_name = str(folder / "automatic_circle")
    for name in activity.solution_animations.get_object_names():
        activity.solution_animations[name].storage_dir = str(folder)
    for name in settings.solution.monitor.report_files.get_object_names():
        settings.solution.monitor.report_files[name].file_name = str(folder / "diagnostic_monitor.out")


def set_modified_body_force_weighted(settings):
    pressure = settings.solution.methods.spatial_discretization.discretization_scheme["pressure"]
    available = pressure.allowed_values()
    candidates = [item for item in available if "mod" in item.lower()
                  and ("weight" in item.lower() or "bfw" in item.lower())]
    if len(candidates) != 1:
        raise ValueError(f"Unable to identify Modified Body Force Weighted in native choices: {available}")
    pressure.set_state(candidates[0])
    assert pressure.get_state() == candidates[0]
    return {"new_token": candidates[0], "allowed_values": available}


def run_branch(solver, case, folder, balanced, grid=None, level_set=False, mbfw=False):
    sigma, _ = load_inputs()
    jump = sigma / RADIUS
    label = "GEOMETRIC_PRESSURE_JUMP" if balanced else "GEOMETRIC_UNIFORM_PRESSURE"
    folder = folder / label
    folder.mkdir()
    plan = {
        "reference_radius_m": RADIUS, "native_mesh_cells": 15905 if grid else 14981, "expected_jump_Pa": jump,
        "retain_baseline_physics": True, "solver_algorithm_change": (
            "CLSVOF" if level_set else "Modified Body Force Weighted pressure interpolation" if mbfw else "none"),
        "pressure_sample_definition": {
            "liquid": "r < 0.6R and alpha > 0.99", "gas": "1.4R < r < 2R and alpha < 0.01",
            "rule": "difference of native cell-center medians"},
        "endpoint_time_s": DT, "max_iterations": CAP, "pressure_jump_relative_limit": PRESSURE_LIMIT,
        "continuity_limit": CONTINUITY_LIMIT, "parasitic_speed_limit_m_s": .01*sigma/.004,
        "liquid_volume_conservation_relative_limit": LIQUID_BALANCE_LIMIT,
        "volume_fraction_initialization": "Triangle/circle geometric area overlap",
        "initial_pressure": "alpha-weighted continuum pressure jump" if balanced else "uniform",
        "prior_checkpoint_sha256": digest(case),
        "geometry_source_sha256": digest(grid/"circle_cell_fractions.npz" if grid else GEO),
    }
    (folder / "PLAN.json").write_text(json.dumps(plan,indent=2),encoding="utf-8")
    trn = folder / "native.trn"
    solver.transcript.start(file_name=str(trn))
    settings = solver.settings
    settings.file.read_case(file_name=str(case))
    original_controls = selected_controls(settings)
    verify_baseline(original_controls)
    baseline_outlet = settings.setup.boundary_conditions.pressure_outlet.get_state()
    if grid:
        mesh = grid/"A03_circle_local_refinement.msh"
        preparation = json.loads((grid/"MESH_REFINEMENT.json").read_text())
        assert preparation["refined_mesh_sha256"] == digest(mesh)
        settings.file.replace_mesh(file_name=str(mesh))
        settings.mesh.check()
        settings.mesh.quality()
    if level_set:
        cls = settings.setup.models.multiphase.hybrid_models.coupled_level_set
        cls.level_set = True
        assert cls.level_set.get_state() and cls.weighting.get_state() == "none"
        (folder / "LEVEL_SET_CONFIG.json").write_text(json.dumps(cls.get_state(),indent=2),encoding="utf-8")
    expected = deepcopy(original_controls)
    if mbfw:
        switch = set_modified_body_force_weighted(settings)
        expected["spatial_discretization"]["discretization_scheme"]["pressure"] = switch["new_token"]
        (folder / "PRESSURE_INTERPOLATION_SWITCH.json").write_text(
            json.dumps(switch,indent=2),encoding="utf-8")
    controls = selected_controls(settings)
    assert expected == controls
    (folder / "INITIAL_CONTROLS.json").write_text(json.dumps(controls,indent=2),encoding="utf-8")
    converted_outlet = settings.setup.boundary_conditions.pressure_outlet.get_state()
    assert baseline_outlet.keys() == converted_outlet.keys() == {"gas_vent","crack_exit"}
    for name in ("gas_vent","crack_exit"):
        for domain in ("phase-1","phase-2","mixture"):
            original_phase = baseline_outlet[name]["phase"][domain]
            converted_phase = converted_outlet[name]["phase"][domain]
            assert all(converted_phase.get(key) == value for key,value in original_phase.items())
    route_native_outputs(settings, folder)
    native, initial, initialization = initialize(solver, controls, jump if balanced else 0.,grid)
    reference_start = metrics(initial, sigma)
    assert abs(initial["time_s"]) < 1e-15 and reference_start["peak_speed_m_s"] < 1e-12
    assert abs(reference_start["pressure_jump_Pa"] - (jump if balanced else 0.0)) < 1e-8
    assert abs(reference_start["liquid_equivalent_radius_m"]/RADIUS - 1) < 1e-11
    (folder / "INITIALIZATION_RECEIPT.json").write_text(json.dumps(initialization,indent=2),encoding="utf-8")
    settings.file.write_case_data(file_name=str(folder / "circle_initial.cas.h5"))
    np.savez_compressed(folder / "circle_initial.npz", **initial)
    settings.solution.run_calculation.dual_time_iterate(time_step_count=1, max_iter_per_step=CAP)
    final, outlets, curvature = native.capture(controls)
    assert abs(final["time_s"]-DT) < 1e-15
    settings.file.write_case_data(file_name=str(folder / "circle_step01.cas.h5"))
    np.savez_compressed(folder / "circle_step01.npz", **final)
    for _ in range(10):
        try:
            transcript = terminal_step(trn.read_text(errors="replace"), DT, CONTINUITY_LIMIT)
            break
        except ValueError:
            time.sleep(.2)
    else:
        raise ValueError("Could not identify terminal iteration and convergence in the native transcript")
    measurements = metrics(final,sigma)
    phase = phase_checks(initial, final, outlets)
    checks = {
        "terminal_convergence": transcript["passed"],
        "pressure_accuracy": measurements["relative_pressure_difference"] <= PRESSURE_LIMIT,
        "spurious_speed": measurements["peak_speed_m_s"] <= .01*sigma/.004,
        "liquid_conservation": abs(phase["liquid_conservation_relative_error"]) <= LIQUID_BALANCE_LIMIT
    }
    result = {
        "label": label, "initial": reference_start, "terminal": measurements, "native": transcript,
        "same_native_controls_as_v04_circle": controls == json.loads((V04/"A03_ITERATION_PROBE_01/BASELINE_CONTROLS.json").read_text()),
        "phase_and_local_mass_checks": phase, "interface_metadata": curvature, "admission_checks": checks,
        "diagnostic_passed": all(checks.values()), "native_outlets": outlets,
        "artifact_sha256": {name: digest(folder/name) for name in ("circle_initial.cas.h5",
                            "circle_initial.dat.h5", "circle_step01.cas.h5", "circle_step01.dat.h5",
                            "circle_initial.npz", "circle_step01.npz")},
        "interpretation": "One A03-independent planar stationary-circle step on the native mesh"
    }
    (folder / "EXECUTION.json").write_text(json.dumps(result,indent=2,allow_nan=False),encoding="utf-8")
    try:
        export_contours(solver,folder)
    except Exception as trouble:
        (folder / "CONTOUR_EXPORT_ERROR.txt").write_text(repr(trouble),encoding="utf-8")
    solver.transcript.stop()
    return result


def run(attempt, branches, refined=False, level_set=False, mbfw=False, two_screens=False):
    paths, terminal = source_checkpoint()
    case = paths[STEM+".cas.h5"]
    originals = {key: digest(path) for key,path in paths.items()}
    grid = HERE/"FLUENT_CIRCLE_LOCAL_REFINEMENT" if refined else None
    mode = "REFINED" if refined else "GEOMETRY"
    if level_set:
        mode += "_CLSVOF"
    if mbfw:
        mode += "_MBFW"
    folder = HERE / f"A03_CIRCULAR_{mode}_{attempt:02d}"
    screens = [(folder, grid, level_set, mbfw)]
    if two_screens:
        screens.append((HERE / f"A03_CIRCULAR_GEOMETRY_MBFW_{attempt:02d}", None, False, True))
    assert not any(path.exists() for path, *_ in screens)
    with (ROOT / "logs/heavy-solver.lock").open("a+b") as lock:
        lock.seek(0)
        msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
        solver = None
        try:
            ram = preflight()
            folder.mkdir()
            plan = {"active_solver_guard": "logs/heavy-solver.lock",
                    "memory_at_launch_bytes": ram, "prior_terminal_checkpoint_qualification": terminal,
                    "engine": "Fluent 2026 R1 bundled PyFluent, GUI, double precision, 2 processors",
                    "checkpoint_input_sha256": originals}
            (folder / "LAUNCH.json").write_text(json.dumps(plan,indent=2),encoding="utf-8")
            pyfluent.config.launch_fluent_ip = "127.0.0.1"
            solver = pyfluent.launch_fluent(product_version="26.1", dimension=2, precision="double",
                    processor_count=2, ui_mode="gui", mode="solver", cwd=str(folder),
                    start_timeout=60, cleanup_on_exit=False, start_watchdog=False, start_transcript=False,
                    env={"REMOTING_SERVER_ADDRESS": "127.0.0.1"})
            for i, (destination, native_grid, cls, pressure_method) in enumerate(screens):
                if i:
                    destination.mkdir()
                    (destination / "LAUNCH.json").write_text(json.dumps(plan,indent=2),encoding="utf-8")
                try:
                    results = [run_branch(solver, case, destination, name=="balanced",native_grid,cls,pressure_method)
                               for name in branches]
                    assert all(digest(paths[key]) == sha for key, sha in originals.items())
                    v04 = json.loads((QUALIFIED/"EXECUTION.json").read_text())
                    combo = {
                        "baseline_v04": {key: v04[key] for key in ("initial","terminal","native","diagnostic_passed")},
                        "branches": results, "preserved_original_checkpoints": True,
                    }
                    (destination / "CIRCLE_COMPARISON.json").write_text(json.dumps(combo,indent=2,allow_nan=False),encoding="utf-8")
                    print(destination.name, [(r["terminal"]["relative_pressure_difference"],
                          r["diagnostic_passed"]) for r in results],flush=True)
                except Exception as branch_error:
                    (destination / "EXECUTION_ERROR.txt").write_text(repr(branch_error),encoding="utf-8")
                    if not two_screens:
                        raise
                    solver.transcript.stop()
                    print(destination.name, repr(branch_error), flush=True)
        except Exception as trouble:
            if folder.is_dir():
                (folder / "EXECUTION_ERROR.txt").write_text(repr(trouble),encoding="utf-8")
            raise
        finally:
            lock.seek(0)
            msvcrt.locking(lock.fileno(), msvcrt.LK_UNLCK, 1)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--attempt",type=int,default=1)
    parser.add_argument("--branch",choices=("uniform","balanced"),action="append")
    parser.add_argument("--local-refinement",action="store_true")
    parser.add_argument("--sequential-screens",action="store_true",
                        help="Run the refined-mesh and original-mesh pressure screens in one guarded Fluent session.")
    formulation = parser.add_mutually_exclusive_group()
    formulation.add_argument("--level-set",action="store_true")
    formulation.add_argument("--modified-pressure",action="store_true")
    options = parser.parse_args()
    branches = options.branch or (["balanced"] if options.local_refinement or options.level_set or options.modified_pressure
                                   else ["uniform","balanced"])
    if options.sequential_screens:
        assert options.local_refinement and not options.level_set and not options.modified_pressure
    run(options.attempt,branches,options.local_refinement,options.level_set,options.modified_pressure,
        options.sequential_screens)
