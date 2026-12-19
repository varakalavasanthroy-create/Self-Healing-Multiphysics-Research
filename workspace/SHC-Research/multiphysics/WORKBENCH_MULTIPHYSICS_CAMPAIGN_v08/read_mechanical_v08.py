
"""Read Mechanical's result binary and compare load sets with the admitted archived model."""
import csv
import hashlib
import json
from pathlib import Path
import re
import sys

from ansys.dpf import core as dpf
from ansys.mapdl import reader
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

HERE = Path(__file__).resolve().parent
V04 = HERE.parent / "WORKBENCH_MULTIPHYSICS_CAMPAIGN_v04"
sys.path.insert(0, str(V04))
from gap_common_projection import BASE, CASE, Trace

WORK = HERE / "G01_Mode_I_V08_files/dp0/SYS-1/MECH"

def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream,"sha256").hexdigest()

def write_json(path, data):
    with path.open("x", encoding="utf-8") as stream:
        json.dump(data, stream, indent=2, allow_nan=False)
        stream.write("\n")

def main():
    assert "Mechanical completion state: Solved" in (HERE / "MECHANICAL_NATIVE_SOLVE.log").read_text()
    rst, = WORK.glob("*.rst")
    solve = WORK / "solve.out"
    output = solve.read_text(errors="strict")
    assert re.search(r"20001\s+3702\s+HSFLD242", output)
    assert len(re.findall(r"SUBSTEP\s+\d+\s+COMPLETED", output)) == 4
    assert "*** ERROR ***" not in output
    results = reader.read_binary(rst)
    assert np.array_equal(results.time_values, [.25, .5, .75, 1.])
    assert any(list(row)==[20001,242] for row in results.mesh.ekey)
    server = dpf.start_local_server(ansys_path=r"C:/Program Files/ANSYS Inc/v261",
                                    config=dpf.AvailableServerConfigs.InProcessServer, as_global=False)
    model = dpf.Model(str(rst), server=server)
    trace = Trace(BASE / CASE[0], 0)
    xyz = trace.xyz
    n = len(xyz)
    assert n == 155241 and np.count_nonzero(results.mesh.nnum==155242) == 1
    with np.load(BASE.parents[1] / "meshes/L0/mesh.npz") as mesh:
        b = mesh["cavity_b"]
        vol = float(mesh["volume_core"])
    historical = json.loads((V04 / "MECH_NATIVE_POSTPROCESS_SOLID_NODES.json").read_text(encoding="utf-8"))
    old = historical["states"]
    qp = np.stack(np.meshgrid(np.linspace(trace.xlo+.25e-6,trace.xhi-.002e-6,110),
                              np.linspace(trace.zlo+.25e-6,trace.zhi-.25e-6,81)),axis=-1).reshape(-1,2)
    ti = 0.
    previous_axial_force = 0.
    work = 0.
    rows=[]
    for index,time in enumerate(results.time_values,1):
        field = model.results.displacement.on_time_scoping([index]).eval()[0]
        a = np.full((n,3), np.nan)
        ids = np.asarray(field.scoping.ids)
        physical = ids <= n
        a[ids[physical]-1] = field.data[physical]
        assert np.isfinite(a).all()
        cert, _, sample_gap = trace.state(a, qp, float(time))
        rf, node, dof = results.nodal_reaction_forces(index-1)
        disp = a[np.clip(node-1,0,n-1),1]
        top = float(rf[(dof==2)&(node<=n)&(disp>0)].sum())
        bottom = float(rf[(dof==2)&(node<=n)&(disp<0)].sum())
        axial_force = .5*(top-bottom)
        work += .5*(axial_force+previous_axial_force)*1e-8*(float(time)-ti)
        previous_axial_force, ti = axial_force, float(time)
        solid_energy = model.results.stiffness_matrix_energy.on_time_scoping([index]).eval()[0]
        energy_ids = np.asarray(solid_energy.scoping.ids)
        stored = float(np.asarray(solid_energy.data)[energy_ids<=105591].sum())
        assert np.count_nonzero(energy_ids<=105591) == 105591
        cavity_delta_volume = float(np.sum(b*a))
        cavity_pressure = -1.5e9*cavity_delta_volume/vol
        cavity_energy = vol*cavity_pressure**2/(2*1.5e9)
        prev = old[index-1]
        row={"set":index,"time":float(time),"top_reaction_N":top,"bottom_reaction_N":bottom,
             "axial_force_balance_N":float(rf[(dof==2)&(node<=n)].sum()),
             "solid_energy_J":stored,"reconstructed_linear_cavity_energy_J":cavity_energy,
             "external_prescribed_displacement_work_J":work,
             "relative_work_energy_difference":abs(work-stored-cavity_energy)/(stored+cavity_energy),
             "cavity_increment_from_volume_Pa":cavity_pressure,
             "archived_direct_native_V04_pressure_increment_Pa":prev["core_pressure_increment_Pa"],
             "relative_pressure_difference_vs_V04":abs(cavity_pressure/prev["core_pressure_increment_Pa"]-1),
             "maximum_displacement_m":float(np.linalg.norm(a,axis=-1).max()),
             "maximum_sampled_common_projected_gap_m":float(sample_gap.max()),
             "minimum_sampled_common_projected_gap_m":float(sample_gap.min()),
             "projected_gap_certificate":cert}
        rows.append(row)
    stress = dpf.operators.result.stress_von_mises(data_sources=model.metadata.data_sources, time_scoping=[4], requested_location=dpf.locations.nodal, server=server).outputs.fields_container()[0]
    ids = np.asarray(stress.scoping.ids)
    solid = (ids<=n)&np.isfinite(stress.data)
    coord = xyz[ids[solid]-1]
    values = stress.data[solid]*1e-6
    mid = np.abs(coord[:,2])<=2e-6
    fig,ax=plt.subplots(figsize=(6.6,5.1),layout="constrained")
    image=ax.scatter(coord[mid,0]*1e6,coord[mid,1]*1e6,c=values[mid],s=5,cmap="viridis")
    fig.colorbar(image,ax=ax,label="Nodal equivalent stress (MPa)")
    ax.set(xlabel="x (micrometres)",ylabel="y (micrometres)",aspect="equal",
           title="G01 Mode I | Mechanical terminal material section")
    fig.savefig(HERE/"G01_V08_NATIVE_STRESS_SECTION.png",dpi=180)
    plt.close(fig)
    report={"rst":rst.relative_to(HERE).as_posix(),"rst_sha256":digest(rst),
            "native_solver_output":solve.relative_to(HERE).as_posix(),"output_sha256":digest(solve),
            "actual_cavity_elements":3702,"pressure_node":155242,"element_types":results.mesh.ekey.tolist(),
            "terminal_nodal_equivalent_stress_Pa":float(values.max()*1e6),"native_solver_warning_count":output.count("*** WARNING ***"),
            "pressure_evidence_scope":"Cavity pressure reconstructed from actual Mechanical displacement and archived oriented cavity volume derivative. Compared against V04 native POST1 HDSP. This is not a direct read of V08 HDSP.",
            "states":rows}
    write_json(HERE/"MECHANICAL_V08_NATIVE_READBACK.json",report)
    with (HERE/"MECHANICAL_V08_LOAD_PATH.csv").open("x",newline="",encoding="utf-8") as out:
        writer=csv.DictWriter(out,fieldnames=list(rows[0])[:-1],extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)
    print(json.dumps({key:value for key,value in rows[-1].items() if key!="projected_gap_certificate"},indent=2))

if __name__=="__main__":
    main()
