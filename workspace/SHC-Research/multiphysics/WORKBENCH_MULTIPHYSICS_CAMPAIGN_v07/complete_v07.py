"""Verify native results and publish a supplement without replacing the initial V07 evidence."""
import argparse
from copy import deepcopy
from hashlib import file_digest
import json
from pathlib import Path
from xml.etree import ElementTree
from zipfile import ZIP_DEFLATED, ZipFile

from package_v07 import MANIFEST, NS, read, record, sha, verify

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
SUP=HERE/"COMPLETION_01"
PARENT_ZIP=HERE/"REPRODUCIBLE_EVIDENCE_PACKAGE.zip"
FLUENT=HERE/"FLUENT_STATIC_VENT_MENISCUS"
WORKBENCH_ARCHIVE=HERE/"G01_Mode_I_V07.wbpz"
WORKBOOK="MATLAB_MECHANICAL_FLUENT_COMPARISON.xlsx"


def write(name, doc):
    with (SUP/name).open("x", encoding="utf-8") as f:
        json.dump(doc,f,ensure_ascii=False,indent=2)


def native_verified(case):
    archive_record=record(WORKBENCH_ARCHIVE)
    data=read(case/"EXECUTION.json")
    assert data["production_checkpoint_unchanged"] and data["A03_time_advanced_s"]==0.
    assert data["A03_accepted_restart_time_s"]==15e-9
    plans=read(case/"PLAN.json")
    assert plans["retained_continuity_and_momentum_limit"]==1e-5
    assert plans["bulk_pressure_jump_relative_limit"]==.05
    saved_checkpoint={name:HERE.with_name("WORKBENCH_MULTIPHYSICS_CAMPAIGN_v02")/name
                      for name in plans["qualified_checkpoint_sha256"]}
    for name, path in saved_checkpoint.items():
        assert sha(path)==plans["qualified_checkpoint_sha256"][name]
    for name,pin in data["native_file_sha256"].items():
        assert sha(case/name)==pin
    follow=FLUENT/"FIXTURE_TRANSPORT_01"
    transport=read(follow/"EXECUTION.json")
    assert transport["production_checkpoint_unchanged"] and transport["A03_time_advanced_s"]==0.
    assert transport["terminal"]["step"]==2 and abs(transport["terminal"]["time_s"]-3e-9)<1e-15
    for name,pin in transport["native_file_sha256"].items():
        assert sha(follow/name)==pin
    fine=FLUENT/"L2_CASE_02"
    fine_result=read(fine/"EXECUTION.json")
    assert fine_result["production_checkpoint_unchanged"] and fine_result["A03_time_advanced_s"]==0.
    for name,pin in fine_result["native_file_sha256"].items():
        assert sha(fine/name)==pin
    fine_plan=read(fine/"PLAN.json")
    assert fine_plan["qualified_checkpoint_sha256"]==plans["qualified_checkpoint_sha256"]
    assert fine_plan["registered_mesh_cells"]==33449
    mech=read(HERE/"G01_V07_NATIVE_LOAD_STUDY.json")
    embedded=[]
    with ZipFile(WORKBENCH_ARCHIVE) as w:
        assert "G01_Mode_I_V07.wbpj" in w.namelist()
        for item in mech["cases"].values():
            name,pin=next((k,v) for k,v in item["source_files"].items() if k.endswith(".rst"))
            assert sha(HERE/name)==pin
            with w.open(name) as result:
                assert file_digest(result,"sha256").hexdigest()==pin
            embedded.append(record(HERE/name))
    assert len(embedded)==2
    assert sha(PARENT_ZIP)==read(HERE/"PACKAGE_VERIFICATION.json")["sha256"]
    return data,plans,transport,fine_result,{"parent_v07_package": record(PARENT_ZIP),"workbench_archive":archive_record,
                       "workbench_project":record(WORKBENCH_ARCHIVE.with_suffix(".wbpj")),
                       "verified_embedded_result_files":embedded,
                       "verified_a03_checkpoint":[record(path) for path in saved_checkpoint.values()],
                       "native_meniscus_files":[record(case/name) for name in data["native_file_sha256"]],
                       "native_transport_step_files":[record(follow/name) for name in transport["native_file_sha256"]],
                       "native_finer_fixture_files":[record(fine/name) for name in fine_result["native_file_sha256"]]}


def prepare(case):
    cfd,plan,transport,fine,manifest=native_verified(case)
    SUP.mkdir(exist_ok=False)
    source=read(HERE/"WORKBOOK_INPUT.json")
    state=read(HERE/"SCIENTIFIC_ADMISSION_STATUS.json")
    case_path=(case/"EXECUTION.json").relative_to(HERE).as_posix()
    assert state["Gate_6A_original"]=="REJECTED"
    assert state["G01_stage_7_propagation"].startswith("BLOCKED")
    assert state["independent_A03"]["qualified_time_s"]==15e-9
    state["independent_A03"]["V07_static_vent_fixture"]={
        "status":cfd["fixture_qualification"],"evidence":case_path,
        "scope":"New one-step equilibrium fixture on the original A03 native mesh and vent boundary. No A03 continuation.",
        "does_not_advance_A03_time":True,"bulk_pressure_jump_Pa":cfd["endpoint"]["gas_minus_liquid_pressure_jumps_Pa"],
        "relative_jump_errors":cfd["endpoint"]["absolute_relative_jump_errors"],
        "peak_vent_speed_m_s":cfd["endpoint"]["peak_vent_velocity_m_per_s"],
        "mixed_cell_curvature_abs_rms_relative":cfd["endpoint"]["mixed_cell_curvature_abs_rms_relative"],
        "full_meniscus_force_balance_status":"UNRESOLVED_NEAR_WALL_CURVATURE",
        "followup_transport_screen":transport,
        "L2_screen":{"outcome":fine["fixture_qualification"],"terminal":fine["terminal"],
                     "endpoint":fine["endpoint"],"evidence":"FLUENT_STATIC_VENT_MENISCUS/L2_CASE_02/EXECUTION.json"},
        "exact_native_time_integrated_solver_flux_status":"UNAVAILABLE"}
    stages=source["stages"]
    stages[3][3:]=["Verified V07 .wbpz and both embedded native result files. Published base package preserved.","NATIVE_COMPLETION_MANIFEST.json"]
    stages[10][3:]=["15 ns remains the accepted A03 checkpoint. Independent static vent fixture executed.","../"+case_path]
    stages[11][3:]=["Measured pressure, wall curvature and phase transport in independent L1 and L2 vent fixtures.",
                    "../FLUENT_STATIC_VENT_MENISCUS/L2_CASE_02/EXECUTION.json"]
    state["stages"]=deepcopy(stages[1:])
    source["metrics"]=[r for r in source["metrics"] if not (r[0]=="V07 static vent pressure jump" and r[-1]=="Native solve pending")]
    reference=read(HERE/"MATLAB_V07_RESULTS.json")["planar_gas_minus_liquid_pressure_jump_Pa"][0]
    end=cfd["endpoint"]
    for idx, word in enumerate(("left","right")):
        source["metrics"].append([f"Static vent {word} pressure jump","Native vent bulk medians after 1.5 ns",
                                 end["gas_minus_liquid_pressure_jumps_Pa"][idx],"Pa",reference,
                                 "Pass" if abs(end["absolute_relative_jump_errors"][idx])<=plan["bulk_pressure_jump_relative_limit"] else "Fail"])
    source["metrics"] += [
        ["Static vent continuity","Independent startup history",
         cfd["terminal"]["residuals"][0],"dimensionless",plan["retained_continuity_and_momentum_limit"],
         "Pass" if cfd["checks"]["continuity_and_momentum"] else "Fail"],
        ["Static vent peak speed","Native cell vector magnitude",
         end["peak_vent_velocity_m_per_s"],"m/s",plan["earlier_interface_diagnostic_speed_ceiling_m_s"],
         "Pass" if cfd["checks"]["earlier_interface_diagnostic_speed_ceiling"] else "Fail"],
        ["Static vent mixed-cell curvature error","RMS magnitude error against 50,000 inverse metres",
         end["mixed_cell_curvature_abs_rms_relative"],"relative","","Unresolved"],
        ["Static fixture step-two continuity","Independent fixture continuation to 3 ns",
         transport["terminal"]["residuals"][0],"dimensionless",1e-5,
         "Pass" if transport["terminal"]["passed"] else "Fail"],
        ["Static fixture step-two phase transport","Largest absolute cell volume fraction change",
         transport["max_vol_fraction_change"],"fraction",0,"Diagnostic"]]
    for idx, side in enumerate(("left","right")):
        source["metrics"].append([f"L2 static vent {side} pressure jump","Native bulk medians after 1.5 ns",
                                 fine["endpoint"]["gas_minus_liquid_pressure_jumps_Pa"][idx],"Pa",reference,
                                 "Pass" if fine["endpoint"]["absolute_relative_jump_errors"][idx]<=.05 else "Fail"])
    source["metrics"] += [
        ["L2 static vent continuity","Independent startup history",
         fine["terminal"]["residuals"][0],"dimensionless",1e-5,
         "Pass" if fine["checks"]["continuity_and_momentum"] else "Fail"],
        ["L2 static vent peak speed","Native cell vector magnitude",
         fine["endpoint"]["peak_vent_velocity_m_per_s"],"m/s",0,"Diagnostic"],
        ["L2 static vent mixed-cell curvature error","RMS magnitude error against 50,000 inverse metres",
         fine["endpoint"]["mixed_cell_curvature_abs_rms_relative"],"relative","","Unresolved"]]
    assert len(source["registry"])==241 and len({r[0] for r in source["registry"][1:]})==240
    assert state["counts"]["physically_fracture_qualified"]==0 and state["counts"]["production_CFD_admitted"]==0
    write("WORKBOOK_INPUT.json",source)
    write("SCIENTIFIC_ADMISSION_STATUS.json",state)
    write("NATIVE_COMPLETION_MANIFEST.json",manifest)
    print(cfd["fixture_qualification"],len(source["stages"])-1,len(source["metrics"])-1,len(source["registry"])-1)


def seal():
    book=SUP/WORKBOOK
    with ZipFile(book) as w:
        assert w.testzip() is None
        xml=ElementTree.fromstring(w.read("xl/worksheets/sheet3.xml"))
        rows=xml.findall("w:sheetData/w:row",NS)
        expected=read(SUP/"WORKBOOK_INPUT.json")["registry"]
        assert len(rows)==len(expected)==241
        strings=[]
        if "xl/sharedStrings.xml" in w.namelist():
            strings=["".join(t.text or "" for t in row.findall(".//w:t",NS))
                     for row in ElementTree.fromstring(w.read("xl/sharedStrings.xml"))]
        for row, source in zip(rows,expected,strict=True):
            values=[""]*len(source)
            for cell in row.findall("w:c",NS):
                value=cell.findtext("w:v",default="",namespaces=NS)
                label=cell.attrib.get("t")
                if label=="s":
                    value=strings[int(value)]
                elif label=="inlineStr":
                    value="".join(t.text or "" for t in cell.findall(".//w:t",NS))
                values[ord(cell.attrib["r"][0])-65]=value
            assert values==source
    include={PARENT_ZIP, HERE/"complete_v07.py", HERE/"fluent_meniscus_v07.py",
             HERE/"fluent_fixture_transport_v07.py", HERE/"prepare_l2_meniscus_v07.py",
             HERE/"plot_v07_vent_native.py", HERE/"write_v07_completion_report.py",
             HERE/"NATIVE_MENISCUS_READBACK.md", HERE/"audit_native_meniscus_v07.py"}
    include.update(p for p in SUP.iterdir() if p.is_file())
    ext={".py",".json",".csv",".md",".log",".h5",".npz",".png",".txt",".trn"}
    for path in FLUENT.rglob("*"):
        if path.is_file() and path.suffix.lower() in ext and path.stat().st_size and not path.name.startswith(
            ("cleanup","fluent-","server_info")):
            include.add(path)
    files=sorted(include)
    entries=[record(f,HERE) for f in files]
    package=SUP/"REPRODUCIBLE_EVIDENCE_PACKAGE_COMPLETION_01.zip"
    with ZipFile(package,"x",ZIP_DEFLATED,compresslevel=5) as z:
        for path,row in zip(files,entries,strict=True):
            z.write(path,row["path"])
        z.writestr(MANIFEST,json.dumps(entries,indent=2))
    write("PACKAGE_VERIFICATION.json",{"verified_files":verify(package),
          "sha256":sha(package),"preserved_base_payloads":verify(PARENT_ZIP),"registry_parity":240})


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    sub=p.add_subparsers(dest="command",required=True)
    run=sub.add_parser("prepare")
    run.add_argument("--case",type=Path,default=FLUENT/"CASE")
    sub.add_parser("seal")
    arg=p.parse_args()
    prepare(arg.case.resolve()) if arg.command=="prepare" else seal()
