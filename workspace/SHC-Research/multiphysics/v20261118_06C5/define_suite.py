"""Freeze benchmark definitions before evaluating any new diagnostic FE result."""
from common import HERE, load, now, save


def main():
    hertz = {
        "material": {"E_Pa": 3.4e9, "nu": 0.35},
        "sphere_radius_m": 1e-3,
        "indentation_m": 4e-7,
        "domain_radius_m": 1e-3,
        "domain_depth_m": 1e-3,
        "cells_per_reference_radius": [8, 16, 32],
        "formulation": "PLANE182 axisymmetric, rigid analytical CARC TARGE169, CONTA172 augmented Lagrange Gauss, frictionless",
        "reference": "Hertz load, radius and pressure in a homogeneous elastic half-space under a rigid sphere.",
    }
    cycle = {
        "material": hertz["material"], "side_m": 1e-3, "initial_gap_m": 2.5e-6,
        "pressure_Pa": 1e6, "tangent_travel_m": 50e-6, "cells_per_side": 4,
        "times_and_phases": {"1": "initial_open", "2": "compressed", "3": "sliding_at_fixed_compression",
                             "4": "unloaded_open", "5": "fully_reopened"},
        "formulation": "SOLID185 on oversized rigid flat TARGE170, CONTA174 pure nodal Lagrange multiplier, frictionless",
    }
    crack = {
        "material": hertz["material"], "half_extent_x_m": 1e-3, "half_extent_y_m": 1e-3,
        "extent_z_m": 1e-3, "x_cells_each_side": 6, "y_cells_each_side": 4, "z_cells": 6,
        "formulation": "Matched SOLID185 cracked prism and flexible TARGE170 with independent CONTA175 nodal-force unilateral multipliers",
        "sequence": {"1": "affine compression", "2": "compression plus manufactured tangential jumps",
                     "3": "unloaded and manufactured opening"},
        "pressure_Pa": 1e6, "sliding_amplitude_m": 5e-7, "tearing_amplitude_m": 4e-7,
        "opening_amplitude_m": 5e-7,
        "scope": "A manufactured exact smooth elasticity field verifies contact observables. It supplies no crack-growth or J reference.",
    }
    save(HERE / "REVISED_CONTACT_BENCHMARK_DEFINITIONS.json", {
        "frozen_utc": now(), "scope": "Proposed contact verification only",
        "B1_uniform": {"existing_source": "v20261118_06C4/PATCH_QUALIFICATION.json",
                       "pressure_Pa": 1e6, "force_N": 1.0, "new_solve": False},
        "B2_Hertz": hertz, "B3_B4_slide_and_close_open": cycle, "B5_cracked_body": crack,
    })
    save(HERE / "FROZEN_REVISED_ACCEPTANCE_CRITERIA.json", {
        "utc": now(), "new_native_solve_budget": 6,
        "original_full_patch_limits": {"L1": 0.05, "L2": 0.05, "Linf": 0.05, "penetration_nm": 1.5625},
        "B1": load(HERE.parent / "v20261118_06C4" / "FROZEN_PLAN.json")["patch_limits"],
        "B2": {
            "finest_radius_relative": 0.08, "finest_force_relative": 0.08, "finest_peak_relative": 0.10,
            "finest_radial_area_weighted_pressure_L2": 0.12, "middle_fine_force_radius_relative": 0.05,
            "middle_fine_pressure_L2": 0.06, "pressure_vs_pilot_force_relative": 0.02,
            "max_native_and_geometric_penetration_nm": 1.5625, "max_tensile_relative_to_peak": 1e-6,
            "far_extent_per_contact_radius_min": 40.0, "contact_radius_over_R_max": 0.025,
            "work_relative": 0.04,
            "rationale": "Hertz is an asymptotic half-space reference. Explicit finite-domain and edge allowances cover a/R=0.02, far support at 50 reference radii, and mesh bracketing. The pressure L2 includes the moving contact edge. Peak is the native sample maximum and edge radius is bracketed, never a fitted curve. Three controlled meshes are required.",
        },
        "B3_B4": {
            "closed_force_relative": 0.01, "closed_full_pressure_Linf": 0.02,
            "max_tangent_force_over_normal": 1e-5, "tangent_displacement_relative": 1e-4,
            "max_native_and_geometric_penetration_nm": 1.5625, "closed_max_gap_nm": 1.5625,
            "open_min_gap_m": 1e-6, "open_normal_force_N": 1e-5, "tensile_pressure_Pa": 1.0,
            "onset_displacement_bracket_m": 1.5e-7, "work_balance_relative_to_peak": 0.05,
            "rationale": "Flat interfaces give an exact linear unilateral reaction and rigid tangential translation. Separate support reactions and geometric gap verify pressure and sliding. Force-work uncertainty includes discrete transition-time sampling.",
        },
        "B5": {
            "pressure_dof_reference_L2": 0.08, "pressure_dof_reference_Linf": 0.15,
            "closed_identifiable_contact_force_relative": 0.04,
            "manufactured_xz_jump_relative": 0.20, "manufactured_opening_L2_relative": 0.20,
            "normal_gap_or_penetration_nm": 1.5625, "tensile_force_over_contact_scale": 1e-6,
            "force_equilibrium_relative": 1e-4, "min_scaled_Jacobian": 0.90,
            "max_contact_work_over_peak_bulk_energy": 0.01,
            "refinement_required_for_suite_qualification": True,
            "refined_l2_jump_and_identified_pressure_relative": 0.10,
            "rationale": "Manufactured smooth fields on one coarse Q1 mesh allow interpolation error but preserve nonpenetration and force balance. Pressure norms are on independent nodal-force basis data including exterior duplicate nodes. The shared front has no distinct constraint or native nodal pressure. The full geometry and resultant, with front scope explicit, are included. A second mesh is required if the first demonstrates a controlled, finite transferable method.",
        },
        "contact_fracture_J_or_G": "Requires a separate verified energy-release or face-traction-aware formulation. No reuse of traction-free Stage 5 domain integral in contact-loaded heterogeneous domains.",
        "Gate_6A_original": "REJECTED", "Gate_6A_revised": "PROPOSED_NOT_APPROVED",
    })


if __name__ == "__main__":
    main()

