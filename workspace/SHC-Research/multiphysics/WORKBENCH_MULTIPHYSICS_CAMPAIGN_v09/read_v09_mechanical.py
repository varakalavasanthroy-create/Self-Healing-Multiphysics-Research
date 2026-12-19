
"""Verify the conditional partial-fill Workbench result against native and independent evidence."""
import csv
import hashlib
import json
from pathlib import Path
import re
import sys
from zipfile import ZipFile

from ansys.dpf import core as dpf
from ansys.mapdl import reader
import numpy as np
from scipy.integrate import quad

HERE=Path(__file__).resolve().parent
V04=HERE.with_name("WORKBENCH_MULTIPHYSICS_CAMPAIGN_v04")
sys.path.insert(0,str(V04))
from gap_common_projection import BASE,CASE,Trace

WORK=HERE/"G01_Mode_I_V09_files/dp0/SYS-1/MECH"

def load(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))

def hash_file(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f,"sha256").hexdigest()

def save(path,value):
    with path.open("x",encoding="utf-8") as f:
        json.dump(value,f,indent=2,allow_nan=False)
        f.write("\n")

def main():
    plan=load(HERE/"MECHANICAL_V09_PLAN.json")
    assert hash_file(HERE/"MATLAB_V09_CAVITY_RESULTS.json")==plan["matlab_results_sha256"]
    ref=load(HERE/"MATLAB_V09_CAVITY_RESULTS.json")
    inputs=load(HERE/"CAVITY_INPUTS.json")
    limits=plan["predeclared_acceptance"]
    completed="Mechanical completion state: Solved" in (HERE/"MECHANICAL_NATIVE_SOLVE.log").read_text()
    assert completed
    rst,=WORK.glob("*.rst")
    output=WORK/"solve.out"
    transcript=output.read_text(errors="replace")
    assert re.search(r"3\s+3702\s+HSFLD242",transcript) and "*** ERROR ***" not in transcript
    assert len(re.findall(r"SUBSTEP\s+\d+\s+COMPLETED",transcript))==5
    direct,=WORK.rglob("v09_hydro_readback.csv")
    with direct.open(newline="") as f:
        export=list(csv.DictReader(f))
    assert len(export)==5 and [int(float(v["set"])) for v in export]==[1,2,3,4,5]
    r=reader.read_binary(rst)
    time=np.array([0.1,0.325,0.55,0.775,1.0])
    assert np.allclose(r.time_values,time,rtol=0,atol=1e-13)
    assert any(list(ids)==[3,242] for ids in r.mesh.ekey)
    server=dpf.start_local_server(ansys_path="C:/Program Files/ANSYS Inc/v261",
                                  config=dpf.AvailableServerConfigs.InProcessServer,as_global=False)
    model=dpf.Model(str(rst),server=server)
    assert "MKS" in str(model.metadata.result_info.unit_system)
    trace=Trace(BASE/CASE[0],0)
    n=len(trace.xyz)
    with np.load(BASE.parents[1]/"meshes/L0/mesh.npz") as m:
        b=m["cavity_b"]
        material=m["material"]
    qp=np.stack(np.meshgrid(np.linspace(trace.xlo+.25e-6,trace.xhi-.030e-6,110),
                             np.linspace(trace.zlo+.25e-6,trace.zhi-.25e-6,81)),axis=-1).reshape(-1,2)
    V0=ref["volume_m3"]
    p0=ref["native_candidate_initial_absolute_Pa"]
    phi=ref["native_candidate_gas_fraction"]
    K=inputs["bulk_modulus_Pa"]
    m0=V0*ref["native_candidate_density_kg_m3"]
    C=inputs["free_volume_increment_over_V0_at_ref_load"]/inputs["reference_uy_separation_m"]
    B=inputs["structure_volume_compliance_over_V0_per_Pa"]
    prevf=0.
    prevu=0.
    work=0.
    rows=[]
    u_last=None
    for idx,(direct_set,expected) in enumerate(zip(export,ref["native_candidate_rows_u_Pabs_dP_VoverV0"]),1):
        given,matlab_p,matlab_dp,matlab_ratio=expected
        saved_time=float(direct_set["time"])
        assert abs(saved_time-time[idx-1])<1e-10
        dp=float(direct_set["hdsp_Pa"])
        actual_volume=float(direct_set["current_volume_m3"])
        original_volume=float(direct_set["original_volume_m3"])
        fluid_mass=float(direct_set["fluid_mass_kg"])
        direct_change=actual_volume-original_volume
        pressure=p0+dp
        assert pressure>0 and abs(original_volume/V0-1)<1e-6
        f=model.results.displacement.on_time_scoping([idx]).eval()[0]
        identifiers=np.asarray(f.scoping.ids)
        trial=np.full((n,3),np.nan)
        mask=(identifiers>0)&(identifiers<=n)
        trial[identifiers[mask]-1]=f.data[mask]
        assert np.isfinite(trial).all()
        u_last=trial
        geom_dv=float(np.sum(trial*b))
        cert,_,gap=trace.state(trial,qp,saved_time)
        forces,nodes,dof=r.nodal_reaction_forces(idx-1)
        coord=trace.xyz[np.clip(nodes-1,0,n-1),1]
        support=(nodes<=n)&(dof==2)
        top=float(forces[support&np.isclose(coord,trace.xyz[:,1].max(),rtol=0,atol=1e-15)].sum())
        bottom=float(forces[support&np.isclose(coord,trace.xyz[:,1].min(),rtol=0,atol=1e-15)].sum())
        f_axial=(top-bottom)/2
        work+=(f_axial+prevf)*(given-prevu)/2
        prevf,prevu=f_axial,given
        energy=model.results.stiffness_matrix_energy.on_time_scoping([idx]).eval()[0]
        ids=np.asarray(energy.scoping.ids)
        solid=float(np.asarray(energy.data)[ids<=105591].sum())
        assert (ids<=105591).sum()==105591
        eos_potential=V0*quad(lambda p:(p-p0)*((1-phi)*np.exp(-(p-p0)/K)/K + phi*p0/p**2),
                             p0,pressure,epsabs=1e-14)[0]
        predicted_dv=V0*(matlab_ratio-1)
        reconstructed_eos_dv=V0*((1-phi)*np.expm1(-dp/K)+phi*np.expm1(np.log(p0/pressure)))
        error=abs(work-solid-eos_potential)/max(1e-25,solid+eos_potential)
        row={"set":idx,"time_s":saved_time,"support_separation_m":given,
             "native_HDSP_Pa":dp,"conditional_native_absolute_pressure_Pa":pressure,
             "matlab_predicted_absolute_pressure_Pa":matlab_p,"pressure_error_Pa":dp-matlab_dp,
             "nominal_cavity_reference_volume_m3":V0,"native_reference_volume_m3":original_volume,
             "native_cavity_volume_change_m3":direct_change,"native_cavity_volume_m3":actual_volume,
             "matlab_predicted_cavity_volume_change_m3":predicted_dv,"displacement_reconstructed_cavity_change_m3":geom_dv,
             "eos_volume_change_reconstructed_m3":reconstructed_eos_dv,
             "native_to_matlab_volume_change_relative_error":None if given==0 else abs(direct_change/predicted_dv-1),
             "native_cavity_mass_kg":fluid_mass,"fluid_mass_error_relative":abs(fluid_mass/m0-1),
             "top_reaction_N":top,"bottom_reaction_N":bottom,"axial_force_balance_N":float(forces[support].sum()),
             "external_support_work_J":work,"solid_elastic_energy_J":solid,"reconstructed_core_potential_J":eos_potential,
             "relative_work_energy_error":None if given==0 else error,
             "max_solid_deformation_m":float(np.linalg.norm(trial,axis=1).max()),
             "max_sampled_signed_crack_gap_m":float(gap.max()),"gap_certificate":cert}
        rows.append(row)
    stress=dpf.operators.result.stress_principal_1(data_sources=model.metadata.data_sources,
           time_scoping=[5],requested_location=dpf.locations.elemental,server=server).outputs.fields_container()[0]
    eid=np.asarray(stress.scoping.ids)
    is_solid=(eid>0)&(eid<=len(material))
    solid_material=material[eid[is_solid]-1]
    values=np.asarray(stress.data)[is_solid]
    metrics={
       "native_element_averaged_matrix_max_principal_stress_Pa":float(values[solid_material==1].max()),
       "native_element_averaged_shell_max_principal_stress_Pa":float(values[solid_material==2].max()),
       "checks":{
           "zero_reference_pressure":abs(rows[0]["native_HDSP_Pa"])<=limits["initial_hdsp_absolute_max_Pa"],
           "matlab_absolute_pressure":max(abs(x["pressure_error_Pa"]) for x in rows)<=limits["native_minus_matlab_delta_pressure_abs_max_Pa"],
           "matlab_relative_volume_increments":max(x["native_to_matlab_volume_change_relative_error"] for x in rows[1:])<=limits["relative_cavity_volume_increment_error_max"],
           "fluid_inventory_conserved":max(x["fluid_mass_error_relative"] for x in rows)<=limits["relative_fluid_inventory_error_max"],
           "energy_work":max(x["relative_work_energy_error"] for x in rows[1:])<=limits["relative_external_work_energy_max"],
           "supported_positive_absolute_pressure":min(x["conditional_native_absolute_pressure_Pa"] for x in rows)>=limits["actual_positive_pressure_screen_min_Pa"],
           "saved_gap_certificates":all(x["gap_certificate"]["continuum_guarded_nonnegative"] for x in rows)
       }
    }
    assert u_last is not None
    with (HERE/"G01_V09_NATIVE_SOLID_U50.npz").open("xb") as f:
        np.savez_compressed(f,displacement_m=u_last,ids=np.arange(1,n+1))
    files={q.relative_to(HERE).as_posix():hash_file(q) for q in (rst,output,direct)}
    with ZipFile(HERE/"G01_Mode_I_V09.wbpz") as z:
        assert z.testzip() is None
        assert any(path.endswith("/file.rst") for path in z.namelist())
    result={"model_id":plan["model_id"],"native_files":files,
            "outcome":"PASS_IN_CONDITIONAL_SCOPE" if all(metrics["checks"].values()) else "CONDITIONAL_SCREENS_NOT_ALL_PASSED",
            "states":rows,**metrics}
    save(HERE/"MECHANICAL_V09_READBACK.json",result)
    with (HERE/"MECHANICAL_V09_LOAD_PATH.csv").open("x",newline="",encoding="utf-8") as f:
        w=csv.DictWriter(f,list(rows[0])[:-1],extrasaction="ignore")
        w.writeheader();w.writerows(rows)
    print(json.dumps({"outcome":result["outcome"],**metrics,"terminal":{k:v for k,v in rows[-1].items() if k!="gap_certificate"}},indent=2))
if __name__=="__main__":
    main()
