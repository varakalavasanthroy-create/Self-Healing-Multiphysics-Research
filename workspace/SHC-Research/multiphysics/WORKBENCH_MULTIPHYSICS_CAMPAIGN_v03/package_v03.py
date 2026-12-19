"""Verify numerical evidence and seal the V03 package."""
import argparse
import csv
import hashlib
import json
from pathlib import Path, PurePosixPath
from xml.etree import ElementTree
from zipfile import ZIP_DEFLATED, ZipFile

from fluent_step_acceptance import terminal_step

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
V02=HERE.with_name("WORKBENCH_MULTIPHYSICS_CAMPAIGN_v02")
NS={"x":"http://schemas.openxmlformats.org/spreadsheetml/2006/main"}


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream,"sha256").hexdigest()


def verify_book():
    with (HERE/"UPDATED_240_CASE_REGISTRY.csv").open(newline="",encoding="utf-8-sig") as stream:
        expected=list(csv.reader(stream))
    with ZipFile(HERE/"MATLAB_MECHANICAL_FLUENT_COMPARISON.xlsx") as book:
        assert book.testzip() is None
        names=ElementTree.fromstring(book.read("xl/workbook.xml")).findall("x:sheets/x:sheet",NS)
        assert [x.attrib["name"] for x in names]==["Stage status","Validation","Candidate registry"]
        strings=[]
        if "xl/sharedStrings.xml" in book.namelist():
            root=ElementTree.fromstring(book.read("xl/sharedStrings.xml"))
            strings=["".join(t.text or "" for t in x.findall(".//x:t",NS)) for x in root]
        sheet=ElementTree.fromstring(book.read("xl/worksheets/sheet3.xml"))
        data=[]
        for row in sheet.findall("x:sheetData/x:row",NS):
            values=[""]*len(expected[0])
            for col in row.findall("x:c",NS):
                idx=ord(col.attrib["r"][0])-65
                kind=col.get("t")
                val=col.findtext("x:v",default="",namespaces=NS)
                if kind=="s":
                    val=strings[int(val)]
                elif kind=="inlineStr":
                    val="".join(t.text or "" for t in col.findall(".//x:t",NS))
                values[idx]=val
            data.append(values)
        assert data==expected
    return len(data)-1


def verify_zip(path):
    with ZipFile(path) as archive:
        assert archive.testzip() is None
        manifest=json.loads(archive.read("PACKAGE_PAYLOAD_SHA256.json"))
        members=archive.namelist()
        assert len(members)==len(set(members)) and set(members)=={r["member"] for r in manifest}|{"PACKAGE_PAYLOAD_SHA256.json"}
        for item in manifest:
            name=item["member"]
            member=PurePosixPath(name)
            assert not member.is_absolute() and ".." not in member.parts and ":" not in name and chr(92) not in name
            with archive.open(name) as stream:
                assert hashlib.file_digest(stream,"sha256").hexdigest()==item["sha256"]
            assert archive.getinfo(name).file_size==item["bytes"]
    return len(manifest)


def seal():
    assert verify_book()==240
    file=HERE/"FRACTURE_3D_OPEN_REFERENCE/MATCHED_AREA_AND_ENERGY.csv"
    with file.open(newline="",encoding="utf-8") as stream:
        records=list(csv.DictReader(stream))
    assert len(records)==8
    assert all(float(r["min_gap_nm"])>0 and float(r["positive_3d_scaled_jacobian_lower_bound"])>.7 for r in records)
    native=[HERE/"G01_Mode_I_V03.wbpj",HERE/"G01_Mode_I_V03_Reviewed.wbpz",
            HERE/"G01_NATIVE_REVIEW/G01_C01_M1_L0_native.rst",
            HERE/"G01_NATIVE_REVIEW/G01_L0_native_solids.cdb",
            *HERE.glob("A03_*/*.h5")]
    for record in records:
        file=HERE/"FRACTURE_3D_OPEN_REFERENCE"/record["name"]/"fracture.rst"
        assert digest(file)==record["rst_sha256"]
        native.append(file)
    with ZipFile(HERE/"G01_Mode_I_V03_Reviewed.wbpz") as wb:
        assert wb.testzip() is None
        assert "G01_Mode_I_V03.wbpj" in wb.namelist()
        assert any("SYS-6.mechdb" in f for f in wb.namelist())
    audit=json.loads((HERE/"CFD_STEP_ADMISSION.json").read_text())
    assert audit["last_qualified_time_s"]==15e-9
    transcript=(HERE/"A03_LOCAL_CONTINUITY_03/native.trn").read_text(errors="replace")
    assert not terminal_step(transcript,15.75e-9)["passed"]
    assert terminal_step(transcript,16.5e-9)["passed"] and not audit["v03_800_iterations"][-1]["qualified_chain"]

    sources=[
        V02/"UPDATED_240_CASE_REGISTRY.csv", V02/"STAGE6_CONTACT_QUALIFICATION.json",
        V02/"FLUENT_PRESSURE_AMG_PROBE/accepted_step_10.cas.h5",
        V02/"FLUENT_PRESSURE_AMG_PROBE/accepted_step_10.dat.h5",
        V02/"FLUENT_PRESSURE_AMG_PROBE/probe_native.trn",
        V02/"FLUENT_PRESSURE_HALF_STEP_RESTART/probe_native.trn",
        V02/"MATLAB_REFERENCE_RESULTS.json", V02/"ORIGINAL_WORKFLOW_RECOVERY.md",
        HERE.parent/"v20261118_06C6/fracture_deck.py", HERE.parent/"v20261118_06C6/hertz_deck.py",
        ROOT/"research/literature/v20261109_master_01/CURRENT_RESULTS_AND_BLOCKERS.md",
    ]
    for rel in json.loads((HERE/"G01_MODE_I_READBACK.json").read_text())["source_sha256"]:
        sources.append(HERE.parent/"v20261115_02"/rel)
    manifest=dict(archive_and_native=[artifact(p) for p in native],
                  retained_dependencies=[artifact(p) for p in sources],registry_csv_xlsx_parity=240,
                  solver_native_reference_cases=8,
                  cfd_authority="CFD_STEP_ADMISSION.json supersedes the flawed raw checkpoint filename claims")
    with (HERE/"NATIVE_MANIFEST.json").open("x",encoding="utf-8") as stream:
        json.dump(manifest,stream,indent=2)
    lightweight={".py",".m",".mjs",".md",".json",".csv",".png",".txt",".log",".xlsx",".wbjn",".wbpj"}
    payload=[(p,p.name) for p in HERE.iterdir() if p.is_file() and p.suffix in lightweight]
    folders=[HERE/"G01_NATIVE_REVIEW",HERE/"FRACTURE_3D_OPEN_REFERENCE",*HERE.glob("A03_*")]
    for folder in folders:
        for entry in folder.rglob("*"):
            if entry.is_file() and entry.suffix in {".step",".err",".json",".csv",".inp",".out",".npz",".png",".trn",".h5"}:
                if not entry.name.startswith("fluent-") and entry.name!="export.inp":
                    payload.append((entry,entry.relative_to(HERE).as_posix()))
    for old in sources[:8]:
        if old.suffix in {".csv",".json",".trn",".md"}:
            payload.append((old,"reused_v02/"+old.relative_to(V02).as_posix()))
    package=HERE/"REPRODUCIBLE_EVIDENCE_PACKAGE.zip"
    index=[dict(member=name,sha256=digest(p),bytes=p.stat().st_size) for p,name in payload]
    with ZipFile(package,"x",compression=ZIP_DEFLATED,compresslevel=6) as archive:
        for item,name in payload:
            archive.write(item,name)
        archive.writestr("PACKAGE_PAYLOAD_SHA256.json",json.dumps(index,indent=2))
    count=verify_zip(package)
    print(dict(sha256=digest(package),files_verified=count,candidate_parity=240,native_open_cases=8))
    (HERE/"PACKAGE_VERIFICATION.json").write_text(json.dumps(dict(
        package_sha256=digest(package), files_verified=count,candidate_registry_records=240,
        native_open_cases_checked=8,corrected_fluent_chain_verified=True),indent=2))


def artifact(path):
    return dict(project_relative=path.relative_to(ROOT).as_posix(),bytes=path.stat().st_size,sha256=digest(path))


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--verify",type=Path)
    args=parser.parse_args()
    if args.verify:
        print(f"Verified {verify_zip(args.verify)} file hashes against the package manifest")
    else:
        seal()
