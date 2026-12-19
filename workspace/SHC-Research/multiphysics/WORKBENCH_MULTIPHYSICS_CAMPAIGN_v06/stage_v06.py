"""Verify the inherited narrow admission and stage a two-run load-scaling study."""
import hashlib
import json
from pathlib import Path
import re
import zipfile

HERE = Path(__file__).resolve().parent
V05 = HERE.with_name("WORKBENCH_MULTIPHYSICS_CAMPAIGN_v05")
V04 = HERE.with_name("WORKBENCH_MULTIPHYSICS_CAMPAIGN_v04")
ROOT = HERE.parents[1]


def sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream,"sha256").hexdigest()


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def save(name, data):
    with (HERE/name).open("x", encoding="utf-8") as output:
        json.dump(data,output,indent=2)


def main():
    package = V05/"REPRODUCIBLE_EVIDENCE_PACKAGE.zip"
    assert sha(package)==read(V05/"PACKAGE_VERIFICATION.json")["sha256"]
    names = ("G01_L1_NATIVE_AREA.json","G01_L1_AREA_PLAN.json","MODE_I_ADMISSION_BASIS.md",
             "SCIENTIFIC_ADMISSION_STATUS.json","G01_ALONG_FRONT_WINDOW_SUMMARY.json")
    with zipfile.ZipFile(package) as z:
        for name in names:
            assert (V05/name).read_bytes()==z.read(name)
    basis = read(V05/names[0])
    assert len(basis["cases"])==4 and basis["stationary_window_diagnostic"]=="PASS"
    for case in basis["cases"]:
        assert case["terminal_opening"]["continuum_guarded_nonnegative"]
        for name,pin in case["sha256"].items():
            assert sha(V05/name)==pin
    state = read(V05/"SCIENTIFIC_ADMISSION_STATUS.json")
    assert state["Gate_6A_original"]=="REJECTED" and state["Gate_6A_revised"]=="PROPOSED_NOT_APPROVED"
    inherited = read(V04/"G01_PHYSICAL_GAP_HISTORY.json")
    assert len(inherited["saved_set_history"])==4 and inherited["all_evaluated_FE_states_nonpenetrating"]
    matched = basis["matches"][0]
    assert matched["advance_nm"]==200 and matched["native_vs_fixed_field_relative"]<.05
    registry = V05/"UPDATED_240_CASE_REGISTRY.csv"
    assert sha(registry)=="ce6951fa6debd727936a77cdff116b1b76745c411532f6796a4a3d47aaf7dea3"
    (HERE/registry.name).write_bytes(registry.read_bytes())
    save("MODE_I_NUMERICAL_ADMISSION.json",{
         "user_authorization":"V06 section 4, limited opening-only methodology approval",
         "case":"G01_C01_M1","Gate_6A_original":"REJECTED",
         "opening_only_stationary_method":"ADMITTED_NUMERICALLY_IN_DEMONSTRATED_SCOPE",
         "authoritative_load_relative_displacement_m":1e-8,
         "method_scope":"Intact coupled epoxy-shell-cavity model, traction-free stationary crack, finite epoxy interior front window, native equilibria at the demonstrated loading. Center 25 um axial half-width and 5.25 um radial support.",
         "stationary_center_window_G_J_m2":matched["native_stationary_window_G_J_m2"],
         "mesh_relative_change":matched["native_finest_to_L0_200nm_relative"],
         "fixed_field_relative_difference":matched["native_vs_fixed_field_relative"],
         "amplitude_relative_change":basis["amplitude_relative_difference"],
         "saved_gap_scope":"Terminal nonnegative gaps verified in four independent variants, V04 in four unperturbed saved states and their interpolation. No observation of nonlinear states between the saves.",
         "other_admissions":{"pointwise_fracture":"UNQUALIFIED","nonlinear_contact":"UNQUALIFIED",
               "Mode_II_III":"UNQUALIFIED","physical_crack_initiation":"MISSING_TARGET_CALIBRATION",
               "propagation_or_rupture":"BLOCKED","production_CFD":"BLOCKED","experimental":"NONE"},
         "evidence_sha256":{f"{V05.name}/{n}":sha(V05/n) for n in names},
    })
    sources=read(V04/"G01_NATIVE_AREA_PLAN.json")
    cases=[]
    for case in sources["cases"]:
        path=V04/case["deck"]
        assert sha(path)==case["sha256"]
        deck=path.read_text(encoding="ascii")
        pre=deck.split("/POST1\n",1)[0]
        assert pre.count("NSUBST,1,1,1\n")==1
        assert "ET,2,HSFLD242" in pre and "TBDATA,1,1.5000000000000000e+09,0,970" in pre
        pre=pre.replace("NSUBST,1,1,1\n","NSUBST,2,2,2\n")
        def scale(match):
            value=float(match[2])
            assert abs(value)==5e-9 or value==0.
            return match[1]+f"{value/2:.16e}"
        pre,count=re.subn(r"(?m)^(D,\d+,UY,)([^\n]+)$",scale,pre)
        assert count>1000
        pn=155242
        post="\n".join(["/POST1","ALLSEL,ALL","SET,FIRST","*GET,vsets,ACTIVE,0,SET,NSET",
                       "*CFOPEN,scaled_energy,csv","*VWRITE","('time,pressure_Pa,solid_energy_J')",
                       "*DO,vindex,1,vsets","SET,,,,,,,vindex","*GET,vt,ACTIVE,0,SET,TIME",
                       f"*GET,vpr,NODE,{pn},HDSP","ESEL,S,TYPE,,1","ETABLE,ERAS","ETABLE,ven,SENE",
                       "SSUM","*GET,ve,SSUM,0,ITEM,ven","ALLSEL,ALL","*VWRITE,vt,vpr,ve",
                       "(E24.16,2(',',E24.16))","*ENDDO","*CFCLOS","SET,LAST","FINISH","SAVE",""])
        output=HERE/f"g01_v06_{case['label']}.inp"
        with output.open("x",encoding="ascii",newline="\n") as stream:
            stream.write(pre+post)
        cases.append({"label":case["label"],"job":"v06"+case["label"],"deck":output.name,"sha256":sha(output),
                      "source_sha256":case["sha256"],"source_area_m2":case["one_face_crack_area_m2"],
                      "changed_axial_D_entries":count})
    forces=read(V04/"G01_NATIVE_AREA_CROSSCHECK.json")
    save("G01_SCALING_PLAN.json",{"frozen_relative_G_quadratic_mismatch":.05,
         "hypothesis":"Test approximate load-squared response below the approved 10 nm configuration, using new 2.5 and 5 nm native equilibria. No damage law or physical advance.",
         "same_paired_L0_crack_shapes":True,"load_end_displacement_m":5e-9,
         "reference_G_10nm_J_m2":forces["re_equilibrated_native_G_J_m2"],
         "one_face_delta_area_m2":forces["delta_crack_area_m2"],"cases":cases})


if __name__=="__main__":
    main()
