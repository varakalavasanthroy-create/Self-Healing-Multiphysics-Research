"""Reopen the actual G01 native result and test the retained crack-face map."""
import csv
import hashlib
import json
from pathlib import Path
import re

from ansys.mapdl import reader
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.tri as mtri
import numpy as np

HERE = Path(__file__).resolve().parent
STAGE = HERE.parent/"v20261115_02"


def sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def polynomial(x, y):
    return np.array([1, x, y, x*x, x*y, y*y])


REFERENCE_TRIANGLE = np.array([[0.,0.],[1.,0.],[0.,1.],[.5,0.],[.5,.5],[0.,.5]])
INVERSE_SHAPES = np.linalg.inv(np.array([polynomial(*p) for p in REFERENCE_TRIANGLE]))


def quadratic_minimum(vals):
    coefficients = INVERSE_SHAPES @ vals
    _, b, c, d, e, f = coefficients
    options = list(vals[:3])
    for j, k, m in ((0,1,3),(1,2,4),(2,0,5)):
        aa = 2*(vals[j]+vals[k]-2*vals[m])
        bb = vals[k]-vals[j]-aa
        if aa > 0:
            t = -bb/(2*aa)
            if 0<t<1:
                options.append(vals[j]+bb*t+aa*t*t)
    determinant = 4*d*f-e*e
    if determinant > 0 and d > 0:
        x, y = np.array([e*c-2*f*b,e*b-2*d*c])/determinant
        if x>0 and y>0 and x+y<1:
            options.append(polynomial(x,y)@coefficients)
    return float(min(options))


def face_check(mesh, archived, u, path):
    source_lower = archived["lower_ids"]-1
    source_upper = archived["upper_ids"]-1
    if (source_upper < 0).any() or (source_lower < 0).any():
        raise ValueError("Unexpected crack-face connectivity numbering")
    xyz = mesh["xyz"]
    lower = xyz[source_lower]
    upper = xyz[source_upper]
    assert np.max(abs(lower-upper)) < 1e-12
    dq = u[source_upper]-u[source_lower]
    gaps = dq[...,1]
    assert np.max(abs(archived["lower_m"]-lower-u[source_lower])) < 1e-15
    assert np.max(abs(archived["upper_m"]-upper-u[source_upper])) < 1e-15
    assert np.max(abs(gaps-archived["normal_gap_m"])) < 1e-15
    # Record the in-plane mismatch separately. Matching material coordinates
    # does not by itself bound the gap after projection to a common surface.
    points = lower[..., [0,2]]
    edge = np.transpose(points[:,1:3]-points[:,0,None], (0,2,1))
    dxz = np.linalg.inv(edge)
    magnitude = np.linalg.norm(dq[..., [0,2]], axis=2)
    minima = np.array([quadratic_minimum(g) for g in gaps])
    area = abs(np.linalg.det(edge))/2
    mid_only_mean = gaps[:,3:6].mean(axis=1)
    with path.open("x",newline="") as stream:
        w = csv.writer(stream)
        w.writerow(("facet","mean_x_m","mean_z_m","area_m2","quadratic_minimum_m","mean_gap_m","max_nodal_tangential_shift_m"))
        w.writerows(zip(range(len(area)),points[...,0].mean(axis=1),points[...,1].mean(axis=1),
                        area,minima,mid_only_mean,magnitude.max(axis=1),strict=True))
    return dict(faces=len(area), face_minimum_m=float(minima.min()),
                negative_face_count=int(np.sum(minima < -1e-12)), gap_max_nodal_m=float(gaps.max()),
                nominal_crack_area_m2=float(area.sum()), crack_volume_screen_m3=float(area@mid_only_mean),
                unshared_min_nodal_m=float(gaps[source_lower!=source_upper].min()),
                max_nodal_tangent_m=float(magnitude.max()),
                projection_scope="Matched material parameter nonpenetration. Full closest-point swept contact inactive screen is still pending.",
                max_reference_edge_inverse_per_m=float(np.linalg.norm(dxz,axis=(1,2)).max()))


def run():
    results = []
    pinned = {}
    for level, name in enumerate(("L0_A03","L1_A01")):
        base = STAGE/"runs/G01_C01_M1"/name
        mesh_path = STAGE/"meshes"/f"L{level}"/"mesh.npz"
        mesh = np.load(mesh_path)
        execution = read_json(base/"execution.json")
        config = read_json(base/"input.json")
        transfer = read_json(base/"transfer.json")
        metrics = read_json(base/"metrics.json")
        assert config["core_bulk_Pa"] == 1.5e9
        for path, expected in [(mesh_path,config["mesh_sha256"]),
                               (base/"model.inp",config["deck_sha256"]),
                               (base/"model.rst",transfer["source_rst_sha256"]),
                               *((base/file,digest) for file,digest in execution["outputs"].items())]:
            pinned[path.relative_to(STAGE).as_posix()] = sha(path)
            assert pinned[path.relative_to(STAGE).as_posix()] == expected, str(path)
        state = reader.read_binary(base/"model.rst")
        u = np.loadtxt(base/"displacement.csv",delimiter=",",skiprows=1)
        assert np.array_equal(u[:,0],np.arange(1,len(u)+1))
        u = u[:len(mesh["xyz"]),1:4]
        assert np.isfinite(u).all()
        with np.load(base/"actual_aperture.npz") as surfaces:
            assert surfaces["source_rst_sha256"].item() == transfer["source_rst_sha256"]
            screen=face_check(mesh,surfaces,u,HERE/f"G01_L{level}_APERTURE_AUDIT.csv")
            lower_ids=surfaces["lower_ids"]-1
            gap=surfaces["normal_gap_m"]
        mesh_extent=float(mesh["L_m"])
        tip=float(mesh["tip_m"])
        outer_radius=np.linalg.norm(mesh["xyz"][mesh["tet"][mesh["material"]==2,:4]-1],axis=-1).max()
        screen.update(dict(level=level,source=name,core_pressure_increment_Pa=metrics["pressure_Pa"],
                max_displacement_nm=float(np.linalg.norm(u,axis=1).max()*1e9),
                shell_element_average_principal_max_Pa=metrics["shell_max_element_principal_stress_Pa"],
                energy_J=metrics["strain_energy_solid_plus_core_J"], reaction_work_J=metrics["half_reaction_work_J"],
                energy_relative_difference=metrics["energy_work_relative_error"],
                matlab_tet4_displacement_difference=metrics["independent_MATLAB_linear_vs_MAPDL_quadratic_displacement_relative_L2"],
                saved_time_sets=state.time_values.tolist(), case_cube_side_m=mesh_extent,
                shell_outer_radius_m=float(outer_radius), ligament_m=float(-tip-outer_radius)))
        deck=(base/"model.inp").read_text()
        solution=deck.split("/SOLU",1)[1].split("/POST1",1)[0]
        screen["native_solve_commands"]=len(re.findall(r"^SOLVE\s*$",solution, re.M))
        screen["declared_geometric_nonlinearity"]=re.findall(r"^NLGEOM[, ].*",solution,re.M)
        assert screen["negative_face_count"]==0
        results.append(screen)

        if level == 0:
            xyz=mesh["xyz"]
            mid=np.abs(xyz[:,2])<=3e-6
            fig, ax=plt.subplots(1,3,figsize=(14,4.1),layout="constrained")
            for i, values, title in ((0,np.linalg.norm(u,axis=1),"Total displacement"),
                                     (1,u[:,1],"Opening-direction displacement")):
                chart=ax[i].scatter(xyz[mid,0]*1e6,xyz[mid,1]*1e6,c=values[mid]*1e9,s=2)
                ax[i].set(title=title,xlabel="x (µm)",ylabel="y (µm)",aspect="equal")
                fig.colorbar(chart,ax=ax[i],label="nm")
            p=xyz[lower_ids].reshape(-1,3)
            face_corner=p.reshape(-1,6,3)[:,:3,[0,2]].reshape(-1,2)
            conn=np.arange(len(face_corner)).reshape(-1,3)
            tri=mtri.Triangulation(face_corner[:,0]*1e6,face_corner[:,1]*1e6,conn)
            chart=ax[2].tripcolor(tri,gap[:,:3].ravel()*1e9,shading="gouraud")
            ax[2].set(title="Paired crack opening",xlabel="x (µm)",ylabel="z (µm)",aspect="equal")
            fig.colorbar(chart,ax=ax[2],label="nm")
            fig.savefig(HERE/"G01_NATIVE_DISPLACEMENT_AND_APERTURE.png",dpi=170)
            plt.close(fig)
            stab=np.loadtxt(base/"stress_energy.csv",delimiter=",",skiprows=1)
            conn=mesh["tet"][:,:4]-1
            assert np.array_equal(stab[:,0],np.arange(1,len(conn)+1))
            cent=xyz[conn].mean(axis=1)
            shell=mesh["material"]==2
            fig, ax=plt.subplots(1,2,figsize=(10,4.4),layout="constrained")
            for j,(title,keep) in enumerate((("Matrix and shell section",abs(cent[:,2])<2e-6),
                                            ("Polymer shell section",shell & (abs(cent[:,2])<2e-6)))):
                graphic=ax[j].scatter(cent[keep,0]*1e6,cent[keep,1]*1e6,c=stab[keep,1]/1e6,s=5)
                ax[j].set(title=title,xlabel="x (µm)",ylabel="y (µm)",aspect="equal")
                fig.colorbar(graphic,ax=ax[j],label="Element-averaged principal stress (MPa)")
            fig.savefig(HERE/"G01_NATIVE_PRINCIPAL_STRESS.png",dpi=170)
            plt.close(fig)
    finest = read_json(STAGE/"condensed_results/L2_A01/metrics.json")
    out = dict(direct_native=results, derived_finest=finest, historical_fracture=read_json(STAGE/"FRACTURE_ADMISSION.json"),
               historical_mesh_screen=read_json(STAGE/"MESH_ASSESSMENT.json"), source_sha256=pinned)
    with (HERE/"G01_MODE_I_READBACK.json").open("x",encoding="utf-8") as stream:
        json.dump(out,stream,indent=2)
    print([(r["level"],r["face_minimum_m"],r["core_pressure_increment_Pa"]) for r in results])


if __name__ == "__main__":
    run()
