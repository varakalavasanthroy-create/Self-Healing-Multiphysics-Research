"""Prepare a blocked CDB for visual review of the original G01 solids."""
import hashlib
import json
import msvcrt
from pathlib import Path
import re
import shutil
import subprocess

import psutil

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
base = HERE.parent/"v20261115_02/runs/G01_C01_M1/L0_A03"
src_input = json.loads((base/"input.json").read_text())
src_transfer = json.loads((base/"transfer.json").read_text())
inputs = {"model.inp": src_input["deck_sha256"], "model.rst": src_transfer["source_rst_sha256"]}
for name, expect in inputs.items():
    assert hashlib.sha256((base/name).read_bytes()).hexdigest() == expect


def native_only_prep():
    # The source already defines every node, solid, cavity element and named
    # selection. Only the pre-solution commands are replayed.
    deck = (base/"model.inp").read_text()
    prep = re.split(r"^/SOLU\s*$", deck, maxsplit=1, flags=re.M)[0]
    assert "FINISH" in prep and not re.search(r"^SOLVE", prep, re.M)
    prefix = prep.replace("/FILNAME,model", "/FILNAME,G01_export\n/UNITS,SI", 1)
    return prefix+"""\n/PREP7
ESEL,S,TYPE,,1
ESEL,R,MAT,,1
CM,G01_MATRIX,ELEM
ESEL,S,TYPE,,1
ESEL,R,MAT,,2
CM,G01_SHELL,ELEM
ESEL,S,TYPE,,1
NSLE,S,ALL
CDWRITE,DB,G01_L0_native_solids,cdb,,,,BLOCKED
FINISH
/EXIT,NOSAVE
"""


out = HERE/"G01_NATIVE_REVIEW"
with (ROOT/"logs/heavy-solver.lock").open("a+b") as lock:
    lock.seek(0)
    msvcrt.locking(lock.fileno(),msvcrt.LK_NBLCK,1)
    try:
        active = [p.info["name"] for p in psutil.process_iter(["name"])
                  if re.match(r"^(ansys(?:[0-9]|\.exe)|mapdl|matlab|fluent|cortex|cx2610|fl2610)",p.info["name"] or "",re.I)]
        if active or psutil.virtual_memory().available < 8*2**30:
            raise RuntimeError(f"Existing solver guard blocked native export: {active}")
        out.mkdir()
        shutil.copyfile(base/"model.rst", out/"G01_C01_M1_L0_native.rst")
        shutil.copyfile(HERE.parent/"v20261115_02/meshes/L0/geometry.step", out/"G01_L0_original_geometry.step")
        (out/"export.inp").write_text(native_only_prep(), encoding="ascii")
        solver = Path(r"C:\Program Files\ANSYS Inc\v261\ansys\bin\winx64\ANSYS261.exe")
        command=[str(solver),"-b","-smp","-np","2","-m","1024","-j","G01_export","-i","export.inp","-o","export.out"]
        rc=subprocess.run(command,cwd=out,creationflags=subprocess.CREATE_NO_WINDOW).returncode
        cdb=out/"G01_L0_native_solids.cdb"
        log=(out/"export.out").read_text(errors="replace")
        assert rc==0 and cdb.is_file() and "*** ERROR ***" not in log
        cdb_text=cdb.read_text(errors="replace")
        assert all(k in cdb_text for k in ("NBLOCK","EBLOCK","G01_MATRIX","G01_SHELL"))
        receipt=dict(operation="MAPDL CDWRITE, no solution", source=inputs, command=command,
                     copied_rst_sha256=hashlib.sha256((out/"G01_C01_M1_L0_native.rst").read_bytes()).hexdigest(),
                     cdb_sha256=hashlib.sha256(cdb.read_bytes()).hexdigest(),
                     core_supported_in_import=False,
                     scope="Solid mesh review. Native RST and historical full HSFLD242 deck are separate authoritative analysis evidence.")
        assert receipt["copied_rst_sha256"]==inputs["model.rst"]
        (out/"EXPORT_RECEIPT.json").write_text(json.dumps(receipt,indent=2))
    finally:
        lock.seek(0)
        msvcrt.locking(lock.fileno(),msvcrt.LK_UNLCK,1)
