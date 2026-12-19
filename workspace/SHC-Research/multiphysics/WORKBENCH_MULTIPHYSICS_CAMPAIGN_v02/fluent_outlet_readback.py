"""Compare native face flux at two failed states and their accepted restart."""
import csv
import json
import msvcrt

from fluent_native_phase import HERE, ROOT, hash_file, np, pyfluent
from fluent_pressure_probe import preflight


def run():
    states = [
        ("amg_failed", "FLUENT_PRESSURE_AMG_PROBE/failed_trial", 16.5e-9),
        ("half_step_failed", "FLUENT_PRESSURE_HALF_STEP_RESTART/failed_trial", 16.5e-9),
        ("accepted", "FLUENT_PRESSURE_AMG_PROBE/accepted_step_10", 15e-9),
    ]
    out = HERE/"FLUENT_OUTLET_READBACK_02"
    with (ROOT/"logs/heavy-solver.lock").open("a+b") as lock:
        lock.seek(0)
        msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
        try:
            preflight()
            out.mkdir()
            pins = {stem+"."+kind+".h5": hash_file(HERE/(stem+"."+kind+".h5"))
                    for _, stem, _ in states for kind in ("cas", "dat")}
            pyfluent.config.launch_fluent_ip = "127.0.0.1"
            solver = pyfluent.launch_fluent(
                product_version="26.1", dimension=2, precision="double", processor_count=1,
                ui_mode="gui", mode="solver", cwd=str(out), start_timeout=60, cleanup_on_exit=False,
                start_watchdog=False, start_transcript=False,
                env={"REMOTING_SERVER_ADDRESS": "127.0.0.1"},
            )
            solver.transcript.start(file_name=str(out/"readback.trn"))
            data = solver.fields.solution_variable_data
            records = []
            face_rows = []
            for label, stem, expected in states:
                solver.settings.file.read_case_data(file_name=str(HERE/(stem+".cas.h5")))
                t = float(solver.settings.solution.run_calculation.transient_controls.flow_time.get_state())
                assert abs(t-expected) < 1e-13
                outlets = solver.settings.setup.boundary_conditions.pressure_outlet
                info = solver.fields.solution_variable_info.get_zones_info()
                for zone in outlets.get_object_names():
                    zone_id = int(info[zone].zone_id)

                    def field(variable, domain="mixture"):
                        payload = data.get_data(variable_name=variable, zone_names=[zone], domain_name=domain)
                        return np.asarray(payload[zone])

                    mixture = field("SV_FLUX")
                    gas = field("SV_FLUX", "phase-1")
                    liquid = field("SV_FLUX", "phase-2")
                    centre = field("SV_CENTROID").reshape(len(mixture), 2)
                    area = field("SV_AREA").reshape(len(mixture), 2)
                    error = float(np.max(abs(gas+liquid-mixture)))
                    assert error < 1e-12 and np.isfinite(mixture).all()
                    records.append(dict(
                        state=label, saved_time_s=t, zone=zone, zone_id=zone_id,
                        faces=len(mixture), negative_native_mixture_flux_faces=int(np.sum(mixture < 0)),
                        positive_native_mixture_flux_faces=int(np.sum(mixture > 0)),
                        native_mixture_flux_unit_depth_kg_s=float(mixture.sum()),
                        negative_mixture_flux_unit_depth_kg_s=float(mixture[mixture < 0].sum()),
                        native_gas_flux_unit_depth_kg_s=float(gas.sum()),
                        native_liquid_flux_unit_depth_kg_s=float(liquid.sum()),
                        phase_additivity_max_unit_depth_kg_s=error,
                        source_stem=stem,
                    ))
                    face_rows.extend((label, t, zone, zone_id, *xy, *a, m, g, l)
                                     for xy, a, m, g, l in zip(centre, area, mixture, gas, liquid, strict=True))
            assert all(hash_file(HERE/name)==value for name, value in pins.items())
            with (out/"OUTLET_NATIVE_FACE_FLUX.csv").open("x", newline="") as stream:
                w = csv.writer(stream)
                w.writerow(("state","time_s","zone","zone_id","x_m","y_m","area_x","area_y",
                            "mixture_native_unit_depth_kg_s","gas_native_unit_depth_kg_s","liquid_native_unit_depth_kg_s"))
                w.writerows(face_rows)
            result = dict(source_sha256=pins, timesteps_advanced=0, states=records,
                          failed_state_use="DIAGNOSTIC_ONLY",
                          interpretation="The native face flux sum is not the scaled cell continuity residual.")
            with (out/"OUTLET_READBACK_RESULT.json").open("x") as stream:
                json.dump(result, stream, indent=2)
            print(json.dumps(result, indent=2))
        finally:
            lock.seek(0)
            msvcrt.locking(lock.fileno(), msvcrt.LK_UNLCK, 1)


if __name__=="__main__":
    run()
