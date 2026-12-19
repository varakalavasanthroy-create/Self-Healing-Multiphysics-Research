"""Guarded, bounded CSS restart probe from the qualified A03 15 ns state."""
import argparse
import json
import msvcrt
from pathlib import Path
import re
import sys
import time

import numpy as np
from scipy.spatial import cKDTree

from fluent_interface_audit import ROOT, HERE, V03, MESH, digest, load_inputs

V02 = HERE.with_name("WORKBENCH_MULTIPHYSICS_CAMPAIGN_v02")
sys.path[:0] = [str(V03), str(V02)]
from fluent_a03 import parse_faces
from fluent_native_phase import pyfluent
from fluent_pressure_probe import preflight
from fluent_step_acceptance import terminal_step

INITIAL = 15e-9
DT = 1.5e-9
LIMIT = 400
STEPS = 2
CONTINUITY_LIMIT = 1e-5
LIQUID_BALANCE_SCREEN = .001
STEM = "FLUENT_PRESSURE_AMG_PROBE/accepted_step_10"


def source_checkpoint():
    receipt = json.loads((V03 / "CFD_STEP_ADMISSION.json").read_text())
    assert receipt["last_qualified_time_s"] == INITIAL and receipt["v02_main"][0]["qualified_chain"]
    native = V02 / "FLUENT_PRESSURE_AMG_PROBE/probe_native.trn"
    proof = terminal_step(native.read_text(errors="replace"), INITIAL, CONTINUITY_LIMIT)
    assert proof["passed"] and proof["step"] == 10
    expected = json.loads((V02 / "FLUENT_OUTLET_READBACK_02/OUTLET_READBACK_RESULT.json").read_text())["source_sha256"]
    paths = {f"{STEM}.{ext}.h5": V02 / f"{STEM}.{ext}.h5" for ext in ("cas", "dat")}
    assert all(digest(p) == expected[n] for n, p in paths.items())
    return paths, proof


def selected_controls(config):
    methods = config.solution.methods
    advanced = config.solution.controls.advanced
    phase = config.setup.models.multiphase
    calc = config.solution.run_calculation
    forces = phase.phase_interaction.forces
    wall = config.setup.boundary_conditions.wall["solid_wall"]
    sigma = forces.surface_tension[0]
    angle = wall.phase["mixture"].multiphase.contact_angles["phase-2-phase-1"]
    fluids = {}
    for identity in ("phase-1", "phase-2"):
        phase_material = phase.phases[identity].material.get_state()
        native_mat = config.setup.materials.fluid[phase_material]
        fluids[identity] = {
            "name": phase_material, "density": native_mat.density.get_state(),
            "viscosity": native_mat.viscosity.get_state(),
        }
    return {
        "surface_tension_method": forces.surface_tension_model_type.get_state(),
        "surface_tension_on": forces.surface_tension_model.get_state(),
        "wall_adhesion": forces.wall_adhesion.get_state(),
        "surface_tension_coefficient_method": sigma.ppt_methods.get_state(),
        "surface_tension_coefficient": sigma.ppt_constant.get_state(),
        "contact_angle": angle.value.get_state(),
        "contact_angle_method": angle.option.get_state(),
        "fluid_materials": fluids,
        "multiphase_model": phase.model.get_state(),
        "dt_s": calc.parameters.time_step_size.get_state(),
        "spatial_discretization": methods.spatial_discretization.get_state(),
        "transient_formulation": methods.transient_formulation.get_state(),
        "p_v_coupling": methods.p_v_coupling.get_state(),
        "implicit_body_force": methods.expert.implicit_bodyforce_treatment.get_state(),
        "pressure_amg": advanced.multi_grid.mg_controls["pressure"].get_state(),
        "under_relaxation": config.solution.controls.under_relaxation.get_state(),
        "thresholds": {p: config.solution.monitor.residual.equations[p].absolute_criteria.get_state()
                       for p in ("continuity", "x-velocity", "y-velocity")},
    }


def verify_baseline(values):
    sigma, theta = load_inputs()
    assert values["multiphase_model"] == "vof"
    assert values["surface_tension_method"] == "Continuum Surface Force"
    assert values["surface_tension_on"] and values["wall_adhesion"]
    assert values["surface_tension_coefficient_method"] == "constant"
    assert abs(values["surface_tension_coefficient"] - sigma) < 1e-13
    assert abs(values["contact_angle"] - theta) < 1e-12
    assert abs(values["dt_s"] - DT) < 1e-15
    assert values["transient_formulation"] == "unsteady-1st-order"
    assert values["p_v_coupling"]["flow_scheme"] == "PISO"
    assert int(values["p_v_coupling"]["neighbor_correction_itr_count"]) == 1
    assert values["implicit_body_force"]
    assert float(values["pressure_amg"]["termination_criteria"]) == .001
    assert all(float(val) == CONTINUITY_LIMIT for val in values["thresholds"].values())


class FieldReader:
    def __init__(self, solver):
        self.solver = solver
        mesh = np.load(MESH)
        self.points, self.centres = mesh["points"], mesh["centres"]
        self.geom = parse_faces(MESH.parent / "CFD01_fluent.msh")
        self.sv = solver.fields.solution_variable_data

    def values(self, name, zone="fluid", domain="mixture"):
        return np.asarray(self.sv.get_data(variable_name=name, zone_names=[zone], domain_name=domain)[zone])

    def capture(self, controls):
        co = self.values("SV_CENTROID").reshape(-1, 2)
        dist, reverse = cKDTree(self.centres).query(co)
        assert dist.max() < 1e-12 and len(np.unique(reverse)) == len(self.centres) == 14981
        registration = np.argsort(reverse)
        volume = self.values("SV_VOLUME")[registration]
        alpha = self.values("SV_VOF", domain="phase-2")[registration]
        assert np.isfinite(alpha).all() and (alpha >= -1e-8).all() and (alpha <= 1 + 1e-8).all()
        p = self.values("SV_P")[registration]
        velocity = np.column_stack((self.values("SV_U")[registration], self.values("SV_V")[registration]))
        density_settings = [controls["fluid_materials"][phase]["density"] for phase in ["phase-1", "phase-2"]]
        assert all(v.get("option") in ("constant", "value") for v in density_settings)
        d_gas, d_liquid = [float(v["value"]) for v in density_settings]
        density = d_gas + (d_liquid-d_gas)*alpha
        settings = self.solver.settings
        walls = settings.setup.boundary_conditions.wall.get_object_names()
        assert walls == ["solid_wall"]
        mixture, liquid, boundary = np.zeros(len(co)), np.zeros(len(co)), np.zeros(len(co), dtype=np.int32)
        boundary_totals = {}

        for index, name in ((3, "interior"), (6, "gas_vent"), (7, "crack_exit")):
            geometry = self.geom[index]
            mids = self.points[geometry[:, :2]-1].mean(axis=1)
            native_xy = self.values("SV_CENTROID", name).reshape(-1, 2)
            d, ids = cKDTree(mids).query(native_xy)
            assert d.max() < 1e-12 and len(np.unique(ids)) == len(mids) == len(ids)
            order = np.argsort(ids)
            owner = geometry[:, 2]-1
            neighbor = geometry[:, 3]-1
            assert (owner >= 0).all()
            normal = self.values("SV_AREA", name).reshape(-1, 2)[order]
            interior = neighbor >= 0
            direction = mids - self.centres[owner]
            direction[interior] = self.centres[neighbor[interior]] - self.centres[owner[interior]]
            orient = np.sign((normal * direction).sum(axis=1))
            assert np.all(orient != 0)
            f_mix = orient * self.values("SV_FLUX", name)[order]
            f_l = orient * self.values("SV_FLUX", name, "phase-2")[order]
            f_g = orient * self.values("SV_FLUX", name, "phase-1")[order]
            assert float(abs(f_mix-f_l-f_g).max()) < 1e-12
            np.add.at(mixture, owner, f_mix)
            np.add.at(liquid, owner, f_l)
            np.add.at(mixture, neighbor[interior], -f_mix[interior])
            np.add.at(liquid, neighbor[interior], -f_l[interior])
            if index != 3:
                boundary[owner] = index
                boundary_totals[name] = {"mixture": float(f_mix.sum()), "liquid": float(f_l.sum()),
                                         "gas": float(f_g.sum())}

        curv_fields = {}
        exported_curvature = {}
        for domain in ("mixture", "phase-1", "phase-2"):
            names = self.solver.fields.solution_variable_info.get_variables_info(
                zone_names=["fluid"], domain_name=domain).solution_variables
            curv_fields[domain] = [str(name) for name in names if re.search("CURV|KAPPA", str(name), re.I)]
            for name in curv_fields[domain]:
                data = self.values(name, domain=domain)
                if data.shape == alpha.shape and np.isfinite(data).all():
                    exported_curvature[domain.replace("-", "") + "_" + name] = data[registration]
        return {
            "time_s": float(settings.solution.run_calculation.transient_controls.flow_time.get_state()),
            "xy_m": self.centres, "volume_per_depth_m2": volume, "alpha": alpha,
            "pressure_Pa": p, "velocity_m_s": velocity, "density": density,
            "constant_phase_densities": np.array([d_gas, d_liquid]),
            "net_mass_flux": mixture, "liquid_net_flux": liquid, "outlet_zone": boundary,
            **exported_curvature,
        }, boundary_totals, curv_fields


def balance(old, field, outlets):
    v_o, v = old["volume_per_depth_m2"], field["volume_per_depth_m2"]
    assert np.array_equal(v_o, v)
    interval = field["time_s"] - old["time_s"]
    assert abs(interval - DT) < 1e-15
    liquid_density = field["constant_phase_densities"][1]
    alpha_o, alpha = old["alpha"], field["alpha"]
    liquid_before = float(alpha_o @ v_o)
    liquid_after = float(alpha @ v)
    liquid_boundary = sum(p["liquid"] for p in outlets.values())
    liquid_err = (liquid_after-liquid_before + interval*liquid_boundary/liquid_density) / liquid_before
    mix = v*(field["density"]-old["density"])/interval + field["net_mass_flux"]
    close = (alpha > 1e-8) & (alpha < 1-1e-8)
    coords = field["xy_m"]
    nearby = cKDTree(coords[close]).query(coords)[0] < 2e-6 if np.any(close) else np.zeros(len(coords), bool)
    l1 = float(abs(mix).sum())
    return dict(liquid_inventory_closure_relative=liquid_err, max_speed_m_s=float(
                    np.linalg.norm(field["velocity_m_s"], axis=1).max()),
                reconstructed_mixture_L1_kg_s_per_m=l1,
                reconstructed_mixture_net_kg_s_per_m=float(mix.sum()),
                defect_fraction_within_2um_of_mixed_alpha=float(abs(mix)[nearby].sum()/l1) if l1 else 0.0,
                liquid_volume_per_depth_m2=liquid_after, liquid_boundary_kg_s_per_m=liquid_boundary,
                passed=abs(liquid_err) <= LIQUID_BALANCE_SCREEN)


def export_contours(solver, where):
    settings = solver.settings.results.graphics
    settings.views.restore_view(view_name="front")
    for label, quantity in (("liquid_volume_fraction", "phase-2-vof"), ("pressure", "pressure"),
                            ("velocity", "velocity-magnitude")):
        plot = settings.contour.create(name="v04_"+label)
        plot.field = quantity
        plot.surfaces_list = []
        plot.filled = True
        plot.node_values = False
        plot.display()
        settings.views.auto_scale()
        solver.tui.display.save_picture(str(where / (label+".png")))


def run(attempt, iteration_diagnostic=False):
    paths, proof = source_checkpoint()
    checkpoint_pins = {n: digest(p) for n, p in paths.items()}
    baseline_outputs = {n: digest(p) for n, p in paths.items()}
    diagnostic = "ITERATION" if iteration_diagnostic else "CSS"
    max_iterations = 2400 if iteration_diagnostic else LIMIT
    change = ("Raise the nonlinear iteration cap from 400 to 2400"
              if iteration_diagnostic else "Continuum Surface Force to Continuum Surface Stress")
    run_folder = HERE / f"A03_{diagnostic}_PROBE_{attempt:02d}"
    trn = run_folder / "native.trn"
    solver = None
    with (ROOT / "logs/heavy-solver.lock").open("a+b") as guard:
        guard.seek(0)
        msvcrt.locking(guard.fileno(), msvcrt.LK_NBLCK, 1)
        try:
            free_ram = preflight()
            run_folder.mkdir()
            plan = {"qualified_predecessor": proof, "input_sha256": checkpoint_pins,
                    "dt_s": DT, "max_steps": STEPS, "max_iterations": max_iterations,
                    "continuity_limit": CONTINUITY_LIMIT, "liquid_balance_screen": LIQUID_BALANCE_SCREEN,
                    "min_available_ram_bytes_at_launch": free_ram, "processes": 2,
                    "only_numerical_change": change,
                    "method_reference": "https://ansyshelp.ansys.com/public/views/secured/corp/v261/en/flu_th/flu_th_vof_surf_tens.html"}
            (run_folder / "PLAN.json").write_text(json.dumps(plan, indent=2)+"\n")
            pyfluent.config.launch_fluent_ip = "127.0.0.1"
            solver = pyfluent.launch_fluent(product_version="26.1", dimension=2, precision="double",
                    processor_count=2, ui_mode="gui", mode="solver", cwd=str(run_folder),
                    start_timeout=60, cleanup_on_exit=False, start_watchdog=False, start_transcript=False,
                    env={"REMOTING_SERVER_ADDRESS": "127.0.0.1"})
            solver.transcript.start(file_name=str(trn))
            config = solver.settings
            config.file.read_case_data(file_name=str(paths[f"{STEM}.cas.h5"]))
            (run_folder / "NATIVE_RELEASE.txt").write_text(str(solver.get_fluent_version())+"\n")
            calc = config.solution.run_calculation
            assert abs(calc.transient_controls.flow_time.get_state() - INITIAL) < 1e-15
            before = selected_controls(config)
            (run_folder / "BASELINE_CONTROLS.json").write_text(json.dumps(before, indent=2)+"\n")
            verify_baseline(before)
            fields = FieldReader(solver)
            predecessor, outlet_previous, curv = fields.capture(before)
            np.savez_compressed(run_folder / "baseline.npz", **predecessor)
            (run_folder / "BASELINE_FLUX.json").write_text(json.dumps(
                dict(outlets=outlet_previous, active_svar_curvature=curv), indent=2)+"\n")
            try:
                info = solver.fields.field_info.get_scalar_fields_info()
                curv_fields = {name: value for name, value in info.items() if "curv" in str(value).lower()}
                (run_folder / "SCALAR_CURVATURE_METADATA.json").write_text(
                    json.dumps(curv_fields, indent=2, default=str)+"\n")
            except (AttributeError, RuntimeError) as exc:
                (run_folder / "SCALAR_CURVATURE_METADATA.txt").write_text(repr(exc)+"\n")
            force = config.setup.models.multiphase.phase_interaction.forces
            if not iteration_diagnostic:
                force.surface_tension_model_type = "Continuum Surface Stress"
            after = selected_controls(config)
            (run_folder / "TRIAL_CONTROLS.json").write_text(json.dumps(after, indent=2)+"\n")
            expected = {**before, "surface_tension_method": "Continuum Surface Stress"}
            assert after == (before if iteration_diagnostic else expected), (
                "This solver build changed more than the permitted surface-tension setting.",
                {key: (before[key], after[key]) for key in before if before[key] != after[key]})

            act = config.solution.calculation_activity
            act.auto_save.root_name = str(run_folder / "automatic_guarded")
            if "capsule_release_native" in act.solution_animations.get_object_names():
                act.solution_animations["capsule_release_native"].storage_dir = str(run_folder)
            for name in config.solution.monitor.report_files.get_object_names():
                safe = re.sub(r"[^A-Za-z0-9_-]", "_", name)
                config.solution.monitor.report_files[name].file_name = str(run_folder / (safe+".out"))

            steps, last = [], INITIAL
            for j in range(1, STEPS+1):
                calc.dual_time_iterate(time_step_count=1, max_iter_per_step=max_iterations)
                endpoint = INITIAL+j*DT
                for _ in range(8):
                    try:
                        native = terminal_step(trn.read_text(errors="replace"), endpoint, CONTINUITY_LIMIT)
                        break
                    except ValueError:
                        time.sleep(.5)
                else:
                    raise RuntimeError("Native terminal-step transcript was not flushed")
                field, outlet, native_curv = fields.capture(after)
                check = balance(predecessor, field, outlet)
                passed = bool(native["passed"] and check["passed"])
                assert abs(field["time_s"] - endpoint) < 1e-15
                label = f"step_{native['step']:02d}_{'accepted' if passed else 'failed'}"
                file = run_folder / (label+".cas.h5")
                config.file.write_case_data(file_name=str(file))
                np.savez_compressed(run_folder / (label+".npz"), **field)
                steps.append({"native": native, "balance_screen": check, "outlets": outlet,
                              "native_curvature_fields": native_curv, "qualified_chain": passed,
                              "case_sha256": digest(file),
                              "data_sha256": digest(run_folder / (label+".dat.h5"))})
                if passed:
                    last = endpoint
                else:
                    break
                predecessor = field
            assert all(digest(p) == baseline_outputs[n] for n, p in paths.items())
            (run_folder / "EXECUTION.json").write_text(json.dumps({
                 "mode": "independent prescribed-opening CFD numerical diagnostic",
                 "last_qualified_time_s": last, "steps": steps, "mesh_convergence": "NOT_TESTED",
                 "timestep_convergence": "NOT_TESTED", "source_unchanged": True,
             }, indent=2, allow_nan=False, default=lambda value: value.item())+"\n")
            try:
                export_contours(solver, run_folder)
            except Exception as exc:
                (run_folder / "NATIVE_CONTOUR_ERROR.txt").write_text(repr(exc))
            print([(r["native"]["time_s"], r["native"]["residuals"][0],
                    r["qualified_chain"]) for r in steps], flush=True)
        except Exception as exc:
            if run_folder.exists():
                (run_folder / "EXECUTION_ERROR.txt").write_text(repr(exc)+"\n")
            raise
        finally:
            guard.seek(0)
            msvcrt.locking(guard.fileno(), msvcrt.LK_UNLCK, 1)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--attempt", type=int, default=1)
    parser.add_argument("--iteration-diagnostic", action="store_true")
    options = parser.parse_args()
    run(options.attempt, options.iteration_diagnostic)
