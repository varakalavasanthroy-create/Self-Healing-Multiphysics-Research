"""Make two blocked CDB inputs from the saved Stage 6C6 meshes, without solving."""
import json
import re
import subprocess
from pathlib import Path

import msvcrt
import psutil

here = Path(__file__).resolve().parent
root = here.parent.parent
source = here.parent / "v20261118_06C6" / "NATIVE"
prefixes = []
for case, name in (("HERTZ_AL_N08", "Hertz_N08"), ("PRISM_H3_OPEN", "Prism_H3_terminal")):
    deck = (source/case/"case.inp").read_text()
    lines = deck.split("/PREP7", 1)[1].split("FINISH", 1)[0].splitlines()
    if case.startswith("PRISM"):
        for i, line in enumerate(lines):
            fields = line.split(",")
            if fields[0] == "N":
                fields[2:] = [format(float(x)*1000, ".17e") for x in fields[2:]]
            if fields[0] in {"D","F"}:
                fields[3] = format(float(fields[3])*(1000 if fields[0]=="D" else 1e6), ".17e")
            if fields[0] == "R":
                fields[5] = format(float(fields[5])*1000, ".17e")
            if fields[:3] == ["RMODIF","1","24"]:
                fields[3] = format(float(fields[3])*1e6, ".17e")
            lines[i] = ",".join(fields)
    # Stage source connects contact/target through real ID 1. Explicit unit flag
    # documents normalization. Workbench's import properties must agree.
    prefixes.extend(["/CLEAR,NOSTART","/UNITS,MPA","/PREP7",*lines,"ALLSEL,ALL",
                     f"CDWRITE,DB,{name},cdb,,,,BLOCKED","FINISH"])
deckpath=here/"export_models.inp"
with deckpath.open("x",encoding="ascii") as f:
    f.write("\n".join(prefixes+["/EXIT,NOSAVE"])+"\n")
with (root/"logs/heavy-solver.lock").open("a+b") as lock:
    lock.seek(0)
    msvcrt.locking(lock.fileno(),msvcrt.LK_NBLCK,1)
    try:
        active = [r.info["name"] for r in psutil.process_iter(["name"])
                  if re.match(r"^(ansys\d+|mapdl|matlab|fluent)",r.info["name"] or "",re.I)]
        if active or psutil.virtual_memory().available < 8*2**30:
            raise RuntimeError(f"Export resource guard blocked: {active}")
        command=[r"C:\Program Files\ANSYS Inc\v261\ansys\bin\winx64\ANSYS261.exe",
                 "-b","-smp","-np","2","-m","1024","-j","export","-i",deckpath.name,"-o","export.out"]
        result=subprocess.run(command,cwd=here)
        for name in ("Hertz_N08","Prism_H3_terminal"):
            file=here/(name+".cdb")
            if not file.is_file() or "NBLOCK" not in file.read_text(errors="replace") or "EBLOCK" not in file.read_text(errors="replace"):
                raise RuntimeError(f"Missing blocked model: {file}")
        print(json.dumps({"exit":result.returncode,"operation":"CDB export only, no SOLVE","cases":["Hertz_N08","Prism_H3_terminal"]}))
    finally:
        lock.seek(0)
        msvcrt.locking(lock.fileno(),msvcrt.LK_UNLCK,1)
