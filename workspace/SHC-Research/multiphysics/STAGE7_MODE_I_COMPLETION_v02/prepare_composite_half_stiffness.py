"""Prepare the qualified numerical cohesive-stiffness sensitivity at fixed G01 scope."""
import json
from pathlib import Path
import ce_quadrature_coupon as common
from prepare_composite_g01 import HERE, OUT as ORIGINAL


OUT=ORIGINAL.with_name("G01_COMPOSITE16_HALF_STIFFNESS")
PROJECT="G01_Composite16_Half_Stiffness"
PIN=HERE/"G01_COMPOSITE16_PREPARATION.json"


def main():
    assert not OUT.exists()
    prepared=common.read(PIN)
    assert all(common.digest(ORIGINAL/name)==sha for name,sha in prepared["input_sha256"].items())
    previous=common.read(ORIGINAL/"G01_COHESIVE_WORKBENCH_PLAN.json")
    qualified=HERE.with_name("STAGE7_MODE_I_COMPLETION_v01")/"stiffness_coupon/INTER204_NATIVE_LAW_VERIFICATION.json"
    q=common.read(qualified)
    assert q["status"]=="PASS_NATIVE_ELEMENT_CONSTITUTIVE_FIXTURE" and all(q["checks"].values())
    qplan=common.read(qualified.with_name("INTER204_VERIFICATION_PLAN.json"))
    assert qplan["initial_to_final_opening_ratio"]==5e-5
    assert qplan["conditional_normal_traction_Pa"]==39e6
    assert abs(qplan["normal_energy_J_per_m2"]-78.0716911764706)<1e-10
    OUT.mkdir(parents=True)
    for name in prepared["input_sha256"]:
        text=(ORIGINAL/name).read_text(encoding="utf8")
        if name=="g01_v11_cz_reference.inp":
            original="TBDATA,1,"+",".join(f"{v:.17e}" for v in previous["law_C1_to_C5"])
            changed=previous["law_C1_to_C5"].copy()
            assert changed[-1]==2.5e-5
            changed[-1]=5e-5
            target="TBDATA,1,"+",".join(f"{v:.17e}" for v in changed)
            assert text.count(original)==1
            text=text.replace(original,target)
        elif name in ("configure_g01_refined.wbjn","configure_g01_cohesive_mechanical.py","solve_g01_refined.wbjn","solve_g01_cohesive_mechanical.py"):
            text=text.replace(ORIGINAL.as_posix(),OUT.as_posix()).replace("G01_Composite16_Equilibrium",PROJECT)
            text=text.replace("G01 exact-trace composite16 equilibrium","G01 composite16 half-stiffness sensitivity")
        if name=="G01_COHESIVE_WORKBENCH_PLAN.json":
            continue
        common.write(OUT/name,text)
    plan=previous.copy()
    plan["law_C1_to_C5"]=previous["law_C1_to_C5"][:-1]+[5e-5]
    plan["input_sha256"]={name:common.digest(OUT/name) for name in previous["input_sha256"]}
    plan["parent_fixture_sha256"]=common.digest(qualified)
    plan["parent_fixture_verification"]=qualified.relative_to(HERE.parent).as_posix()
    plan["fixture_path_absolute"]=qualified.as_posix()
    plan["initial_stiffness_sensitivity_factor"]=.5
    plan["same_peak_strength_and_fracture_work"]=True
    plan["sensitivity_scope"]="Only numerical initial normal/tangential stiffness is halved through alpha. Same geometry, original trial space, composite16 quadrature, material strength/work, gas-liquid EOS, pressure-floor and 0–50nm schedule."
    common.write(OUT/"G01_COHESIVE_WORKBENCH_PLAN.json",json.dumps(plan,indent=2))
    pins={p.name:common.digest(p) for p in OUT.iterdir() if p.is_file()}
    common.write(HERE/"G01_COMPOSITE16_HALF_STIFFNESS_PREPARATION.json",json.dumps({
        "status":"PREPARED_FOR_PREVIEW_ONLY_NO_SOLVE_REQUESTED","working_directory":OUT.as_posix(),
        "input_sha256":pins,"parent_preparation_sha256":common.digest(PIN),
        "expected_change":"C5 alpha2.5e-5 to5e-5, exactly half initial cohesive stiffness.",
        "same_peak39MPa_same_separation_work78p071691_Jm2":True,
        "physical_stage7_admitted":False,
    },indent=2))
    print(OUT/"configure_g01_refined.wbjn")


if __name__=="__main__":
    main()
