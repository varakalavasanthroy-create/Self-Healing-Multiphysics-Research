
"""Assemble the V08 scientific decision and portable workbook inputs from checked evidence."""
import csv
import hashlib
import json
from pathlib import Path
from zipfile import ZipFile

HERE=Path(__file__).resolve().parent
V07=HERE.parent/"WORKBENCH_MULTIPHYSICS_CAMPAIGN_v07"
FLUENT=HERE/"FLUENT_WALL_CURVATURE/L1_SMOOTH4_01"

def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))

def sha(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f,"sha256").hexdigest()

def write(name,value):
    with (HERE/name).open("x",encoding="utf-8") as f:
        json.dump(value,f,indent=2,allow_nan=False)
        f.write("\n")

admission=read(HERE/"MODE_I_NUMERICAL_ADMISSION.json")
registry=HERE/"UPDATED_240_CASE_REGISTRY.csv"
assert sha(registry)==sha(V07/registry.name)
assert sha(HERE/"MATERIAL_PROPERTY_TRACEABILITY.csv")==sha(V07/"MATERIAL_PROPERTY_TRACEABILITY.csv")
assert sha(HERE/"MODE_I_NUMERICAL_ADMISSION.json")==sha(V07/"MODE_I_NUMERICAL_ADMISSION.json")
with registry.open(encoding="utf-8-sig",newline="") as f:
    rows=list(csv.reader(f))
assert len(rows)==241 and len(set(r[0] for r in rows[1:]))==240
old_status=read(V07/"COMPLETION_01/SCIENTIFIC_ADMISSION_STATUS.json")
gate=read(HERE/"DETERMINISTIC_GATE_READBACK.json")
assert gate["contact"]["outcome"]=="REJECTED" and gate["contact"]["threshold"]==.05
mechanical=read(HERE/"MECHANICAL_V08_NATIVE_READBACK.json")
terminal=mechanical["states"][-1]
assert len(mechanical["states"])==4 and mechanical["actual_cavity_elements"]==3702
assert all(s["projected_gap_certificate"]["continuum_guarded_nonnegative"] for s in mechanical["states"])
assert sha(HERE/mechanical["rst"])==mechanical["rst_sha256"]
assert sha(HERE/mechanical["native_solver_output"])==mechanical["output_sha256"]
with ZipFile(HERE/"G01_Mode_I_V08.wbpz") as archive:
    members=archive.namelist()
    assert any(f.endswith("G01_Mode_I_V08.wbpj") for f in members)
    assert any(f.endswith("/SYS-1/MECH/file.rst") for f in members)
    assert any(f.endswith("/SYS-1.mechdb") for f in members)
    assert archive.testzip() is None
local=read(HERE/"G01_L2_LOCAL_FRACTURE.json")["levels"]
difference=local[2]["central_window_G_J_m2"]/local[1]["central_window_G_J_m2"]-1.
closest=max(f["signed_difference_fraction_of_energy_derivative"] for f in local[2]["opening_fits"])
f=read(FLUENT/"EXECUTION.json")
assert f["screen"]=="REJECTED_AS_CORRECTION" and f["archived_A03_checkpoint_unchanged"]
assert f["A03_time_advanced_s"]==0. and f["native_terminal_record"]["passed"]
assert max(f["endpoint"]["absolute_relative_jump_errors"])>.05
assert all(sha(FLUENT/name)==digest for name,digest in f["native_file_sha256"].items())
mat=read(HERE/"MATLAB_V08_LOADING_RESULTS.json")
screens={
    "Gate_6A_original":"REJECTED",
    "Gate_6A_revised_general":"GENERAL_METHODOLOGY_NOT_APPROVED",
    "G01_Mode_I_stationary_10_nm":"ADMITTED_IN_PREVIOUSLY_APPROVED_NUMERICAL_SCOPE",
    "local_pointwise_fracture":"UNQUALIFIED",
    "physical_initiation_and_growth":"BLOCKED",
    "stage_7_blockers":["Target resin, cure and precracked fracture law are missing.",
                         "The target sealed-liquid initial absolute pressure and phase-transition data are missing.",
                         "The local fracture criterion and its coupling to the cavity remain unverified."],
    "shell_rupture":"BLOCKED",
    "hydraulic_connectivity":"INTACT_LIGAMENT_DISCONNECTED",
    "production_Fluent":"BLOCKED",
    "A03_continuation":"REJECTED_OR_PENDING_CORRECTION",
    "A03_last_qualified_time_s":15e-9,
    "V08_static_vent_smoothing":"REJECTED",
    "cfds_experimentally_validated":0,
    "experimental_validation":"NONE",
    "registered_candidates":240,
    "historical_conditional_structural_cases":4,
    "general_contact_qualified_cases":0,
    "physical_fracture_qualified_cases":0,
    "rupture_qualified_cases":0,
    "hydraulically_connected_cases":0,
    "production_Fluent_admitted_cases":0,
    "production_Fluent_completed_cases":0,
    "registry_sha256":sha(registry),
    "stages_7_14_production_authorization":"BLOCKED_BY_SCIENTIFIC_DEPENDENCIES",
    "latest_evidence":{
        "native_graphical_Mechanical":"MECHANICAL_V08_NATIVE_READBACK.json",
        "archived_L2_reconstructed_fracture":"G01_L2_LOCAL_FRACTURE.json",
        "MATLAB_MCP":"MATLAB_V08_LOADING_RESULTS.json",
        "native_Fluent_static_vent":"FLUENT_WALL_CURVATURE/L1_SMOOTH4_01/EXECUTION.json",
        "A03_old_failures":"../WORKBENCH_MULTIPHYSICS_CAMPAIGN_v07/SCIENTIFIC_ADMISSION_STATUS.json"
    }
}
assert old_status["Gate_6A_original"]=="REJECTED"
write("SCIENTIFIC_ADMISSION_STATUS.json",screens)

fluent_path="FLUENT_WALL_CURVATURE/L1_SMOOTH4_01/EXECUTION.json"
workbook=read(V07/"COMPLETION_01/WORKBOOK_INPUT.json")
for step, name, status, message, file in [
    (1,"Analytical models","VERIFIED IN SCOPE","Actual MATLAB MCP load and cavity envelope. Far extrapolations are conditional.","MATLAB_V08_LOADING_RESULTS.json"),
    (2,"Initial structural models","VERIFIED 10 NM FIXED CRACK","Native Mechanical solve with mesh and cavity coupling matched to earlier V04.","MECHANICAL_V08_NATIVE_READBACK.json"),
    (3,"Reproducibility","VERIFIED IN SCOPE","240 identities byte-identical. Native Workbench archive and native CFD pair indexed.","NATIVE_MANIFEST.json"),
    (5,"Independent J integral","STATIONARY WINDOW ONLY","Three archived basis fields. Local opening fits and traction remain unresolved.","G01_L2_LOCAL_FRACTURE.json"),
    (6,"Contact","LIMITED MODE I ONLY","Original Gate 6A rejected. Stationary opening-only 10 nm admission preserved.","SCIENTIFIC_ADMISSION_STATUS.json"),
    (7,"Heterogeneous propagation","BLOCKED","Missing material and cavity calibration and independently verified local fracture criterion.","SCIENTIFIC_ADMISSION_STATUS.json"),
    (8,"Capsule rupture","BLOCKED","Shell and interface failure calibration missing. Ligament intact.","MATERIAL_PROPERTY_TRACEABILITY.csv"),
    (9,"Structural-fluid transfer","BLOCKED","No physical breach or connected path.","SCIENTIFIC_ADMISSION_STATUS.json"),
    (10,"Fluent transport","A03 REJECTED BEYOND 15 NS","Static-vent smoothing worsened pressure and curvature. A03 left at its qualified checkpoint.",fluent_path),
    (11,"Crack filling and wetting","CONDITIONAL BENCHMARKS ONLY","Existing prescribed-opening and slit benchmarks retained. No coupled release.",fluent_path),
    (12,"Curing","BLOCKED TARGET INPUTS","Retained normalized sensitivity. Target formulation and cure calibration absent.","../WORKBENCH_MULTIPHYSICS_CAMPAIGN_v07/DOWNSTREAM_MATERIAL_EVIDENCE.md"),
    (13,"Mechanical recovery","BLOCKED","No qualified cure or healed material properties.","MATERIAL_PROPERTY_TRACEABILITY.csv"),
    (14,"Optimization and validation","NO EXPERIMENTAL VALIDATION","240 preserved candidate IDs. No matched independent target experiment.","SCIENTIFIC_ADMISSION_STATUS.json"),
]:
    workbook["stages"][step]=[step,name,status,message,file]
metrics=workbook["metrics"][:1]
metrics += [
    ["Mechanical V08","Native G01 terminal maximum projected crack opening",terminal["maximum_sampled_common_projected_gap_m"],"m",None,"Scoped fixed-crack"],
    ["Mechanical V08","Terminal outer-face axial reaction",terminal["top_reaction_N"],"N",None,"Verified native"],
    ["Mechanical V08","Integrated external work / energy relative difference",terminal["relative_work_energy_difference"],"fraction",None,"Verified numerical"],
    ["Mechanical V08","Cavity pressure via native displacement and volume derivative",terminal["cavity_increment_from_volume_Pa"],"Pa",terminal["archived_direct_native_V04_pressure_increment_Pa"],"Reconstructed"],
    ["Archived ANSYS fields","Independent central energy derivative, L0",local[0]["central_window_G_J_m2"],"J/m²",None,"Stationary"],
    ["Archived ANSYS fields","Independent central energy derivative, L1",local[1]["central_window_G_J_m2"],"J/m²",None,"Stationary"],
    ["Archived ANSYS fields","Independent central energy derivative, L2",local[2]["central_window_G_J_m2"],"J/m²",None,"Stationary"],
    ["Archived ANSYS fields","L2 central energy increase versus L1",difference,"fraction",None,"Diagnostic"],
    ["Archived ANSYS fields","Closest L2 local opening fit error",abs(closest),"fraction",None,"Pointwise unqualified"],
    ["MATLAB MCP","Formal conditional fracture equality, lower comparator",min(min(mat["formal_fracture_equality_displacement_m"])),"m",None,"Extrapolation"],
    ["MATLAB MCP","Formal conditional fracture equality, upper comparator",max(max(mat["formal_fracture_equality_displacement_m"])),"m",None,"Extrapolation"],
    ["Fluent versus MATLAB","Static meniscus worst bulk pressure-jump error, baseline",max(f["baseline"]["absolute_relative_jump_errors"]),"fraction",.05,"Pass within one step"],
    ["Fluent versus MATLAB","Static meniscus worst bulk pressure-jump error, four passes",max(f["endpoint"]["absolute_relative_jump_errors"]),"fraction",.05,"Fail"],
    ["Fluent native","Continuity, four passes",f["native_terminal_record"]["residuals"][0],"scaled",1e-5,"Pass within one step"],
    ["Fluent native","Mixed-cell curvature RMS error, four passes",f["endpoint"]["mixed_cell_curvature_abs_rms_relative"],"fraction",None,"Worsened"],
    ["Fluent native","Peak vent speed, four passes",f["endpoint"]["peak_vent_velocity_m_per_s"],"m/s",f["baseline"]["peak_vent_velocity_m_per_s"],"Worsened"],
]
workbook["metrics"]=metrics
workbook["registry"]=rows
write("WORKBOOK_INPUT.json",workbook)
print(json.dumps({"archive_members":len(members),"archived_L1_to_L2_discrete_derivative_change":difference,
                  "closest_local_fit_error":abs(closest),"registry_rows":len(rows)-1,
                  "fluent_candidates":1,"mechanical_solves":1},indent=2))
