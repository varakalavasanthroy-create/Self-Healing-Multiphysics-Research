"""Preserve source metadata and build a linear solid-only matrix assembly."""
import re
import shutil

from common import BASE, EXPORTS, HERE, ORIGINAL, ROOT, load, now, note, save, sha


def main():
    old_zip = EXPORTS / "REPRODUCIBLE_EVIDENCE_PACKAGE.zip"
    if sha(old_zip) != load(EXPORTS / "PACKAGE_SHA256.json")["sha256"]:
        raise ValueError("Historical evidence ZIP hash mismatch")
    names = [
        "AL_GAUSS", "PURE_LM_NODAL", "PURE_LM_N8", "PURE_LM_N12", "ORIGINAL_CYLINDER_PURE_LM",
    ]
    sources = [
        old_zip, EXPORTS / "DELIVERED_MANIFEST.json", EXPORTS / "hb.py",
        EXPORTS / "STAGE6C4_CONTACT_ADMISSION.json", EXPORTS / "NATIVE_BLOCK_STABILITY_DIAGNOSTICS.json",
        EXPORTS / "ORIGINAL_NATIVE_INTERFACE_CLASSIFICATION.csv", EXPORTS / "CORRECTED_240_CASE_REGISTRY.csv",
        BASE / "PATCH_QUALIFICATION.json", BASE / "ANSYS_CONTACT_FORMULATION_COMPARISON.csv",
        BASE / "FINAL_RESOURCE_AND_SECURITY.json", BASE / "FROZEN_PLAN.json",
        BASE / "FULL_PATCH_PRESSURE_CONVERGENCE.csv", BASE / "CONTACT_FORCE_DECOMPOSITION.csv",
        BASE / "STAGE6C4_CONTACT_ADMISSION.json", ORIGINAL / "pairing.json", ORIGINAL / "ORIGINAL_DIAGNOSTIC_RESULT.json",
    ]
    for index, name in enumerate(names):
        assembly = "A01" if index < 2 else "A02"
        sources += [
            EXPORTS / f"NATIVE_MATRIX_EXPORTS/{assembly}/{name}.hb",
            EXPORTS / f"NATIVE_MATRIX_EXPORTS/{assembly}/{name}.mapping",
            EXPORTS / f"OPERATOR_RESULTS/{name}/RESULTS.json",
            EXPORTS / f"OPERATOR_RESULTS/{name}/MULTIPLIER_COORDINATES.json",
            EXPORTS / f"OPERATOR_RESULTS/{name}/SAVED_SOLUTION_AND_LOADS.json",
        ]
        sources += [BASE / f"NATIVE_CONTACT_ATTEMPTS/{name}/{file}" for file in
                    ("patch.inp", "patch.rst", "patch.full", "model.json", "solver.out", "patch.err")]
    for folder, files in {
        "v20261116_05": ("FRACTURE_ADMISSION.json", "ENERGY_RELEASE_CROSSCHECK.md"),
        "v20261116_06C": ("STAGE6C_CONTACT_ADMISSION.json", "SPATIAL_PRESSURE_CONVERGENCE.csv"),
        "v20261116_06C2": ("ORIGINAL_PRESSURE_FAILURE_REPRODUCTION.md", "STAGE6C2_CONTACT_ADMISSION.json"),
        "v20261116_06C3": ("MATH_DERIVATION.md", "FIELD_ANALYSIS_SUMMARY.json", "EXACT_AREA_EDGE_CONTRIBUTIONS.csv", "STAGE6C3_CONTACT_ADMISSION.json", "PROJECTION_DIAGNOSTICS.json"),
        "toolchain_integration_20261116_01": ("LOCAL_MCP_SERVER_INVENTORY.json", "LOCAL_PLUGIN_INVENTORY.json", "LOCAL_SKILL_INVENTORY.json", "RESEARCH_AUTOMATION_ARCHITECTURE.md"),
    }.items():
        sources += [HERE.parent / folder / file for file in files]
    for document in ("simulation-failure-diagnosis", "microcapsule-mesh-validator", "composite-fracture-analysis"):
        sources.append(ROOT / "skills" / document / "SKILL.md")
    present = sorted({path for path in sources if path.is_file()})
    manifest = {
        "files": [{"path": path.relative_to(ROOT).as_posix(), "size": path.stat().st_size, "sha256": sha(path)} for path in present],
        "optional_missing": [path.relative_to(ROOT).as_posix() for path in sources if not path.is_file()],
        "historical_verified_zip_sha256": sha(old_zip), "utc": now(),
    }
    if (HERE / "SOURCE_MANIFEST.json").exists():
        if load(HERE / "SOURCE_MANIFEST.json")["files"] != manifest["files"]:
            raise ValueError("Source pins changed since the first preparation attempt")
        note(HERE / "LIFTING_PREPARATION_DIAGNOSTIC.md", "The initial deck extraction expected explicitly numbered EN commands. The source uses 768 sequential E commands. The input guard correctly stopped before any native launch. The corrected extraction preserves those E commands and their ordering.\n")
    else:
        save(HERE / "SOURCE_MANIFEST.json", manifest)
        shutil.copyfile(EXPORTS / "CORRECTED_240_CASE_REGISTRY.csv", HERE / "CORRECTED_240_CASE_REGISTRY.csv")
    original = (ORIGINAL / "patch.inp").read_text()
    mesh = original.split("NSEL", 1)[0]
    lines = [line for line in mesh.splitlines() if re.match(r"^(ET,1,|KEYOPT,1,|MP,|MAT,|N,|E,|EN,|TYPE,)", line)]
    if not any(line == "KEYOPT,1,2,2" for line in lines) or sum(line.startswith("E,") for line in lines) != 768:
        raise ValueError("Unexpected solid model. Do not assemble a different numerical formulation.")
    if any(line.startswith("TYPE,") and line != "TYPE,1" for line in lines):
        raise ValueError("A contact element leaked into the structural assembly")
    folder = HERE / "LIFTING/ORIGINAL_SOLID_ONLY"
    folder.mkdir(parents=True, exist_ok=False)
    plan = {
        "utc": now(), "hypothesis": "The original solid block can be exported before essential-DOF elimination by assembling the identical linear SOLID185 topology and settings under WRFULL. Native mixed FF is independently checked against solid FF.",
        "scope": "Structural assembly only. No displacements, stresses, or coupled model results are produced by WRFULL.",
        "source": str((ORIGINAL / "patch.inp").relative_to(ROOT)), "source_sha256": sha(ORIGINAL / "patch.inp"),
        "numerical_limits": {
            "structural_internal_force_vs_ENF_relative": 5e-6,
            "solid_vs_mixed_free_tangent_asymmetry_or_difference_relative": 1e-8,
            "native_support_reaction_relative": 5e-6,
            "free_equilibrium_relative_to_reaction_norm": 5e-6,
            "prescribed_DOF_match_m": 1e-14,
            "geometric_constraint_m": 1.5625e-9,
        },
        "docs": "MAPDL 2026 R1 Command Reference WRFULL and HBMAT. WRFULL only on separate linear structural model.",
    }
    save(HERE / "LIFTING_PLAN.json", plan)
    deck = ["! Original SOLID185 mesh, material and element integration. No contacts or loads.", "/CLEAR", "/PREP7"]
    deck += lines
    deck += [
        "FINISH", "/SOLU", "ANTYPE,STATIC", "NLGEOM,OFF", "EQSLV,SPARSE",
        "WRFULL,1", "SOLVE", "FINISH", "/AUX2", "FILEAUX2,case,full",
        "HBMAT,solid,hb,,ASCII,STIFF,YES,YES", "FINISH", "/EXIT,NOSAVE",
    ]
    note(folder / "case.inp", "\n".join(deck) + "\n")
    save(folder / "INPUT.json", {
        "deck_sha256": sha(folder / "case.inp"), "criteria_sha256": sha(HERE / "LIFTING_PLAN.json"),
        "execution_kind": "ASSEMBLY_ONLY",
    })


if __name__ == "__main__":
    main()

