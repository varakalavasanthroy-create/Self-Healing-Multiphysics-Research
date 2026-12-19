
"""Build or verify V08 portable evidence and index the saved engineering binaries."""
import argparse
import csv
import hashlib
import json
from pathlib import Path, PurePosixPath
from zipfile import ZIP_DEFLATED, ZipFile

HERE=Path(__file__).resolve().parent
PROJECT=HERE.parent.parent
PACK=HERE/"REPRODUCIBLE_EVIDENCE_PACKAGE.zip"
RUN=HERE/"FLUENT_WALL_CURVATURE/L1_SMOOTH4_01"
V07=HERE.parent/"WORKBENCH_MULTIPHYSICS_CAMPAIGN_v07"
V04=HERE.parent/"WORKBENCH_MULTIPHYSICS_CAMPAIGN_v04"
V02=HERE.parent/"WORKBENCH_MULTIPHYSICS_CAMPAIGN_v02"

def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))

def safe(name):
    p=PurePosixPath(name)
    assert not p.is_absolute() and ".." not in p.parts and "\\" not in name and ":" not in name
    return p

def entry(path,expected=None,fresh=True):
    relative=path.relative_to(PROJECT).as_posix()
    safe(relative)
    if fresh or expected is None:
        with path.open("rb") as f:
            value=hashlib.file_digest(f,"sha256").hexdigest()
        assert expected is None or value==expected, relative
    else:
        value=expected
    return {"path":relative,"bytes":path.stat().st_size,"sha256":value}

def make_index():
    records={}
    def add(path,pin=None,fresh=True):
        record=entry(path,pin,fresh)
        if record["path"] in records:
            assert record==records[record["path"]]
        records[record["path"]]=record
    for f in sorted((HERE/"G01_Mode_I_V08_files").rglob("*")):
        if f.is_file() and f.suffix.lower() in {".mechdb",".rst",".cdb",".dat",".out",".gst",".mntr",".err",".xml"}:
            add(f)
    for path in [HERE/"G01_Mode_I_V08.wbpj", HERE/"G01_Mode_I_V08.wbpz",
                 HERE/"G01_L0_native_solids.cdb",*HERE.glob("MECHANICAL_V08*.dat")]:
        add(path)
    fluent=read(RUN/"EXECUTION.json")
    plan=read(RUN/"PLAN.json")
    for name,value in fluent["native_file_sha256"].items():
        add(RUN/name,value)
    for name,value in plan["fixture_native_pins"].items():
        add(V07/"FLUENT_STATIC_VENT_MENISCUS/CASE"/name,value)
    for name,value in plan["A03_pins"].items():
        add(V02/name,value)
    previous_archive=read(HERE/"G01_ARCHIVE_INPUT_RECEIPT.json")["archive"]
    add(PROJECT/previous_archive["path"],previous_archive["sha256"],fresh=False)
    assert records[previous_archive["path"]]["bytes"]==previous_archive["bytes"]
    add(V04/"coupled_g01_mode_i.inp",read(HERE/"MECHANICAL_PRE_SOLVE_RECEIPT.json")["native_source_sha256"])
    for name in ("MODE_I_NUMERICAL_ADMISSION.json","MATERIAL_PROPERTY_TRACEABILITY.csv","UPDATED_240_CASE_REGISTRY.csv"):
        add(V07/name,entry(HERE/name)["sha256"])
    for prior in ("MECH_NATIVE_POSTPROCESS_SOLID_NODES.json","gap_common_projection.py","MATLAB_V04_RESULTS.json"):
        add(V04/prior)
    for script in ["fluent_meniscus_v07.py","meniscus_geometry_v07.py","probe_interfaces.py"]:
        add(V07/script)
    for path in [HERE.parent/"WORKBENCH_MULTIPHYSICS_CAMPAIGN_v06/fluent_a03_v06.py", V04/"fluent_css_restart.py"]:
        add(path)
    l2=read(HERE/"G01_L2_LOCAL_FRACTURE.json")
    for row in l2["reference_sources"]+[source for mesh in l2["levels"] for source in mesh["source_records"]]:
        add(HERE.parent/safe(row["path"]),row["sha256"])
        assert records[(HERE.parent/row["path"]).relative_to(PROJECT).as_posix()]["bytes"]==row["bytes"]
    return sorted(records.values(),key=lambda r:r["path"])

def reproducible_files():
    root_allowed={".csv",".json",".log",".m",".md",".mjs",".png",".py",".wbjn",".xlsx"}
    blocked={"MCP_READ_ONLY_RECEIPTS.json","MATLAB_V08_MCP_01.json","MATLAB_V08_MCP_02.json",
             "PACKAGE_VERIFICATION.json"}
    files=[f for f in HERE.iterdir() if f.is_file() and f.suffix in root_allowed and f.name not in blocked]
    files += [HERE/"mechanical_cavity_template.inp"]
    files += sorted((HERE/"WORKBOOK_PREVIEWS").glob("*.png"))
    files += sorted(f for f in (HERE/"FLUENT_WALL_CURVATURE").rglob("*")
                    if f.is_file() and f.suffix in {".png",".csv",".json",".trn",".txt"}
                    and (f.name in {"native.trn","ERROR.txt"} or f.suffix not in {".trn",".txt"}))
    return sorted(set(files))

def make():
    records=make_index()
    path=HERE/"NATIVE_MANIFEST.json"
    with path.open("x",encoding="utf-8") as f:
        json.dump({"path_base":"SHC-Research","files":records,
                   "raw_connection_receipts":"Retained locally. Portable package contains a scoped tool-use summary.",
                   "large_evidence_policy":"Native projects, model databases and large inputs and outputs are indexed by path, length and SHA-256.",
                   "historical_archive_note":"The V07 archive hash was verified during import."},f,indent=2)
    files = reproducible_files()
    receipt = {}
    with ZipFile(PACK,"x",compression=ZIP_DEFLATED,compresslevel=6) as zip:
        for path in files:
            name=path.relative_to(HERE).as_posix()
            safe(name)
            data=path.read_bytes()
            zip.writestr(name,data)
            receipt[name]=hashlib.sha256(data).hexdigest()
        zip.writestr("PACKAGE_SHA256.json",json.dumps(receipt,indent=2)+"\n")
    return verify()

def verify(native=False):
    with ZipFile(PACK) as archive:
        names=archive.namelist()
        assert len(set(names))==len(names) and archive.testzip() is None
        for name in names:
            safe(name)
        manifest=json.loads(archive.read("PACKAGE_SHA256.json"))
        assert set(manifest)|{"PACKAGE_SHA256.json"} == set(names)
        for name,value in manifest.items():
            assert hashlib.sha256(archive.read(name)).hexdigest()==value,name
        index=json.loads(archive.read("NATIVE_MANIFEST.json"))["files"]
        for row in index:
            safe(row["path"])
            if native:
                check=entry(PROJECT/row["path"],row["sha256"])
                assert check==row
    out={"status":"PASS","archive_entries":len(names),"portable_hashes_verified":len(manifest),
         "indexed_native_and_source_files":len(index),"native_index_rehashed":native}
    return out

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action",choices=("build","verify"))
    parser.add_argument("--native",action="store_true")
    args=parser.parse_args()
    if args.action=="build":
        assert not PACK.exists()
        result=make()
        with (HERE/"PACKAGE_VERIFICATION.json").open("x",encoding="utf-8") as out:
            json.dump(result,out,indent=2)
    else:
        result=verify(args.native)
    print(json.dumps(result,indent=2))
