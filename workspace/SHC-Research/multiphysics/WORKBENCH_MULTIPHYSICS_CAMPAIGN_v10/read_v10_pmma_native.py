
"""Read only a completed G01 Workbench sensitivity result and compare the retained PMMA model."""
import argparse
import csv
import importlib.util
import json
from pathlib import Path
import re
import sys

import numpy as np
from scipy.integrate import quad
from scipy.optimize import brentq

from audit_pmma_interface import HERE, STAGE, V09, audit, digest, load_json

V08 = HERE.with_name("WORKBENCH_MULTIPHYSICS_CAMPAIGN_v08")
V04 = HERE.with_name("WORKBENCH_MULTIPHYSICS_CAMPAIGN_v04")
sys.path.insert(0, str(V04))
from gap_common_projection import BASE, CASE, Trace


def safe_file(path):
    result = path.resolve(strict=True)
    assert result.is_relative_to(HERE), f"Unexpected data path {result}"
    return result


def bind_actual_deck(path, receipt, pmma, attempt=HERE):
    # Allow only the generated work-directory comments and timing metadata to differ.
    original = attempt / receipt["deck"]
    assert digest(original) == receipt["mechanical_deck_sha256"]
    def physical(lines):
        return [line.split("!", 1)[0].strip().lower() for line in lines
                if line.strip() and not line.startswith("!") and not line.lower().startswith(("/title,","_wb_projectscratch_dir(1)"))]
    with original.open(encoding="utf-8") as f0, path.open(encoding="utf-8") as f1:
        assert physical(f0) == physical(f1)
    values = path.read_text(encoding="utf-8").upper()
    for parameter, expected in (("EX", pmma[0]), ("NUXY", pmma[1])):
        assert any(float(value) == expected for value in re.findall(rf"(?m)^MP,{parameter},2,([^,\n]+)", values))
    assert len(re.findall(r"(?m)^TBPT,,", values)) == 82
    baseline = V09 / "MECHANICAL_V09_PREVIEW.dat"
    baseline_lines = baseline.read_text(encoding="utf-8").upper()
    def pv(lines):
        return re.findall(r"(?m)^TBPT,,([^!\n]+)", lines)
    assert pv(values) == pv(baseline_lines)


def scoped_mode_i(displacement):
    path = V09 / "MATERIAL_FRACTURE/g01_mode_i_interaction_integral.py"
    sys.path.insert(0, str(path.parent))
    spec = importlib.util.spec_from_file_location("local_mode_i_v09", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    control = load_json(V08/"G01_L2_LOCAL_FRACTURE.json")["levels"][0]
    records, mesh_info = module.evaluate(0, control, {},
                       actual_u_override=displacement, profiles_um=((3.5, 0, 25), (5.25, 0, 25)))
    old = load_json(V09/"MECHANICAL_V09_NATIVE_50NM_FRACTURE.json")["windows"]
    for new, reference in zip(records, old):
        assert new["radius_um"] == reference["radius_um"]
        new["V09_weighted_KI_Pa_sqrt_m"] = reference["interaction_KI_Pa_sqrt_m"]
        new["weighted_KI_ratio_to_V09"] = new["interaction_KI_Pa_sqrt_m"]/new["V09_weighted_KI_Pa_sqrt_m"]
    return {"windows": records, "epoxy_only_layout": mesh_info, "implementation_sha256": digest(path)}


def main():
    from ansys.dpf import core as dpf
    from ansys.mapdl import reader

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rst", type=Path, required=True)
    parser.add_argument("--hydro", type=Path)
    parser.add_argument("--attempt-dir", type=Path, default=HERE)
    parser.add_argument("--shell-modulus", type=float, required=True)
    parser.add_argument("--output-prefix", default="G01_PMMA_SHELL_SENSITIVITY")
    args = parser.parse_args()
    assert re.fullmatch("[A-Za-z0-9_]+", args.output_prefix)
    rst = safe_file(args.rst)
    solve_dir = rst.parent
    hydro = safe_file(args.hydro or solve_dir/"v09_hydro_readback.csv")
    solve_out, solved_deck = map(safe_file, (solve_dir/"solve.out", solve_dir/"ds.dat"))
    attempt = args.attempt_dir.resolve(strict=True)
    assert attempt.is_dir() and attempt.is_relative_to(HERE)
    receipt = load_json(attempt/"MECHANICAL_V10_PRE_SOLVE_RECEIPT.json")
    plan = load_json(attempt/"MECHANICAL_V10_PLAN.json")
    pmma = (float(plan["pmma_Young_Pa"]), float(plan["pmma_poisson_retained"]))
    assert args.shell_modulus == pmma[0] and receipt["status"] == "PASS"
    assert "Mechanical completion state: Solved" in (attempt/"MECHANICAL_NATIVE_SOLVE.log").read_text()
    bind_actual_deck(solved_deck, receipt, pmma, attempt)
    transcript=solve_out.read_text(errors="replace")
    assert re.search(r"3\s+3702\s+HSFLD242",transcript) and "*** ERROR ***" not in transcript
    steps=plan["steps"]
    load_substeps=int(steps["step_2_substeps"])
    expected_time=np.linspace(steps["step_1_time_s"],steps["step_2_end_time_s"],load_substeps+1)
    expected_load=np.linspace(steps["step_1_support_separation_m"],steps["step_2_support_separation_m"],load_substeps+1)
    assert len(re.findall(r"SUBSTEP\s+\d+\s+COMPLETED",transcript))==len(expected_time)
    with hydro.open(newline="") as f:
        direct = list(csv.DictReader(f))
    assert len(direct) == len(expected_time)
    native = reader.read_binary(rst)
    np.testing.assert_allclose(native.time_values, expected_time, rtol=0., atol=1e-13)
    assert any(list(ids)==[3,242] for ids in native.mesh.ekey)
    mesh = STAGE/"meshes/L0/mesh.npz"
    old_index = {v["path"]:v["sha256"] for v in load_json(V09/"NATIVE_MANIFEST.json")["files"]}
    assert digest(mesh) == old_index[mesh.relative_to(HERE.parents[1]).as_posix()]
    with np.load(mesh) as source:
        xyz=source["xyz"]
        conn, mat=source["tet"]-1, source["material"]
        cavity_faces, b=source["cavity_faces"]-1, source["cavity_b"]
        v0=float(source["volume_core"])
    n=len(xyz)
    assert n == 155241 and len(conn) == 105591
    server=dpf.start_local_server(ansys_path="C:/Program Files/ANSYS Inc/v261",
                                  config=dpf.AvailableServerConfigs.InProcessServer, as_global=False)
    model=dpf.Model(str(rst),server=server)
    assert "MKS" in str(model.metadata.result_info.unit_system)
    trace=Trace(BASE/CASE[0],0)
    np.testing.assert_array_equal(xyz,trace.xyz)
    qp=np.stack(np.meshgrid(np.linspace(trace.xlo+.25e-6,trace.xhi-.030e-6,110),
                             np.linspace(trace.zlo+.25e-6,trace.zhi-.25e-6,81)),axis=-1).reshape(-1,2)
    bulk, p0, gas=(float(plan[k]) for k in ("retained_liquid_bulk_modulus_Pa",
                         "absolute_initial_pressure_Pa","conditional_initial_gas_volume_fraction"))
    ref_tol=plan["predeclared_acceptance"]
    def phase_volume_change(pa):
        dp=pa-p0
        return v0*((1-gas)*np.expm1(-dp/bulk)+gas*np.expm1(np.log(p0/pa)))
    rows=[]
    prev_displacement=prev_force=work=0.
    for i,(state, time, gap_control) in enumerate(zip(direct,native.time_values,expected_load),1):
        assert int(float(state["set"]))==i
        assert abs(time-float(state["time"]))<1e-13
        gauge=float(state["hdsp_Pa"])
        pa=p0+gauge
        original=float(state["original_volume_m3"])
        actual=float(state["current_volume_m3"])
        assert abs(original/v0-1)<1e-6 and pa>0
        f=model.results.displacement.on_time_scoping([i]).eval()[0]
        identifiers=np.asarray(f.scoping.ids)
        u=np.full(xyz.shape,np.nan)
        mask=(identifiers>0)&(identifiers<=n)
        u[identifiers[mask]-1]=f.data[mask]
        assert np.isfinite(u).all()
        volume_displacement=float(np.sum(b*u))
        predicted=brentq(lambda value: phase_volume_change(value)-volume_displacement,
                         15000.,160000.,xtol=1e-9)
        energy=model.results.stiffness_matrix_energy.on_time_scoping([i]).eval()[0]
        ids=np.asarray(energy.scoping.ids)
        assert (ids<=105591).sum()==105591
        solid_energy=float(np.asarray(energy.data)[ids<=105591].sum())
        liquid= v0*quad(lambda p:(p-p0)*((1-gas)*np.exp(-(p-p0)/bulk)/bulk+gas*p0/p**2),
                        p0,pa,epsabs=1e-14)[0]
        forces,nodes,dof=native.nodal_reaction_forces(i-1)
        support=(nodes<=n)&(dof==2)
        coord=xyz[np.clip(nodes-1,0,n-1),1]
        top=float(forces[support&np.isclose(coord,xyz[:,1].max(),rtol=0,atol=1e-15)].sum())
        bottom=float(forces[support&np.isclose(coord,xyz[:,1].min(),rtol=0,atol=1e-15)].sum())
        assigned=(top-bottom)/2
        work+=(assigned+prev_force)*(gap_control-prev_displacement)/2
        prev_force,prev_displacement=assigned,gap_control
        cert,_,gap=trace.state(u,qp,time)
        row={"set":i,"time_s":float(time),"support_separation_m":float(gap_control),
             "native_HDSP_Pa":gauge,"conditional_native_absolute_pressure_Pa":pa,
             "independent_EOS_pressure_by_solid_displacement_Pa":predicted,
             "pressure_native_minus_independent_Pa":pa-predicted,
             "native_cavity_mass_kg":float(state["fluid_mass_kg"]),
             "native_cavity_volume_change_m3":actual-original,
             "displacement_reconstructed_volume_change_m3":volume_displacement,
             "top_reaction_N":top,"bottom_reaction_N":bottom,
             "axial_force_balance_N":float(forces[support].sum()),
             "external_support_work_J":work,"native_solid_energy_J":solid_energy,"reconstructed_core_potential_J":liquid,
             "relative_work_energy_error":abs(work-solid_energy-liquid)/(solid_energy+liquid) if i>1 else None,
             "max_solid_deformation_m":float(np.linalg.norm(u,axis=1).max()),
             "max_sampled_signed_crack_gap_m":float(gap.max()),"gap_certificate":cert}
        rows.append(row)
    s, table = audit(xyz,conn,mat,u,cavity_faces,b,rows[-1]["native_HDSP_Pa"],pmma=pmma)
    s["terminal_native_solid_energy_relative_mismatch"]=abs(s["reconstructed_total_solid_energy_J"]/rows[-1]["native_solid_energy_J"]-1.)
    assert s["terminal_native_solid_energy_relative_mismatch"] < 1e-4
    v09_base=load_json(HERE/"G01_PMMA_INTERFACE_V10.json")["meshes"][0]
    v09_native=load_json(V09/"MECHANICAL_V09_READBACK.json")["states"][-1]
    ref_mass=rows[0]["native_cavity_mass_kg"]
    checks={
       "native_zero_reference_pressure":abs(rows[0]["native_HDSP_Pa"])<=ref_tol["initial_hdsp_absolute_max_Pa"],
       "independent_EOS_pressure":max(abs(row["pressure_native_minus_independent_Pa"]) for row in rows)<=ref_tol["eos_pressure_from_native_geometry_max_difference_Pa"],
       "native_fluid_mass_conserved":max(abs(row["native_cavity_mass_kg"]/ref_mass-1.) for row in rows)<=ref_tol["relative_fluid_inventory_error_max"],
       "energy_work":max(row["relative_work_energy_error"] for row in rows[1:])<=ref_tol["relative_external_work_energy_max"],
       "supported_positive_absolute_pressure":min(row["conditional_native_absolute_pressure_Pa"] for row in rows)>=ref_tol["actual_positive_pressure_screen_min_Pa"],
       "strict_all_saved_gap_certificate":all(row["gap_certificate"]["continuum_guarded_nonnegative"] for row in rows),
       "loaded_sets_gap_certificate":all(row["gap_certificate"]["continuum_guarded_nonnegative"] for row in rows[1:]),
    }
    fracture=scoped_mode_i(u)
    result={
       "model_id":plan["model_id"],"PMMA_E_Pa":pmma[0],"PMMA_nu":pmma[1],
       "new_native_Mechanical_scope":"Stationary intact 50 nm elastically bonded G01 configuration with identical V09 conditional P-V data and reduced shell modulus. Existing physical admissions remain unchanged.",
       "checks":checks,"states":rows,"terminal_interface_and_PMMA":s,"weighted_epoxy_fracture":fracture,
       "V09_comparison":{
          "terminal_pressure_change_Pa":rows[-1]["conditional_native_absolute_pressure_Pa"]-v09_native["conditional_native_absolute_pressure_Pa"],
          "terminal_gap_fractional_change":rows[-1]["max_sampled_signed_crack_gap_m"]/v09_native["max_sampled_signed_crack_gap_m"]-1.,
          "terminal_gauss_PMMA_max_principal_stress_fractional_change":s["PMMA_gauss_principal_stress_Pa"]["max"]/v09_base["PMMA_gauss_principal_stress_Pa"]["max"]-1.,
          "terminal_gauss_PMMA_max_principal_strain_fractional_change":s["PMMA_gauss_principal_strain"]["max"]/v09_base["PMMA_gauss_principal_strain"]["max"]-1.,
          "terminal_interface_p99_projected_normal_fractional_change":s["outer_projected_tensile_normal_Pa"]["p99"]/v09_base["outer_projected_tensile_normal_Pa"]["p99"]-1.,
          "terminal_interface_p99_projected_shear_fractional_change":s["outer_projected_shear_Pa"]["p99"]/v09_base["outer_projected_shear_Pa"]["p99"]-1.,
          "solver_algorithm_note":plan["newton"]
       },
       "native_files":[{"path":f.relative_to(HERE).as_posix(),"bytes":f.stat().st_size,"sha256":digest(f)}
                        for f in (rst,hydro,solve_out,solved_deck)],
    }
    checks = {name: bool(passed) for name, passed in checks.items()}
    result["checks"] = checks
    encoded = json.dumps(result, indent=2, allow_nan=False)
    destination=HERE/(args.output_prefix+".json")
    with destination.open("x",encoding="utf-8") as output:
        output.write(encoded + "\n")
    with (HERE/(args.output_prefix+"_STATES.csv")).open("x",newline="",encoding="utf-8") as output:
        w=csv.DictWriter(output,[k for k in rows[0] if k!="gap_certificate"],extrasaction="ignore")
        w.writeheader(); w.writerows(rows)
    with (HERE/(args.output_prefix+"_FACETS.csv")).open("x",newline="",encoding="utf-8") as output:
        w=csv.writer(output)
        w.writerow(("x_m","y_m","z_m","nx","ny","nz","area_m2",
                         "projected_normal_traction_face_average_Pa","projected_shear_traction_face_average_Pa"))
        w.writerows(table)
    print(json.dumps({"checks":checks,"terminal_pressure_Pa":rows[-1]["conditional_native_absolute_pressure_Pa"],
                     "terminal_max_principal_shell_stress_Pa":s["PMMA_gauss_principal_stress_Pa"]["max"],
                     "V09_comparison":result["V09_comparison"]},indent=2))

if __name__=="__main__":
    main()
