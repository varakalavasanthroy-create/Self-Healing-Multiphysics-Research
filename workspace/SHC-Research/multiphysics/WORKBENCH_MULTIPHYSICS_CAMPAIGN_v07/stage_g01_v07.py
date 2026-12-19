"""Scale only the prescribed tensile displacement in the existing V06 shape pair."""
import json
from pathlib import Path
import re

from prepare_v07_inputs import sha, read, write

HERE=Path(__file__).resolve().parent
V06=HERE.with_name("WORKBENCH_MULTIPHYSICS_CAMPAIGN_v06")
TERMINAL_SUPPORT_SEPARATION_M=30e-9


def main():
    prediction=read(HERE/"MATLAB_V07_RESULTS.json")
    historical=read(V06/"G01_SCALING_PLAN.json")
    assert prediction["selected_for_conditional_fixed_crack_native_diagnostic"]
    assert abs(prediction["relative_support_displacement_m"][-1]-TERMINAL_SUPPORT_SEPARATION_M)<1e-15
    cases=[]
    for old in historical["cases"]:
        prior=V06/old["deck"]
        assert sha(prior)==old["sha256"]
        reference=prior.read_text(encoding="ascii")
        pre,post=reference.split("/POST1\n",1)
        assert "ET,2,HSFLD242" in pre and "TBDATA,1,1.5000000000000000e+09,0,970" in pre
        assert pre.count("NSUBST,2,2,2")==1 and "NLGEOM,ON" not in pre
        def scale(match):
            val=float(match[2])
            assert abs(val)==2.5e-9 or val==0.0
            original=match[1]
            return original+f"{val*(TERMINAL_SUPPORT_SEPARATION_M/historical['load_end_displacement_m']):.16e}"
        pre,count=re.subn(r"(?m)^(D,\d+,UY,)([^\n]+)$",scale,pre)
        assert count==old["changed_axial_D_entries"]
        assert post.count("*CFCLOS\n")==1
        energy,tail=post.split("*CFCLOS\n",1)
        stats="\n".join(["*CFOPEN,element_response,csv","*VWRITE",
            "('time,element,s1_Pa,von_mises_Pa')","*DO,vindex,1,vsets","ALLSEL,ALL",
            "SET,,,,,,,vindex","*GET,vt,ACTIVE,0,SET,TIME","ESEL,S,TYPE,,1","ETABLE,ERAS",
            "ETABLE,vs1,S,1","ETABLE,veq,S,EQV","*GET,ven,ELEM,0,COUNT",
            "*DO,vnum,1,ven","*GET,vss,ELEM,vnum,ETAB,vs1","*GET,vse,ELEM,vnum,ETAB,veq",
            "*VWRITE,vt,vnum,vss,vse","(F8.4,',',F12.0,2(',',E24.16))","*ENDDO","*ENDDO",
            "*CFCLOS","ALLSEL,ALL",""])
        deck=HERE/f"g01_v07_{old['label']}.inp"
        with deck.open("x",encoding="ascii",newline="\n") as stream:
            stream.write(pre+"/POST1\n"+energy+"*CFCLOS\n"+stats+tail)
        cases.append({**old,"deck":deck.name,"job":"v07"+old["label"],
                      "sha256":sha(deck),"source_deck_sha256":sha(prior)})
    write("G01_SCALING_PLAN.json",{**historical,
          "frozen_relative_G_quadratic_mismatch":.05,
          "load_end_displacement_m":TERMINAL_SUPPORT_SEPARATION_M,
          "scope":"Conditional coarse fixed-crack tensile loading, no crack growth, rupture or new admission.",
          "hypothesis":"Test whether larger elastic support separation preserves positive crack gaps and the window energy response without changing the reference geometry pair.",
          "selection_evidence_sha256":sha(HERE/"MATLAB_V07_RESULTS.json"),"cases":cases})


if __name__=="__main__":
    main()
