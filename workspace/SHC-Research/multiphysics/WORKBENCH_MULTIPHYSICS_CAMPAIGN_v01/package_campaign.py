"""Seal a portable evidence package with an explicit native file index."""
import argparse
import csv
import hashlib
import json
from pathlib import Path
import zipfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
WB = HERE.parent/"v20261118_06C7_Workbench"
MANIFEST = HERE/"NATIVE_EXECUTION_MANIFEST.json"
PACKAGE = HERE/"REPRODUCIBLE_EVIDENCE_PACKAGE.zip"

def sha(path):
    with path.open("rb") as handle:
        return hashlib.file_digest(handle,"sha256").hexdigest()

def verify():
    with zipfile.ZipFile(PACKAGE) as package:
        if package.testzip() is not None:
            raise ValueError("ZIP CRC check failed")
        hashes = json.loads(package.read("PACKAGE_HASHES.json"))
        if set(package.namelist()) != set(hashes) | {"PACKAGE_HASHES.json"}:
            raise ValueError("ZIP membership differs from the manifest")
        for name, value in hashes.items():
            if hashlib.sha256(package.read(name)).hexdigest() != value:
                raise ValueError(name+" failed SHA-256 verification")
        rows=list(csv.DictReader(package.read("UPDATED_240_CASE_REGISTRY.csv").decode().splitlines()))
        expected={f"G{g:02}_C{c:02}_M{m}" for g in range(1,13) for c in range(1,6) for m in range(1,5)}
        if len(rows)!=240 or {r["case_id"] for r in rows}!=expected:
            raise ValueError("Candidate identity check failed")
        print(f"Verified {len(hashes)} SHA-256 entries and 240 canonical candidate IDs.")

def create():
    native = WB/"Stage6_Mechanical_files/dp0/SYS-3/MECH"
    old = ROOT/"MICROCAPSULE_REAL_ANSYS_SIMULATION/08_fluent_cases/CFD01_L1_A02"
    paths = [WB/"Stage6_Mechanical.wbpj",WB/"Stage6_Mechanical.wbpz",native/"file.rst",
             native/"ds.dat",native/"solve.out",WB/"Hertz_N08.cdb",WB/"Prism_H3_terminal.cdb",
             old/"final.cas.h5",old/"final.dat.h5",
             HERE.parent/"v20261115_02/runs/G01_C01_M1/L0_A03/model.rst",HERE/"COMPLETE_14_STAGE_STATUS.xlsx"]
    with zipfile.ZipFile(paths[1]) as archive:
        names=archive.namelist()
        if archive.testzip() is not None or not any(n.lower().endswith(".rst") for n in names):
            raise ValueError("Workbench archive failed CRC check or lacks the native result")
    manifest={
        "native_files":[{"path":p.relative_to(ROOT).as_posix(),"bytes":p.stat().st_size,"sha256":sha(p)} for p in paths],
        "workbench_archive_members":names,
        "new_run":"Workbench 2026 R1 > Mechanical > H3 terminal load > Solution.Solve(True)",
        "resource_status":"Shared byte lock, local Academic Research, two cores, 80.996 seconds",
        "large_binaries":"Native Workbench archive and large RSTs are indexed outside the portable evidence package.",
    }
    with MANIFEST.open("x") as f:
        json.dump(manifest,f,indent=2)
    selected = {}
    for p in HERE.iterdir():
        if p.suffix not in {".md",".py",".mjs",".json",".xlsx",".csv",".png"}:
            continue
        if (p.name.startswith(("G01_NATIVE_MECHANICAL_SECTION","G01_NATIVE_MECHANICAL_READBACK"))
                and "_FINAL." not in p.name):
            continue
        selected[p.name] = p
    for p in WB.iterdir():
        if p.suffix in {".wbjn",".py",".m",".log",".json",".png"} and not p.name.startswith("02_"):
            selected["Workbench/"+p.name] = p
    for p in (native/"ds.dat",native/"solve.out",WB/"prism_mechanical_comparable.dat"):
        selected["Workbench/"+p.name] = p
    with zipfile.ZipFile(PACKAGE,"x",compression=zipfile.ZIP_DEFLATED) as package:
        for key,p in sorted(selected.items()):
            package.write(p,key)
        package.writestr("PACKAGE_HASHES.json",json.dumps({k:sha(p) for k,p in selected.items()},indent=2))
    verify()

if __name__ == "__main__":
    args=argparse.ArgumentParser()
    args.add_argument("--verify",action="store_true")
    if args.parse_args().verify:
        verify()
    else:
        create()
