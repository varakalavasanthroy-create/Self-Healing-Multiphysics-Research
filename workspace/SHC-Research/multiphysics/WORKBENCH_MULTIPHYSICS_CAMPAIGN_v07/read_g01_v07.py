"""Certify saved crack gaps and read native G01 deformation, stress and energy."""
import csv
import json
from pathlib import Path
import sys

from ansys.dpf import core as dpf
from ansys.mapdl import reader
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from prepare_v07_inputs import sha, read, write

HERE=Path(__file__).resolve().parent
V04=HERE.with_name("WORKBENCH_MULTIPHYSICS_CAMPAIGN_v04")
sys.path.insert(0,str(V04))
from gap_common_projection import BASE, CASE, STAGE, Trace


def terminal_plot(rst, u, coordinates):
    ids, sc = rst.nodal_stress(1)
    tensor=sc[:,:6]
    take=(ids!=155242)&np.isfinite(tensor).all(axis=1)&(abs(coordinates[ids,2])<=2e-6)
    xx, yy, zz, xy, yz, xz=tensor[take].T
    vm=np.sqrt(.5*((xx-yy)**2+(yy-zz)**2+(zz-xx)**2)+3*(xy**2+yz**2+xz**2))
    pos=coordinates[ids[take],:2]*1e6
    fig, axes=plt.subplots(1,2,figsize=(10.7,4.8),layout="constrained",sharey=True)
    for ax, field, title, unit in zip(axes, (np.linalg.norm(u[ids[take]],axis=1)*1e9,vm*1e-6),
                      ("Total displacement","Nodal von Mises stress"),("nm","MPa")):
        points=ax.scatter(*pos.T,c=field,s=7,edgecolors="none",cmap="viridis")
        ax.set(xlabel="x (µm)",title=title,aspect="equal")
        fig.colorbar(points,ax=ax,label=unit)
    axes[0].set(ylabel="y (µm)")
    fig.suptitle("G01 ±200 nm virtual-area study · larger crack shape · 30 nm support separation")
    fig.savefig(HERE/"G01_NATIVE_STRESS_DEFORMATION.png",dpi=175)
    plt.close(fig)


def main():
    plan=read(HERE/"G01_SCALING_PLAN.json")
    matlab=read(HERE/"MATLAB_V07_RESULTS.json")
    trace=Trace(BASE/CASE[0],0)
    matched=np.loadtxt(V04/"G01_PHYSICAL_GAP_L0_PROJECTION.csv",delimiter=",",skiprows=1,usecols=(0,1))
    matched=matched[matched[:,0]<trace.front_x-.23e-6]
    volume=read(V04/"MATLAB_V04_RESULTS.json")["G01_native_geometry_cavity_checks"][0]["initial_volume_m3"]
    with np.load(STAGE/"meshes/L0/mesh.npz") as mesh:
        material=mesh["material"]
    server=dpf.start_local_server(ansys_path=r"C:\Program Files\ANSYS Inc\v261",
                                  config=dpf.AvailableServerConfigs.InProcessServer,as_global=False)
    cases={}
    project=HERE/"G01_Mode_I_V07_files"/"dp0"
    for variant in plan["cases"]:
        staged,=project.rglob(variant["deck"])
        assert sha(staged)==variant["sha256"]
        folder=staged.parent
        native=folder/(variant["job"]+".rst")
        output=folder/"workbench_main.out"
        stresses=folder/"element_response.csv"
        energies=folder/"scaled_energy.csv"
        log=output.read_text(errors="replace")
        assert "*** ERROR ***" not in log and "RUN COMPLETED" in log
        assert log.count("SOLUTION CONVERGED AFTER")>=2
        rst=reader.read_binary(native)
        assert np.array_equal(rst.time_values,[.5,1.]) and np.array_equal(rst.mesh.ekey,[[1,187],[2,242]])
        model=dpf.Model(str(native),server=server)
        coordinates=np.full((len(trace.xyz)+2,3),np.nan)
        coordinates[rst.mesh.nnum]=rst.mesh.nodes
        energy=np.genfromtxt(energies,delimiter=",",names=True,encoding="ascii")
        stress=np.genfromtxt(stresses,delimiter=",",names=True,encoding="ascii")
        assert np.array_equal(energy["time"],rst.time_values)
        assert len(stress)==2*len(material)
        u=np.full_like(coordinates,np.nan)
        points=[]
        for step,t in enumerate(rst.time_values):
            field=model.results.displacement.on_time_scoping([step+1]).eval()[0]
            u.fill(np.nan)
            u[field.scoping.ids]=field.data
            assert np.isfinite(u[1:-1]).all()
            shift=u[1:-1]+coordinates[1:-1]-trace.xyz
            gap,_,_=trace.state(shift,matched,t)
            rf,ids,dof=rst.nodal_reaction_forces(step)
            axial=dof==2
            disp=u[ids[axial],1]
            expected=.5*plan["load_end_displacement_m"]*t
            assert np.all((abs(disp)<2e-15)|(abs(abs(disp)-expected)<2e-15))
            e=energy[step]
            p=float(e["pressure_Pa"])
            elastic=float(e["solid_energy_J"])
            fluid=volume*p*p/(2*1.5e9)
            work=.5*float(np.dot(rf[axial],disp))
            selected=stress[stress["time"]==t]
            assert np.array_equal(selected["element"],np.arange(1,len(material)+1))
            assert np.isfinite(selected["s1_Pa"]).all() and np.isfinite(selected["von_mises_Pa"]).all()
            region={
                region:{"maximum_element_averaged_principal_Pa":float(selected["s1_Pa"][material==mid].max()),
                        "maximum_element_averaged_von_mises_Pa":float(selected["von_mises_Pa"][material==mid].max())}
                for mid,region in enumerate(("matrix","shell"),1)}
            points.append({"solver_time":float(t),"support_separation_nm":float(2*expected*1e9),
                           "gap":gap,"maximum_deformation_m":float(np.linalg.norm(u[1:-1],axis=1).max()),
                           **region,"cavity_pressure_increment_Pa":p,"solid_strain_energy_J":elastic,
                           "cavity_energy_J":fluid,"total_energy_J":elastic+fluid,
                           "support_half_work_J":work,"work_energy_relative":abs(work/(elastic+fluid)-1),
                           "net_axial_reaction_N":float(rf[axial].sum())})
        if variant["label"]=="more":
            terminal_plot(rst,u,coordinates)
        companions=(staged,native,output,stresses,energies,folder/(variant["job"]+".mntr"))
        cases[variant["label"]]={"states":points,"native_warning_count":log.count("*** WARNING ***"),
                                 "source_files":{f.relative_to(HERE).as_posix():sha(f) for f in companions}}
        del model,rst,field
    rows=[]
    for step,(small,large) in enumerate(zip(cases["less"]["states"],cases["more"]["states"])):
        dA=plan["one_face_delta_area_m2"]
        window=(small["total_energy_J"]-large["total_energy_J"])/dA
        half=(small["support_half_work_J"]-large["support_half_work_J"])/dA
        expected=matlab["coarse_paired_predicted_G_J_m2"][step]
        rows.append({"support_separation_nm":small["support_separation_nm"],"G_J_m2":window,
                     "support_half_work_G_J_m2":half,"prediction_G_J_m2":expected,
                     "relative_quadratic_G_difference":abs(window/expected-1),
                     "relative_paired_work_G_difference":abs(half/window-1),
                     "maximum_open_gap_nm":max(a["gap"]["physical_sample_normal_max_m"]*1e9 for a in (small,large)),
                     "both_saved_gaps_nonnegative":all(a["gap"]["continuum_guarded_nonnegative"] and
                        a["gap"]["physical_sample_negative_count"]==0 for a in (small,large)),
                     "maximum_matrix_principal_MPa":max(a["matrix"]["maximum_element_averaged_principal_Pa"]*1e-6 for a in (small,large)),
                     "maximum_shell_principal_MPa":max(a["shell"]["maximum_element_averaged_principal_Pa"]*1e-6 for a in (small,large)),
                     "most_negative_core_increment_kPa":min(a["cavity_pressure_increment_Pa"]*1e-3 for a in (small,large))})
    passed=all(r["relative_quadratic_G_difference"]<=.05 and r["relative_paired_work_G_difference"]<=.05
               and r["both_saved_gaps_nonnegative"] for r in rows)
    write("G01_V07_NATIVE_LOAD_STUDY.json",{"cases":cases,"results":rows,
          "diagnostic_outcome":"PASS_IN_TESTED_NUMERICAL_SCOPE" if passed else "REJECTED",
          "scope":"Coarse stationary fixed-crack numerical probe at 15 and 30 nm with same virtual crack-area interval. Does not extend V06 admission."})
    with (HERE/"G01_V07_NATIVE_LOAD_STUDY.csv").open("x",encoding="utf-8",newline="") as out:
        w=csv.DictWriter(out,fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print(json.dumps(rows,indent=2))


if __name__=="__main__":
    main()
