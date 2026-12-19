"""Run one predeclared VOF formulation trial from the accepted A03 checkpoint."""
import argparse
import csv
import json
import msvcrt
import sys
import time

import numpy as np
from scipy.spatial import cKDTree

from phase_balance_v06 import HERE, V05, balance, write_json
from parse_native_transport_v06 import implicit_endpoint

sys.path.insert(0, str(V05))
from fluent_circle_v05 import (ROOT, STEM, DT, CONTINUITY_LIMIT, LIQUID_BALANCE_LIMIT,
                              FieldReader, digest, export_contours, preflight, pyfluent,
                              route_native_outputs, selected_controls, source_checkpoint,
                              terminal_step, verify_baseline)
from fluent_a03_pressure_v05 import SOURCE, mass_screens


class PhaseFields(FieldReader):
    """Save the oriented, native Fluent scalar SV_FLUX on each registered face."""
    def sample(self, controls):
        cell, outlet, curvature = self.capture(controls)
        face = {}
        gas = np.zeros(len(cell["alpha"]))
        metadata = {}
        for index, name in ((3, "interior"), (4, "solid_wall"), (6, "gas_vent"), (7, "crack_exit")):
            topo = self.geom[index]
            center = self.points[topo[:, :2]-1].mean(axis=1)
            distance, native_order = cKDTree(center).query(self.values("SV_CENTROID", name).reshape(-1, 2))
            assert distance.max() < 1e-12 and len(np.unique(native_order)) == len(center) == len(native_order)
            order = np.argsort(native_order)
            owner, neighbor = topo[:, 2]-1, topo[:, 3]-1
            interior = neighbor >= 0
            direction = center-self.centres[owner]
            direction[interior] = self.centres[neighbor[interior]]-self.centres[owner[interior]]
            normal = self.values("SV_AREA", name).reshape(-1, 2)[order]
            sign = np.sign((normal*direction).sum(axis=1))
            assert np.all(sign != 0)
            flux, variables = [], {}
            for domain in ("mixture", "phase-1", "phase-2"):
                listed = self.solver.fields.solution_variable_info.get_variables_info(
                    zone_names=[name], domain_name=domain).solution_variables
                variables[domain] = [str(v) for v in listed if "FLUX" in str(v) or "VOF" in str(v)]
                if "SV_FLUX" in listed:
                    flux.append(sign*self.values("SV_FLUX", name, domain)[order])
                elif name == "solid_wall":
                    flux.append(np.zeros(len(owner)))
                else:
                    raise RuntimeError(f"Missing native flux at {name}/{domain}")
            assert np.max(abs(flux[0]-flux[1]-flux[2])) < 1e-12
            if name == "solid_wall":
                assert not any(np.any(val) for val in flux)
            np.add.at(gas, owner, flux[1])
            np.add.at(gas, neighbor[interior], -flux[1][interior])
            metadata[name] = variables
            face[name] = {"coords": center, "owner": owner, "neighbor": neighbor, "native_normal": normal,
                          "orientation": sign, "mixture": flux[0], "gas": flux[1], "liquid": flux[2]}
        assert np.max(abs(cell["net_mass_flux"]-cell["liquid_net_flux"]-gas)) < 1e-12
        cell["gas_net_flux"] = gas
        return cell, outlet, curvature, face, metadata


def boundary_quadrature(folder, start, end, old, new):
    dt = float(new["time_s"]-old["time_s"])
    result = {}
    for name in ("gas_vent", "crack_exit", "solid_wall"):
        a, b = start[name], end[name]
        assert all(np.array_equal(a[k], b[k]) for k in ("coords", "owner", "orientation"))
        areas = np.linalg.norm(a["native_normal"], axis=1)
        phase = {}
        pos = a["owner"]
        with (folder/f"{name}_NATIVE_FACE_FLUX.csv").open("x", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["x_m", "y_m", "owner_cell_1_based", "native_area_per_depth_m", "native_to_outward_sign",
                             "owner_liquid_vol_fraction_start", "owner_liquid_vol_fraction_end",
                             "liquid_start_kg_s_m", "liquid_end_kg_s_m", "liquid_trapezoid_kg_m",
                             "gas_start_kg_s_m", "gas_end_kg_s_m", "gas_trapezoid_kg_m"])
            for i, (x, y) in enumerate(a["coords"]):
                writer.writerow([x, y, pos[i]+1, areas[i], a["orientation"][i], old["alpha"][pos[i]],
                                 new["alpha"][pos[i]], a["liquid"][i], b["liquid"][i],
                                 .5*dt*(a["liquid"][i]+b["liquid"][i]), a["gas"][i], b["gas"][i],
                                 .5*dt*(a["gas"][i]+b["gas"][i])])
        for key in ("gas", "liquid"):
            trap = .5*dt*(a[key]+b[key])
            phase[key] = {"left_kg_m": float(dt*a[key].sum()), "right_kg_m": float(dt*b[key].sum()),
                          "trapezoid_net_kg_m": float(trap.sum()), "trapezoid_L1_faces_kg_m": float(abs(trap).sum()),
                          "trapezoid_inward_kg_m": float(-trap[trap < 0].sum()),
                          "trapezoid_outward_kg_m": float(trap[trap > 0].sum()),
                          "native_nonzero_start_faces": int(np.count_nonzero(a[key])),
                          "native_nonzero_end_faces": int(np.count_nonzero(b[key]))}
        result[name] = phase
    return result


def main(implicit):
    paths, signature = source_checkpoint()
    pins = {name: digest(file) for name, file in paths.items()}
    max_iterations = 400
    folder = HERE/("A03_VOF_IMPLICIT_COMPRESSIVE_02" if implicit else "A03_VOF_EACH_ITERATION_01")
    hypothesis = "Test whether lagged phase fractions contribute to the vent-local failure."
    change = "Update explicit VOF every nonlinear iteration."
    if implicit:
        prior = HERE/"A03_VOF_EACH_ITERATION_01"/"EXECUTION.json"
        explicit = json.loads(prior.read_text(encoding="utf-8"))
        assert not explicit["passed"] and explicit["native"]["residuals"][0] > .1
        change = ("Use implicit VOF with the sharp-interface Compressive face scheme. "
                  "Retain the newly active native phase relaxation factor of 0.5, "
                  "as measured in the preparation-only attempt.")
        hypothesis = ("Explicit geometric reconstruction repeated within nonlinear iterations was unstable. "
                      "Test implicit phase transport with a documented matching face scheme.")
    with (ROOT/"logs/heavy-solver.lock").open("a+b") as lock:
        lock.seek(0)
        msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
        try:
            free_ram = preflight()
            folder.mkdir()
            write_json(folder/"PLAN.json", {
                "native_checkpoint_signature": signature, "source_sha256": pins,
                "only_numerical_change": change, "hypothesis": hypothesis,
                "previous_rejected_trial_sha256": digest(prior) if implicit else None,
                "continuity_and_momentum_limit": CONTINUITY_LIMIT, "dt_s": DT,
                "liquid_inventory_relative_limit": LIQUID_BALANCE_LIMIT, "steps": 1, "max_iterations": max_iterations,
                "guard_available_ram_bytes": free_ram, "cores": 2})
            pyfluent.config.launch_fluent_ip = "127.0.0.1"
            solver = pyfluent.launch_fluent(product_version="26.1", dimension=2, precision="double",
                    processor_count=2, ui_mode="gui", mode="solver", cwd=str(folder), start_timeout=60,
                    cleanup_on_exit=False, start_watchdog=False, start_transcript=False,
                    env={"REMOTING_SERVER_ADDRESS": "127.0.0.1"})
            transcript = folder/"native.trn"
            solver.transcript.start(file_name=str(transcript))
            config = solver.settings
            config.file.read_case_data(file_name=str(paths[STEM+".cas.h5"]))
            calc = config.solution.run_calculation
            controls = selected_controls(config)
            verify_baseline(controls)
            multi = config.setup.models.multiphase
            all_phase = multi.get_state()
            sources = {"mass_transfer_list": all_phase["phase_interaction"].get("mass_transfer_list", []),
                       "cell_zone_fluid_settings": config.setup.cell_zone_conditions.fluid.get_state()}
            boundary = config.setup.boundary_conditions.get_state()
            expert = multi.advanced_formulation.explicit_expert_options
            write_json(folder/"BASELINE_SETTINGS.json", {"release": str(solver.get_fluent_version()),
                       "controls": controls, "multiphase": all_phase, "sources": sources, "boundary": boundary,
                       "explicit_expert_options": expert.get_state()})
            assert not sources["mass_transfer_list"]
            assert all(not state.get("sources", {}).get("enable", False)
                       for state in sources["cell_zone_fluid_settings"].values())
            assert str(multi.vof_parameters.vof_formulation.get_state()).lower() == "explicit"
            reader = PhaseFields(solver)
            old, _, _, faces0, metadata0 = reader.sample(controls)
            assert abs(float(old["time_s"])-15e-9) < 1e-15
            with np.load(SOURCE/"baseline.npz") as historical:
                assert all(np.array_equal(old[k], historical[k]) for k in ("xy_m", "alpha", "pressure_Pa", "velocity_m_s"))
            np.savez_compressed(folder/"BASELINE_FIELDS.npz", **old)
            if expert.solve_vof_every_iter.get_state():
                write_json(folder/"EXECUTION.json", {"status": "BLOCKED_SETTING_ALREADY_ACTIVE",
                           "last_qualified_time_s": 15e-9, "native_steps": 0})
                return
            route_native_outputs(config, folder)
            if implicit:
                multi.vof_parameters.vof_formulation.set_state("implicit")
                schemes = config.solution.methods.spatial_discretization.discretization_scheme
                schemes.set_state({**controls["spatial_discretization"]["discretization_scheme"], "mp": "compressive"})
                trial = multi.get_state()
                assert trial["vof_parameters"]["vof_formulation"] == "implicit"
                assert trial["vof_parameters"]["interface_modeling_options"] == all_phase["vof_parameters"]["interface_modeling_options"]
                assert trial["phase_interaction"] == all_phase["phase_interaction"]
                altered = selected_controls(config)
                expected_spatial = {**controls["spatial_discretization"],
                                    "discretization_scheme": {**controls["spatial_discretization"]["discretization_scheme"],
                                                              "mp": "compressive"}}
                expected_relaxation = {**controls["under_relaxation"], "mp": .5}
                assert altered == {**controls, "spatial_discretization": expected_spatial,
                                   "under_relaxation": expected_relaxation}, {
                    key: (controls[key], altered[key]) for key in controls if controls[key] != altered[key]}
                unadvanced, _, _, _, _ = reader.sample(controls)
                assert all(np.array_equal(unadvanced[key], old[key])
                           for key in ("time_s", "xy_m", "volume_per_depth_m2", "alpha", "pressure_Pa", "velocity_m_s"))
            else:
                expert.solve_vof_every_iter.set_state(True)
                assert expert.solve_vof_every_iter.get_state()
                expected = all_phase["advanced_formulation"]["explicit_expert_options"]
                expected["solve_vof_every_iter"] = True
                assert multi.get_state() == all_phase
                assert selected_controls(config) == controls
            assert config.setup.boundary_conditions.get_state() == boundary
            write_json(folder/"TRIAL_SETTINGS.json", {"multiphase": multi.get_state(),
                       "controls": selected_controls(config)})
            calc.dual_time_iterate(time_step_count=1, max_iter_per_step=max_iterations)
            for _ in range(12):
                try:
                    parse = implicit_endpoint if implicit else terminal_step
                    native = parse(transcript.read_text(errors="replace"), 15e-9 + DT, CONTINUITY_LIMIT)
                    break
                except ValueError:
                    time.sleep(.5)
            else:
                raise RuntimeError("No complete native terminal transcript")
            current, outlets, curvature, faces1, metadata1 = reader.sample(controls)
            assert abs(float(current["time_s"])-native["time_s"]) < 1e-15
            local = mass_screens(old, current, outlets)
            previous_trial = json.loads((SOURCE/"EXECUTION.json").read_text())["steps"][0]["outlets"]
            with np.load(SOURCE/"baseline.npz") as l, np.load(SOURCE/"step_11_failed.npz") as r:
                reference = mass_screens(l, r, previous_trial)["vent_band_l1_mixture_mass_defect_kg_s_per_m"]
            regional = local["vent_band_l1_mixture_mass_defect_kg_s_per_m"] < reference
            passed = bool(native["passed"] and abs(local["liquid_inventory_error_relative"]) <= LIQUID_BALANCE_LIMIT
                          and regional and np.isfinite(current["pressure_Pa"]).all()
                          and np.isfinite(current["velocity_m_s"]).all())
            stem = f"step_11_{'accepted' if passed else 'failed'}"
            config.file.write_case_data(file_name=str(folder/(stem+".cas.h5")))
            np.savez_compressed(folder/(stem+".npz"), **current)
            quadrature, residuals = balance(old, current)
            boundary_balance = boundary_quadrature(folder, faces0, faces1, old, current)
            for phase, info in quadrature["phases"].items():
                chosen = info["inventory_change_kg_m"] + sum(
                    values[phase]["trapezoid_net_kg_m"] for values in boundary_balance.values())
                assert abs(chosen-info["quadrature"]["trapezoid"]["global_net_kg_m"]) < 1e-21
            np.savez_compressed(folder/"LOCAL_PHASE_BALANCE.npz", xy_m=current["xy_m"], **residuals)
            write_json(folder/"PHASE_FLUX_EVIDENCE.json", {
                "native_origin": "Native face SV_FLUX separately requested from each phase and mixture, matched to mesh centroids and outward normals.",
                "time_quadrature": "Trapezoid from two outer-step samples, with endpoint rules for sensitivity. Internal explicit-advection flux integral not observed.",
                "boundary_flux": boundary_balance, "phase_balances": quadrature,
                "native_phase_flux_metadata_before": metadata0, "native_phase_flux_metadata_after": metadata1})
            assert all(digest(path) == pins[name] for name, path in paths.items())
            write_json(folder/"EXECUTION.json", {"native": native, "passed": passed, "source_unchanged": True,
                      "last_qualified_time_s": native["time_s"] if passed else 15e-9,
                      "local_mixture_metrics": local, "vent_defect_comparison_kg_s_m": reference,
                      "vent_defect_reduced": regional, "native_curvature": curvature,
                      "native_output_sha256": {suffix: digest(folder/(stem+suffix))
                                              for suffix in (".cas.h5", ".dat.h5", ".npz")}})
            try:
                export_contours(solver, folder)
            except Exception as exc:
                (folder/"NATIVE_CONTOUR_ERROR.txt").write_text(repr(exc), encoding="utf-8")
            solver.transcript.stop()
            print(json.dumps({"terminal": native, "qualified": passed, "vent_reduced": regional}))
        except Exception as exc:
            if folder.exists():
                (folder/"EXECUTION_ERROR.txt").write_text(repr(exc), encoding="utf-8")
            raise
        finally:
            lock.seek(0)
            msvcrt.locking(lock.fileno(), msvcrt.LK_UNLCK, 1)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--implicit", action="store_true")
    main(parser.parse_args().implicit)
