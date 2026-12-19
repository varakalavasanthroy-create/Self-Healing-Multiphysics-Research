"""Seal portable V07 results and hash large native Workbench evidence in place."""
import argparse
import csv
from hashlib import file_digest
import json
from pathlib import Path, PurePosixPath
from xml.etree import ElementTree
from zipfile import ZIP_DEFLATED, ZipFile

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
V06=HERE.with_name("WORKBENCH_MULTIPHYSICS_CAMPAIGN_v06")
MANIFEST="PACKAGE_PAYLOAD_SHA256.json"
NS={"w":"http://schemas.openxmlformats.org/spreadsheetml/2006/main"}


def sha(path):
    with path.open("rb") as f:
        return file_digest(f,"sha256").hexdigest()


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def write(path,payload):
    with path.open("x",encoding="utf-8") as stream:
        json.dump(payload,stream,indent=2)


def record(path,root=ROOT):
    return {"path":path.relative_to(root).as_posix(),"bytes":path.stat().st_size,"sha256":sha(path)}


def verify(package):
    with ZipFile(package) as z:
        items=json.loads(z.read(MANIFEST))
        names=z.namelist()
        assert len(names)==len(set(names))
        assert set(names)=={MANIFEST,*[row["path"] for row in items]}
        for row in items:
            name=row["path"]
            p=PurePosixPath(name)
            assert not p.is_absolute() and ".." not in p.parts and ":" not in name and chr(92) not in name
            assert z.getinfo(name).file_size==row["bytes"]
            with z.open(name) as f:
                assert file_digest(f,"sha256").hexdigest()==row["sha256"]
    return len(items)


def workbook_parity():
    with (HERE/"UPDATED_240_CASE_REGISTRY.csv").open(encoding="utf-8-sig",newline="") as stream:
        cases=list(csv.reader(stream))
    assert len(cases)==241 and len({row[0] for row in cases[1:]})==240
    assert (HERE/"UPDATED_240_CASE_REGISTRY.csv").read_bytes()==(V06/"UPDATED_240_CASE_REGISTRY.csv").read_bytes()
    with ZipFile(HERE/"MATLAB_MECHANICAL_FLUENT_COMPARISON.xlsx") as z:
        assert z.testzip() is None
        strings=[]
        if "xl/sharedStrings.xml" in z.namelist():
            strings=["".join(t.text or "" for t in row.findall(".//w:t",NS))
                     for row in ElementTree.fromstring(z.read("xl/sharedStrings.xml"))]
        sheets=ElementTree.fromstring(z.read("xl/workbook.xml")).findall("w:sheets/w:sheet",NS)
        assert [node.get("name") for node in sheets]==["Stage status","Validation","Candidate registry"]
        expected=read(HERE/"WORKBOOK_INPUT.json")
        for index, count in enumerate((15,len(expected["metrics"]),241),1):
            sheet=ElementTree.fromstring(z.read(f"xl/worksheets/sheet{index}.xml"))
            rows=sheet.findall("w:sheetData/w:row",NS)
            assert len(rows)==count
        for row, entries in zip(rows,cases,strict=True):
            data=[""]*len(entries)
            for c in row.findall("w:c",NS):
                value=c.findtext("w:v",default="",namespaces=NS)
                kind=c.attrib.get("t")
                if kind=="s":
                    value=strings[int(value)]
                elif kind=="inlineStr":
                    value="".join(t.text or "" for t in c.findall(".//w:t",NS))
                data[ord(c.attrib["r"][0])-65]=value
            assert data==entries
    return len(cases)-1


def seal():
    state=read(HERE/"SCIENTIFIC_ADMISSION_STATUS.json")
    assert state["Gate_6A_original"]=="REJECTED" and state["G01_stage_7_propagation"].startswith("BLOCKED")
    assert state["independent_A03"]["qualified_time_s"]==15e-9
    assert state["counts"]["production_CFD_admitted"]==0
    refs=read(HERE/"MATLAB_V07_MCP_01.json")
    assert refs["inputs_unchanged"] and not refs["response"].get("isError")
    for relative,pin in refs["input_sha256"].items():
        assert sha(ROOT/relative)==pin
    assert sha(HERE/"MATLAB_V07_RESULTS.json")==refs["result_sha256"]
    source_package=V06/"REPRODUCIBLE_EVIDENCE_PACKAGE.zip"
    assert sha(source_package)==read(V06/"PACKAGE_VERIFICATION.json")["sha256"]
    archive=HERE/"G01_Mode_I_V07.wbpz"
    data=read(HERE/"G01_V07_NATIVE_LOAD_STUDY.json")
    large=set()
    placed=set()
    z=ZipFile(archive) if archive.is_file() else None
    try:
        if z:
            assert "G01_Mode_I_V07.wbpj" in z.namelist()
        for case in data["cases"].values():
            for rel,pin in case["source_files"].items():
                path=HERE/rel
                assert sha(path)==pin
                if path.suffix==".rst":
                    if z:
                        with z.open(rel) as stream:
                            assert file_digest(stream,"sha256").hexdigest()==pin
                    large.add(path)
                    large.update(p for p in (path.with_suffix(suffix)for suffix in (".db",".full",".esav",".rdb"))
                                 if p.is_file())
                    placed.update(p for p in (path.with_suffix(".err"),path.with_suffix(".log")) if p.is_file())
                else:
                    placed.add(path)
    finally:
        if z:
            z.close()
    diagnostics=HERE/"FLUENT_STATIC_VENT_MENISCUS"/"CASE"
    prior=HERE.with_name("WORKBENCH_MULTIPHYSICS_CAMPAIGN_v02")
    if diagnostics.joinpath("EXECUTION.json").is_file():
        cfd=read(diagnostics/"EXECUTION.json")
        frozen=read(diagnostics/"PLAN.json")["qualified_checkpoint_sha256"]
        for name,pin in cfd["native_file_sha256"].items():
            assert sha(diagnostics/name)==pin
    else:
        assert state["independent_A03"]["V07_static_vent_fixture"]["status"]=="NOT_EXECUTED_SHARED_RESOURCE_GUARD"
        old=V06/"A03_VOF_EACH_ITERATION_01/PLAN.json"
        frozen=read(old)["source_sha256"]
    for name,pin in frozen.items():
        assert sha(prior/name)==pin
    actual={"archived_result_files_verified":len(data["cases"]) if z else 0,
            "candidate_registry_parity":workbook_parity(),
            "workbench_project":record(archive.with_suffix(".wbpj")),
            "indexed_native_binaries":[record(p) for p in sorted(large|({archive} if z else set()))],
            "verified_V06_package":record(source_package),
            "verified_source_files":[record(ROOT/name) for name in refs["input_sha256"]],
            "verified_fluent_checkpoint":[record(prior/name) for name in frozen]}
    write(HERE/"NATIVE_MANIFEST.json",actual)
    ext={".py",".m",".mjs",".json",".csv",".md",".wbjn",".wbpj",".log",".err",".out",".mntr",".xlsx",".h5",".inp",".npz",".png",".txt",".trn"}
    candidates=set(HERE.iterdir())|set((HERE/"FLUENT_STATIC_VENT_MENISCUS").rglob("*"))|placed
    files=sorted(p for p in candidates if p.is_file() and p.stat().st_size>0 and p.suffix in ext
        and p.name not in {"MCP_READ_ONLY_RECEIPTS.json","PACKAGE_VERIFICATION.json"}
        and not p.name.startswith(("cleanup","fluent-","server_info")))
    entries=[record(p,HERE) for p in files]
    package=HERE/"REPRODUCIBLE_EVIDENCE_PACKAGE.zip"
    with ZipFile(package,"x",ZIP_DEFLATED,compresslevel=5) as z:
        for path,item in zip(files,entries,strict=True):
            z.write(path,item["path"])
        z.writestr(MANIFEST,json.dumps(entries,indent=2))
    summary={"verified_files":verify(package),"sha256":sha(package),
             "verified_archived_workbench_results":actual["archived_result_files_verified"],
             "candidate_registry_parity":240}
    write(HERE/"PACKAGE_VERIFICATION.json",summary)
    print(json.dumps(summary,indent=2))


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--verify",type=Path)
    args=parser.parse_args()
    if args.verify:
        print(f"Verified {verify(args.verify)} payload files")
    else:
        seal()
