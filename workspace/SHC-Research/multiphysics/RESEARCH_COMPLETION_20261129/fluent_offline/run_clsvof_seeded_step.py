"""Run at most one guarded matched static Fluent fixture step on a fresh copy."""

import argparse
import hashlib
import json
import msvcrt
from pathlib import Path
import re
import sys
import time
import traceback

import numpy as np
from scipy.spatial import cKDTree


HERE = Path(__file__).resolve().parent
MULTI = HERE.parents[1]
V11 = MULTI / "WORKBENCH_MULTIPHYSICS_CAMPAIGN_v11"
sys.path.insert(0, str(V11))
from run_wall_fixture_v11 import (CONTINUITY_LIMIT, DT, GAP_PRESSURE, LIQUID_BALANCE_LIMIT, MixedFields,
    MOVES, PRESSURE_LIMIT, ROOT, V06, VELOCITY_LIMIT, balance, boundary_quadrature, build, cff_controls,
    export, measure, preflight, pyfluent, route_native_outputs, selected_controls, set_svar, verify_baseline,
    verify_triangle_baseline, write_json)


UPDATE = "Coupled Level Set + VOF with default weighting none"
SOURCE = MOVES / "NATIVE_01"
GEOMETRY = MOVES / "MENISCUS_INITIAL_GEOMETRY.npz"
MESH = MOVES / "CFD01_wall_aligned.msh"
A03_CASE = MULTI / "WORKBENCH_MULTIPHYSICS_CAMPAIGN_v02/FLUENT_PRESSURE_AMG_PROBE/accepted_step_10.cas.h5"
PHYSICAL_FIELDS = ("xy_m", "volume_per_depth_m2", "pressure_Pa", "alpha", "velocity_m_s", "time_s")
REGIONS = ("left_wall", "right_wall", "interior")
RESIDUALS = ("continuity", "x-velocity", "y-velocity")
ZERO_LEVEL_SET_FLUX_ADDITIONS = [
    {"path": f"pressure_outlet/{zone}/phase/mixture/multiphase/backflow_level_set_function_flux",
     "state": "appeared", "observed": {"option": "value", "value": 0.0}}
    for zone in ("crack_exit", "gas_vent")
]


def digest(path):
    output = hashlib.sha256()
    with path.open("rb") as source:
        for block in iter(lambda: source.read(1 << 20), b""):
            output.update(block)
    return output.hexdigest()


def immutable_inputs():
    historical_plan = json.loads((SOURCE / "PLAN.json").read_text(encoding="utf-8"))
    execution = json.loads((SOURCE / "EXECUTION.json").read_text(encoding="utf-8"))
    assert execution["fixture_decision"] == "REJECTED_ONE_STEP_SCREEN"
    pins = {SOURCE / name: sha for name, sha in execution["native_file_sha256"].items()}
    pins[GEOMETRY] = historical_plan["vof_sha256"]
    pins[MESH] = historical_plan["mesh_sha256"]
    for name, sha in historical_plan["A03_hashes"].items():
        pins[MULTI / "WORKBENCH_MULTIPHYSICS_CAMPAIGN_v02" / name] = sha
    verify_input_pins(pins)
    assert DT == historical_plan["time_step_s"] == 1.5e-9
    assert historical_plan["iteration_budget"] == 400
    assert CONTINUITY_LIMIT == historical_plan["continuity_momentum_limit"] == 1e-5
    assert PRESSURE_LIMIT == historical_plan["absolute_relative_pressure_jump_limit"] == .05
    assert LIQUID_BALANCE_LIMIT == historical_plan["liquid_balance_relative_limit"] == .001
    assert VELOCITY_LIMIT == historical_plan["speed_ceiling_m_s"] == .08
    baseline = verify_triangle_baseline()["regions"]
    for region in REGIONS:
        rms = "net_capillary_pressure_N_m3_rms"
        assert np.isclose(baseline[region][rms], historical_plan["baseline_force_regions"][region][rms], rtol=1e-12)
    return historical_plan, pins


def verify_input_pins(pins):
    for path, expected in pins.items():
        if digest(path) != expected:
            raise ValueError(f"Immutable source mismatch: {path.relative_to(ROOT)}")


def check_common_state(old, new, additions, path=()):
    """Accept only new, explicitly named level-set equation settings."""
    if isinstance(old, dict) and isinstance(new, dict):
        if not old.keys() <= new.keys():
            raise ValueError(f"Required setting disappeared at {path}: {old.keys() - new.keys()}")
        for key in old:
            check_common_state(old[key], new[key], additions, (*path, key))
        for key in new.keys() - old.keys():
            if "levelset" not in re.sub(r"[^a-z]", "", key.lower()):
                raise ValueError(f"Unexpected new setting at {(*path, key)}: {new[key]}")
            additions["/".join((*path, key))] = new[key]
    elif old != new:
        raise ValueError(f"Existing setting changed at {path}: {old!r} => {new!r}")


def state_differences(expected, observed, location=()):
    if isinstance(expected, dict) and isinstance(observed, dict):
        result = []
        for key in sorted(expected.keys() | observed.keys()):
            if key not in expected:
                result.append({"path": "/".join((*location, key)), "state": "appeared", "observed": observed[key]})
            elif key not in observed:
                result.append({"path": "/".join((*location, key)), "state": "missing", "expected": expected[key]})
            else:
                result.extend(state_differences(expected[key], observed[key], (*location, key)))
        return result
    if observed == expected:
        return []
    return [{"path": "/".join(location), "state": "changed", "expected": expected, "observed": observed}]


def terminal_readback(transcript):
    """Read residuals by name so a new equation cannot shift the accepted columns."""
    marker = re.search(r"Flow time = ([\de.+-]+)s, time step = (\d+)", transcript, re.I)
    if marker is None:
        raise ValueError("Missing physical timestep marker")
    endpoint = float(marker[1])
    assert abs(endpoint - DT) < 1e-15 and int(marker[2]) == 1
    labels, final_iteration, values = [], None, None
    block = transcript[:marker.start()]
    for line in block.splitlines():
        parts = line.strip().split()
        if parts and parts[0] == "iter" and all(name in parts for name in RESIDUALS):
            labels = parts
        if labels and parts and parts[0].isdecimal():
            positions = [labels.index(name) for name in RESIDUALS]
            if all(index < len(parts) and re.fullmatch(r"[+-]?\d+\.\d+[eE][+-]\d+", parts[index]) for index in positions):
                final_iteration = int(parts[0])
                values = {name: float(parts[index]) for name, index in zip(RESIDUALS, positions)}
    if values is None:
        raise ValueError("Missing a complete iteration row with the frozen residual names")
    converged = bool(re.search(rf"!\s+{final_iteration}\s+solution is converged", block, re.I))
    return {"time_s": endpoint, "step": 1, "last_iteration": final_iteration, "columns": labels,
            "residuals": values, "terminal_converged_marker": converged,
            "passed": converged and max(values.values()) <= CONTINUITY_LIMIT}


def run(plan, pins, attempt):
    OUT = HERE / f"CLSVOF_STATIC_V11_{attempt}"
    solver = None
    steps = 0
    with (ROOT / "logs/heavy-solver.lock").open("a+b") as lock:
        lock.seek(0)
        msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
        try:
            available = preflight()
            OUT.mkdir(exist_ok=False)
            write_json(OUT / "PLAN.json", {
                "scope": "Matched static vent fixture; no A03 solution data are loaded or advanced.",
                "only_independent_change": UPDATE, "solver_release": "26.1", "free_ram_bytes": available,
                "initialization_route": "reopen the static fixture case" if attempt == "01" else
                "replay historical V11 construction from the immutable A03 case only, replacing the mesh before static initialization; no A03 data loaded",
                "runner_sha256": digest(Path(__file__)),
                "allowed_new_boundary_values_for_level_set_equation_only": ZERO_LEVEL_SET_FLUX_ADDITIONS if attempt == "05" else [],
                "baseline_plan": plan,
                "verified_immutable_input_sha256": {path.relative_to(ROOT).as_posix(): sha for path, sha in pins.items()},
            })
            pyfluent.config.launch_fluent_ip = "127.0.0.1"
            solver = pyfluent.launch_fluent(
                product_version="26.1", dimension=2, precision="double", processor_count=2,
                ui_mode="gui" if attempt == "01" else "no_gui", mode="solver", cwd=str(OUT),
                start_timeout=60, cleanup_on_exit=attempt == "05",
                start_watchdog=False, start_transcript=False, env={"REMOTING_SERVER_ADDRESS": "127.0.0.1"},
            )
            transcript = OUT / "native.trn"
            solver.transcript.start(file_name=str(transcript))
            config = solver.settings
            saved = json.loads((V06 / "A03_VOF_EACH_ITERATION_01/BASELINE_SETTINGS.json").read_text(encoding="utf-8"))
            config.file.read_case(file_name=str(SOURCE / "initial.cas.h5"))
            reopened = config.setup.boundary_conditions.get_state()
            write_json(OUT / "REOPENED_V11_NATIVE_BC_COMPARISON.json", {
                "changes_vs_original_pre_solve_baseline": state_differences(saved["boundary"], reopened),
                "same": saved["boundary"] == reopened,
            })
            if attempt != "01":
                config.file.read_case(file_name=str(A03_CASE))
                config.file.replace_mesh(file_name=str(MESH))
            controls = selected_controls(config)
            verify_baseline(controls)
            assert controls == saved["controls"]
            assert controls["spatial_discretization"]["discretization_scheme"]["mp"] == "geo-reconstruct"
            boundary = config.setup.boundary_conditions.get_state()
            difference = state_differences(saved["boundary"], boundary)
            write_json(OUT / "PRE_TOGGLE_BOUNDARY_CHECK.json", {"changes": difference, "frozen_wall_and_boundary": boundary})
            assert not difference, "Existing V11 fixture boundary state does not match the archived setup after reconstruction"
            multiphase = config.setup.models.multiphase
            before = multiphase.get_state()
            assert before["vof_parameters"]["vof_formulation"] == "explicit"
            assert not before["phase_interaction"].get("mass_transfer_list", [])
            assert not before["phase_interaction"]["forces"].get("jump_adhesion", False)
            cls = multiphase.hybrid_models.coupled_level_set
            assert not cls.level_set.get_state()
            cls.level_set.set_state(True)
            assert cls.level_set.get_state() and cls.weighting.get_state() == "none"
            new_controls = selected_controls(config)
            after = multiphase.get_state()
            native_boundary = config.setup.boundary_conditions.get_state()
            boundary_changes = state_differences(boundary, native_boundary)
            write_json(OUT / "LIVE_ACTIVATION_READBACK.json", {
                "multiphase_before": before,
                "multiphase_after": after,
                "same_boundary": boundary == native_boundary,
                "boundary_changes": boundary_changes,
                "numerical_control_changes": state_differences(controls, new_controls),
            })
            additions = {}
            check_common_state(controls, new_controls, additions)
            verify_baseline(new_controls)
            assert after["phase_interaction"] == before["phase_interaction"]
            assert after["vof_parameters"] == before["vof_parameters"]
            expected = ZERO_LEVEL_SET_FLUX_ADDITIONS if attempt == "05" else []
            assert boundary_changes == expected, "Boundary changes exceed the allowed zero-flux defaults for the introduced level-set equation"
            write_json(OUT / "LEVEL_SET_CONFIG.json", {"before": before, "after": after, "controls": new_controls,
                       "boundary": saved["boundary"], "documented_new_equation_settings": additions})

            route_native_outputs(config, OUT)
            config.solution.initialization.standard_initialize()
            reader = MixedFields(solver)
            with np.load(GEOMETRY, allow_pickle=False) as state:
                centroid = reader.values("SV_CENTROID").reshape(-1, 2)
                distance, order = cKDTree(state["centres"]).query(centroid)
                assert distance.max() < 1e-13 and len(np.unique(order)) == len(centroid) == 15029
                assert np.allclose(reader.values("SV_VOLUME"), state["areas"][order], rtol=1e-6, atol=1e-20)
                alpha = state["alpha"][order]
            for domain, fractions in (("phase-2", alpha), ("phase-1", 1 - alpha)):
                variables = solver.fields.solution_variable_info.get_variables_info(zone_names=["fluid"], domain_name=domain).solution_variables
                for name in ("SV_VOF", "SV_VOF_M1"):
                    if name in variables:
                        set_svar(reader, domain, name, fractions)
            set_svar(reader, "mixture", "SV_P", -GAP_PRESSURE * alpha)
            start, _, _, faces0, _ = reader.sample(new_controls)
            with np.load(SOURCE / "initial.npz", allow_pickle=False) as original:
                distances, permutation = cKDTree(original["xy_m"]).query(start["xy_m"])
                assert distances.max() < 1e-13 and len(np.unique(permutation)) == 15029
                assert float(start["time_s"]) == float(original["time_s"]) == 0.0
                for field in PHYSICAL_FIELDS[:-1]:
                    assert np.allclose(start[field], original[field][permutation], rtol=1e-11, atol=1e-12 if field == "pressure_Pa" else 1e-16), field
            solver.tui.solution.initialization.levelset_auto_init()
            seed_start, _, _, new_faces, _ = reader.sample(new_controls)
            order = cKDTree(seed_start["xy_m"]).query(start["xy_m"])[1]
            assert float(seed_start["time_s"]) == float(start["time_s"]) == 0.0
            for field in PHYSICAL_FIELDS[:-1]:
                np.testing.assert_allclose(seed_start[field][order], start[field], rtol=1e-11,
                    atol=1e-12 if field == "pressure_Pa" else 1e-16)
            assert selected_controls(config) == new_controls
            assert config.setup.boundary_conditions.get_state() == native_boundary
            assert multiphase.get_state() == after
            seed_phi = reader.values("SV_LSF")
            with np.load(HERE / "ANALYTIC_LEVEL_SET_REFERENCE.npz", allow_pickle=False) as ref:
                distances, ref_order = cKDTree(ref["cell_centres_m"]).query(centroid)
                assert distances.max() < 1e-13 and len(np.unique(ref_order)) == len(centroid)
                expect = -ref["signed_distance_positive_liquid_m"][ref_order]
            pure = (alpha < 1e-8) | (alpha > 1.0 - 1e-8)
            near = pure & (np.abs(expect) >= 1e-7) & (np.abs(expect) <= 3e-6)
            assert (expect[near] > 0).any() and (expect[near] < 0).any()
            assert np.isfinite(seed_phi).all()
            seed_agreement = float(np.mean(np.sign(seed_phi[near]) == np.sign(expect[near])))
            write_json(OUT / "NATIVE_SEED_DECISION.json", {
                "native_initializer": "solver.tui.solution.initialization.levelset_auto_init()",
                "case_time_s": 0, "regular_fields_preserved": True,
                "native_raw_signed_distance_extrema_m": [float(seed_phi.min()), float(seed_phi.max())],
                "near_interface_pure_cells": int(near.sum()),
                "sign_agreement_with_analytic_gas_positive": seed_agreement,
            })
            assert seed_phi.min() < 0 < seed_phi.max() and seed_agreement >= .95, "Native geometric seed did not pass independent phase sign check"
            start, faces0 = seed_start, new_faces
            if attempt == "05":
                fields = solver.fields.solution_variable_info.get_variables_info(zone_names=["fluid"], domain_name="mixture").solution_variables
                field = "SV_LSF"
                signed_distance = reader.values(field) if field in fields else None
                initialized = signed_distance is not None and np.isfinite(signed_distance).all()
                has_interface = initialized and signed_distance.min() < 0 < signed_distance.max()
                write_json(OUT / "LEVEL_SET_INITIALIZATION_CHECK.json", {
                    "initial_fluid_geometry_pressure_and_velocity_match": True,
                    "readable_signed_distance_field": field in fields,
                    "signed_distance_extrema_m": [float(signed_distance.min()), float(signed_distance.max())] if initialized else None,
                    "native_initial_state_has_both_level_set_signs": bool(has_interface),
                    "method_reference": "ANSYS Fluent Theory Guide 26.1 §14.3.12.1.2 geometric level-set re-initialization",
                })
                assert initialized, "Native level-set readback required for first-step diagnostic"
                np.savez_compressed(OUT / "INITIAL_NATIVE_LEVEL_SET.npz", centroid_m=centroid, signed_distance_m=signed_distance)
            write_json(OUT / "FIRST_STEP_HYPOTHESIS.json", {
                "hypothesis": "A native geometric level-set initialization reproduces the matched interface before a single static fixture timestep.",
                "source": "https://ansyshelp.ansys.com/public/Views/Secured/corp/v252/en/flu_ug/flu_ug_sec_mphase_using_steps_vof.html",
                "initial_level_set_manually_patched": False,
                "native_geometric_seed_used": True,
                "independent_reference_sha256": digest(HERE / "ANALYTIC_LEVEL_SET_REFERENCE.npz"),
                "pass_requires_post_step_native_level_set": True,
                "max_physical_steps": 1,
                "max_iterations": 400,
                "only_static_fixture": True,
                "A03_advancement_allowed": False,
            })
            config.file.write_case_data(file_name=str(OUT / "initial.cas.h5"))
            assert cff_controls(OUT / "initial.cas.h5") == cff_controls(SOURCE / "initial.cas.h5")
            np.savez_compressed(OUT / "initial.npz", **start)
            config.solution.run_calculation.dual_time_iterate(time_step_count=1, max_iter_per_step=400)
            steps = 1
            config.file.write_case_data(file_name=str(OUT / "endpoint.cas.h5"))
            end, outlet, _, faces1, _ = reader.sample(new_controls)
            np.savez_compressed(OUT / "endpoint.npz", **end)
            assert abs(float(end["time_s"]) - DT) < 1e-15
            native_end = reader.values("SV_LSF")
            assert native_end.shape == signed_distance.shape and np.isfinite(native_end).all()
            end_alpha = end["alpha"]
            native_xyz = reader.values("SV_CENTROID").reshape(-1, 2)
            distance, end_order = cKDTree(end["xy_m"]).query(native_xyz)
            assert distance.max() < 1e-13 and len(np.unique(end_order)) == len(native_xyz)
            end_alpha = end_alpha[end_order]
            with np.load(HERE / "ANALYTIC_LEVEL_SET_REFERENCE.npz", allow_pickle=False) as reference:
                ref_distance, ref_order = cKDTree(reference["cell_centres_m"]).query(native_xyz)
                assert ref_distance.max() < 1e-13
                phi_reference = reference["signed_distance_positive_liquid_m"][ref_order]
            has_native_interface = bool(native_end.min() < 0 < native_end.max())
            pure = (end_alpha < 1e-8) | (end_alpha > 1-1e-8)
            signed_agreement = float(np.mean(np.sign(native_end[pure]) == np.sign(phi_reference[pure])))
            near = pure & (np.abs(phi_reference) >= 1e-7) & (np.abs(phi_reference) <= 3e-6)
            assert (phi_reference[near] > 0).any() and (phi_reference[near] < 0).any()
            near_sign_agreement = float(np.mean(-np.sign(native_end[near]) == np.sign(phi_reference[near])))
            np.savez_compressed(OUT / "ENDPOINT_NATIVE_LEVEL_SET.npz", centroid_m=native_xyz,
                                signed_distance_m=native_end, solver_alpha=end_alpha, initial_analytic_m=phi_reference)
            write_json(OUT / "ENDPOINT_LEVEL_SET_CHECK.json", {
                "extrema_m": [float(native_end.min()), float(native_end.max())],
                "both_native_signs": has_native_interface,
                "pure_cell_agreement_positive_liquid": signed_agreement,
                "pure_cell_agreement_negative_liquid": float(np.mean(-np.sign(native_end[pure]) == np.sign(phi_reference[pure]))),
                "pure_cells_compared_to_initial_geometric_reference": int(pure.sum()),
                "near_interface_0p1_to_3um_pure_cells": int(near.sum()),
                "best_convention_near_interface_sign_agreement": near_sign_agreement,
            })
            for _ in range(10):
                try:
                    residual = terminal_readback(transcript.read_text(errors="replace"))
                    break
                except ValueError:
                    time.sleep(.5)
            else:
                raise RuntimeError("Frozen native residuals could not be verified")
            end_measure = measure(end)
            phase_balance, phase_arrays = balance(start, end)
            ports = boundary_quadrature(OUT, faces0, faces1, start, end)
            np.savez_compressed(OUT / "LOCAL_PHASE_RESIDUALS.npz", xy_m=end["xy_m"], **phase_arrays)
            write_json(OUT / "PHASE_FLUX_EVIDENCE.json", {"boundary": ports, "cell_balance": phase_balance,
                       "exact_native_time_integrated_solver_flux_recovered": False})
            recorded = build(OUT / "endpoint", OUT / "endpoint.npz")
            export(OUT, recorded)
            rms = "net_capillary_pressure_N_m3_rms"
            values = {region: recorded[1]["regions"][region][rms] for region in REGIONS}
            original = {region: plan["baseline_force_regions"][region][rms] for region in REGIONS}
            liq = phase_balance["phases"]["liquid"]["quadrature"]["trapezoid"]
            checks = {
                "continuity_and_momentum": bool(residual["passed"]),
                "native_level_set_has_both_signs": has_native_interface,
                "native_near_interface_sign_agreement": near_sign_agreement >= .95,
                "pressure_jump": max(end_measure["absolute_relative_jump_errors"]) <= PRESSURE_LIMIT,
                "absolute_speed_ceiling": end_measure["peak_native_velocity_m_per_s"] <= VELOCITY_LIMIT,
                "global_liquid_inventory": abs(liq["global_net_relative_to_initial_inventory"]) <= LIQUID_BALANCE_LIMIT,
                "lower_left_wall_force_rms": values["left_wall"] < original["left_wall"],
                "lower_right_wall_force_rms": values["right_wall"] < original["right_wall"],
                "interior_force_rms_does_not_increase": values["interior"] <= original["interior"],
                "peak_vent_velocity_does_not_increase": end_measure["peak_vent_velocity_m_per_s"] <= plan["baseline_peak_vent_speed_m_s"],
            }
            verify_input_pins(pins)
            write_json(OUT / "EXECUTION.json", {
                "decision": "STATIC_ONE_STEP_SCREEN_PASS_ONLY" if all(checks.values()) else "REJECTED_STATIC_ONE_STEP_SCREEN",
                "checks": {name: bool(value) for name, value in checks.items()}, "terminal": residual,
                "endpoint": end_measure, "regional_force": recorded[1], "native_outlets_kg_s_m": outlet,
                "A03_advanced_s": 0, "A03_accepted_checkpoint_s": 15e-9,
                "file_sha256": {name: digest(OUT / name) for name in ("initial.cas.h5", "initial.dat.h5", "initial.npz",
                               "endpoint.cas.h5", "endpoint.dat.h5", "endpoint.npz")},
            })
            solver.transcript.stop()
        except Exception:
            if OUT.is_dir():
                (OUT / "ERROR.txt").write_text(traceback.format_exc(), encoding="utf-8")
                write_json(OUT / "STOP_REASON.json", {"classification": "NATIVE_DIAGNOSTIC_INCOMPLETE",
                           "completed_native_steps": steps, "A03_advanced_s": 0})
            raise
        finally:
            try:
                if solver is not None:
                    solver.exit(timeout=15, timeout_force=False)
            finally:
                lock.seek(0)
                msvcrt.locking(lock.fileno(), msvcrt.LK_UNLCK, 1)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("action", choices=("preflight", "one-static-step"))
    cli.add_argument("--attempt", choices=("05",), default="05")
    options = cli.parse_args()
    frozen, input_pins = immutable_inputs()
    if options.action == "preflight":
        print(json.dumps({"pins_verified": len(input_pins), "free_ram_bytes": preflight(), "native_solver_launched": False}))
    else:
        run(frozen, input_pins, options.attempt)
