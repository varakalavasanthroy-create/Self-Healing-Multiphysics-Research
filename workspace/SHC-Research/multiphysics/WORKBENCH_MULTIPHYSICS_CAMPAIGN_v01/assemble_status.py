"""Join current evidence with the immutable 240-case registry."""
from collections import Counter
import csv
import json
from pathlib import Path

here = Path(__file__).resolve().parent
old = here.parent/"v20261118_06C6"
prism = json.loads((here/"PRISM_MECHANICAL_RESULTS.json").read_text())
historical = json.loads((old/"STAGE6C6_ADMISSION.json").read_text())
work = here.parent/"v20261118_06C7_Workbench"
root = here.parent.parent
fluent = root/"MICROCAPSULE_REAL_ANSYS_SIMULATION"
a02 = json.loads((fluent/"08_fluent_cases/CFD01_L1_A02/history.json").read_text())[-1]
with (old/"CORRECTED_240_CASE_REGISTRY.csv").open() as f:
    reader = csv.DictReader(f)
    registry = list(reader)
    fields = reader.fieldnames
expected={f"G{g:02}_C{c:02}_M{m}" for g in range(1,13) for c in range(1,6) for m in range(1,5)}
if len(registry)!=240 or {r["case_id"] for r in registry}!=expected:
    raise ValueError("Candidate IDs failed integrity check")
if len({r["case_id"] for r in registry if r["solved"]=="True"})!=4:
    raise ValueError("Unexpected change in the capsule solver count")
(here/"UPDATED_240_CASE_REGISTRY.csv").write_bytes((old/"CORRECTED_240_CASE_REGISTRY.csv").read_bytes())
stages = [
    (1,"Analytical models","VERIFIED_WITHIN_BENCHMARK_SCOPE","99 historical tests passed and two optimization tests were excluded. New MATLAB MCP terminal prism and Hertz checks.","multiphysics/v20261115_01/MATLAB.log"),
    (2,"Initial structural models","CONDITIONAL","Four solved G01 cases. Fixed cracks and elastic evidence. Only compatible 1.5 GPa variants may be compared.","multiphysics/v20261115_02/EXECUTION_RESULTS.md"),
    (3,"Reproducibility","VERIFIED_IN_SCOPE","Stage 6C6 sealed hashes and 240 candidate identities checked. New Workbench project and native results archived.","multiphysics/v20261118_06C6/CLEAN_VERIFICATION.json"),
    (4,"Homogeneous fracture","CONDITIONAL","Reference SIF/J checks have scoped agreement. Empty native CINT contour lists leave domain visibility unresolved.","multiphysics/v20261116_04/FRACTURE_ADMISSION.json"),
    (5,"Independent J integral","VERIFIED_IN_SCOPE","Homogeneous stationary straight-front method. Applicability to contact-loaded heterogeneous domains remains open.","multiphysics/v20261116_05/FRACTURE_ADMISSION.json"),
    (6,"Nonlinear contact","BLOCKED","Original Gate 6A rejected. Revised suite unapproved. Mechanical H3 opening passed. Perimeter force and 3D fracture unresolved.","multiphysics/WORKBENCH_MULTIPHYSICS_CAMPAIGN_v01/PRISM_MECHANICAL_RESULTS.json"),
    (7,"Heterogeneous propagation","BLOCKED","Case-specific contact/fracture evidence and applicable fracture law required.","multiphysics/v20261118_06C6/STAGE6D_CASE_PLAN.json"),
    (8,"Shell rupture","BLOCKED","No demonstrated breach or calibrated shell and interface damage.","multiphysics/v20261115_02/FRACTURE_ADMISSION.json"),
    (9,"Mechanical–Fluent transfer","BLOCKED","Matched crack-face fields exist. The G01 core is disconnected across the intact ligament.","multiphysics/v20261115_02/runs/G01_C01_M1/L0_A03/transfer.json"),
    (10,"Fluent transport","CONDITIONAL_BENCHMARK_ONLY","Saved prescribed-opening flow. Three-grid transient study stopped at step 13. Zero production release solves.","MICROCAPSULE_REAL_ANSYS_SIMULATION/remaining_stages_validation/v20261116_04/TECHNICAL_EXECUTION_REPORT.md"),
    (11,"Filling and wetting","CONDITIONAL_BENCHMARK_ONLY","Filling estimates are conditional. Historical 4 µm screen at 30 µs failed.","MICROCAPSULE_REAL_ANSYS_SIMULATION/remaining_stages_validation/v20261116_03/02_filling_gate/REVERSE_FLOW_DISCRIMINATION.json"),
    (12,"Curing","BLOCKED","Mathematical benchmark exists. Target formulation and kinetics calibration required.","MICROCAPSULE_REAL_ANSYS_SIMULATION/remaining_stages_validation/v20261116_03/05_curing/CURING_EQUATION_VERIFICATION_AND_CALIBRATION.md"),
    (13,"Mechanical recovery","BLOCKED","Conditional calculations. Matched healed interface and fracture evidence required.","MICROCAPSULE_REAL_ANSYS_SIMULATION/remaining_stages_validation/v20261116_03/06_mechanical_recovery/CONDITIONAL_RECOVERY_BENCHMARK.md"),
    (14,"Optimization and experiments","BLOCKED","Historical finite-grid screen. Independent target validation unavailable.","multiphysics/v20261118_06C6/STAGE6C6_ADMISSION.json"),
]
case_rows = [[r[k] for k in fields] for r in registry]
metrics = [
    ["Prism H3 terminal opening","Mechanical RST plus MATLAB MCP", prism["opening_relative_L2"],"fraction",0.2,"PASS"],
    ["Prism H3 relative L2 difference vs old H3","Same terminal model",prism["opening_relative_L2_difference_from_old_result"],"fraction",None,"REPRODUCED"],
    ["Prism H3 peak opening","Current paired nodes",prism["maximum_opening_nm"],"nm",None,"COMPUTED"],
    ["Prism H3 support force residual norm","Native reactions",prism["equilibrium_norm_N"],"N",None,"COMPUTED"],
    ["Prism H3 residual force","Archived native result",historical["nature_of_remaining_prism_force"]["maximum_refined_perimeter_force_N"],"N",1e-5,"FAIL"],
    ["Hertz reference axial force","MATLAB MCP",0.041329534662868,"N",None,"ANALYTICAL_REFERENCE"],
    ["Hertz reference peak pressure","MATLAB MCP",49.33349802962454,"MPa",None,"ANALYTICAL_REFERENCE"],
    ["A02 equivalent liquid length","Archived native checkpoint",a02["equivalent_crack_liquid_length_m"]*1e6,"µm",None,"PRESCRIBED_OPENING"],
    ["A02 crack filling fraction","Archived native checkpoint",a02["crack_filling_fraction"],"fraction",None,"PRESCRIBED_OPENING"],
]
status = {"original_gate":"REJECTED","revised_gate":"PROPOSED_NOT_APPROVED","stage_6D":"BLOCKED",
          "new_interactive_homogeneous_solves":1,"new_capsule_solves":0,
          "registry":dict(Counter(r["status"] for r in registry)),"counts":historical["campaign"],
          "stages":[dict(zip(("stage","research_stage","status","scope","evidence"),r)) for r in stages]}
(here/"SCIENTIFIC_ADMISSION_STATUS.json").write_text(json.dumps(status,indent=2),encoding="utf8")
(here/"WORKBOOK_INPUT.json").write_text(json.dumps(dict(
    stages=[["Stage","Research stage","Scientific status","Evidence scope","Evidence path"],*stages],
    metrics=[["Quantity","Provenance","Value","Unit","Limit","Disposition"],*metrics],
    registry=[fields,*case_rows]),ensure_ascii=False),encoding="utf8")
