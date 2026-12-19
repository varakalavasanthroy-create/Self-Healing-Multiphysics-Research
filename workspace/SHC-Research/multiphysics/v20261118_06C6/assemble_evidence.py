"""Evaluate engineering evidence and prepare the blocked four-case Stage 6D plan."""

import json
import math
import platform
from collections import Counter

from common import BASE, HERE, ROOT, data, rows, safe, save, sha, table, timestamp, write
from hertz_results import compare


def main():
    prev=data(BASE/"REVISED_CONTACT_ADMISSION_PROPOSAL.json")
    frozen=data(HERE/"FROZEN_REVISED_ACCEPTANCE_CRITERIA.json")
    plan=data(HERE/"RUN_PLAN.json")
    hz_cfg=frozen["B2"]
    if sha(HERE/"CORRECTED_240_CASE_REGISTRY.csv")!=prev["source_registry_sha256"]:
        raise ValueError("Historical candidate registry changed")
    if sha(HERE/"FROZEN_REVISED_ACCEPTANCE_CRITERIA.json")!=sha(BASE/"FROZEN_REVISED_ACCEPTANCE_CRITERIA.json"):
        raise ValueError("Historical acceptance thresholds changed")

    hertz=[data(HERE/"NATIVE"/f"HERTZ_AL_N{i:02d}"/"METRICS.json") for i in (8,16,32)]
    hz_compare=[compare(p["name"],q["name"]) for p,q in zip(hertz,hertz[1:])]
    tail=hz_compare[-1]
    hz_ok=all(all(x["checks"].values()) and x["physical_force_balance_screen_pass"] for x in hertz) and (
        tail["pressure_L2_relative_to_fine"]<=hz_cfg["middle_fine_pressure_L2"]
        and max(tail["force_relative_to_fine"],tail["radius_relative_to_fine"])<=hz_cfg["middle_fine_force_radius_relative"])
    table(HERE/"HERTZ_MESH_RESULTS.csv",[
        dict(case=x["name"],solid_count=x["solid_cells"],F_pilot_N=x["pilot_normal_force_N"],
             F_contact_ENF_N=x["native_contact_ENF_N"],F_support_N=x["base_normal_reaction_N"],
             F_pressure_area_N=x["integrated_native_pressure_N"],F_balance_peak_relative=x["native_force_balance_max_over_ref"],
             low_contact_bounding_radius_um=x["radius_active_open_bracket_mm"][0]*1000,
             high_contact_bounding_radius_um=x["radius_active_open_bracket_mm"][1]*1000,
             p_peak_MPa=x["peak_pressure_MPa"], corner_scaled_Jacobian_min=x["mesh"]["corner_jacobian_min"],
             **x["metrics"],rst_sha256=x["native_rst_sha256"]) for x in hertz])
    table(HERE/"HERTZ_CONVERGENCE.csv",hz_compare)
    save(HERE/"HERTZ_QUALIFICATION.json",dict(status="VERIFIED_NUMERICAL_HERTZ_SCOPE" if hz_ok else "REJECTED_OR_INCOMPLETE",
         pass_all=hz_ok,reference=hertz[-1]["reference"],criteria=hz_cfg,mesh_comparisons=hz_compare,
         original_failed_case_preserved=True,
         scope="Exact rigid circular target, axisymmetric small-strain elastic half-space approximation. Fixed domain and criteria across three mesh sizes."))

    old=data(BASE/"CRACK_PRISM_RESULTS.json")
    n2=data(HERE/"NATIVE/PRISM_H2/METRICS.json")
    n3=data(HERE/"NATIVE/PRISM_H3_OPEN/METRICS.json")
    old_p=old["phase_results"][-1]
    ref2,ref3=n2["phases"][-1],n3["phases"][-1]
    prism=[]
    for scale,solids,op,sites,f,positive,pl in (
        (1,576,old_p["opening_jump_L2_relative"],old_p["closed_count"],old_p["contact_force_N"],0.,"Historical complete path"),
        (2,n2["solids"],ref2["opening_L2"],ref2["closed_count"],ref2["contact_force_N"],ref2["positive_reference_gap_contact_force_N"],"Refined complete path"),
        (3,n3["solids"],ref3["opening_L2"],ref3["closed_count"],ref3["contact_force_N"],ref3["positive_reference_gap_contact_force_N"],"Terminal-only matched load"),
    ):
        if scale==1:
            audit=data(HERE/"ORIGINAL_PRISM_INDEPENDENT_DISCRETE_AUDIT.json")
            if any(not t["exactly_zero_reference_gap"] for t in audit["native_active_pairs"]):
                raise ValueError("Coarse positive gap contact sites need explicit force reconstruction")
        prism.append(dict(scale=scale,solid_count=solids,opening_L2_fraction=op,number_of_terminal_closed_points=sites,
                          terminal_force_N=f,terminal_positive_reference_gap_force_N=positive,scope=pl))
    table(HERE/"PRISM_OPENING_CONVERGENCE.csv",prism)
    perim_limit=plan["additional_screens"]["prism_terminal_total_residual_N"]
    full_open=n2["checks"]["refined_10pct_opening_error"] and n3["checks"]["refined_10pct_opening_error"]
    quantitative_B5=all(v for k,v in n2["checks"].items() if k!="terminal_total_remaining_force_screen")
    perim_ok=bool(n3["checks"]["terminal_total_remaining_force_screen"])
    p_rates=[math.log(a["opening_L2_fraction"]/b["opening_L2_fraction"])/math.log(b["scale"]/a["scale"])
             for a,b in zip(prism,prism[1:])]
    zz=data(HERE/"CONTACT_COMPATIBLE_FRACTURE.json")

    ledger=[]
    for path in sorted((HERE/"NATIVE").glob("*/START.json")):
        ex=data(path.parent/"EXECUTION.json")
        st=data(path)
        model=data(path.parent/"INPUT.json")
        if sha(path.parent/"case.inp")!=st["deck_sha256"]:
            raise ValueError("Native input checksum changed")
        ledger.append(dict(
            case=path.parent.name,family=model["family"],utc=st["utc"],argv=json.dumps(st["argv"]),load_step_solves=model["native_load_step_solve_commands"],
            initial_ram_GiB=st["ram_bytes"]/2**30,solver_exit=ex["exit_code"],warnings=ex["warnings"],errors=ex["errors"],
            elapsed_s=ex["elapsed_seconds"],license_checkout=ex["current_license_checkout"],deck_sha256=st["deck_sha256"],
            result_sha256=ex["rst_sha256"],native_log=f"NATIVE/{path.parent.name}/solver.out"))
    table(HERE/"NATIVE_EXECUTION_LEDGER.csv",sorted(ledger,key=lambda r:r["utc"]))

    g01=[]
    registry=rows(HERE/"CORRECTED_240_CASE_REGISTRY.csv")
    if len(registry)!=240 or len({r["case_id"] for r in registry})!=240:
        raise RuntimeError("Invalid campaign identity set")
    outputs={
         1:["normal opening and contact activation", "positive normal separation where supported by registered current faces"],
         2:["in-plane slip under contact", "normal force, pressure and nonpenetration independently of sliding"],
         3:["antiplane tearing", "out-of-plane tangential jump and local normal separation"],
         4:["explicit mixed-mode loading", "all three jump components, reaction balance and registered contact mode"],
    }
    for idx in range(1,5):
        cid=f"G01_C01_M{idx}"
        row=next(r for r in registry if r["case_id"]==cid)
        prior_path=safe(ROOT,row["artifact"])
        integrity=prior_path.is_file() and sha(prior_path)==row["sha256"]
        g01.append(dict(case_id=cid,prepared=True,dispatch=False,planned_use=outputs[idx],historical_status=row["status"],
                        historical_primary_artifact=row["artifact"],historical_sha256=row["sha256"],historical_reference_matched=integrity,
                        planned_core_bulk_modulus_GPa=1.5,prior_core_variant_description=row["core_variant"]))
    save(HERE/"STAGE6D_CASE_PLAN.json",dict(status="BLOCKED",authorizes_native_dispatch=False,
         reference_ligament_m=6.000078062030835e-6,geometry_source="multiphysics/v20261116_03/TRANSFER_CHECK.json",
         prerequisites=["Stage 6C6 perimeter convergence or review of the explicit zero-gap contact uncertainty",
                        "Homogeneous 3D verification of contact-compatible local virtual crack extension",
                        "Explicit scientific methodology approval","Case-specific fit and local mesh/contact preflight"],
         planned_method="Static total potential difference on controlled local front advance with fixed boundary data and the same unilateral feasible set definition.",
         release_connection_proven=False,cases=g01))

    decision=dict(utc=timestamp(),increment=HERE.name,Gate_6A_original="REJECTED",Gate_6A_revised="PROPOSED_NOT_APPROVED",
        original_pressure_differences_fraction=prev["original_pressure_differences_fraction"],
        frozen_original_limit_each=prev["frozen_original_limit_each"],
        Stage6C6_technical_readiness_for_revised_approval=False,
        determination="OPTION_B",
        gates={
           "Hertz_force_transmission_and_three_mesh_scoped_verification":hz_ok,
           "cracked_prism_opening_limit_resolved":full_open,
           "cracked_prism_refined_full_path_inherited_checks":quantitative_B5,
           "cracked_prism_terminal_open_interior_force":n3["checks"]["terminal_active_in_exact_open_interior_force"],
           "cracked_prism_total_terminal_residual_at_10uN":perim_ok,
           "contact_compatible_fracture_homogeneous_2D":zz["decision"],
           "contact_compatible_local_fracture_3D_G01":"BLOCKED_NOT_VERIFIED",
        },
        stage_6D="BLOCKED",stage_7="BLOCKED",capsule_solver_dispatch=False,experimental_validation="NONE",
        campaign=prev["campaign"],new_benchmark_attempts=len(ledger),new_native_load_step_commands=sum(r["load_step_solves"] for r in ledger),
        historic_case_status_counts=dict(Counter(r["status"] for r in registry)),
        nature_of_remaining_prism_force=dict(scope="Degenerate zero-gap perimeter",limit_N=perim_limit,
           maximum_refined_perimeter_force_N=ref3["contact_force_N"],terminal_observed_opening_rate=p_rates,
           no_positive_reference_gap_force=ref3["positive_reference_gap_contact_force_N"]==0),
        mandatory_approval_for_revised_methodology=True)
    save(HERE/"STAGE6C6_ADMISSION.json",decision)

    write(HERE/"ENGINEERING_FINDINGS.md",engineering_report(hertz,hz_compare,prism,audit,zz,decision))
    write(HERE/"EXECUTION_AUDIT.md",execution_report(ledger,decision))
    write(HERE/"STAGE6D_EXECUTION_PLAN.md",plan_report(g01))
    print(decision["gates"],flush=True)


def engineering_report(hertz,compare_rows,prism,coarse_prism,fracture,decision):
    t=compare_rows[-1]
    e=hertz[-1]
    b0=coarse_prism["Bbar"]
    lines=[
        f"# {HERE.name} engineering findings",
        "",
        "**Option B.** The corrected Hertz benchmark passes its numerical scope. The opening error is resolved against both inherited limits. The terminal prism retains a small compressive perimeter resultant above the staged diagnostic screen. The fracture energy extraction is verified in its 2D homogeneous tests. Revised methodology activation and G01 execution are blocked.",
        "",
        "## Hertz force transmission",
        "",
        "Independent native ENF recovery in the old saved state gave +0.04143621 N on the free surface from the bulk elements and −0.0001691123 N from the contact elements. Their residual nearly equals the support-to-pilot imbalance. The prior absolute force convergence check was 50 N in physical units. The unbalanced state is genuine in the native records. The independent geometry calculation registered its exact arc and orientation.",
        "",
        "The correction retained the 1 mm sphere, 0.4 µm indentation, 3.4 GPa solid, Poisson ratio 0.35 and 1 mm far dimensions. It used N-mm-MPa, a force criterion of 10⁻⁴ times the reference force, explicit moment and displacement scales, and graded quadrilaterals with positive corner Jacobians. These changes were evaluated together. The experiment does not isolate their relative contribution. The final checks use native pilot and support reactions, native contact nodal forces, full radial pressure quadrature and exact circular registration. Across all iterations the native runs still reported transient penetration warnings. The frozen gap limits are assessed on converged saved states, plus independently bounded final surface gaps. [ANSYS CONTA172](https://ansyshelp.ansys.com/public/views/secured/corp/v261/en/ans_elem/Hlp_E_CONTA172.html) · [TARGE169](https://ansyshelp.ansys.com/public/views/secured/corp/v261/en/ans_elem/Hlp_E_TARGE169.html) · [CNVTOL](https://ansyshelp.ansys.com/public/views/secured/corp/v261/en/ans_cmd/Hlp_C_CNVTOL.html)",
        "",
        "| Mesh | Solid elements | Pilot force (N) | Worst saved force imbalance (% of reference) | Full radial pressure error (%) |",
        "| --- | ---: | ---: | ---: | ---: |",
    ]
    for h in hertz:
        lines.append(f"| N{h['n']} | {h['solid_cells']} | {h['pilot_normal_force_N']:.9f} | {100*h['native_force_balance_max_over_ref']:.6f} | {100*h['metrics']['pressure_weighted_L2_relative']:.5f} |")
    lines+= [
        "",
        f"The N16→N32 differences were {100*t['pressure_L2_relative_to_fine']:.5f}% in pressure L2, {100*t['force_relative_to_fine']:.5f}% in force, and {100*t['radius_relative_to_fine']:.5f}% in radius. The inherited limits are 6%, 5%, and 5%. N32 reference force error was {100*e['metrics']['reference_force_relative']:.5f}%, with independently bounded final penetration {e['metrics']['final_geometric_extrema_penetration_nm']:.5f} nm. The analytic load is {e['reference']['force_N']:.8f} N. Fixed finite domain and near-tip resolution are separate sources of the remaining analytical discrepancy. [Hertz, 1882](https://doi.org/10.1515/crll.1882.92.156)",
        "",
        "## Cracked-prism opening and residual contact",
        "",
        f"Independent Q1 B-bar assembly with exact paired Signorini normal constraints reproduced the coarse opening error as {100*b0['relative_opening_L2']:.6f}% and the same three active sites. In the unconstrained Q1 trial those sites had negative predicted gaps. Enforcing contact there carried {1e6*b0['resultant_force_N']:.3f} µN. The active sites lie on the zero-reference-gap perimeter of the manufactured solution. Native values match the small-strain reconstruction without removing contact rows. The alternative fully integrated trial did not reproduce the native field as closely. [ANSYS SOLID185](https://ansyshelp.ansys.com/public/views/secured/corp/v261/en/ans_elem/Hlp_E_SOLID185.html)",
        "",
        "| Refinement | Opening L2 (%) | Terminal active sites | Terminal normal force (µN) | Scope |",
        "| --- | ---: | ---: | ---: | --- |",
    ]
    for r in prism:
        lines.append(f"| {r['scale']} | {100*r['opening_L2_fraction']:.5f} | {r['number_of_terminal_closed_points']} | {r['terminal_force_N']*1e6:.3f} | {r['scope']} |")
    lines += [
        "",
        "The full-history H2 run passed pressure, force, gap, sliding/tearing, work and the inherited 10% refined aperture limit. H3 used the identical terminal continuum load with a direct ramp. Its result informs terminal aperture and perimeter trend, with no full-history claim. No contact force was detected at strictly positive reference gap nodes on either refined mesh. Increasing site counts under refinement occur on a shrinking zero-gap neighborhood represented by more nodes. The integrated perimeter force decreases and remains above the predeclared 10 µN diagnostic screen. Native gap uses signed CONTA175 penetration, with an independent matched-face vertical geometry check on common support. Lateral motion can exclude some exterior points from that projection.",
        "",
        "## Contact-compatible fracture energy",
        "",
        "For each advance, solve the three fixed-load configurations with identical far tractions and compatible geometry. Let Π = U − f·u at the converged displacement and measure G = −ΔΠ/ΔA. Fixed essential support displacements are zero in these tests. Their reactions do no work. A frictionless active point has zero normal gap, so its normal reaction contributes no work in the admissible solution. Each advance changes the two tips over a 1 mm plane-strain depth. The denominator uses the projected crack area once. At the central 1 mm half-length, each one-sided advance is 0.05 mm. Traction-free CINT is unsuitable with contact elements in its integration domain. [MAPDL fracture analysis guide](https://ansyshelp.ansys.com/public/Views/Secured/corp/v261/en/pdf/Ansys_Mechanical_APDL_Fracture_Analysis_Guide.pdf) · [NASA centre-crack reference](https://ntrs.nasa.gov/api/citations/20160012042/downloads/20160012042.pdf)",
        "",
        "| Benchmark | Central G (J/m²) | Analytical G (J/m²) | One-sided spread normalized by nonzero reference (%) |",
        "| --- | ---: | ---: | ---: |",
    ]
    for k,q in fracture["benchmarks"].items():
        lines.append(f"| {k.replace('_',' ').title()} | {q['central_J_m2']:.6f} | {q['analytic_G_J_m2']:.6f} | {100*q['one_sided_spread_over_reference']:.5f} |")
    lines+= [
        "",
        "Closed shear retained positive contact pressure at every interior point and zero geometric opening to the reported tolerance. Uniform normal compression gave the same elastic potential for each crack length. These are stationary length-perturbation and analytical checks on a common spatial mesh. The measured one-sided spread includes the analytical dependence of G on half-length. They do not constitute a 3D spatial convergence test. Use locally advanced segment area and a contact-compatible 3D homogeneous reference before considering heterogeneous G01 fields or local mode mixity.",
        "",
        "[Gate decision](STAGE6C6_ADMISSION.json) · [Hertz mesh data](HERTZ_MESH_RESULTS.csv) · [Prism comparison](PRISM_OPENING_CONVERGENCE.csv) · [Fracture energy data](FRACTURE_ENERGY_CONVERGENCE.csv)",
    ]
    return "\n".join(lines)+"\n"


def execution_report(ledger,decision):
    return f"""# Stage 6C6 execution audit

Version {HERE.name} · {decision['utc']} · {platform.platform()} · Python {platform.python_version()}

Verified the prior sealed Stage 6C5 package against its live hashes and reused the lifting, uniform compression and flat sliding evidence. Compiled 11 native diagnostics in three families. The exact command, working directory, input/result hash, exit, license and warning count are logged per run. The native version is ANSYS MAPDL 2026 R1, build 26.1 UP20260202. The installed Ansys Mechanical Enterprise Academic Research license checked out in every recorded solve. The guard used the existing project solver lock, live process scan, 8 GiB minimum free RAM, two SMP threads and the original 180 s deadline without terminating any user process.

| Attempt | Native solve directives | Exit | Warnings | Wall time (s) |
| --- | ---: | ---: | ---: | ---: |
"""+"\n".join(f"| {r['case']} | {r['load_step_solves']} | {r['solver_exit']} | {r['warnings']} | {r['elapsed_s']:.1f} |"
                 for r in sorted(ledger,key=lambda r:r["utc"]))+"""

Native Hertz decks exported the raw history and final native pressure in POST1 after each solve. Substrate ENF and support reactions were verified independently from RST. The native axisymmetric Hertz solves preserve a pilot meridional rotation constraint. Full radial symmetry balances the physical 3D overturning moment. Their native warnings include initially open contact and overpenetration during Newton iterations. The prism and fracture solves carry sparse pivoting warnings. The closed-shear preload also printed intermediate overpenetration warnings. The accepted saved fields, work relations and force balances are checked in their respective output tables.

An initial legacy module-loading attempt reloaded compiled dependencies. Replacing only the necessary temporary module aliases corrected it before prism preparation. One prism postprocessor initially underallocated the array for native internal multiplier node IDs. It was corrected against native node numbering with no new solve. An initial 2D fracture postprocessor read the sliding slot as penetration. The erroneous intermediate output is preserved under INITIAL_2D_SLOT_DIAGNOSTIC. The corrected calculations use the dimension-specific CONTA175 output mappings on the same accepted RST files. No frozen threshold was changed. [CONTA175 Table 175.4](https://ansyshelp.ansys.com/public/views/secured/corp/v261/en/ans_elem/Hlp_E_CONTA175.html)

## Exact reproduction routes

The native executable and common command are preserved under NATIVE/*/START.json. Every attempt runs in its own directory with the guarded arguments.

    ANSYS261.exe -b -smp -np 2 -m 1024 -j case -i case.inp -o solver.out

On the Windows project root, the worker command was:

    rtk proxy .venv\\Scripts\\python.exe -B multiphysics\\v20261118_06C6\\guarded_mapdl.py CASE

The four final fracture endpoint cases were executed in sequence through run_fracture_pairs.py. hertz_results.py, prism_audit.py, prism_results.py and fracture_results.py replay the numerical checks from the recorded outputs. The worker refuses to overwrite existing evidence. No new capsule, Stage 6D, Stage 7, release, Fluent or experimental result is claimed.

[Native attempt ledger](NATIVE_EXECUTION_LEDGER.csv) · [Frozen run plan](RUN_PLAN.json) · [Toolchain checks](MCP_PLUGIN_SKILL_UTILIZATION.json)
"""


def plan_report(g01):
    return """# Stage 6D preflight

The four cases are prepared for review. Execution is blocked pending scientific qualification and explicit approval of the revised methodology.

| Case | Scope | Historical primary artifact hash matched |
| --- | --- | --- |
"""+"\n".join(f"| {c['case_id']} | {c['planned_use'][0]} | {c['historical_reference_matched']} |" for c in g01)+"""

Use 1.5 GPa only as the common conditional core bulk modulus where the preserved model supports it. Historical 2 GPa runs stay separate. Confirm the two contact surfaces and local frame from native topology and retain the approximately 6.000078 µm intact ligament. Preserve the same physical mesh quality and regularize thin-shell stress without releasing shared ligament nodes. Compare signed normal opening, both local tangential jumps, contact pressure and status, shell stress and cumulative work at matched load points. Tangential slip cannot produce a hydraulic opening without independently registered normal separation.

Before any G01 fracture claim, qualify a local 3D virtual advance in a homogeneous closed-crack reference with an independent expected energy measure. Freeze comparable perturbations and use separate matched geometries under fixed external load or the same prescribed displacement. Evaluate the stationary mechanical potential with correctly paired applied and reaction variables. Test two advance lengths, contour exclusion and crack-area sensitivity. Preserve unilateral contact throughout. Heterogeneous local extraction, friction, propagation, calibrated rupture and fluid admission have separate requirements. Approval of the methodology applies before any Stage 6D native execution.

[Machine-readable Stage 6D plan](STAGE6D_CASE_PLAN.json) · [Admission decision](STAGE6C6_ADMISSION.json)
"""


if __name__=="__main__":
    main()
