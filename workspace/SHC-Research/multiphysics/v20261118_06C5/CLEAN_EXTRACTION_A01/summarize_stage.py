"""Consolidate verified native evidence, bounded failures, and the unapproved proposal."""

import csv

import numpy as np
from ansys.mapdl import reader

from common import BASE, EXPORTS, HERE, ROOT, csvout, load, save, sha


def read_csv(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def saved_reactions(name, time):
    folder = HERE / "BENCHMARKS" / name
    r = reader.read_binary(folder / "case.rst")
    s = np.flatnonzero(np.isclose(r.time_values, time, rtol=0, atol=1e-12))
    if len(s) != 1:
        raise ValueError("Native result time not uniquely identified")
    raw, node, axis = r.nodal_reaction_forces(int(s[0]))
    return {(int(n), int(a)): f * 1e6 for f, n, a in zip(raw, node, axis)}


def main():
    c3 = HERE.parent / "v20261116_06C3"
    original = load(c3 / "STAGE6C3_CONTACT_ADMISSION.json")
    frozen = {r["criterion"]: r["value"] for r in original["criteria"] if r["criterion"].startswith("frozen_full_patch_")}
    if len(frozen) != 3 or any(v <= .05 for v in frozen.values()):
        raise ValueError("Historical full-patch rejection does not match")
    case_rows = read_csv(HERE / "CORRECTED_240_CASE_REGISTRY.csv")
    canonical = {f"G{i:02d}_C{j:02d}_M{k}" for i in range(1, 13) for j in range(1, 6) for k in range(1, 5)}
    digest_registry = sha(HERE / "CORRECTED_240_CASE_REGISTRY.csv")
    if len(case_rows) != len(canonical) or {r["case_id"] for r in case_rows} != canonical or digest_registry != sha(EXPORTS / "CORRECTED_240_CASE_REGISTRY.csv"):
        raise ValueError("Case registry altered")
    counts = {
        "candidate_cases": len(case_rows),
        "conditional_capsule_structural_cases": sum(r["capsule_structural_execution"] == "CONDITIONAL_SOLVED" for r in case_rows),
        "capsule_contact_qualified": sum(r["contact_qualification"] == "PASS" for r in case_rows),
        "capsule_fracture_qualified": sum(r["fracture_admitted"].lower() == "true" for r in case_rows),
        "capsule_rupture": sum(r["capsule_breach_rupture"] == "PASS" for r in case_rows),
        "capsule_hydraulically_connected": sum(r["release_connected"].lower() == "true" for r in case_rows),
        "capsule_CFD_admitted": sum(r["CFD_admitted"].lower() == "true" for r in case_rows),
        "production_Fluent_completed": sum(r["CFD_completion"] == "COMPLETED" for r in case_rows),
        "experimentally_validated_cases": sum(r["experimental_validation"] == "PASS" for r in case_rows),
    }
    b1 = load(BASE / "PATCH_QUALIFICATION.json")
    b2 = load(HERE / "HERTZ_DIAGNOSTIC_RESULTS.json")
    uncorrected = load(HERE / "FLAT_CYCLE_RESULTS.json")
    cycle = load(HERE / "FLAT_CYCLE_TNOP24_RESULTS.json")
    crank = load(HERE / "CRACK_PRISM_RESULTS.json")
    # Match the scalar POST1 reaction independently in the source RST. This does
    # not use the Python reader's unsupported mixed-layout pilot displacement.
    observed = {}
    for name in ("HERTZ_N08", "FLAT_CYCLE", "FLAT_CYCLE_TNOP", "FLAT_CYCLE_TNOP24"):
        config = load(HERE / "BENCHMARKS" / name / "INPUT.json")
        t = 1.0 if name.startswith("HERTZ") else 4.
        r = saved_reactions(name, t)
        observed[name] = {"time": t, "pilot_RFy_N": r.get((config["pilot"], 2), 0.)}
        if name.startswith("HERTZ"):
            observed[name]["bottom_RFy_N"] = sum(r.get((node, 2), 0.) for node in config["bottom_nodes"])
    for name, value in (("HERTZ_N08", -b2["pilot_force_N"]), ("FLAT_CYCLE", uncorrected["exact_phase_results"][3]["native_target_RFy_N"]),
                        ("FLAT_CYCLE_TNOP24", cycle["exact_phase_results"][3]["native_target_RFy_N"])):
        if abs(observed[name]["pilot_RFy_N"] - value) > 1e-10:
            raise ValueError(f"{name}: source scalar reaction {observed[name]['pilot_RFy_N']} and native POST1 {value} disagree")
    if abs(observed["HERTZ_N08"]["bottom_RFy_N"] - b2["bottom_support_force_N"]) > 1e-10:
        raise ValueError("Hertz specimen bottom reaction discrepancy")
    failed = reader.read_binary(HERE / "BENCHMARKS/HERTZ_N08_EQUIL/case.rst")
    observed["HERTZ_N08_EQUIL"] = {
        "last_converged_TIME": float(max(t for t in failed.time_values if t < 1.0)),
        "rejected_debug_TIME": 1.0, "rejected_debug_substep": 999999,
    }
    save(HERE / "NATIVE_SCALAR_REACTION_CROSSCHECK.json", observed)

    def benchmark_row(name, claim, decision, source, value, unit, reference, evidence, metadata=None):
        execution = metadata or {}
        return dict(name=name, claim=claim, decision=decision, provenance=source, value=value, unit=unit,
                    reference=reference, native_exit=execution.get("exit_code"), native_errors=execution.get("native_errors"),
                    native_warnings=execution.get("native_warnings"), native_elapsed_s=execution.get("elapsed_s"),
                    native_result_sha256=execution.get("output_sha256"), evidence_workspace_relative=evidence)

    rows = []
    for patch in ("PURE_LM_NODAL", "PURE_LM_N8", "PURE_LM_N12"):
        record = BASE / "NATIVE_CONTACT_ATTEMPTS" / patch / "ANALYSIS_V2/RESULTS.json"
        native = next(r for r in read_csv(BASE / "ANSYS_CONTACT_FORMULATION_COMPARISON.csv") if r["name"] == patch)
        if sha(record) != native["sha256"] or b1["decision"] != "PASS":
            raise ValueError("Prior patch evidence disagrees")
        rows.append(benchmark_row(patch, "B1 native minimum pressure", "PASS_SCOPED", "PRIOR_CONVERGED_NATIVE",
                                  float(native["native_pressure_min_Pa"]), "Pa", 1e6, record.relative_to(ROOT).as_posix()))
    primary = {
        "HERTZ_N08": ("B2 pilot reaction", "REJECTED_IMBALANCE", b2["pilot_force_N"], "N", b2["F_Hertz_N"], "HERTZ_DIAGNOSTIC_RESULTS.json"),
        "HERTZ_N08_EQUIL": ("B2 last converged TIME", "REJECTED_NONLINEAR_NONCONVERGENCE",
                            observed["HERTZ_N08_EQUIL"]["last_converged_TIME"], "TIME", 1.0,
                            "BENCHMARKS/HERTZ_N08_EQUIL/case.err"),
        "FLAT_CYCLE": ("B4 pilot reaction at TIME 4", "REJECTED_TENSION", observed["FLAT_CYCLE"]["pilot_RFy_N"], "N", 0.,
                       "FLAT_CYCLE_RESULTS.json"),
        "FLAT_CYCLE_TNOP": ("B4 pilot reaction at TIME 4 after wrong-slot correction", "REJECTED_SETTING_UNCHANGED",
                            observed["FLAT_CYCLE_TNOP"]["pilot_RFy_N"], "N", 0., "NATIVE_SCALAR_REACTION_CROSSCHECK.json"),
        "FLAT_CYCLE_TNOP24": ("B4 pilot reaction at TIME 4 with corrected switching", "PASS_SCOPED",
                              observed["FLAT_CYCLE_TNOP24"]["pilot_RFy_N"], "N", 0., "FLAT_CYCLE_TNOP24_RESULTS.json"),
        "CRACK_PRISM": ("B5 area-weighted opening-jump relative L2", crank["decision"],
                        crank["phase_results"][2]["opening_jump_L2_relative"], "fraction", .20, "CRACK_PRISM_RESULTS.json"),
    }
    attempts = []
    for name, description in primary.items():
        path = HERE / "BENCHMARKS" / name
        log = load(path / "EXECUTION.json")
        start = load(path / "START.json")
        claim, decision, value, unit, ref, evidence = description
        if sha(path / "case.inp") != start["deck_sha256"] or sha(path / "case.rst") != log["output_sha256"]:
            raise ValueError("Benchmark input/result identity inconsistent")
        rows.append(benchmark_row(name, claim, decision, "CURRENT_NATIVE_DIAGNOSTIC_WITH_INDEPENDENT_CHECK",
                                  value, unit, ref, (HERE / evidence).relative_to(ROOT).as_posix(), log))
        attempts.append({"directory": path.relative_to(HERE).as_posix(), "command": start["command"], "utc": start["utc"],
                         "deck_sha256": start["deck_sha256"], "criteria_sha256": start["criteria_sha256"],
                         "raw_result_sha256": log["output_sha256"], "exit": log["exit_code"], "errors": log["native_errors"],
                         "warnings": log["native_warnings"], "elapsed_s": log["elapsed_s"], "decision": decision})
    rows.append(benchmark_row("FLAT_CYCLE_TNOP24", "B3 normal force during 50 µm slide", cycle["B3_sliding_decision"],
                              "CURRENT_NATIVE_POST1", cycle["exact_phase_results"][2]["native_target_RFy_N"], "N", 1.0,
                              (HERE / "FLAT_CYCLE_TNOP24_RESULTS.json").relative_to(ROOT).as_posix()))
    csvout(HERE / "NATIVE_CONTACT_BENCHMARK_RESULTS.csv", rows)
    save(HERE / "NATIVE_ATTEMPT_LEDGER.json", sorted(attempts, key=lambda a: a["utc"]))
    failure = [
        ("ORIGINAL_GATE_6A", "REJECTED", "Frozen full-patch L1, L2, Linf exceed 5%", "ORIGINAL_BENCHMARK_SUITABILITY_REPORT.md", "Keep unchanged"),
        ("HERTZ_N08", "REJECTED", "Native converged status with roughly one reference-load unit of residual reaction imbalance", "HERTZ_DIAGNOSTIC_RESULTS.json", "Establish force balance on one coarse mesh"),
        ("HERTZ_N08_EQUIL", "REJECTED", "Nonconvergence at TIME 0.486828125 with physical force scaling", "BENCHMARKS/HERTZ_N08_EQUIL/case.err", "Diagnose active-set and geometry before N16 and N32"),
        ("FLAT_CYCLE", "REJECTED", "Default TNOP permits tensile traction during opening", "FLAT_CYCLE_RESULTS.json", "Corrected in separate FLAT_CYCLE_TNOP24 variant"),
        ("FLAT_CYCLE_TNOP", "REJECTED", "Trial wrote SLTO slot 23, leaving TNOP at default", "BENCHMARKS/FLAT_CYCLE_TNOP/solver.out", "Use documented slot 24 and verify native printout"),
        ("B5", "REJECTED", "Coarse L2 opening error exceeds frozen 0.20; residual active contacts", "CRACK_PRISM_RESULTS.json", "Preserve loads and diagnose terminal opening before refinement"),
        ("MIXED_RST_LAYOUT", "BLOCKED_NODAL_DISPLACEMENT_READER", "Rotational pilot changes Python nodal result layout", "NATIVE_READONLY/A01/probe.out", "Use native POST1 and independent source RST reaction cross-check"),
        ("BULK_ENF_SIGN_A01", "CORRECTED_DERIVED_CHECK", "Original comparison used the wrong native nodal-force direction", "LIFTING/ANALYSIS_A01_RAW_ENF_SIGN/PRESCRIBED_DISPLACEMENT_VERIFICATION.json", "Known compression direction and independently summed ENF"),
        ("CANDIDATE_PRESSURE", "PARTIALLY_UNIDENTIFIABLE", "24 coordinates invisible to free equilibrium", "PRESSURE_IDENTIFIABILITY_REPORT.md", "Use revised tests with observable trace"),
        ("FINITE_CONTACT_STABILITY", "CONDITIONAL", "No mesh-uniform pressure-space stability or arbitrary-case basis proof", "FINITE_SYSTEM_STABILITY_ANALYSIS.csv", "Bound the scope of each formulation"),
        ("CLOSED_CRACK_FRACTURE", "BLOCKED", "No verified face-traction-aware driving-force method", "STAGE6D_EXECUTION_PLAN.md", "Establish independent closed/open references"),
        ("PREFECT_AUTHENTICATION", "BLOCKED_SOLVER_DISPATCH", "Loopback API read succeeds without authentication", "LOCAL_INFRASTRUCTURE_CHECK.json", "Keep evidence-only manual flow"),
        ("STAGE6D", "BLOCKED", "Revised methodology pending B2/B5 qualification and explicit approval", "SCIENTIFIC_METHODOLOGY_REVISION.md", "Retain all capsule case gates"),
    ]
    csvout(HERE / "FAILURE_REGISTER.csv", [
        dict(item=id, status=status, reason=reason, evidence=evidence, next_action=action)
        for id, status, reason, evidence, action in failure
    ])
    save(HERE / "REVISED_CONTACT_ADMISSION_PROPOSAL.json", {
        "Gate_6A_original": "REJECTED",
        "Gate_6A_revised": "PROPOSED_NOT_APPROVED",
        "original_pressure_differences_fraction": frozen,
        "frozen_original_limit_each": .05, "frozen_original_penetration_limit_nm": 1.5625,
        "determination": "OPTION_B",
        "approval_required": True, "technically_qualified_for_approval": False,
        "source_registry_sha256": digest_registry,
        "criteria": {
            "Dirichlet_lifting": {"decision": "PASS_SCOPED_RECONSTRUCTION", "evidence": "PRESCRIBED_DISPLACEMENT_VERIFICATION.json"},
            "B1_uniform": {"decision": "PASS_SCOPED", "evidence": "../v20261118_06C4/PATCH_QUALIFICATION.json"},
            "B2_Hertz": {"decision": b2["decision"], "evidence": "HERTZ_DIAGNOSTIC_RESULTS.json"},
            "B3_sliding": {"decision": cycle["B3_sliding_decision"], "evidence": "FLAT_CYCLE_TNOP24_RESULTS.json"},
            "B4_open_close": {"decision": cycle["B4_transition_decision"], "evidence": "FLAT_CYCLE_TNOP24_RESULTS.json"},
            "B5_cracked_body": {"decision": crank["decision"], "evidence": "CRACK_PRISM_RESULTS.json"},
            "mesh_uniform_stability": {"decision": "CONDITIONAL", "evidence": "FINITE_SYSTEM_STABILITY_ANALYSIS.csv"},
            "contact_compatible_fracture": {"decision": "BLOCKED", "evidence": "STAGE6D_EXECUTION_PLAN.md"},
        },
        "stage_6D": "BLOCKED", "stage_6D_native_dispatch": False,
        "new_native_benchmark_solve_attempts": len(attempts), "native_assembly_only": 1, "native_POST1_read_only": 2,
        "new_capsule_runs": 0, "campaign": counts, "experimental_validation": "NONE",
    })
    road = load(EXPORTS / "FOURTEEN_STAGE_STATUS.json")
    for row in road:
        row["current_increment"] = "v20261118_06C5"
        if row["stage"] == 6:
            row.update(status="REJECTED_ORIGINAL; PROPOSED_NOT_APPROVED; STAGE6D_BLOCKED",
                       reason="Scoped lifting and flat cycle checks pass. Hertz balance and cracked-prism opening fail.",
                       evidence="REVISED_CONTACT_ADMISSION_PROPOSAL.json", current_native_FE_solves=len(attempts),
                       current_native_AUX2_exports=1, current_gate="REJECTED")
    save(HERE / "FOURTEEN_STAGE_STATUS.json", road)
    print(f"{len(attempts)} native solve attempts accounted for. {len(case_rows)} unchanged candidates. Option B.")


if __name__ == "__main__":
    main()
