"""Compile V07 admission and workbook rows from the executed numerical branches."""
import argparse
import csv
from pathlib import Path

from prepare_v07_inputs import read, write

HERE=Path(__file__).resolve().parent
V06=HERE.with_name("WORKBENCH_MULTIPHYSICS_CAMPAIGN_v06")


def main(blocked_by_viewer=False):
    mech=read(HERE/"G01_V07_NATIVE_LOAD_STUDY.json")
    matlab=read(HERE/"MATLAB_V07_RESULTS.json")
    vent=HERE/"FLUENT_STATIC_VENT_MENISCUS"
    fixture_record=vent/"CASE/EXECUTION.json"
    if fixture_record.is_file():
        cfd=read(fixture_record)
        assert cfd["production_checkpoint_unchanged"] and cfd["A03_time_advanced_s"]==0
        assert cfd["A03_accepted_restart_time_s"]==15e-9
        meniscus="FLUENT_STATIC_VENT_MENISCUS/CASE/EXECUTION.json"
        vent_status=cfd["fixture_qualification"]
    else:
        assert blocked_by_viewer
        cfd=None
        meniscus="FLUENT_STATIC_VENT_MENISCUS/MENISCUS_REFERENCE.json"
        vent_status="NOT_EXECUTED_SHARED_RESOURCE_GUARD"
    state=read(V06/"SCIENTIFIC_ADMISSION_STATUS.json")
    old_scope=read(HERE/"MODE_I_NUMERICAL_ADMISSION.json")
    assert old_scope["Gate_6A_original"]=="REJECTED"
    state["G01_opening_application_6D"]=old_scope["opening_only_stationary_method"]
    state["G01_reduced_load_scaling_V07"]={
        "state":mech["diagnostic_outcome"],"support_separation_nm":[15,30],
        "evidence":"G01_V07_NATIVE_LOAD_STUDY.json",
        "extends_V06_numerical_admission":False}
    state["G01_stage_7_propagation"]="BLOCKED_TARGET_CALIBRATION_LOCAL_FRACTURE_AND_CAVITY_STATE"
    state["G01_initiation_status"]="UNDETERMINED_FOR_TARGET_MATERIAL"
    state["G01_local_fracture_V07"]={"status":"UNQUALIFIED","evidence":"G01_OPENING_FIT_SENSITIVITY.json"}
    state["material_calibration_V07"]={"status":"GENERIC_ASSUMED_EPOXY_FIXTURE","evidence":"MATERIAL_PROPERTY_TRACEABILITY.csv"}
    state["independent_A03"]["V07_static_vent_fixture"]={
        "scope":"Separately initialized planar liquid slug on the original fixed A03 mesh and boundary case",
        "status":vent_status,"evidence":meniscus,"does_not_advance_A03_time":True}
    assert state["counts"]["candidates"]==240 and state["counts"]["production_CFD_admitted"]==0
    assert state["counts"]["experimental_validation"]==0
    with (HERE/"UPDATED_240_CASE_REGISTRY.csv").open(encoding="utf-8-sig",newline="") as f:
        registry=list(csv.reader(f))
    assert len(registry)==241 and len({row[0] for row in registry[1:]})==240
    assert (HERE/"UPDATED_240_CASE_REGISTRY.csv").read_bytes()==(V06/"UPDATED_240_CASE_REGISTRY.csv").read_bytes()
    prev=read(V06/"WORKBOOK_INPUT.json")
    rows=prev["stages"]
    rows[1][3:]=["MATLAB MCP computed the G01 load-envelope and planar vent pressure reference.","MATLAB_V07_RESULTS.json"]
    rows[2][3:]=["Same bonded G01 matrix, shell and coupled cavity. Native 15 and 30 nm fixed-crack diagnostic.","G01_V07_NATIVE_LOAD_STUDY.json"]
    rows[3][3:]=["Source and output SHA-256, native project and two indexed solver results, and 240 preserved candidate records.","NATIVE_MANIFEST.json"]
    rows[5][2:]=["STATIONARY WINDOW VERIFIED IN SCOPE",
                "The V07 opening fit shows that pointwise fracture remains unresolved.","G01_OPENING_FIT_SENSITIVITY.json"]
    rows[6][2:]=["MODE I STATIONARY 10 nm ADMITTED",
                "Limited V06 admission applies. Original Gate 6A remains rejected.","MODE_I_NUMERICAL_ADMISSION.json"]
    rows[7][3:]=["Unknown target fracture calibration, unresolved local fracture and absolute core pressure.",
                 "FRACTURE_METHOD_AND_ADMISSION.md"]
    rows[10][3:]=["A03 remains at 15 ns. The static vent fixture is an independent diagnostic.",meniscus]
    rows[11][3:]=[("Native vent pressure, wall-curvature and phase-flow diagnostics. Capsule remains sealed."
                  if cfd else "Vent geometry and analytical jump prepared. Native fixture awaits the shared solver guard."),meniscus]
    if (HERE/"DOWNSTREAM_MATERIAL_EVIDENCE.md").is_file():
        for index in (12,13,14):
            rows[index][4]="DOWNSTREAM_MATERIAL_EVIDENCE.md"
    metrics=prev["metrics"]
    for i,row in enumerate(mech["results"]):
        label=f"V07 paired G01 at {row['support_separation_nm']:g} nm"
        metrics += [[f"{label} stationary window G","Coarse native shape-pair test",
                     row["G_J_m2"],"J/m²",row["prediction_G_J_m2"],"Conditional numerical"],
                    [f"{label} crack opening","Largest registered normal gap of either perturbed geometry",
                     row["maximum_open_gap_nm"],"nm",matlab["nominal_unperturbed_predicted_opening_m"][i]*1e9,"Shape comparison"],
                    [f"{label} matrix principal stress","Native maximum of element-averaged stresses",
                     row["maximum_matrix_principal_MPa"],"MPa",matlab["nominal_unperturbed_predicted_matrix_principal_Pa"][i]*1e-6,"Conditional numerical"],
                    [f"{label} shell principal stress","Native maximum of element-averaged stresses",
                     row["maximum_shell_principal_MPa"],"MPa",matlab["nominal_unperturbed_predicted_shell_principal_Pa"][i]*1e-6,"Conditional numerical"],
                    [f"{label} minimum core pressure increment","Native coupled liquid-cavity HDSP",
                     row["most_negative_core_increment_kPa"],"kPa",
                     matlab["nominal_unperturbed_predicted_pressure_increment_Pa"][i]*1e-3,"Incremental only"]]
    pressure_ref=matlab["planar_gas_minus_liquid_pressure_jump_Pa"][0]
    if cfd:
        delta=cfd["endpoint"]["gas_minus_liquid_pressure_jumps_Pa"]
        for side,jump,error in zip(("Left","Right"),delta,cfd["endpoint"]["absolute_relative_jump_errors"]):
            metrics.append([f"V07 vent meniscus {side.lower()} pressure jump","Native bulk pressure medians at one step",
                            jump,"Pa",pressure_ref,"Pass" if error<=.05 else "Fail"])
        metrics.append(["V07 static vent continuity","New fixture with its own residual history",
                        cfd["terminal"]["residuals"][0],"dimensionless",1e-5,
                        "Pass" if cfd["terminal"]["passed"] else "Fail"])
        metrics.append(["V07 static vent native peak speed","One-step perturbed capillary equilibrium",
                        cfd["endpoint"]["peak_vent_velocity_m_per_s"],"m/s",0.,"Diagnostic"])
    else:
        metrics.append(["V07 static vent pressure jump","MATLAB planar balance for independently defined fixture",
                        pressure_ref,"Pa","","Native solve pending"])
    state["stages"]=rows[1:]
    write("SCIENTIFIC_ADMISSION_STATUS.json",state)
    write("WORKBOOK_INPUT.json",{"stages":rows,"metrics":metrics,"registry":registry})
    print(f"Prepared {len(rows)-1} stage records, {len(metrics)-1} comparison metrics and 240 unchanged candidates")


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--blocked-by-viewer",action="store_true")
    main(parser.parse_args().blocked_by_viewer)
