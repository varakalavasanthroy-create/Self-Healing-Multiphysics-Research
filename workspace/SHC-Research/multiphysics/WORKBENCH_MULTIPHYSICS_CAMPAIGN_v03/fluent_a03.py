"""Local mass-defect audit and two-step A03 restart from the retained 15 ns field."""
import hashlib
import json
import msvcrt
from pathlib import Path
import re
import sys
import time

import numpy as np
from scipy.spatial import cKDTree

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
V02=HERE.with_name("WORKBENCH_MULTIPHYSICS_CAMPAIGN_v02")
sys.path.insert(0,str(V02))
from fluent_pressure_probe import preflight
from fluent_native_phase import pyfluent
from fluent_step_acceptance import terminal_step

STUDY=ROOT/"MICROCAPSULE_REAL_ANSYS_SIMULATION/remaining_stages_validation/v20261116_04/07_numerical_verification/three_grid_native_study"
MESH=STUDY/"07_fluent_meshes/CFD01_L1"
FOLDER=HERE/"A03_LOCAL_CONTINUITY_03"
LIMIT=800
DT=.75e-9


def sha(path):
    digest=hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda:stream.read(1024*1024),b""):
            digest.update(block)
    return digest.hexdigest()


def parse_faces(mesh):
    face={}
    current=None
    for line in mesh.read_text().splitlines():
        start=re.fullmatch(r"\(13 \(([0-9a-f]+) [0-9a-f]+ [0-9a-f]+ [0-9a-f]+ 2\)\(",line)
        if start:
            current=int(start[1],16)
            face[current]=[]
        elif current is not None:
            if line.startswith("))"):
                current=None
            else:
                face[current].append([int(s,16) for s in line.split()])
    assert {k:len(v) for k,v in face.items()}=={3:22046,4:828,6:15,7:8}
    return {k:np.array(v) for k,v in face.items()}


def run(neighbor_probe=False):
    global FOLDER
    if neighbor_probe:
        FOLDER=HERE/"A03_PISO_NEIGHBOR_PROBE"
    dt, limit, steps = (1.5e-9,400,2) if neighbor_probe else (DT,LIMIT,2)
    positions=np.load(MESH/"topology.npz")
    xy, cent=positions["points"],positions["centres"]
    geometries=parse_faces(MESH/"CFD01_fluent.msh")
    assert cent.shape==(14981,2)
    states=[
        ("accepted", "FLUENT_PRESSURE_AMG_PROBE/accepted_step_10", 15e-9),
        ("failed_full", "FLUENT_PRESSURE_AMG_PROBE/failed_trial",16.5e-9),
        ("failed_half", "FLUENT_PRESSURE_HALF_STEP_RESTART/failed_trial",16.5e-9),
    ]
    expected=json.loads((V02/"FLUENT_OUTLET_READBACK_02/OUTLET_READBACK_RESULT.json").read_text())["source_sha256"]
    for _,path,_ in states:
        for ext in ("cas","dat"):
            f=path+"."+ext+".h5"
            assert sha(V02/f)==expected[f]
    with (ROOT/"logs/heavy-solver.lock").open("a+b") as lock:
        lock.seek(0)
        msvcrt.locking(lock.fileno(),msvcrt.LK_NBLCK,1)
        try:
            ram=preflight()
            FOLDER.mkdir()
            trn=FOLDER/"native.trn"
            plan=dict(max_iterations=limit,dt_s=dt,start_s=15e-9,end_s=15e-9+steps*dt,
                     ram_bytes=ram,native_threshold=1e-5,processors=2,
                     purpose=("Test one additional PISO neighbor correction with the original 1.5 ns timestep and 400 iterations. "
                              "Interface cells dominate the independent reconstructed defect. Two steps maximum."
                              if neighbor_probe else "Only increase the iteration budget on the half-step branch. Two steps maximum."),
                     source_sha256=expected,fluent_mesh_sha256=sha(MESH/"CFD01_fluent.msh"),
                     topology_sha256=sha(MESH/"topology.npz"))
            (FOLDER/"PLAN.json").write_text(json.dumps(plan,indent=2))
            pyfluent.config.launch_fluent_ip="127.0.0.1"
            s=pyfluent.launch_fluent(product_version="26.1",dimension=2,precision="double",
                processor_count=2,ui_mode="gui",mode="solver",cwd=str(FOLDER),start_timeout=60,
                cleanup_on_exit=False,start_watchdog=False,start_transcript=False,
                env={"REMOTING_SERVER_ADDRESS":"127.0.0.1"})
            s.transcript.start(file_name=str(trn))
            data=s.fields.solution_variable_data
            def sv(name,zone,domain="mixture"):
                return np.asarray(data.get_data(variable_name=name,zone_names=[zone],domain_name=domain)[zone])

            def local_state(label):
                c=sv("SV_CENTROID","fluid").reshape(-1,2)
                err, order=cKDTree(cent).query(c)
                assert err.max()<1e-12 and len(set(order))==len(c)==len(cent)
                cidx=np.argsort(order)
                volume=sv("SV_VOLUME","fluid")[cidx]
                alpha=sv("SV_VOF","fluid","phase-2")[cidx]
                densities=[]
                for phase in ("phase-1","phase-2"):
                    material=s.settings.setup.models.multiphase.phases[phase].material.get_state()
                    setting=s.settings.setup.materials.fluid[material].density
                    assert setting.option.get_state() in ("constant","value"), f"Nonconstant density for {phase}"
                    densities.append(float(setting.value.get_state()))
                density=densities[0]+(densities[1]-densities[0])*alpha
                pressure=sv("SV_P","fluid")[cidx]
                velocity=np.c_[sv("SV_U","fluid")[cidx],sv("SV_V","fluid")[cidx]]
                net=np.zeros(len(cent))
                liquid_net=np.zeros(len(cent))
                boundary=np.zeros(len(cent),dtype=int)
                flux_summaries={}
                walls=s.settings.setup.boundary_conditions.wall.get_object_names()
                assert walls==["solid_wall"], f"Unexpected wall names {walls}"
                zones={3:"interior",6:"gas_vent",7:"crack_exit"}
                for fid,name in zones.items():
                    lines=geometries[fid]
                    mids=xy[lines[:,:2]-1].mean(axis=1)
                    native_xy=sv("SV_CENTROID",name).reshape(-1,2)
                    distance, ids=cKDTree(mids).query(native_xy)
                    assert distance.max()<1e-12 and len(set(ids))==len(mids)==len(ids)
                    inv=np.argsort(ids)
                    owner=lines[:,2]-1
                    neighbor=lines[:,3]-1
                    assert (owner>=0).all()
                    av=sv("SV_AREA",name).reshape(-1,2)[inv]
                    interior=neighbor>=0
                    direction=mids-cent[owner]
                    direction[interior]=cent[neighbor[interior]]-cent[owner[interior]]
                    orientation=np.sign((av*direction).sum(axis=1))
                    assert np.all(orientation!=0)
                    fm=sv("SV_FLUX",name)[inv]*orientation
                    fl=sv("SV_FLUX",name,"phase-2")[inv]*orientation
                    fg=sv("SV_FLUX",name,"phase-1")[inv]*orientation
                    assert float(abs(fm-fl-fg).max())<1e-12
                    np.add.at(net,owner,fm)
                    np.add.at(liquid_net,owner,fl)
                    np.add.at(net,neighbor[interior],-fm[interior])
                    np.add.at(liquid_net,neighbor[interior],-fl[interior])
                    if fid in (6,7):
                        boundary[owner]=fid
                        flux_summaries[name]=dict(mixture=float(fm.sum()),liquid=float(fl.sum()),gas=float(fg.sum()))
                t=float(s.settings.solution.run_calculation.transient_controls.flow_time.get_state())
                state=dict(time_s=t,xy_m=cent,volume_per_depth_m2=volume,alpha=alpha,density=density,
                           constant_phase_densities=np.array(densities),
                           pressure_Pa=pressure,velocity_m_s=velocity,net_mass_flux=net,liquid_net_flux=liquid_net,
                           outlet_zone=boundary)
                np.savez_compressed(FOLDER/(label+".npz"),**state)
                return state,flux_summaries

            results={}
            balance={}
            for name,source,times in states:
                if neighbor_probe and name!="accepted":
                    continue
                s.settings.file.read_case_data(file_name=str(V02/(source+".cas.h5")))
                results[name],balance[name]=local_state(name)
                assert abs(results[name]["time_s"]-times)<1e-13
            # The old half-step transcript independently shows a decreasing
            # continuity tail ending within 2% of the frozen threshold.
            prior_trn=(V02/"FLUENT_PRESSURE_HALF_STEP_RESTART/probe_native.trn").read_text(errors="replace")
            continuity=np.array([float(p) for p in re.findall(
                r"^\s*\d+\s+(\d+\.\d+e[+-]\d+)\s+\d+\.\d+e[+-]\d+\s+\d+\.\d+e[+-]\d+",prior_trn,re.M)])
            assert 1e-5 < continuity[-1] < 1.02e-5 and continuity[-1]<continuity[-50]
            source=V02/(states[0][1]+".cas.h5")
            s.settings.file.read_case_data(file_name=str(source))
            cfg=s.settings
            transient=str(cfg.solution.methods.transient_formulation.get_state())
            pvs=str(cfg.solution.methods.p_v_coupling.flow_scheme.get_state())
            calc=cfg.solution.run_calculation
            assert abs(float(calc.transient_controls.flow_time.get_state())-15e-9)<1e-13
            assert "piso" in pvs.lower()
            for problem in ("continuity","x-velocity","y-velocity"):
                assert float(cfg.solution.monitor.residual.equations[problem].absolute_criteria.get_state())==1e-5
            calc.parameters.time_step_size=dt
            piv=cfg.solution.methods.p_v_coupling
            count=piv.neighbor_correction_itr_count
            assert int(count.get_state())==1
            if neighbor_probe:
                piv.neighbor_correction_itr_count=2
                assert int(piv.neighbor_correction_itr_count.get_state())==2
            activity=cfg.solution.calculation_activity
            activity.auto_save.root_name=str(FOLDER/"periodic_output")
            if "capsule_release_native" in activity.solution_animations.get_object_names():
                activity.solution_animations["capsule_release_native"].storage_dir=str(FOLDER)
            m=cfg.solution.monitor
            for report in m.report_files.get_object_names():
                m.report_files[report].file_name=str(FOLDER/(re.sub(r"[^A-Za-z0-9_-]","_",report)+".out"))
            trials=[]
            for j in range(1,steps+1):
                calc.dual_time_iterate(time_step_count=1,max_iter_per_step=limit)
                time.sleep(1)
                history=trn.read_text(errors="replace")
                final=terminal_step(history,15e-9+j*dt)
                passed=final["passed"]
                name=f"restart_{j:02d}_{'accepted' if passed else 'failed'}"
                cfg.file.write_case_data(file_name=str(FOLDER/(name+".cas.h5")))
                results[name],balance[name]=local_state(name)
                state=results[name]
                assert abs(state["time_s"]-(15e-9+j*dt))<1e-13
                trials.append(dict(name=name,accepted=passed,**final))
                if not passed:
                    break
            assert all(sha(V02/name)==identity for name,identity in expected.items())
            (FOLDER/"EXECUTION.json").write_text(json.dumps(dict(
                transient_formulation=transient,p_v_coupling=pvs,attempts=trials,
                outlet_flux=balance,three_grid_verified=False,timestep_verified=False),indent=2))
            try:
                views=s.settings.results.graphics.views
                views.restore_view(view_name="front")
                for label, field in (("liquid_volume_fraction","phase-2-vof"),
                                     ("pressure","pressure"),("velocity","velocity-magnitude")):
                    collection=s.settings.results.graphics.contour
                    plot=collection.create(name="v03_"+label)
                    plot.field=field
                    plot.surfaces_list=[]
                    plot.filled=True
                    plot.node_values=False
                    plot.display()
                    views.auto_scale()
                    s.tui.display.save_picture(str(FOLDER/(label+".png")))
            except Exception as error:
                (FOLDER/"NATIVE_CONTOUR_ATTEMPT.txt").write_text(repr(error))
            print(trials,flush=True)
        finally:
            lock.seek(0)
            msvcrt.locking(lock.fileno(),msvcrt.LK_UNLCK,1)


if __name__=="__main__":
    run("--neighbor-probe" in sys.argv)
