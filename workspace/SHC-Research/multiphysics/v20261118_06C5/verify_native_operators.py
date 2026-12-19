"""Reassess the five prior HBMAT systems using their native physical equation ordering."""

import re
import numpy as np
from scipy.linalg import null_space, orth
from scipy.sparse import bmat, csc_matrix
from scipy.sparse.linalg import splu

from common import BASE, EXPORTS, HERE, ORIGINAL, ROOT, csvout, load, save, sha
from hb_native import mapping, read
from lifting import model_data


def permitted_flat_rigid_modes(model, free, essential, char_length):
    """Compute rigid modes from the disconnected solids and the actual BC geometry."""
    m = len(free)
    by_body = {}
    for solid in model["solids"]:
        by_body.setdefault(solid["body"], set()).update(solid["nodes"])
    blocks = []
    for nodes in by_body.values():
        x = {n: np.asarray(model["nodes"][str(n)]) / char_length for n in nodes}
        center = np.mean(list(x.values()), axis=0)
        row = lambda n, a: np.r_[np.eye(3)[a], np.cross(np.eye(3), x[n] - center)[:, a]]
        constrained = np.asarray([row(n, a) for n, a in essential if n in nodes])
        basis = null_space(constrained)
        if basis.size:
            block = np.zeros((m, basis.shape[1]))
            for j, (_, n, a) in enumerate(free):
                if n in nodes:
                    block[j] = row(n, a) @ basis
            blocks.append(block)
    return orth(np.column_stack(blocks))


def matrix_row(historical, trace_test, condensations):
    name = historical["name"]
    folder = EXPORTS / "NATIVE_MATRIX_EXPORTS" / historical["batch"]
    native = BASE / "NATIVE_CONTACT_ATTEMPTS" / name
    hb = folder / (name + ".hb")
    eq_path = folder / (name + ".mapping")
    A, rhs, facts = read(hb)
    eqmap = mapping(eq_path, A.shape[0])
    op = EXPORTS / "OPERATOR_RESULTS" / name
    states = load(op / "SAVED_SOLUTION_AND_LOADS.json")
    conversions = load(op / "MULTIPLIER_COORDINATES.json")
    if sha(native / "patch.full") != historical["native_source_full_sha256"] or facts["sha256"] != historical["HB"]["sha256"]:
        raise ValueError("Native FULL or HBMAT identity mismatch")
    if sha(native / "patch.rst") != states["source_RST_sha256"]:
        raise ValueError("Saved field provenance changed")
    deck = (native / "patch.inp").read_text()
    if re.search(r"^(CP|CE|CERIG|ACEL),", deck, re.M):
        raise ValueError("Assess unaccounted solver-side constraint/force transformations")
    if native == ORIGINAL:
        nodes, essential = model_data()
        E, L, area_expected = 3400., .001, 21
    else:
        model = load(native / "model.json")
        nodes = {int(n) for n in model["nodes"]}
        essential = {(n, a): v for n, a, v in model["bc"]}
        E, L, area_expected = model["material"]["E_Pa"] / 1e6, model["L_m"], len(conversions)
    node_set = set(nodes)
    phys = [i for i, n, _ in eqmap if n in node_set]
    lm = [i for i, n, _ in eqmap if n not in node_set]
    expected = {(n, a) for n in node_set for a in range(3)} - set(essential)
    if {(eqmap[i][1], eqmap[i][2]) for i in phys} != expected or len(lm) != area_expected:
        raise ValueError("Native map contradicts deck physical/prescribed DOF count")
    if [c["matrix_equation"] - 1 for c in conversions] != lm:
        raise ValueError("Multiplier equation sequence differs from saved pressure conversion")
    if rhs is None or not np.array_equal(rhs, np.array(states["saved_native_rhs"])):
        raise ValueError("Required saved nonlinear RHS differs")

    Kbar = A[phys, :][:, phys] / (E * L)
    rub = (None, None, None, None, None)
    scaled_coupling_sigma = (None, None)
    q_penalty = None
    rigid_modes = None
    rigid_residual = None
    rigid_force = None
    if lm:
        C = A[phys, :][:, lm].toarray()
        d = np.asarray([r["pressure_scale_MN_per_m3"] for r in conversions])
        if np.any(d <= 0) or np.any(abs(A[lm, :][:, lm].data) > 1e-12):
            raise ValueError("Pure LM diagonal block or pressure scale not supported")
        Cbar = C / (L**2 * d)
        lookup = {(n, a): j for j, n, a in (eqmap[i] for i in phys)}
        free_list = {i: row for row, i in enumerate(phys)}
        simplified = np.zeros_like(Cbar)
        for k, row in enumerate(conversions):
            low = lookup[row["lower_physical_node"], 1]
            high = lookup[row["upper_physical_node"], 1]
            simplified[free_list[low], k] = row["reference_basis_area_m2"] / L**2
            simplified[free_list[high], k] = -simplified[free_list[low], k]
        if np.linalg.norm(simplified - Cbar) > 1e-10 * np.linalg.norm(Cbar):
            raise ValueError("Native pressure coordinate change contradicts paired normals")
        gram = Cbar.T @ Cbar
        sv = np.sqrt(np.linalg.eigvalsh(gram))
        rank = int(np.sum(sv > np.finfo(float).eps * max(Cbar.shape) * sv.max()))
        if rank != len(lm):
            raise ValueError("Saved active pressure constraints are rank-deficient")
        if native == ORIGINAL:
            rigid_modes = 0
            D = Cbar
            X = splu(Kbar.tocsc()).solve(D)
            reduced_equilibrium_residual = Kbar @ X - D
            schur_scope = "All 21 active pressure coefficients; no free rigid mode in the solid block."
        else:
            # Frictionless contact supplies normal translation and rocking supports.
            # Condense pressure perturbations doing zero virtual work on those
            # rigid modes. Their complementary force and moments obey body balance.
            r = permitted_flat_rigid_modes(model, [eqmap[i] for i in phys], essential, L)
            rigid_modes = r.shape[1]
            rigid_residual = np.linalg.norm(Kbar @ r)
            rigid_coupling = r.T @ Cbar
            if np.linalg.matrix_rank(rigid_coupling) != rigid_modes:
                raise ValueError(f"{name}: expected coupling to all permitted solid rigid modes absent")
            Q = null_space(rigid_coupling)
            D = Cbar @ Q
            if np.linalg.norm(r.T @ D) > 1e-10:
                raise ValueError("Pressure perturbations do not preserve resultant")
            R = csc_matrix(r)
            projected_solve = bmat([[Kbar, R], [R.T, csc_matrix((rigid_modes, rigid_modes))]], format="csc")
            y = splu(projected_solve).solve(np.vstack((D, np.zeros((rigid_modes, D.shape[1])))))
            X, gauge = y[:-rigid_modes], y[-rigid_modes:]
            reduced_equilibrium_residual = Kbar @ X + r @ gauge - D
            rigid_force = np.linalg.norm(gauge) / np.linalg.norm(D)
            schur_scope = "Projected compliance for pressure perturbations in balance with the uncoupled solids' permitted rigid modes. Check directional stiffness and gauge reaction separately."
        S = D.T @ X
        asym = np.linalg.norm(S - S.T) / np.linalg.norm(S)
        eig = np.linalg.eigvalsh((S + S.T) / 2)
        solve_err = np.linalg.norm(reduced_equilibrium_residual) / np.linalg.norm(D)
        if asym > 1e-10 or solve_err > 1e-9 or eig.min() <= 0:
            raise ValueError(f"{name} Schur symmetry {asym}, solve residual {solve_err}, minimum eigenvalue {eig.min()}")
        scaled_coupling_sigma = (float(sv.min()), float(sv.max()))
        rub = (float(eig.min()), float(eig.max()), float(eig.max() / eig.min()), solve_err, asym)
        condensations[name] = {
            "scaled_C_singular_values": sv.tolist(),
            "standalone_scaled_pressure_Schur_eigenvalues": eig.tolist(),
            "rank": rank,
            "congruence": "Kuu/(E*L), C_native/(alpha*L^2), no multiplier diagonal",
            "scope": schur_scope,
        }
    else:
        rank = 0
        q_penalty = float(np.max(np.abs(Kbar.data)))

    physical_res = historical["native_matrix_times_saved_solution_vs_applied_load_relative"]
    if native == ORIGINAL:
        physical_res = load(HERE / "PRESCRIBED_DISPLACEMENT_VERIFICATION.json")["free_residual_once_with_lifting_relative"]
    return {
        "name": name, "assembled_rows": A.shape[0],
        "structural_free": len(phys), "structural_prescribed": len(essential),
        "nonzero_prescribed": sum(v != 0. for v in essential.values()),
        "native_internal_multiplier": len(lm),
        "HB_symmetry_basis": facts["declared_symmetry"],
        "expanded_nonzero_entries": A.nnz,
        "Kff_nonzero": Kbar.nnz,
        "K_or_AL_scaled_max_entry_diagnostic": q_penalty,
        "multiplier_block_max_abs_native": float(max(abs(A[lm, :][:, lm].data), default=0.)) if lm else None,
        "active_coupling_rank": rank,
        "solid_rigid_normal_modes_accounted": rigid_modes,
        "rigid_mode_scaled_residual": rigid_residual,
        "rigid_mode_gauge_reaction_relative": rigid_force,
        "min_scaled_C_singular": scaled_coupling_sigma[0], "max_scaled_C_singular": scaled_coupling_sigma[1],
        "min_scaled_Schur_eigenvalue": rub[0], "max_scaled_Schur_eigenvalue": rub[1],
        "scaled_Schur_condition": rub[2], "scaled_Schur_linear_residual": rub[3], "scaled_Schur_symmetry_residual": rub[4],
        "prior_physically_scaled_tangent_condition": historical["dimensionless_spectral_condition"],
        "prior_tangent_eigenpair_residual": historical["extreme_eigenpair_relative_residual"],
        "prior_trace_dual_beta_min": trace_test.get("trace_dual_beta_min"),
        "prior_trace_dual_beta_max": trace_test.get("trace_dual_beta_max"),
        "native_saved_RHS_norm_N_force_part": float(np.linalg.norm(rhs[phys]) * 1e6),
        "native_saved_RHS_max_abs_gap_rows_m": float(max(abs(rhs[lm]), default=0.0)) if lm else None,
        "native_total_equilibrium_screen_relative": physical_res,
        "HB_sha256": facts["sha256"], "mapping_sha256": sha(eq_path),
        "HB_relative_to_workspace": hb.relative_to(ROOT).as_posix(),
        "full_sha256": sha(native / "patch.full"), "rst_sha256": states["source_RST_sha256"],
        "saved_state": "assembled nonlinear matrix snapshot; exact iteration marker absent from HBMAT",
        "scope": "Finite saved state only. Pressure-basis and mesh-uniform inf-sup claims remain conditional.",
    }


def main():
    summaries = load(EXPORTS / "COARSE_NATIVE_OPERATOR_RESULTS.json") + load(EXPORTS / "REFINED_NATIVE_OPERATOR_RESULTS.json")
    trace = {row["name"]: row for row in load(EXPORTS / "NATIVE_BLOCK_STABILITY_DIAGNOSTICS.json")}
    spectral = {}
    result = [matrix_row(h, trace.get(h["name"], {}), spectral) for h in summaries]
    if len(result) != 5:
        raise ValueError("Five systems expected")
    csvout(HERE / "FINITE_SYSTEM_STABILITY_ANALYSIS.csv", result)
    save(HERE / "NATIVE_PRESSURE_SPECTRA.json", spectral)
    for row in result:
        print(row["name"], row["assembled_rows"], row["active_coupling_rank"],
              row["scaled_Schur_condition"], row["prior_physically_scaled_tangent_condition"])


if __name__ == "__main__":
    main()
