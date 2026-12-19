
"""Index the actual V09 artifacts and verify the portable evidence package."""
import argparse
import hashlib
import json
from pathlib import Path, PurePosixPath
from zipfile import ZIP_DEFLATED, ZipFile

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
PACK=HERE/"REPRODUCIBLE_EVIDENCE_PACKAGE.zip"
V08=HERE.with_name("WORKBENCH_MULTIPHYSICS_CAMPAIGN_v08")
V07=HERE.with_name("WORKBENCH_MULTIPHYSICS_CAMPAIGN_v07")
V02=HERE.with_name("WORKBENCH_MULTIPHYSICS_CAMPAIGN_v02")
FL=HERE/"FLUENT_FORCE_BALANCE"
ACTUAL=FL/"MODIFIED_PRESSURE_01"

def read(f):
    return json.loads(f.read_text(encoding="utf-8-sig"))

def digest(f):
    with f.open("rb") as out:
        return hashlib.file_digest(out,"sha256").hexdigest()

def safe_name(name):
    p=PurePosixPath(name)
    assert not p.is_absolute() and ".." not in p.parts and "\\" not in name and ":" not in name
    return p

def index():
    paths={}
    def pin(path,expected=None):
        name=path.relative_to(ROOT).as_posix()
        safe_name(name)
        h=digest(path)
        if expected is not None:
            assert h==expected,name
        paths[name]={"path":name,"size_bytes":path.stat().st_size,"sha256":h}

    for source in read(HERE/"CAVITY_INPUTS.json")["source_records"]:
        path=HERE.parent/safe_name(source["path"])
        pin(path,source["sha256"])
        assert path.stat().st_size==source["bytes"]
    prior=read(V08/"NATIVE_MANIFEST.json")["files"]
    pins={p["path"]:p["sha256"] for p in prior}
    for path in [V08/"G01_Mode_I_V08.wbpz",V08/"G01_L0_native_solids.cdb",
                 V08/"G01_Mode_I_V08_files/dp0/SYS-1/MECH/file.rst",
                 V02/"FLUENT_PRESSURE_AMG_PROBE/accepted_step_10.cas.h5",
                 V02/"FLUENT_PRESSURE_AMG_PROBE/accepted_step_10.dat.h5",
                 V07/"FLUENT_STATIC_VENT_MENISCUS/CASE/initial.cas.h5",
                 V07/"FLUENT_STATIC_VENT_MENISCUS/CASE/initial.dat.h5",
                 V07/"FLUENT_STATIC_VENT_MENISCUS/CASE/endpoint.cas.h5",
                 V07/"FLUENT_STATIC_VENT_MENISCUS/CASE/endpoint.dat.h5"]:
        pin(path,pins[path.relative_to(ROOT).as_posix()])
    for name in ("UPDATED_240_CASE_REGISTRY.csv","MODE_I_NUMERICAL_ADMISSION.json",
                 "G01_L2_LOCAL_FRACTURE.json"):
        pin(V08/name)
    for source in read(V08/"G01_L2_LOCAL_FRACTURE.json")["levels"]:
        for old in source["source_records"]:
            pin(HERE.parent/safe_name(old["path"]),old["sha256"])
    for name,value in read(HERE/"MECHANICAL_V09_READBACK.json")["native_files"].items():
        pin(HERE/safe_name(name),value)
    for name,value in read(ACTUAL/"EXECUTION.json")["native_file_sha256"].items():
        pin(ACTUAL/safe_name(name),value)
    for path in HERE.iterdir():
        if path.is_file() and path.suffix in {".wbpj",".wbpz",".rst",".cdb",".dat",".npz"}:
            pin(path)
    for dir in [FL,HERE/"G01_Mode_I_V09_files"]:
        for item in dir.rglob("*"):
            if item.is_file() and item.suffix in {".h5",".npz",".rst",".mechdb",".cdb",".dat",".out",".err",".mntr"}:
                pin(item)
    return sorted(paths.values(),key=lambda r:r["path"])

def enc(data):
    return (json.dumps(data,indent=2,ensure_ascii=False)+"\n").encode("utf-8")

def collect():
    allowed={".md",".py",".m",".mjs",".wbjn",".inp",".json",".csv",".png",".xlsx",".log"}
    denied={"MCP_READ_ONLY_RECEIPTS.json","MCP_READ_ONLY_TRANSPORT.log",
            "MECHANICAL_GUI_CONFIGURATION.json","PACKAGE_VERIFICATION.json"}
    files=[]
    for directory in (HERE,HERE/"MATERIAL_FRACTURE",HERE/"WORKBOOK_PREVIEWS",FL,ACTUAL):
        for path in directory.iterdir():
            if path.is_file() and path.suffix in allowed and path.name not in denied and not (
                    path.name.startswith("MATLAB_V09_") and "_MCP_" in path.name):
                files.append(path)
    return sorted(set(files))

def verify(native):
    with ZipFile(PACK) as z:
        names=z.namelist()
        assert z.testzip() is None and len(names)==len(set(names))
        files=json.loads(z.read("PACKAGE_SHA256.json"))
        assert set(files)|{"PACKAGE_SHA256.json"}==set(names)
        for member,sha in files.items():
            safe_name(member)
            assert hashlib.sha256(z.read(member)).hexdigest()==sha,member
        manifest=json.loads(z.read("NATIVE_MANIFEST.json"))
        for rec in manifest["files"]:
            path=ROOT/safe_name(rec["path"])
            if native:
                assert path.stat().st_size==rec["size_bytes"] and digest(path)==rec["sha256"],str(path)
    return {"status":"PASS","portable_members":len(names),"portable_sha256_matches":len(files),
            "native_index_items":len(manifest["files"]),"native_index_rehashed":bool(native)}

def build():
    native_index=index()
    (HERE/"NATIVE_MANIFEST.json").open("xb").write(enc({"base":"SHC-Research",
                     "files":native_index,"native_files_stored_at_indexed_paths":True,
                     "reproducible_package_excludes_raw_connection_receipts":True}))
    entries={}
    with ZipFile(PACK,"x",compression=ZIP_DEFLATED,compresslevel=6) as z:
        for filename in collect():
            path=filename.relative_to(HERE).as_posix()
            safe_name(path)
            data=filename.read_bytes()
            z.writestr(path,data)
            entries[path]=hashlib.sha256(data).hexdigest()
        z.writestr("PACKAGE_SHA256.json",enc(entries))
    receipt=verify(False)
    (HERE/"PACKAGE_VERIFICATION.json").open("xb").write(enc(receipt))
    return receipt

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action",choices=("build","verify"))
    parser.add_argument("--native",action="store_true")
    args=parser.parse_args()
    print(json.dumps(build() if args.action=="build" else verify(args.native),indent=2))
