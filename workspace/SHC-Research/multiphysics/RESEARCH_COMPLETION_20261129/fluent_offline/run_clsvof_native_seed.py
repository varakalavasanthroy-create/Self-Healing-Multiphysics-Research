"""Test Fluent 26.1 native level-set initialization without advancing time."""
from pathlib import Path
import json
import msvcrt
import traceback

import numpy as np
from scipy.spatial import cKDTree

from run_clsvof_fixture import (
    HERE, ROOT, PHYSICAL_FIELDS, ZERO_LEVEL_SET_FLUX_ADDITIONS, MixedFields,
    digest, immutable_inputs, preflight, pyfluent, selected_controls,
    state_differences, verify_input_pins, write_json,
)

BASE = HERE / "CLSVOF_STATIC_V11_04"
OUT = HERE / "CLSVOF_NATIVE_SEED_V11"
FILES = ("initial.cas.h5", "initial.dat.h5", "initial.npz")
REFERENCE = HERE / "ANALYTIC_LEVEL_SET_REFERENCE.npz"


def registration(target, new):
    distance, order = cKDTree(target).query(new)
    assert distance.max() < 1e-13 and len(np.unique(order)) == len(target) == len(new)
    return order


def physical_equivalence(reference, observed):
    order = registration(reference["xy_m"], observed["xy_m"])
    assert float(reference["time_s"]) == float(observed["time_s"]) == 0
    for field in PHYSICAL_FIELDS[:-1]:
        atol = 1e-12 if field == "pressure_Pa" else 1e-16
        np.testing.assert_allclose(observed[field], reference[field][order], rtol=1e-11, atol=atol)


def run():
    plan, pins = immutable_inputs()
    stop = json.loads((BASE / "STOP_REASON.json").read_text(encoding="utf-8"))
    assert stop["completed_native_steps"] == stop["A03_advanced_s"] == 0
    pins.update({BASE / name: digest(BASE / name) for name in FILES})
    pins[REFERENCE] = digest(REFERENCE)
    receipt = json.loads((BASE / "LEVEL_SET_CONFIG.json").read_text(encoding="utf-8"))
    solver = None
    with (ROOT / "logs/heavy-solver.lock").open("a+b") as lock:
        msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
        try:
            available = preflight()
            OUT.mkdir(exist_ok=False)
            write_json(OUT / "PLAN.json", {
                "purpose": "Call the installed native levelset-auto-init on an unopened fixture copy, with no physical advance.",
                "approved_scope": "Static fixture only, no A03 solution loaded",
                "planned_max_physical_steps": 0,
                "free_ram_bytes": available,
                "pins": {path.relative_to(ROOT).as_posix(): value for path, value in pins.items()},
                "PyFluent_API": "https://fluent.docs.pyansys.com/version/stable/api/solver/tui/solution/initialization/initialization_contents.html",
                "sign_reference": "https://ansyshelp.ansys.com/public/views/secured/corp/v261/en/flu_th/graphics/flu_th_eqn_clsvof_1.svg",
            })
            pyfluent.config.launch_fluent_ip = "127.0.0.1"
            solver = pyfluent.launch_fluent(
                product_version="26.1", dimension=2, precision="double", processor_count=2,
                ui_mode="no_gui", mode="solver", cwd=str(OUT),
                start_timeout=60, cleanup_on_exit=True, start_watchdog=False,
                start_transcript=False, env={"REMOTING_SERVER_ADDRESS": "127.0.0.1"},
            )
            solver.transcript.start(file_name=str(OUT / "native.trn"))
            config = solver.settings
            config.file.read_case_data(file_name=str(BASE / "initial.cas.h5"))
            controls = selected_controls(config)
            assert controls == receipt["controls"]
            changes = state_differences(receipt["boundary"], config.setup.boundary_conditions.get_state())
            assert changes == ZERO_LEVEL_SET_FLUX_ADDITIONS
            assert config.setup.models.multiphase.hybrid_models.coupled_level_set.level_set.get_state()
            fields = MixedFields(solver)
            before, *_ = fields.sample(controls)
            with np.load(BASE / "initial.npz", allow_pickle=False) as stored:
                physical_equivalence(stored, before)
            coordinates = fields.values("SV_CENTROID").reshape(-1, 2)
            initial_phi = fields.values("SV_LSF")
            with np.load(REFERENCE, allow_pickle=False) as ref:
                mapping = registration(ref["cell_centres_m"], coordinates)
                native_convention = -ref["signed_distance_positive_liquid_m"][mapping]
                pure = (ref["native_initial_vof"][mapping] < 1e-8) | (ref["native_initial_vof"][mapping] > 1 - 1e-8)
            near = pure & (np.abs(native_convention) >= 1e-7) & (np.abs(native_convention) <= 3e-6)
            assert near.sum() > 0 and (native_convention[near] > 0).any() and (native_convention[near] < 0).any()
            write_json(OUT / "PRE_SEED.json", {"initial_native_extrema_m": [float(initial_phi.min()), float(initial_phi.max())]})
            solver.tui.solution.initialization.levelset_auto_init()
            after, *_ = fields.sample(controls)
            phi = fields.values("SV_LSF")
            assert phi.shape == initial_phi.shape and np.isfinite(phi).all()
            physical_equivalence(before, after)
            assert controls == selected_controls(config)
            assert config.setup.models.multiphase.hybrid_models.coupled_level_set.level_set.get_state()
            sign_agreement = float(np.mean(np.sign(phi[near]) == np.sign(native_convention[near])))
            success = phi.min() < 0 < phi.max() and sign_agreement >= .95
            np.savez_compressed(OUT / "NATIVE_SEED_READBACK.npz", centroids_m=coordinates,
                                initial_native_m=initial_phi, seeded_native_m=phi, analytic_native_sign_m=native_convention, near=near)
            names = []
            if success:
                config.file.write_case_data(file_name=str(OUT / "seeded.cas.h5"))
                names = ["seeded.cas.h5", "seeded.dat.h5"]
            verify_input_pins(pins)
            write_json(OUT / "SEED_DECISION.json", {
                "status": "SEEDED_STATIC_T0_FIXTURE_ONLY" if success else "REJECTED_NATIVE_SEED",
                "initialized_extrema_m": [float(phi.min()), float(phi.max())],
                "near_interface_sign_agreement": sign_agreement, "near_interface_pure_cells": int(near.sum()),
                "native_physical_time_s": float(after["time_s"]), "A03_advanced_s": 0,
                "preserved_pressure_velocity_phase_fraction": True,
                "completed_physical_steps": 0, "seeded_native_sha256": {name: digest(OUT / name) for name in names},
            })
            solver.transcript.stop()
        except Exception:
            if OUT.is_dir():
                (OUT / "ERROR.txt").write_text(traceback.format_exc(), encoding="utf-8")
                verify_input_pins(pins)
                write_json(OUT / "SEED_DECISION.json", {
                    "status": "NATIVE_SEED_NOT_VERIFIED", "completed_physical_steps": 0, "A03_advanced_s": 0
                })
            raise
        finally:
            try:
                if solver is not None:
                    solver.exit(timeout=15, timeout_force=False)
            finally:
                lock.seek(0)
                msvcrt.locking(lock.fileno(), msvcrt.LK_UNLCK, 1)


if __name__ == "__main__":
    run()
