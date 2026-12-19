"""Execute the static capillary-vent reference in a guarded native Fluent session."""
import argparse
import json
import msvcrt
import re
import sys
import time

import numpy as np
from scipy.spatial import cKDTree

from meniscus_geometry_v07 import FOLDER, GAP_PRESSURE, HEIGHT, HERE, LOWER, MESH, RADIUS, ROOT, THETA, UPPER, V06, digest

sys.path.insert(0,str(V06))
from fluent_a03_v06 import (CONTINUITY_LIMIT, DT, LIQUID_BALANCE_LIMIT, PhaseFields, STEM, balance,
                            boundary_quadrature, export_contours, preflight, pyfluent,
                            route_native_outputs, selected_controls, source_checkpoint,
                            terminal_step, verify_baseline, write_json)

from fluent_circle_v05 import set_svar
from prepare_l2_meniscus_v07 import L2, L2_MSH, PREPARED

PRESSURE_LIMIT = .05
VELOCITY_LIMIT = .01*.032/.004


def region_indices(field, near_distance=None):
    x,y = field["xy_m"].T/HEIGHT
    alpha = field["alpha"]
    domain = (x > LOWER-.7)&(x < UPPER+.55)
    clean = abs(y) < .32
    gas_left = (x > LOWER-.6)&(x < LOWER-.22)&clean&(alpha < .001)
    gas_right = (x > UPPER+.21)&(x < UPPER+.48)&clean&(alpha < .001)
    liquid = (x > LOWER+.40)&(x < UPPER-.40)&clean&(alpha > .999)
    mixed = domain&(alpha > .01)&(alpha < .99)
    if near_distance is not None:
        return domain,mixed & (abs(y) > .5-near_distance),mixed & (abs(y) <= .5-near_distance)
    assert all(mask.sum() >= 8 for mask in (gas_left,gas_right,liquid))
    return gas_left,gas_right,liquid,mixed


def measure(field):
    left,right,liquid,mixed = region_indices(field)
    median = {name:float(np.median(field["pressure_Pa"][mask]))
              for name,mask in (("gas_left",left),("gas_right",right),("liquid",liquid))}
    jumps = [median[key]-median["liquid"] for key in ("gas_left","gas_right")]
    x,y = field["xy_m"].T/HEIGHT
    speed = np.linalg.norm(field["velocity_m_s"],axis=1)
    domain, nearwall, away = region_indices(field,.075)
    curvature = field["phase2_SV_VOF_CURVATURE"]
    expected_curvature = 1/(HEIGHT*RADIUS)
    local = {}
    for if_name, if_mask in (("left",x<.5*(LOWER+UPPER)),("right",x>.5*(LOWER+UPPER))):
        for location, band in (("wall_1p5um",nearwall),("away_1p5um",away)):
            selected = if_mask&band
            vals = curvature[selected]
            if len(vals):
                local[f"{if_name}_{location}"] = {
                    "samples":len(vals),
                    "median_signed_curvature_m_inv":float(np.median(vals)),
                    "relative_abs_curvature_rms":float(np.sqrt(np.mean((abs(vals)/expected_curvature-1.)**2))),
                    "min_max_curvature_m_inv":[float(vals.min()),float(vals.max())],
                    "peak_velocity_m_per_s":float(np.max(speed[selected]))}
    return {
        "native_phase_bulk_pressure_medians_Pa":median,"gas_minus_liquid_pressure_jumps_Pa":jumps,
        "absolute_relative_jump_errors":[abs(delta/GAP_PRESSURE-1) for delta in jumps],
        "expected_curvature_m_inv":float(expected_curvature),
        "mixed_cell_curvature_abs_rms_relative":float(np.sqrt(np.mean((abs(curvature[mixed])/expected_curvature-1.)**2))),
        "mixed_voltage_fraction_cell_count":int(mixed.sum()),
        "contact_line_and_interior_bins":local,
        "peak_native_velocity_m_per_s":float(speed.max()),
        "peak_vent_velocity_m_per_s":float(speed[domain].max()),
        "peak_vent_capillary_number":float(.004*speed[domain].max()/.032),
        "phase_bulk_cell_counts":[int(i.sum()) for i in (left,right,liquid)],
        "liquid_area_per_unit_depth_m2":float(field["alpha"] @ field["volume_per_depth_m2"])
    }


class L2Fields(PhaseFields):
    """Reuse the native phase reader with the archived 33,449-cell registration."""
    def __init__(self, solver):
        from fluent_refined_fields import RefinedFields
        self.solver=solver
        self.sv=solver.fields.solution_variable_data
        with np.load(L2) as geometry:
            self.points=geometry["points"]
            self.centers=self.centres=geometry["centres"]
            self.areas=geometry["areas"]
        geom={}
        header=re.compile(r"\(13 \(([0-9a-f]+) ([0-9a-f]+) ([0-9a-f]+) [0-9a-f]+ 2\)\(")
        active=None
        for line in L2_MSH.read_text(encoding="ascii").splitlines():
            zone=header.fullmatch(line)
            if zone:
                name, first, last=(int(token,16) for token in zone.groups())
                assert active is None and name not in geom
                active=(name,last-first+1,[])
            elif active is not None:
                name,size,values=active
                if line.startswith("))"):
                    assert len(values)==size
                    geom[name]=np.asarray(values,dtype=int)
                    active=None
                else:
                    values.append([int(x,16) for x in line.split()])
        assert active is None and set(geom)=={3,4,6,7}
        for zone,faces in geom.items():
            assert faces.shape[1]==4
            assert faces[:,:2].min()>0 and faces[:,:2].max()<=len(self.points)
            assert faces[:,2].min()>0 and faces[:,2:].max()<=len(self.centres)
            assert np.all(faces[:,3]>0) if zone==3 else np.all(faces[:,3]==0)
        self.faces=self.geom=geom
        self.registration=RefinedFields.registration
        self.ordered=self.registration(self.centers,self.values("SV_CENTROID").reshape(-1,2))
        self.capture=RefinedFields.capture.__get__(self)
        assert len(self.centres)==33449
        assert np.allclose(self.values("SV_VOLUME")[self.ordered],self.areas,rtol=1e-6,atol=1e-20)


def main(l2=False):
    paths, predecessor = source_checkpoint()
    pins = {name:digest(p) for name,p in paths.items()}
    prepared=PREPARED if l2 else FOLDER
    ref_file=prepared/"MENISCUS_REFERENCE.json"
    geo_file=prepared/"MENISCUS_INITIAL_GEOMETRY.npz"
    reference = json.loads(ref_file.read_text())
    assert digest(L2 if l2 else MESH) == reference["mesh_sha256"]
    if l2:
        assert digest(L2_MSH)==reference["fluent_mesh_sha256"]
    folder = FOLDER/("L2_CASE_02" if l2 else "CASE")
    trn = folder/"native.trn"
    lock_file = ROOT/"logs/heavy-solver.lock"
    solver = None
    with lock_file.open("a+b") as lock:
        lock.seek(0)
        msvcrt.locking(lock.fileno(),msvcrt.LK_NBLCK,1)
        try:
            ram = preflight()
            folder.mkdir()
            plan = {"classification":reference["classification"],"restart_production":False,
                    "mesh_control_change":"Existing L2 mesh only. Preserve fluid physics, contact angle and solver controls." if l2 else "None",
                    "registered_mesh_cells":reference["mesh_cells"],
                    "prior_l2_setup_attempt":"L2_CASE stopped before advancement because the parser pinned L1 face counts." if l2 else None,
                    "qualified_original_checkpoint":predecessor,"qualified_checkpoint_sha256":pins,
                    "geometry_reference_sha256":digest(ref_file),"vof_initialization_sha256":digest(geo_file),
                    "time_step_s":DT,"max_iterations":400,"step_count":1,"available_RAM_bytes":ram,
                    "retained_continuity_and_momentum_limit":CONTINUITY_LIMIT,
                    "bulk_pressure_jump_relative_limit":PRESSURE_LIMIT,
                    "liquid_inventory_relative_limit":LIQUID_BALANCE_LIMIT,
                    "earlier_interface_diagnostic_speed_ceiling_m_s":VELOCITY_LIMIT,
                    "scope_limit":"One initial transition from an equilibrium analytic shape. It cannot establish long-time static equilibrium or A03 continuation."}
            write_json(folder/"PLAN.json",plan)
            pyfluent.config.launch_fluent_ip = "127.0.0.1"
            solver = pyfluent.launch_fluent(product_version="26.1",dimension=2,precision="double",
                        processor_count=2,ui_mode="gui",mode="solver",cwd=str(folder),
                        start_timeout=60,cleanup_on_exit=False,start_watchdog=False,start_transcript=False,
                        env={"REMOTING_SERVER_ADDRESS":"127.0.0.1"})
            solver.transcript.start(file_name=str(trn))
            settings = solver.settings
            settings.file.read_case(file_name=str(paths[STEM+".cas.h5"]))
            if l2:
                settings.file.replace_mesh(file_name=str(L2_MSH))
            controls = selected_controls(settings)
            verify_baseline(controls)
            boundaries = settings.setup.boundary_conditions.get_state()
            archived = json.loads((V06/"A03_VOF_EACH_ITERATION_01/BASELINE_SETTINGS.json").read_text())
            assert boundaries == archived["boundary"]
            assert controls == archived["controls"]
            residual0 = settings.solution.monitor.residual.get_state()
            route_native_outputs(settings,folder)
            settings.solution.initialization.standard_initialize()
            native = L2Fields(solver) if l2 else PhaseFields(solver)
            with np.load(geo_file) as g:
                centroid = native.values("SV_CENTROID").reshape(-1,2)
                d, order = cKDTree(g["centres"]).query(centroid)
                assert d.max() < 1e-13 and len(np.unique(order)) == len(centroid) == len(g["alpha"])
                assert np.allclose(native.values("SV_VOLUME"),g["areas"][order],rtol=1e-6,atol=1e-20)
                alpha = g["alpha"][order]
            readback = {}
            for name, frac in (("phase-2",alpha),("phase-1",1-alpha)):
                avail = solver.fields.solution_variable_info.get_variables_info(
                        zone_names=["fluid"],domain_name=name).solution_variables
                readback[name] = {"variablenames":[i for i in avail if "VOF" in i]}
                for field in ("SV_VOF","SV_VOF_M1"):
                    if field in avail:
                        readback[name][field] = set_svar(native,name,field,frac)
            readback["pressure_max_abs_adaptation_Pa"] = set_svar(native,"mixture","SV_P",-GAP_PRESSURE*alpha)
            old,initial_outlets,initial_curvature,faces0,available0 = native.sample(controls)
            initial = measure(old)
            assert abs(initial["liquid_area_per_unit_depth_m2"]/reference["geometric_liquid_area_per_unit_depth_m2"]-1) < 1e-9
            assert float(old["time_s"]) == 0 and initial["peak_native_velocity_m_per_s"] == 0
            assert max(initial["absolute_relative_jump_errors"]) < 1e-11
            write_json(folder/"INITIAL_SETTINGS_AND_READBACK.json",{
                       "native_version":str(solver.get_fluent_version()),"controls":controls,"boundary_match":True,
                       "diagnostic_residual_settings":residual0,"native_initial_export":readback,
                       "phase_field_metadata":available0,"stored_curvature":initial_curvature,
                       "native_outlets":initial_outlets,"initial":initial})
            settings.file.write_case_data(file_name=str(folder/"initial.cas.h5"))
            np.savez_compressed(folder/"initial.npz",**old)
            settings.solution.run_calculation.dual_time_iterate(time_step_count=1,max_iter_per_step=400)
            settings.file.write_case_data(file_name=str(folder/"endpoint.cas.h5"))
            field, outlets, curvature, faces1, available1 = native.sample(controls)
            np.savez_compressed(folder/"endpoint.npz",**field)
            assert abs(float(field["time_s"])-DT) < 1e-15
            for _ in range(10):
                try:
                    terminal = terminal_step(trn.read_text(errors="replace"),DT,CONTINUITY_LIMIT)
                    break
                except ValueError:
                    time.sleep(.5)
            else:
                raise ValueError("Missing native terminal step")
            result = measure(field)
            phases, arrays = balance(old,field)
            faces = boundary_quadrature(folder,faces0,faces1,old,field)
            np.savez_compressed(folder/"LOCAL_PHASE_RESIDUALS.npz",xy_m=field["xy_m"],**arrays)
            write_json(folder/"PHASE_FLUX_EVIDENCE.json",{
                        "status":"Endpoint native per-phase face flux with independent time integration",
                        "exact_native_time_integrated_solver_flux_recovered":False,"boundary":faces,"cell_balance":phases,
                        "svar_flux_metadata":available1})
            liq = phases["phases"]["liquid"]["quadrature"]["trapezoid"]
            checks = {"continuity_and_momentum":terminal["passed"],
                      "pressure_jump":max(result["absolute_relative_jump_errors"]) <= PRESSURE_LIMIT,
                      "earlier_interface_diagnostic_speed_ceiling":result["peak_native_velocity_m_per_s"] <= VELOCITY_LIMIT,
                      "global_liquid_inventory":abs(liq["global_net_relative_to_initial_inventory"]) <= LIQUID_BALANCE_LIMIT}
            assert all(digest(p)==pins[name] for name,p in paths.items())
            write_json(folder/"EXECUTION.json",{
                "fixture_qualification":"ONE_STEP_SCREEN_PASS" if all(checks.values()) else "REJECTED_ONE_STEP_SCREEN",
                "A03_accepted_restart_time_s":predecessor["time_s"],
                "A03_time_advanced_s":0.,"production_checkpoint_unchanged":True,
                "full_static_or_production_admission":"NOT_ESTABLISHED",
                "terminal":terminal,"terminal_residual_settings":settings.solution.monitor.residual.get_state(),
                "checks":checks,"initial":initial,"endpoint":result,"phase_and_curvature_metadata":curvature,
                "end_native_outlets_kg_s_m":outlets,
                "native_file_sha256":{name:digest(folder/name) for name in
                                       ("initial.cas.h5","initial.dat.h5","initial.npz","endpoint.cas.h5","endpoint.dat.h5","endpoint.npz")}})
            try:
                export_contours(solver,folder)
            except Exception as issue:
                (folder/"CONTOUR_EXPORT_ERROR.txt").write_text(repr(issue)+"\n",encoding="utf-8")
            solver.transcript.stop()
            print(json.dumps({"checks":checks,"terminal":terminal,"endpoint":result},
                             indent=2,default=lambda item:item.item()),flush=True)
        except Exception as trouble:
            if folder.is_dir():
                (folder/"ERROR.txt").write_text(repr(trouble)+"\n",encoding="utf-8")
            raise
        finally:
            if solver is not None:
                solver.exit()
            lock.seek(0)
            msvcrt.locking(lock.fileno(),msvcrt.LK_UNLCK,1)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--l2",action="store_true")
    main(parser.parse_args().l2)
