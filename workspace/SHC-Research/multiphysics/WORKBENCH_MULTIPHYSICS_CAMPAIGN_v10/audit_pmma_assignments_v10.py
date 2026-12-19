
"""Inventory retained native Mechanical inputs and trace G01 shell assignments.

This audits ordinary archived inputs and companion files. It does not launch
Workbench or solve, alter any historical file, or assign materials to geometry.
"""
from collections import Counter
import csv
import hashlib
import json
import os
from pathlib import Path
import re
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
MULTI = ROOT / "multiphysics"
PROJECTS = [MULTI / f"WORKBENCH_MULTIPHYSICS_CAMPAIGN_v{i:02}" for i in range(1,10)]
BASE = MULTI / "v20261115_02"
FORMULATION = ROOT / "models/analytical-v1/engineering_enhancement/framework/formulation/open_formulation.json"
CANONICAL = ROOT / "models/analytical-v1/engineering_enhancement/corrected_model/config/ProjectConfig.m"
TEMPLATE = ROOT / "config/matlab18_target_inputs.template.json"
ORIGINAL_DECK = BASE / "runs/G01_C01_M1/L0_A03/model.inp"
KNOWN_EXPORT = PROJECTS[2] / "G01_NATIVE_REVIEW/EXPORT_RECEIPT.json"
KNOWN_GUI = PROJECTS[2] / "G01_MECHANICAL_MATERIAL_VERIFICATION.txt"

MATERIAL_COMMAND = re.compile(r"^MAT,\s*(\d+)", re.M)
PREFERRED_DECK = re.compile(r"^(DS\.DAT|(?:COUPLED_G01|G01_[^\\/]*|VIRTUAL_AREA_[^\\/]*)\.INP)$", re.I)
THERMAL_TEMP_FIELD = re.compile(r"\b(MP,|MPDATA,)")
TARGET_G01_SOURCE_FIELD = re.compile(r"\bG01_(?:SHELL|MATRIX)\b")

def read_json(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))

def sha(path):
    with path.open("rb") as src:
        return hashlib.file_digest(src, "sha256").hexdigest()

def rel(path):
    return path.relative_to(ROOT).as_posix()

def source_record(path,digest=None):
    return {"path":rel(path),"bytes":path.stat().st_size,
            "sha256":sha(path) if digest is None else digest}

def list_files(folder):
    for current, dirs, files in os.walk(folder):
        dirs[:] = sorted(d for d in dirs if not d.startswith(".") and not d.startswith("_") and d != "node_modules")
        for name in sorted(files):
            yield Path(current) / name

def properties(deck):
    result={}
    for line in deck.splitlines():
        command=line.split("!",1)[0]
        if command.startswith("MP,"):
            a=[x.strip() for x in command.split(",")]
            if len(a)>3 and a[1] in {"EX","NUXY","PRXY"}:
                result[(a[1],int(a[2]))]=float(a[3])
        elif command.startswith("MPDATA,"):
            a=[x.strip() for x in command.split(",")]
            if len(a)>5 and a[1]=="UNBL" and a[3] in {"EX","NUXY","PRXY"}:
                result[(a[3],int(a[4]))]=float(a[6] if len(a)>6 and a[6] else a[5])
    def pmma_poisson(mat):
        return result.get(("NUXY",mat),result.get(("PRXY",mat)))
    return result.get(("EX",1)),pmma_poisson(1),result.get(("EX",2)),pmma_poisson(2)

def material_scopes(deck):
    scope = Counter()
    attr=0
    rows=iter(deck.splitlines())
    for line in rows:
        if line.startswith("MAT,"):
            attr=int(line.split(",",1)[1].split("$",1)[0].split(",",1)[0].strip())
        elif line.startswith("EN,"):
            scope[attr]+=1
        elif line.startswith("EBLOCK,"):
            shape=[v.strip() for v in line.split(",")]
            next(rows) # element record format line
            if shape[2]=="COMPACT":
                assert attr
                for record in rows:
                    if record.strip() == "-1":
                        break
                    scope[attr]+=1
            elif shape[2]=="SOLID":
                for record in rows:
                    if record.strip() == "-1":
                        break
                    idx=record.split()
                    assert len(idx)>=11
                    remaining=int(idx[8])-(len(idx)-11)
                    scope[int(idx[0])]+=1
                    while remaining>0:
                        remaining-=len(next(rows).split())
                    assert remaining==0
    return scope

def core_settings(deck):
    if "HSFLD242" not in deck and not re.search(r"^ET,\s*\d+,\s*242\b", deck,re.M):
        return ("NO_HSFLD_IN_THIS_INPUT",None)
    tb=re.search(r"^TB,FLUID,(\d+),([^\r\n]+)",deck,re.M)
    if tb:
        if tb.group(2).strip().endswith("PVDATA"):
            return ("PVDATA_GAS_SENSITIVITY_FROM_1P5_GPA_LIQUID_BASIS",1.5e9)
        data=re.search(r"^TBDATA,1,([^,]+),",deck[tb.end():],re.M)
        if data:
            return ("HSFLD242_LIQUID_ASSUMED_K",float(data.group(1)))
    return ("HSFLD242_WITH_K_UNVERIFIED",None)

def assignment(path,stage,force_candidate=False):
    raw=path.read_bytes()
    data=raw.decode("utf-8-sig",errors="replace").upper()
    matrix,nu_matrix,shell,nu_shell=properties(data)
    signature=(matrix,nu_matrix,shell,nu_shell) in [(3.4e9,0.35,3.12e9,0.37),(3400.,0.35,3120.,0.37)]
    scope=material_scopes(data) if signature or force_candidate else None
    if not force_candidate and not (signature and scope and scope.get(1) and scope.get(2)):
        return None
    assert signature, rel(path)
    assert scope.get(1) and scope.get(2), rel(path)
    k_style,k=core_settings(data)
    cp_info=TARGET_G01_SOURCE_FIELD.search(data) is not None
    close_scope="G01 region attributes plus material fingerprint" if cp_info else "G01 lineage plus two element populations and material fingerprint"
    certainty="CONFIRMED_EXPECTED_PMMA_ELASTIC_ASSIGNMENT"
    return {**source_record(path,hashlib.sha256(raw).hexdigest()),"campaign":stage,
            "role":"imported review/geometry" if path.suffix.lower()==".cdb" else "native Mechanical input",
            "status":certainty,"matrix_mat_id":1,"matrix_E_Pa":3.4e9,"matrix_nu":nu_matrix,
            "matrix_elements":scope[1],"shell_mat_id":2,
            "shell_family":"PMMA (G01 intended nominal material)","shell_E_Pa":3.12e9,"shell_nu":nu_shell,
            "shell_elements":scope[2],"mat_alias_is_not_shell_chemistry":True,
            "core_kind":k_style,"core_bulk_modulus_Pa":k,
            "scope_evidence":close_scope,
            "named_scope_from_deck":"G01_SHELL" if "G01_SHELL" in data else None}

def main():
    assert HERE.name.endswith("_v10")
    original_integrity=read_json(KNOWN_EXPORT)["source"]["model.inp"]
    assert sha(ORIGINAL_DECK)==original_integrity
    assert "SOLID BODY 2" in KNOWN_GUI.read_text().upper() and "MAT2" in KNOWN_GUI.read_text().upper()
    config=read_json(FORMULATION); template=read_json(TEMPLATE)
    assert config["target"]=={"matrix":"epoxy","shell":"PMMA","proposed_core":"DCPD"}
    assert template["formulation"]["id"] is None
    assert "coreBulkModulus (1,1) double {mustBePositive} = 1.5e9" in CANONICAL.read_text()
    assert "shellDeterministicStrength (1,1) double = NaN" in CANONICAL.read_text()
    rows=[]
    inspected=[]
    projects=[]
    v1=read_json(PROJECTS[0]/"G01_NATIVE_MECHANICAL_READBACK_VERIFIED.json")
    assert ROOT/v1["source"]==ORIGINAL_DECK.with_name("model.rst")
    assert "Stage6_Workbench_V02.wbpj" not in list(v1)
    for i,stage_path in enumerate(PROJECTS,1):
        stage=f"V{i:02}"
        project_count=0
        native_count_before=len(rows)
        for path in list_files(stage_path):
            suffix=path.suffix.lower()
            name=path.name
            if suffix==".wbpj":
                title_bytes=path.read_bytes()
                includes_g01=b"G01_L0_native_solids" in title_bytes
                project_count+=1
                projects.append({**source_record(path,hashlib.sha256(title_bytes).hexdigest()),
                                  "campaign":stage,"native_g01_capsule_part":includes_g01,
                                  "status":"G01_MATERIAL_READ_FROM_COMPANION_DECKS" if includes_g01 else "NO_G01_CAPSULE_IN_PROJECT"})
            elif suffix==".wbpz":
                with ZipFile(path) as file:
                    files=file.namelist()
                projects.append({"path":rel(path),"bytes":path.stat().st_size,"campaign":stage,
                                 "archive_listing_entries":len(files),
                                 "native_g01_capsule_part":any("G01_L0_native_solids" in n for n in files),
                                 "status":"ARCHIVE_MEMBER_INDEX_READ; NO_RESULT_MODIFICATION"})
            elif suffix==".cdb" and "G01" in name.upper():
                rows.append(assignment(path,stage,True))
            elif PREFERRED_DECK.fullmatch(name) or (i>=8 and suffix==".dat" and name.startswith("MECHANICAL_")):
                if suffix==".inp" and any(f in name.lower() for f in ("cavity_template","hydro_post","pv_load","pv_reference")):
                    continue  # snippets are covered by the assembled native deck
                record=assignment(path,stage,force_candidate=suffix==".inp" or (i>=8 and name.startswith("MECHANICAL_")))
                if record:
                    rows.append(record)
                else:
                    inspected.append({"path":rel(path),"campaign":stage,"scope":"separate homogeneous verification deck or no G01 capsule assignment"})
        print(stage,project_count,len(rows)-native_count_before,flush=True)
    for path in sorted((BASE/"runs").glob("G01_*/*/model.inp"))+sorted((BASE/"condensed_native").glob("L*/*inp")):
        rows.append(assignment(path,"ARCHIVED_G01",True))
    library=[]
    for path in sorted((ROOT/"microcapsule_geometry_library/mechanical").glob("G*/*_ElasticMesh_coarse.inp")):
        data=path.read_bytes().upper()
        assert b"*ELSET,ELSET=CAPSULE_SHELL" in data
        matched=any(line.startswith((b"*SOLID SECTION",b"*SHELL SECTION",b"*MATERIAL")) for line in data.splitlines())
        assert not matched
        library.append({**source_record(path),"campaign":"GEOMETRY_LIBRARY","role":"named-scope mesh asset",
                        "status":"UNASSIGNED_GEOMETRY_ASSET","shell_family":"PMMA required at model creation","scope_evidence":"CAPSULE_SHELL element set present; material assignment absent"})
    all_rows=rows+library
    assert {row["campaign"] for row in rows} >= {f"V{i:02}" for i in range(3,10)}
    assert len(library)==12
    fields=["path","campaign","role","status","matrix_mat_id","matrix_E_Pa","matrix_nu","matrix_elements",
            "shell_mat_id","shell_family","shell_E_Pa","shell_nu","shell_elements","core_kind",
            "core_bulk_modulus_Pa","named_scope_from_deck","scope_evidence","bytes","sha256",
            "mat_alias_is_not_shell_chemistry"]
    with (HERE/"PMMA_ASSIGNMENT_AUDIT.csv").open("x",encoding="utf-8",newline="") as f:
        writer=csv.DictWriter(f,fieldnames=fields)
        writer.writeheader()
        writer.writerows(all_rows)
    old_cores=sorted({r["core_bulk_modulus_Pa"] for r in rows if r["core_bulk_modulus_Pa"] is not None})
    result={
        "one_project_target":{"matrix":"epoxy","shell":"PMMA","proposed_original_healing_agent":"DCPD",
                              "nominal_capsule_outer_diameter_m":180e-6,"nominal_capsule_shell_thickness_m":1.8e-6,
                              "nominal_liquid_bulk_modulus_Pa":1.5e9,"physical_material_calibration":"NOT_IDENTIFIED"},
        "input_deck_scope":"V01 through V09 Workbench project and archived G01 companion native input files, plus original G01 legacy decks and capsule named-scope geometry assets. Repeated identical staged files are listed by distinct SHA-pinned path.",
        "retained_g01_native_and_review_input_files":len(rows),
        "distinct_material_confirmed_input_hashes":len({row["sha256"] for row in rows}),
        "by_campaign":dict(Counter(r["campaign"] for r in rows)),
        "classified_benchmark_decks":inspected,"native_projects_and_archives":projects,
        "historical_core_bulk_modulus_Pa_observed":old_cores,
        "named_scope_assets_without_assignment":len(library),
        "legacy_dof_notes":{"V01":"Verified reopening reuses legacy G01 L0_A03 results.",
                            "V02":"Contact benchmark Workbench project has no G01 capsule body. G01 output references the archived legacy case.",
                            "V03":"G01 review imports two solid bodies, with capsule shell connected to MAT2. Authoritative full cavity solution is the legacy source.",
                            "V04_to_V07":"Native G01 coupled or perturbed decks retain the intended PMMA linear elastic fingerprint.",
                            "V08":"Native fully filled 1.5 GPa liquid with the preserved PMMA shell.",
                            "V09":"Native conditional PVDATA gas sensitivity with the preserved PMMA shell. Nominal liquid basis remains 1.5 GPa."},
        "evidence":[source_record(p) for p in (FORMULATION,CANONICAL,TEMPLATE,KNOWN_EXPORT,KNOWN_GUI)],
        "identity_limits":"Numeric MAT2 fingerprint and region mapping check the retained intended shell assignment. Exact PMMA grade, capsule processing and measured constitutive response remain unverified.",
        "formulation_status":"Epoxy identity/cure open, original proposed DCPD retained, DCPD grade/isomer purity and catalyst still open.",
        "no_historical_or_native_edits":True,
    }
    with (HERE/"PMMA_ASSIGNMENT_AUDIT.json").open("x",encoding="utf-8") as f:
        json.dump(result,f,indent=2)
        f.write("\n")
    print(json.dumps({k:v for k,v in result.items() if k in
          {"retained_g01_native_and_review_input_files","distinct_material_confirmed_input_hashes",
           "by_campaign","historical_core_bulk_modulus_Pa_observed","named_scope_assets_without_assignment"}},indent=2))
if __name__=="__main__":
    main()
