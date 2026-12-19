
"""Rebuild scoped scientific-admission records and populated workbook inputs."""
from collections import Counter
import csv
import hashlib
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent
V08=HERE.with_name("WORKBENCH_MULTIPHYSICS_CAMPAIGN_v08")
A03=HERE/"FLUENT_FORCE_BALANCE"
MATERIAL=HERE/"MATERIAL_FRACTURE"

def load(p):
    return json.loads(p.read_text(encoding="utf-8-sig"))

def sha(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f,"sha256").hexdigest()

def record(p,data):
    with p.open("x",encoding="utf-8") as f:
        json.dump(data,f,indent=2,allow_nan=False)
        f.write("\n")

def main():
    retained=("UPDATED_240_CASE_REGISTRY.csv","MODE_I_NUMERICAL_ADMISSION.json")
    assert all(sha(HERE/name)==sha(V08/name) for name in retained)
    with (HERE/retained[0]).open(newline="",encoding="utf-8-sig") as f:
        rows=list(csv.reader(f))
    assert len(rows)==241 and len({r[0] for r in rows[1:]})==240
    gate=load(HERE/"DETERMINISTIC_GATE_READBACK.json")
    assert gate["contact"]["outcome"]=="REJECTED" and gate["contact"]["threshold"]==.05
    assert all(v>.05 for v in gate["contact"]["metrics"].values())
    mechanics=load(HERE/"MECHANICAL_V09_READBACK.json")
    terminal=mechanics["states"][-1]
    compare=load(HERE/"MATLAB_V09_CAVITY_RESULTS.json")
    onset=load(HERE/"MATLAB_VAPOR_EQUILIBRIUM.json")
    modes=load(MATERIAL/"REFERENCE_INITIATION_SCREEN_V09.json")
    fluid=load(A03/"MODIFIED_PRESSURE_01/EXECUTION.json")
    a03=load(A03/"FLUENT_A03_ADMISSION.json")
    assert fluid["a03_file_hashes_unchanged"] and fluid["a03_time_advanced_s"]==0.
    assert len(mechanics["states"])==5
    for path,expected in mechanics["native_files"].items():
        assert sha(HERE/path)==expected
    sheet=load(V08/"WORKBOOK_INPUT.json")
    stage_rows=[
        [1,"Analytical models","VERIFIED IN CONDITIONAL SCOPE","MATLAB MCP liquid, gas and illustrative equilibrium vapor models.","MATLAB_V09_CAVITY_RESULTS.json"],
        [2,"Initial structural models",mechanics["outcome"],"Original G01 mesh and physically separate conditional EOS solve.","MECHANICAL_V09_READBACK.json"],
        [3,"Reproducibility","VERIFIED IN SCOPE","240 candidate IDs preserved byte-for-byte. Actual native solver files indexed.","NATIVE_MANIFEST.json"],
        sheet["stages"][4],
        [5,"Independent J integral","WEIGHTED WINDOWS ONLY","Independent epoxy-only modal interaction checks on three archived meshes.","MATERIAL_FRACTURE/G01_INTERACTION_INTEGRAL_V09.json"],
        [6,"Contact","LIMITED MODE I ONLY","Original Gate 6A rejected. Prior stationary opening-only 10 nm approval retained.","MODE_I_NUMERICAL_ADMISSION.json"],
        [7,"Heterogeneous propagation","PHYSICAL GROWTH BLOCKED","Generic target epoxy and cavity state uncalibrated. Weighted mode-I reference screen below comparator.","MATERIAL_FRACTURE/MATERIAL_AND_FRACTURE_DECISION_V09.md"],
        [8,"Capsule rupture","BLOCKED","Capsule shell and interface law absent. No new breach, intact ligament retained.","MATERIAL_FRACTURE/MATERIAL_PROPERTY_TRACEABILITY_V09.csv"],
        [9,"Structural-fluid transfer","BLOCKED","Closed capsule and unqualified rupture or connecting crack path.","SCIENTIFIC_ADMISSION_STATUS.json"],
        [10,"Fluent transport","A03 REJECTED BEYOND 15 NS","One bounded pressure discretization change failed wall-force criterion.","FLUENT_FORCE_BALANCE/FLUENT_A03_ADMISSION.json"],
        [11,"Crack filling and wetting","CONDITIONAL BENCHMARKS ONLY","Prescribed-opening or vent fixtures. System-level filling remains blocked.","FLUENT_FORCE_BALANCE/FLUENT_FORCE_BALANCE_REPORT.md"],
        [12,"Curing","BLOCKED TARGET INPUTS","No matched liquid chemistry or cure trajectory for the target.","MATERIAL_FRACTURE/MATERIAL_REFERENCE_V09.json"],
        [13,"Mechanical recovery","BLOCKED","No calibrated cured composite constitutive response.","MATERIAL_FRACTURE/MATERIAL_REFERENCE_V09.json"],
        [14,"Optimization and validation","NO EXPERIMENTAL VALIDATION","240 retained candidate IDs. No matched independent specimen data.","SCIENTIFIC_ADMISSION_STATUS.json"]
    ]
    metrics=[
        ["Quantity","Method and scope","Calculated","Units","Reference or limit","Decision"],
        ["Terminal absolute cavity pressure","Direct native HDSP + assumed 101325 Pa",terminal["conditional_native_absolute_pressure_Pa"],"Pa",terminal["matlab_predicted_absolute_pressure_Pa"],"Conditional"],
        ["Terminal pressure difference","Mechanical minus MATLAB",terminal["pressure_error_Pa"],"Pa",150.,"Check"],
        ["Gas-free formal zero crossing","MATLAB condensed numerical extrapolation",compare["linear_full_liquid_screen_crossings_m"][0],"m",None,"Arithmetic"],
        ["Reference vapor equilibrium start","MATLAB mass balance; Shell-grade p_sat 186 Pa",onset["equilibrium_saturation_pressure_screen_displacement_m"],"m",None,"Comparator only"],
        ["Reference vapor volume fraction at 50 nm","MATLAB isothermal lever rule",onset["terminal_50nm_vapor_volume_fraction"],"fraction",None,"Comparator only"],
        ["Terminal cavity volume increase","Native ETABLE",terminal["native_cavity_volume_change_m3"],"m³",terminal["matlab_predicted_cavity_volume_change_m3"],"Check"],
        ["Terminal signed crack opening","Native continuous projected field",terminal["max_sampled_signed_crack_gap_m"],"m",None,"Fixed crack"],
        ["Terminal matrix max principal stress","Native element-averaged field",mechanics["native_element_averaged_matrix_max_principal_stress_Pa"],"Pa",35e6,"Conditional comparator"],
        ["Terminal shell max principal stress","Native element-averaged field",mechanics["native_element_averaged_shell_max_principal_stress_Pa"],"Pa",None,"Conditional"],
        ["Terminal work–energy discrepancy","Native solid energy and integrated phase potential",terminal["relative_work_energy_error"],"fraction",.005,"Check"],
        ["Finest weighted Mode-I intensity at 10 nm","Archived native vectors, epoxy-only interaction",modes["max_fine_KI_Pa_sqrt_m"],"Pa√m",modes["conditional_published_low_KIc_Pa_sqrt_m"],"Conditional comparator"],
        ["Conditional weighted Mode-I intensity at 50 nm","L2 central modal interaction, archived pressure-displacement basis",9397.26,"Pa√m",510000.,"Conditional comparator"],
        ["Modified pressure scheme continuity","Native Fluent one-step vent fixture",fluid["terminal"]["residuals"][0],"scaled",1e-5,"Pass"],
        ["Modified pressure scheme bulk jump error","Native Fluent vs the MATLAB 1600 Pa fixture reference",max(fluid["endpoint"]["absolute_relative_jump_errors"]),"fraction",.05,"Pass"],
        ["Modified pressure scheme wall force balance","Native pressure gradient and CSF availability audit",1.549e9,"N/m³",1.466e9,"Fail"],
        ["Accepted A03 time","Read-only reference",15e-9,"s",None,"Checkpoint preserved"]
    ]
    record(HERE/"WORKBOOK_INPUT.json",{"stages":[sheet["stages"][0],*stage_rows],"metrics":metrics,"registry":rows})
    statuses={"stages":{str(r[0]):dict(name=r[1],status=r[2],scope=r[3],evidence=r[4]) for r in stage_rows},
              "Gate_6A_original":"REJECTED","Gate_6A_original_metrics":gate["contact"],
              "Gate_6A_revised_general":"NOT_APPROVED",
              "G01_Mode_I_stationary_10nm_numeric_scope":"ADMISSION_RETAINED",
              "G01_mode_I_partial_filling_50nm":mechanics["outcome"],
              "G01_local_crack_front_pointwise":"UNQUALIFIED",
              "physical_capsule_fracture":"BLOCKED",
              "physical_rupture":"BLOCKED","hydraulic_connectivity":"DISCONNECTED",
              "A03_last_qualified_time_s":15e-9,"A03_restart_qualification":"REJECTED",
              "registered_candidates":240,"historical_conditional_structural_cases":4,
              "production_Fluent_admitted_cases":0,"experimentally_validated_cases":0,
              "registry_sha256":sha(HERE/retained[0])}
    record(HERE/"SCIENTIFIC_ADMISSION_STATUS.json",statuses)
    print(json.dumps({"stages":len(stage_rows),"preserved_case_IDs":len(rows)-1,
                      "checks":mechanics["checks"],"fluent_transferred":False},indent=2))

if __name__=="__main__":
    main()
