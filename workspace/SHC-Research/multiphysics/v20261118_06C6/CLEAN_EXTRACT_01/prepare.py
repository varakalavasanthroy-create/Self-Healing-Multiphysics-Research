"""Pin the previous evidence and predeclare the Stage 6C6 experiment and gates."""

from common import BASE, HERE, ROOT, data, receipt, save, timestamp


def main():
    paths = [
        BASE / name for name in (
            "FROZEN_REVISED_ACCEPTANCE_CRITERIA.json", "REVISED_CONTACT_ADMISSION_PROPOSAL.json",
            "HERTZ_DIAGNOSTIC_RESULTS.json", "HERTZ_N08_NATIVE_PRESSURE_TRACE.csv",
            "CRACK_PRISM_RESULTS.json", "CRACK_PRISM_INDEPENDENT_PAIR_FIELDS.csv",
            "CRACK_PRISM_NATIVE_TIME_SERIES.csv", "CORRECTED_240_CASE_REGISTRY.csv", "build_cracked_benchmark.py",
            "native.py", "infrastructure.py", "MCP_PLUGIN_SKILL_UTILIZATION.json", "LOCAL_INFRASTRUCTURE_CHECK.json",
            "STAGE6D_EXECUTION_PLAN.md", "PACKAGE_SHA256.json", "LIFTING/ORIGINAL_SOLID_ONLY/solver.out",
        )
    ]
    for name in ("HERTZ_N08", "HERTZ_N08_EQUIL", "CRACK_PRISM"):
        for suffix in ("INPUT.json", "case.inp", "solver.out", "case.err", "case.rst"):
            paths.append(BASE / "BENCHMARKS" / name / suffix)
    for name in ("simulation-failure-diagnosis", "microcapsule-mesh-validator", "composite-fracture-analysis"):
        paths.append(ROOT / "skills" / name / "SKILL.md")
    paths.extend((ROOT / "mcp/restricted_files.py", ROOT / "mcp/local_scientific_agents.py", ROOT / "docs/BLOCKERS.md",
                  ROOT / "mcp/research_database.py", ROOT / "shc/local_scientific_team.py",
                  ROOT / "multiphysics/v20261116_03/TRANSFER_CHECK.json"))
    save(HERE / "SOURCE_PINS.json", [receipt(path, ROOT) for path in paths])
    for name in ("FROZEN_REVISED_ACCEPTANCE_CRITERIA.json", "CORRECTED_240_CASE_REGISTRY.csv"):
        with (HERE / name).open("xb") as out:
            out.write((BASE / name).read_bytes())
    b = data(BASE / "REVISED_CONTACT_ADMISSION_PROPOSAL.json")
    save(HERE / "RUN_PLAN.json", {
        "stage": HERE.name, "frozen_utc": timestamp(), "budget_total_native_solves": 13,
        "families": {"HERTZ": 4, "PRISM": 3, "FRACTURE": 6},
        "use_existing_shared_lock": "logs/heavy-solver.lock", "min_free_RAM_GiB": 8, "min_disk_GiB": 4,
        "cpu_threads": 2, "initial_MAPDL_MB": 1024, "attempt_deadline_s": 180,
        "native_order": "Start with one corrected Hertz coarse mesh; admit each refinement after physical balance. Check the prism manufactured fields and scale the Q1 mesh. Run the separate normalized fracture references with the same traction and mesh positions per perturbation family.",
        "authorization": "Local diagnostic homogeneous contact and fracture verification only",
        "disallowed": ["G01", "Stage 6D", "Stage 7", "production CFD"],
        "original_admission": b["Gate_6A_original"], "revised_approval": b["Gate_6A_revised"],
        "frozen_user_limits": "FROZEN_REVISED_ACCEPTANCE_CRITERIA.json, exact Stage 6C5 bytes",
        "additional_screens": {
            "Hertz_relative_axial_force_balance": .001,
            "Hertz_pressure_integral_surface_normal_force_relative": .02,
            "Hertz_min_scaled_Jacobian": .70,
            "prism_terminal_force_on_exact_positive_gap_nodes_over_1N_scale": 1e-6,
            "prism_terminal_total_residual_N": 1e-5,
            "fracture_analytic_relative_G": .08, "fracture_one_sided_spread_relative_G": .065,
            "fracture_elastic_work_relative": 5e-5, "fracture_global_equilibrium_relative": 1e-5,
            "fracture_closed_normal_control_G_over_shear_reference": .01,
            "fracture_closed_gap_nm": 1.5625,
        },
        "geometry_experiments": {
            "Hertz": "Preserve material, indentation, half-space dimensions and exact circular center. Control quadrilateral shapes with nested square shells. Use physical force and moment convergence in N-mm-MPa. Measure native pressure and support forces independently.",
            "Prism": "Preserve continuum weak loads and existing opening criteria. Assess exactly zero reference-gap perimeter separately from opening interior. Compare controlled integer mesh refinements and improve perimeter observation before changing physics.",
            "Fracture": "Small-strain 2D homogeneous central cracks under fixed far tractions, matched outer geometry/mesh across three exact crack lengths per mode. Test tension and compressed frictionless shear with an independent infinite-plate reference plus zero-release compression control.",
        }
    })


if __name__ == "__main__":
    main()
