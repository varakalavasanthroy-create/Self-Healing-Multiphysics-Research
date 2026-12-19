"""Recover a saved failed implicit VOF endpoint in a read-only Fluent post session."""
import json
import msvcrt
import re

import numpy as np

from fluent_a03_v06 import (HERE, ROOT, PhaseFields, SOURCE, balance, boundary_quadrature,
                            digest, export_contours, mass_screens, preflight, pyfluent,
                            selected_controls, source_checkpoint, write_json)


def implicit_endpoint(transcript):
    marker = re.search(r"Flow time =\s*1\.65e-08s, time step =\s*11", transcript)
    assert marker
    block = transcript[:marker.start()]
    assert re.search(r"iter\s+continuity\s+x-velocity\s+y-velocity\s+vf-phase-2", block)
    sci = r"(\d\.\d+e[+-]\d+)"
    rows = re.findall(r"^\s*(\d+)\s+"+r"\s+".join([sci]*4)+r"\s+\d+:\d+:\d+\s+(\d+)\s*$",
                      block,re.M|re.I)
    iteration, *residuals, remaining = rows[-1]
    assert iteration == "996" and remaining == "0" and int(iteration)-int(rows[0][0]) in (399,400)
    assert not re.search(rf"!\s+{iteration}\s+solution is converged", block)
    residuals = list(map(float, residuals))
    assert residuals[0] > 1e-5
    return {"step": 11, "time_s": 16.5e-9, "last_iteration": int(iteration),
            "iteration_delta": 400, "residual_names": ["continuity","x-velocity","y-velocity","vf-phase-2"],
            "residuals": residuals, "terminal_converged_marker": False, "passed": False}


def main():
    folder = HERE/"A03_VOF_IMPLICIT_COMPRESSIVE_02"
    # Parse the section before the GUI save, with no reread-generated iteration table.
    native = implicit_endpoint((folder/"native.trn").read_text(errors="replace"))
    paths, checkpoint = source_checkpoint()
    pins = {key:digest(path) for key,path in paths.items()}
    assert checkpoint["passed"] and pins == json.loads((folder/"PLAN.json").read_text())["source_sha256"]
    saved = folder/"step_11_failed.cas.h5"
    data = folder/"step_11_failed.dat.h5"
    originals = {path:digest(path) for path in (saved,data)}
    post = folder/"READBACK"
    with (ROOT/"logs/heavy-solver.lock").open("a+b") as guard:
        guard.seek(0)
        msvcrt.locking(guard.fileno(), msvcrt.LK_NBLCK, 1)
        try:
            ram = preflight()
            post.mkdir()
            pyfluent.config.launch_fluent_ip = "127.0.0.1"
            solver = pyfluent.launch_fluent(product_version="26.1", dimension=2, precision="double",
                    processor_count=2, ui_mode="gui", mode="solver", cwd=str(post),
                    additional_arguments="-post", start_timeout=60, cleanup_on_exit=False,
                    start_watchdog=False, start_transcript=False,
                    env={"REMOTING_SERVER_ADDRESS": "127.0.0.1"})
            solver.transcript.start(file_name=str(post/"native_readback.trn"))
            config = solver.settings
            config.file.read_case_data(file_name=str(paths[next(key for key in paths if key.endswith(".cas.h5"))]))
            a = selected_controls(config)
            old, _, _, faces0, metadata0 = PhaseFields(solver).sample(a)
            with np.load(folder/"BASELINE_FIELDS.npz") as original:
                assert all(np.array_equal(old[k], original[k]) for k in original.files)
            config.file.read_case_data(file_name=str(saved))
            b = selected_controls(config)
            assert b == json.loads((folder/"TRIAL_SETTINGS.json").read_text())["controls"]
            assert config.setup.models.multiphase.vof_parameters.vof_formulation.get_state() == "implicit"
            current, outlets, curvature, faces1, metadata1 = PhaseFields(solver).sample(b)
            assert abs(float(current["time_s"])-native["time_s"]) < 1e-15
            local = mass_screens(old,current,outlets)
            ref_out = json.loads((SOURCE/"EXECUTION.json").read_text())["steps"][0]["outlets"]
            with np.load(SOURCE/"baseline.npz") as l, np.load(SOURCE/"step_11_failed.npz") as r:
                reference = mass_screens(l,r,ref_out)["vent_band_l1_mixture_mass_defect_kg_s_per_m"]
            np.savez_compressed(folder/"step_11_failed.npz", **current)
            quadrature, residuals = balance(old,current)
            boundary = boundary_quadrature(folder,faces0,faces1,old,current)
            for phase, info in quadrature["phases"].items():
                chosen = info["inventory_change_kg_m"]+sum(
                    value[phase]["trapezoid_net_kg_m"] for value in boundary.values())
                assert abs(chosen-info["quadrature"]["trapezoid"]["global_net_kg_m"]) < 1e-21
            np.savez_compressed(folder/"LOCAL_PHASE_BALANCE.npz", xy_m=current["xy_m"], **residuals)
            write_json(folder/"PHASE_FLUX_EVIDENCE.json", {
                "native_origin": "Fluent pre/post reread of both saved states. Native SV_FLUX was read facewise for each phase.",
                "time_quadrature": "Endpoint trapezoid with left/right sensitivity.",
                "boundary_flux": boundary, "phase_balances":quadrature,
                "native_phase_flux_metadata_before":metadata0, "native_phase_flux_metadata_after":metadata1})
            assert all(digest(path)==pin for path,pin in originals.items())
            assert all(digest(path)==pins[key] for key,path in paths.items())
            write_json(folder/"EXECUTION.json", {"native":native,"passed":False,"source_unchanged":True,
                      "last_qualified_time_s":15e-9,"local_mixture_metrics":local,
                      "vent_defect_comparison_kg_s_m":reference,
                      "vent_defect_reduced":local["vent_band_l1_mixture_mass_defect_kg_s_per_m"] < reference,
                      "native_curvature":curvature,"readback_ram_bytes":ram,"native_saved_after_result_by_gui":True,
                      "native_output_sha256": {suffix:digest(folder/("step_11_failed"+suffix))
                                              for suffix in (".cas.h5",".dat.h5",".npz")}})
            try:
                export_contours(solver,folder)
            except Exception as exc:
                (folder/"NATIVE_CONTOUR_ERROR.txt").write_text(repr(exc),encoding="utf-8")
            solver.transcript.stop()
            print(json.dumps(native,indent=2))
        finally:
            guard.seek(0)
            msvcrt.locking(guard.fileno(), msvcrt.LK_UNLCK, 1)


if __name__ == "__main__":
    main()
