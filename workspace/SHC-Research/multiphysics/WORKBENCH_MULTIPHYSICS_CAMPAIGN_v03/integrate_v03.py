"""Build a scoped comparison and candidate status without promoting any gate."""
import csv
import hashlib
import json
from pathlib import Path
from zipfile import ZipFile

from fluent_step_acceptance import terminal_step

HERE=Path(__file__).resolve().parent
V02=HERE.with_name("WORKBENCH_MULTIPHYSICS_CAMPAIGN_v02")


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def save(name, data):
    with (HERE/name).open("x",encoding="utf-8") as stream:
        json.dump(data,stream,indent=2,ensure_ascii=False,allow_nan=False)
        stream.write("\n")


def trace(root,times):
    if (root/"native.trn").exists():
        raw=(root/"native.trn").read_text(errors="replace")
    else:
        raw=(root/"probe_native.trn").read_text(errors="replace")
    out=[]
    chain=True
    for t in times:
        result=terminal_step(raw,t)
        chain=chain and result["passed"]
        out.append(dict(**result, qualified_chain=chain))
    return out


def run():
    old=V02/"FLUENT_PRESSURE_AMG_PROBE"
    old_half=V02/"FLUENT_PRESSURE_HALF_STEP_RESTART"
    half=HERE/"A03_LOCAL_CONTINUITY_03"
    piso=HERE/"A03_PISO_NEIGHBOR_PROBE"
    cfd=dict(v02_main=trace(old,(15e-9,16.5e-9)),v02_half=trace(old_half,(15.75e-9,16.5e-9)),
             v03_800_iterations=trace(half,(15.75e-9,16.5e-9)),v03_neighbor_2=trace(piso,(16.5e-9,)))
    assert cfd["v02_main"][0]["qualified_chain"]
    assert not cfd["v02_half"][0]["passed"]
    assert not cfd["v03_800_iterations"][0]["passed"] and cfd["v03_800_iterations"][1]["passed"]
    assert not cfd["v03_800_iterations"][1]["qualified_chain"]
    assert not cfd["v03_neighbor_2"][0]["passed"]
    cfd.update(last_qualified_time_s=15e-9, three_grid_verified=False,timestep_verified=False,
               original_physics="PRESCRIBED_OPENING_2D_VOF",
               note="Raw half-step filenames and receipts contain a stale-marker bug. The per-step terminal records and qualified path above take precedence. Solver thresholds retained.")
    save("CFD_STEP_ADMISSION.json",cfd)

    modes=[
        dict(mode="I",status="TERMINAL_FIXED_CRACK_EVIDENCE_ONLY",new_native_mode_solves=0,
             checked=["Paired full-quadratic terminal gaps at L0 and L1","L0/L1 terminal energy work",
                      "Open homogeneous 3D global finite-area reference"],
             needed=["Physical swept common-face gap and contact inactivity","Capsule-specific fracture method",
                     "Explicit approval before changing gate requirements"]),
        dict(mode="II",status="BLOCKED_CONTACT",new_native_mode_solves=0,
             needed=["Sliding complementarity and force checks","Contact-aware local mode II fracture"]),
        dict(mode="III",status="BLOCKED_CONTACT",new_native_mode_solves=0,
             needed=["Out-of-plane tearing, normal complementarity and force checks","Local 3D mode III fracture"]),
        dict(mode="mixed",status="BLOCKED_CONTACT_AND_FRACTURE",new_native_mode_solves=0,
             needed=["Normal, sliding and tearing over the matched load path","Contact-aware mixed fracture and matrix/interface calibration"]),
    ]
    save("MODE_SPECIFIC_ADMISSION.json",dict(original_gate="REJECTED",replacement_route="PROPOSED_NOT_APPROVED",
         methods_approved=False,stage_6D="BLOCKED",modes=modes,proposal="MODE_SPECIFIC_ADMISSION_PROPOSAL.md"))
    stage=read(V02/"SCIENTIFIC_ADMISSION_STATUS.json")
    status={
        1: ("VERIFIED_WITHIN_BENCHMARK_SCOPE","New MATLAB MCP matched-parameter shell, homogeneous crack and rigid finite-slit checks.", "MATLAB_MODE_I.json"),
        2: ("CONDITIONAL","Existing actual G01 Mode I L0/L1 states reopened. Full paired-face quadratic gap evaluated. Finest is condensed.","G01_MODE_I_READBACK.json"),
        3: ("VERIFIED_IN_SCOPE","Source hashes, native result identity, registry parity and package checks preserved.","NATIVE_MANIFEST.json"),
        4: ("OPEN_GLOBAL_REFERENCE_VERIFIED","Eight native 3D open-reference models with two meshes and multiple advances. Local fracture remains conditional.","FRACTURE_3D_OPEN_REFERENCE/SUMMARY.json"),
        5: ("VERIFIED_IN_SCOPE","Stage 5 homogeneous straight-front local J remains scoped. V03 verified an independent global-energy quantity.","FRACTURE_3D_OPEN_REFERENCE/SUMMARY.json"),
        6: ("BLOCKED_REVISED_METHOD_UNAPPROVED","Positive terminal fixed-crack screen. Swept physical gap, separate active-contact modes and explicit review remain pending.","MODE_SPECIFIC_ADMISSION.json"),
        10: ("CONDITIONAL_BENCHMARK_ONLY","15 ns remains accepted. Interface defect localized. 800-iteration half and revised PISO 1.5 ns paths failed.","CFD_STEP_ADMISSION.json"),
        11: ("CONDITIONAL_BENCHMARK_ONLY","Prescribed-opening readback had zero liquid in the crack during this interval. Existing ideal slit excludes dynamic gas-entry effects.","A03_LOCAL_BALANCE_SUMMARY.json"),
    }
    for row in stage["stages"]:
        if row["stage"] in status:
            row["status"],row["scope"],row["evidence"]=status[row["stage"]]
    stage["new_capsule_solves"]=0
    stage["new_homogeneous_reference_solves"]=8
    stage["new_interactive_homogeneous_solves"]=0
    stage["new_fluent_diagnostic_runs"]=2
    save("SCIENTIFIC_ADMISSION_STATUS.json",stage)

    original=V02/"UPDATED_240_CASE_REGISTRY.csv"
    blob=original.read_bytes()
    assert hashlib.sha256(blob).hexdigest()=="ce6951fa6debd727936a77cdff116b1b76745c411532f6796a4a3d47aaf7dea3"
    with original.open(newline="",encoding="utf-8-sig") as stream:
        registry=list(csv.reader(stream))
    expected={f"G{g:02d}_C{c:02d}_M{m}" for g in range(1,13) for c in range(1,6) for m in range(1,5)}
    assert len(registry)==241 and {row[0] for row in registry[1:]}==expected
    with (HERE/"UPDATED_240_CASE_REGISTRY.csv").open("xb") as f:
        f.write(blob)
    m=read(HERE/"G01_MODE_I_READBACK.json")
    g=read(HERE/"FRACTURE_3D_OPEN_REFERENCE/SUMMARY.json")
    balance=read(HERE/"A03_LOCAL_BALANCE_SUMMARY.json")["comparisons"][0]
    s=read(V02/"MATLAB_REFERENCE_RESULTS.json")["matchedSinglePhaseSlit"]
    l0,l1=m["direct_native"]
    rows=[
        ["G01 L0 / L1 maximum aperture", "Direct RSTs and POST1 pairing",l0["gap_max_nodal_m"]*1e9,"nm",l1["gap_max_nodal_m"]*1e9,"Refinement comparison"],
        ["G01 L1 / L2 maximum aperture","Direct L1 and condensed L2",l1["gap_max_nodal_m"]*1e9,"nm",m["derived_finest"]["COD_max_m"]*1e9,"Model-form and refinement"],
        ["G01 core pressure increment L0 / L1", "Native hydrostatic node",l0["core_pressure_increment_Pa"]/1e3,"kPa",l1["core_pressure_increment_Pa"]/1e3,"Same 1.5 GPa core"],
        ["G01 L0 native energy vs half work", "Direct native solve and reaction work",l0["energy_J"],"J",l0["reaction_work_J"],"Energy balance"],
        ["Independent G01 TET4 / TET10 displacement L2", "Historical matched MATLAB and Mechanical",l0["matlab_tet4_displacement_difference"],"fraction",None,"Discretization comparison"],
        ["Global G, reduced advance", "8 native 3D open cases and MATLAB",g["global_G_J_m2"]["fine_smaller_step"],"J/m²",g["global_G_J_m2"]["independent_matlab"],"Homogeneous verification"],
        ["Single-phase slit mass flow", "Saved matched V02 comparison",s["nativeMassFlow_kg_s_per_m"],"kg/s/m",s["analyticalMassFlow_kg_s_per_m"],"Verification reference"],
        ["A03 full-step defect near VOF interface","Native face reconciliation",balance["fraction_L1_within_2um_interface"],"fraction",None,"Within 2 µm"],
        ["A03 800-iteration step at 15.75 ns","Trace reclassified per physical endpoint",cfd["v03_800_iterations"][0]["residuals"][0],"scaled",1e-5,"Fail"],
        ["A03 subsequent diagnostic at 16.5 ns","Trace passed, preceding step failed",cfd["v03_800_iterations"][1]["residuals"][0],"scaled",1e-5,"Diagnostic only"],
        ["A03 PISO neighbor 2 at 16.5 ns","Original timestep/iteration budget",cfd["v03_neighbor_2"][0]["residuals"][0],"scaled",1e-5,"Fail"],
    ]
    save("WORKBOOK_INPUT.json",dict(
        stages=[["Stage","Research stage","Scientific status","Evidence scope","Evidence path"]]+
             [[row[k] for k in ("stage","research_stage","status","scope","evidence")] for row in stage["stages"]],
        metrics=[["Quantity","Evidence","Observed","Unit","Reference or limit","Disposition"]]+rows,
        registry=registry))
    with (HERE/"FAILURE_REGISTER.csv").open("x",encoding="utf-8",newline="") as file:
        writer=csv.writer(file)
        writer.writerow(("scope","status","evidence"))
        writer.writerows([
            ("Frozen original cylinder", "REJECTED", "../WORKBENCH_MULTIPHYSICS_CAMPAIGN_v02/STAGE6_CONTACT_QUALIFICATION.json"),
            ("G01 full load path and fracture method", "NOT_QUALIFIED", "MODE_SPECIFIC_ADMISSION.json"),
            ("CFD half-step bookkeeping", "CORRECTED_FOR_ADMISSION", "CFD_STEP_ADMISSION.json"),
            ("CFD original and targeted restart candidates", "REJECTED_PER_TERMINAL_STEP", "CFD_STEP_ADMISSION.json"),
            ("Capsule rupture, hydraulic coupling and downstream physics", "BLOCKED", "SCIENTIFIC_ADMISSION_STATUS.json"),
        ])
    with ZipFile(HERE/"G01_Mode_I_V03_Reviewed.wbpz") as archive:
        assert archive.testzip() is None
        assert "G01_Mode_I_V03.wbpj" in archive.namelist()
        assert any(n.lower().endswith("sys-6.mechdb") for n in archive.namelist())
    print("240 canonical candidates, terminal CFD gates and reviewed Workbench archive verified")


if __name__=="__main__":
    run()
