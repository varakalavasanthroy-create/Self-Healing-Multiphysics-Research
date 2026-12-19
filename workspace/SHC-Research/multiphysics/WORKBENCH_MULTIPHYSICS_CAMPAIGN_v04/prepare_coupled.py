"""Prepare the original G01 coupled L0 model for a four-point load-path check."""
import hashlib
import json
from pathlib import Path
import re

import numpy as np

HERE=Path(__file__).resolve().parent
V02=HERE.with_name("v20261115_02")
IN=V02/"runs/G01_C01_M1/L0_A03"


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream,"sha256").hexdigest()


def write_input():
    config=json.loads((IN/"input.json").read_text(encoding="utf-8"))
    source=IN/"model.inp"
    assert digest(source)==config["deck_sha256"]
    assert config["core_bulk_Pa"]==1.5e9
    original=source.read_text(encoding="ascii")
    assert "ET,2,HSFLD242" in original and "TBDATA,1,1.5000000000000000e+09,0,970" in original
    prep,post=original.split("/POST1\n",1)
    assert prep.count("\nSOLVE\n")==1 and prep.count("NSUBST,1\n")==1
    assert "\nKBC," not in prep and "\nAUTOTS," not in prep and "OUTRES,ALL,ALL" in prep
    # Workbench controls the analysis jobname and exits the process itself.
    # Geometry, constraints, cavity, material, and solver equilibrium controls
    # are retained as written, except that displacement is explicitly ramped.
    deck=prep.replace("/FILNAME,model\n","",1).replace("NSUBST,1\n",
        "KBC,0\nAUTOTS,OFF\nNSUBST,4,4,4\n",1)
    assert deck.count("/SOLU")==1 and "/EXIT" not in deck
    ap=IN/"actual_aperture.npz"
    with np.load(ap) as fields:
        ids=np.unique(np.r_[fields["lower_ids"].ravel(),fields["upper_ids"].ravel()])
        assert fields["source_rst_sha256"].item()==json.loads((IN/"transfer.json").read_text())["source_rst_sha256"]
    pressure=config["pressure_node"]
    i7="(2(F10.0,','),4(E24.16,','),E24.16)"
    extra=["/POST1","ALLSEL,ALL","SET,FIRST",
        "*GET,v04nsets,ACTIVE,0,SET,NSET","*CFOPEN,path_state,csv",
        "*VWRITE","('set,time,core_pressure_Pa,solid_energy_J')",
        "*DIM,v04face,ARRAY,"+str(len(ids))]
    extra.extend(f"v04face({i})={j}" for i,j in enumerate(ids,1))
    extra+=["*DO,v04k,1,v04nsets","SET,,,,,,,v04k","*GET,v04t,ACTIVE,0,SET,TIME",
        f"*GET,v04pr,NODE,{pressure},HDSP","ESEL,S,TYPE,,1","ETABLE,ERAS","ETABLE,v04en,SENE","SSUM",
        "*GET,v04u,SSUM,0,ITEM,v04en","ALLSEL,ALL",
        "*VWRITE,v04k,v04t,v04pr,v04u","(F10.0,3(',',E24.16))","*ENDDO","*CFCLOS",
        "*CFOPEN,gap_history,csv","*VWRITE","('set,time,node,ux,uy,uz')",
        "*DO,v04k,1,v04nsets","SET,,,,,,,v04k","*GET,v04t,ACTIVE,0,SET,TIME",
        f"*DO,v04j,1,{len(ids)}","v04id=v04face(v04j)","*GET,v04ux,NODE,v04id,U,X",
        "*GET,v04uy,NODE,v04id,U,Y","*GET,v04uz,NODE,v04id,U,Z",
        "*VWRITE,v04k,v04t,v04id,v04ux,v04uy,v04uz","(F10.0,',',E24.16,',',F10.0,3(',',E24.16))",
        "*ENDDO","*ENDDO","*CFCLOS","SET,LAST","FINISH","SAVE"]
    deck+="\n".join(extra)+"\n"
    out=HERE/"coupled_g01_mode_i.inp"
    with out.open("x",encoding="ascii",newline="\n") as stream:
        stream.write(deck)
    assert len(re.findall(r"^N,\d+,",deck,re.M))==155242
    with (HERE/"MECHANICAL_SOLVE_PLAN.json").open("x",encoding="utf-8") as stream:
        json.dump(dict(
            source_deck_sha256=digest(source), staged_deck_sha256=digest(out),
            scope="Guarded readback/diagnostic on the original 1.5 GPa fixed crack. No Stage 6D admission or propagation.",
            changes=["Four ramped saved LOAD1 substeps", "native per-set crack-face displacement and pressure exports",
                     "Workbench controlled jobname and end of process"],
            workbench="Mechanical APDL component with registered input",
            element_types=["SOLID187","HSFLD242"], bulk_Pa=1.5e9, full_normal_displacement_m=1e-8,
            gap_export_nodes=len(ids), desired_substep_times=[.25,.5,.75,1.],
            finite_slot=dict(processors=2,minimum_free_GiB=12,minimum_disk_GiB=20)),stream,indent=2)


if __name__=="__main__":
    write_input()
