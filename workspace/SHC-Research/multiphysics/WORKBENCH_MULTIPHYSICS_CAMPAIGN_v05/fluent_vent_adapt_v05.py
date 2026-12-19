"""One-level native Fluent vent refinement starting from the accepted A03 checkpoint."""
import argparse
import json
import msvcrt
import re
import time

import numpy as np
from scipy.spatial import cKDTree

from fluent_a03_pressure_v05 import BASELINE, SOURCE, VENT_X_M, mass_screens
from fluent_circle_v05 import (HERE, ROOT, STEM, DT, CAP, CONTINUITY_LIMIT, LIQUID_BALANCE_LIMIT,
                               FieldReader, digest, export_contours, preflight, pyfluent,
                               route_native_outputs, selected_controls, source_checkpoint,
                               terminal_step, verify_baseline)
from fluent_refined_fields import RefinedFields
from circle_cell_geometry import SOURCE_MESH

ZONES = {3:"interior", 4:"solid_wall", 6:"gas_vent", 7:"crack_exit"}
TRANSFER_LIMIT = .001


def dump(path, doc):
    path.write_text(json.dumps(doc,indent=2,allow_nan=False,default=lambda value: value.item())+"\n",encoding="utf-8")


def box_from_saved():
    with np.load(SOURCE/"baseline.npz") as a, np.load(SOURCE/"step_11_failed.npz") as b:
        coordinates = a["xy_m"]
        assert np.array_equal(coordinates,b["xy_m"])
        alpha, beta = a["alpha"], b["alpha"]
        mixed = ((alpha > 1e-8) & (alpha < 1-1e-8)) | ((beta > 1e-8) & (beta < 1-1e-8))
        vent = coordinates[mixed & (coordinates[:,0] < VENT_X_M)]
        assert len(vent) > 0
        return vent.min(axis=0) - 3e-6, vent.max(axis=0) + 3e-6


def active_topology(solver, source, target, reader):
    raw = source.read_text(encoding="ascii")
    blocks = re.compile(r"\(\s*(10|13)\s*\(\s*([^()]+?)\s*\)\s*\(([^()]+)\)\s*\)", re.S)
    nodes = {}
    face_blocks = {}
    for match in blocks.finditer(raw):
        zone, first, last, _, kind = (int(s,16) for s in match[2].split())
        if match[1] == "10":
            assert kind in (2,3)
            values = np.fromstring(match[3],sep=" ").reshape(-1,kind)
            assert len(values) == last-first+1
            nodes.update(zip(range(first,last+1),values[:,:2]))
        elif zone in ZONES:
            size = last-first+1
            tokens = [int(v,16) for v in match[3].split()]
            # Fluent two-dimensional faces have two point IDs and owner/neighbor IDs.
            step = 4 if kind == 2 else 5
            assert len(tokens) == size*step and kind in (0,2)
            items = np.asarray(tokens).reshape(-1,step)
            if step == 5:
                assert np.all(items[:,0]==2)
            face_blocks[zone] = items[:,-4:]
    assert nodes and set(face_blocks) == set(ZONES), (len(nodes),list(face_blocks))
    points = np.zeros((max(nodes),2))
    for label, point in nodes.items():
        points[label-1] = point
    active_faces = {}
    cell_nodes = {}
    for zone, name in ZONES.items():
        faces = face_blocks[zone]
        midpoint = points[faces[:,:2]-1].mean(axis=1)
        native = reader.values("SV_CENTROID",name).reshape(-1,2)
        d, index = cKDTree(midpoint).query(native)
        assert d.max() < 1e-12 and len(np.unique(index)) == len(native), (name,d.max(),len(native))
        active = faces[index].copy()
        for a,b,c0,c1 in active:
            for cell in (c0,c1):
                if cell > 0:
                    cell_nodes.setdefault(cell,set()).update((a,b))
        active_faces[zone] = active
    center = []
    areas = []
    id_map = {}
    for cell, ids in sorted(cell_nodes.items()):
        polygon = points[np.asarray(sorted(ids))-1]
        rel = polygon-polygon.mean(axis=0)
        perimeter = polygon[np.argsort(np.arctan2(rel[:,1],rel[:,0]))]
        nxt = np.roll(perimeter,-1,axis=0)
        area = perimeter[:,0]*nxt[:,1]-perimeter[:,1]*nxt[:,0]
        assert area.sum() > 0
        center.append(((perimeter+nxt)*area[:,None]).sum(axis=0) / (3*area.sum()))
        areas.append(area.sum()/2)
        id_map[cell] = len(center)
    native_center = reader.values("SV_CENTROID").reshape(-1,2)
    native_area = reader.values("SV_VOLUME")
    compute_center,compute_area = np.asarray(center),np.asarray(areas)
    d, i = cKDTree(compute_center).query(native_center)
    assert len(center)==len(native_center) and len(np.unique(i))==len(native_center) and d.max()<1e-12
    assert np.allclose(compute_area[i],native_area,rtol=1e-6,atol=1e-21)
    for zone,faces in active_faces.items():
        faces[:,2:] = np.asarray([[id_map.get(c,0) for c in row] for row in faces[:,2:]])
    np.savez_compressed(target/"circle_cell_fractions.npz",points=points,centers=compute_center,areas=compute_area)
    np.savez_compressed(target/"faces.npz",**{str(zone):value for zone,value in active_faces.items()})
    return RefinedFields(solver,target)


def match_parents(new, old):
    with np.load(SOURCE_MESH) as mesh:
        vertices = mesh["points"][mesh["triangles"]]
    origins = vertices[:,0]
    inverse = np.linalg.inv(np.swapaxes(vertices[:,1:]-origins[:,None],1,2))
    assert np.max(abs(old["xy_m"]-vertices.mean(axis=1))) < 1e-12
    centers = new["xy_m"]
    _, near = cKDTree(old["xy_m"]).query(centers,k=30)
    delta = centers[:,None]-origins[near]
    bary = np.einsum("fkij,fkj->fki",inverse[near],delta)
    hit = (np.min(bary,axis=2) >= -1e-7) & (bary.sum(axis=2) <= 1+1e-7)
    assert np.all(hit.sum(axis=1)==1)
    parent = near[hit]
    a, old_a = new["volume_per_depth_m2"],old["volume_per_depth_m2"]
    assert np.all(a>0)
    n = len(old_a)
    reconstructed = np.bincount(parent,weights=a,minlength=n)
    per_parent_area = float(np.max(abs(reconstructed/old_a-1)))
    alpha = new["alpha"]
    phase_by_cell = np.bincount(parent,weights=a*alpha,minlength=n)
    expected = old_a*old["alpha"]
    liquid_global = float((phase_by_cell.sum()-expected.sum())/expected.sum())
    alpha_parent_shift = float(np.max(abs((phase_by_cell-expected)/old_a)))
    counts = np.bincount(parent,minlength=n)
    pv = []
    for item in ("pressure_Pa","velocity_m_s"):
        original = np.atleast_2d(old[item].T)
        columns = np.atleast_2d(new[item].T)
        errors = []
        for x,y in zip(original,columns):
            estimate = np.bincount(parent,weights=a*y,minlength=n)/old_a
            errors.append(float(np.max(abs(estimate-x)) / max(float(abs(x).max()),1e-30)))
        pv.extend(errors)
    hold = {"new_cell_count":len(a),"old_cell_count":n,"refined_original_cells":int((counts>1).sum()),
            "maximum_relative_parent_area_difference":per_parent_area,
            "relative_liquid_inventory_change":liquid_global,"maximum_conservative_parent_alpha_error":alpha_parent_shift,
            "parent_pressure_velocity_max_differences_relative_to_field_extrema":pv}
    checks = {"domain_and_parents_match":per_parent_area<1e-6 and np.all(counts>=1),
              "conservative_liquid_transfer":abs(liquid_global)<TRANSFER_LIMIT and alpha_parent_shift<TRANSFER_LIMIT,
              "pressure_velocity_preserved":max(pv)<TRANSFER_LIMIT}
    return parent,hold,checks


def main(attempt, resume_adapted=False):
    paths, checkpoint = source_checkpoint()
    pins = {name:digest(path) for name,path in paths.items()}
    lower,upper = box_from_saved()
    result = HERE/f"A03_CONTINUATION_VENT_REFINEMENT_{attempt:02d}"
    staged = (HERE/"A03_CONTINUATION_VENT_REFINEMENT_02") if resume_adapted else None
    inherited_geometry = HERE/"A03_CONTINUATION_VENT_REFINEMENT_02.cas"
    inherited = {}
    if staged:
        plan = json.loads((staged/"PLAN.json").read_text())
        assert plan["source_sha256"] == pins and plan["accepted_predecessor"]["passed"]
        assert "solution is converged" not in (staged/"native.trn").read_text().split("Reading results.")[-1]
        inherited = {file.relative_to(HERE).as_posix(): digest(file) for file in (
            staged/"refined_start_15ns.cas.h5", staged/"refined_start_15ns.dat.h5",
            staged/"native.trn", inherited_geometry)}
    with (ROOT/"logs/heavy-solver.lock").open("a+b") as guard:
        guard.seek(0)
        msvcrt.locking(guard.fileno(),msvcrt.LK_NBLCK,1)
        try:
            ram = preflight()
            result.mkdir()
            dump(result/"PLAN.json", {"accepted_predecessor":checkpoint,"source_sha256":pins,
                 "vent_refinement_box_m":[lower.tolist(),upper.tolist()],"reference_controls":"Original PRESTO! and physical boundary conditions",
                 "native_refinement_approach":"One level hanging-node cell register, no solution initialization or re-patching",
                 "startup_parent_phase_and_field_limit":TRANSFER_LIMIT,"dt_s":DT,"cap_steps":2,
                 "continuity_and_momentum_limit":CONTINUITY_LIMIT,"liquid_closure_limit":LIQUID_BALANCE_LIMIT,
                 "vent_defect_screen":"Strictly smaller reconstructed 2 µm vent-band absolute mixture defect than saved failed matched reference",
                 "available_ram_bytes":ram,"adapted_but_unadvanced_artifact_pins":inherited})
            pyfluent.config.launch_fluent_ip="127.0.0.1"
            solver = pyfluent.launch_fluent(product_version="26.1",dimension=2,precision="double",
                    processor_count=2,ui_mode="gui",mode="solver",cwd=str(result),start_timeout=60,
                    cleanup_on_exit=False,start_watchdog=False,start_transcript=False,
                    env={"REMOTING_SERVER_ADDRESS":"127.0.0.1"})
            trn = result/"native.trn"
            solver.transcript.start(file_name=str(trn))
            settings = solver.settings
            settings.file.read_case_data(file_name=str(paths[STEM+".cas.h5"]))
            controls = selected_controls(settings)
            verify_baseline(controls)
            boundaries = settings.setup.boundary_conditions.pressure_outlet.get_state()
            original = FieldReader(solver)
            old,_,_ = original.capture(controls)
            assert abs(old["time_s"]-BASELINE)<1e-15
            with np.load(SOURCE/"baseline.npz") as reference:
                for k in ("alpha","xy_m","velocity_m_s","pressure_Pa"):
                    assert np.array_equal(old[k],reference[k]),k
            route_native_outputs(settings,result)
            if staged:
                settings.file.read_case_data(file_name=str(staged/"refined_start_15ns.cas.h5"))
                route_native_outputs(settings,result)
                meshpath = inherited_geometry
            else:
                adapt = settings.mesh.adapt
                adapt.set.adaption_method="hanging-node"
                adapt.set.maximum_refinement_level=1
                # Maximum-cell-count is inactive in 2D hanging-node mode.
                in_rectangle = ((old["xy_m"]>=lower)&(old["xy_m"]<=upper)).all(axis=1)
                assert np.count_nonzero(in_rectangle)<500
                if adapt.set.additional_refinement_layers.is_active():
                    adapt.set.additional_refinement_layers=0
                register = settings.solution.cell_registers.create(name="v05_vent_local")
                register.type.option="hexahedron"
                register.type.hexahedron.min_point=[float(lower[0]),float(lower[1]),-1e-6]
                register.type.hexahedron.max_point=[float(upper[0]),float(upper[1]),1e-6]
                register.type.hexahedron.inside=True
                register.refine()
                settings.file.write_case_data(file_name=str(result/"refined_start_15ns.cas.h5"))
                # Legacy ASCII export for independent face/cell registration.
                solver.execute_tui("/file/cff-files? no")
                solver.execute_tui("/file/binary-files? no")
                meshpath = result/"native_adapted_geometry.cas"
                settings.file.write_case(file_name=meshpath.as_posix())
                solver.execute_tui("/file/cff-files? yes")
            settings.mesh.check()
            assert selected_controls(settings)==controls
            assert 14981<len(original.values("SV_VOLUME"))<=17000
            assert settings.setup.boundary_conditions.pressure_outlet.get_state()==boundaries
            assert abs(settings.solution.run_calculation.transient_controls.flow_time.get_state()-BASELINE)<1e-15
            refined = active_topology(solver,meshpath,result,original)
            new,outlet,_ = refined.capture(controls)
            parent,transfer,checks = match_parents(new,old)
            np.savez_compressed(result/"refined_start_15ns.npz",parent=parent,**new)
            dump(result/"TRANSFER_RECEIPT.json",{"metrics":transfer,"checks":checks,"passed":bool(all(checks.values()))})
            if not all(checks.values()):
                dump(result/"STARTUP_BLOCKER.json",{"reason":"The native restart refinement failed its frozen transfer checks.",
                     "actual_transfer":transfer,"checks":checks,"retained_admitted_time_s":BASELINE})
                print(result/"STARTUP_BLOCKER.json",flush=True)
                return
            ref_export = json.loads((SOURCE/"EXECUTION.json").read_text())["steps"][0]["outlets"]
            with np.load(SOURCE/"baseline.npz") as l, np.load(SOURCE/"step_11_failed.npz") as r:
                original_defect = mass_screens(l,r,ref_export)["vent_band_l1_mixture_mass_defect_kg_s_per_m"]
            outcomes = []
            last = BASELINE
            for i in (1,2):
                settings.solution.run_calculation.dual_time_iterate(time_step_count=1,max_iter_per_step=CAP)
                stop = BASELINE+i*DT
                current,outlet,_ = refined.capture(controls)
                assert abs(current["time_s"]-stop)<1e-15
                for _ in range(10):
                    try:
                        native = terminal_step(trn.read_text(errors="replace"),stop,CONTINUITY_LIMIT)
                        break
                    except ValueError:
                        time.sleep(.25)
                else:
                    raise ValueError("Missing native terminal convergence evidence")
                metrics = mass_screens(new,current,outlet)
                screen = {"continuity_and_momentum":native["passed"],
                          "liquid_closure":abs(metrics["liquid_inventory_error_relative"])<=LIQUID_BALANCE_LIMIT,
                          "vent_defect_reduced":metrics["vent_band_l1_mixture_mass_defect_kg_s_per_m"]<original_defect,
                          "finite_pressure_velocity":bool(np.isfinite(current["pressure_Pa"]).all() and np.isfinite(current["velocity_m_s"]).all())}
                passed = all(screen.values())
                stem = f"step_{native['step']:02d}_{'accepted_diagnostic' if passed else 'failed'}"
                settings.file.write_case_data(file_name=str(result/(stem+".cas.h5")))
                np.savez_compressed(result/(stem+".npz"),**current)
                outcomes.append({"native":native,"mass_and_interface_checks":metrics,"gate_screens":screen,
                                 "native_files":{stem+"."+suffix:digest(result/(stem+"."+suffix)) for suffix in ("cas.h5","dat.h5","npz")}})
                if not passed:
                    break
                last,new = stop,current
            assert all(digest(path)==pins[name] for name,path in paths.items())
            assert all(digest(HERE/relative)==pin for relative,pin in inherited.items())
            dump(result/"EXECUTION.json",{"steps":outcomes,"accepted_provisional_diagnostic_time_s":last,
                 "source_unchanged":True,"case_specific_mesh_and_timestep_qualification":"PENDING"})
            try:
                export_contours(solver,result)
            except Exception as error:
                (result/"CONTOUR_EXPORT_ERROR.txt").write_text(repr(error),encoding="utf-8")
            print(result/"EXECUTION.json",flush=True)
        except Exception as problem:
            if result.is_dir():
                (result/"EXECUTION_ERROR.txt").write_text(repr(problem),encoding="utf-8")
            raise
        finally:
            guard.seek(0)
            msvcrt.locking(guard.fileno(),msvcrt.LK_UNLCK,1)


if __name__=="__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--attempt",type=int,default=1)
    cli.add_argument("--resume-adapted",action="store_true")
    options = cli.parse_args()
    main(options.attempt,options.resume_adapted)
