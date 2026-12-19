"""Independent small-strain discrete opening/Signorini audit of the saved Q1 prism."""

import itertools

import numpy as np
from scipy.linalg import cholesky, solve_triangular
from scipy.optimize import nnls
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import splu

from common import BASE, HERE, data, rows, save, sha, table
from prism_deck import legacy


def stiffness(vertices, E, nu, shape_derivative, bbar):
    gauss = np.array(list(itertools.product([-1/np.sqrt(3), 1/np.sqrt(3)], repeat=3)))
    _, natural = shape_derivative(gauss)
    J = np.einsum("ai,qaj->qij", vertices, natural)
    w = np.linalg.det(J)
    if min(w) <= 0:
        raise ValueError("Inverted reference hexahedron")
    g = np.einsum("qai,qij->qaj", natural, np.linalg.inv(J))
    B = np.zeros((len(g), 6, 24))
    for i in range(3):
        B[:, i, i::3] = g[:, :, i]
    for i, (j, k) in enumerate(((0, 1), (1, 2), (0, 2)), 3):
        B[:, i, j::3] = g[:, :, k]
        B[:, i, k::3] = g[:, :, j]
    if bbar:
        local_dilatation = B[:, :3].sum(axis=1)
        consistent_dilatation = np.average(local_dilatation, axis=0, weights=w)
        B[:, :3] += (consistent_dilatation - local_dilatation)[:, None, :] / 3
    mu = E/(2*(1+nu))
    lam = E*nu/((1+nu)*(1-2*nu))
    C = np.diag([2*mu]*3+[mu]*3)
    C[:3, :3] += lam
    return np.einsum("qia,ij,qjb,q->ab", B, C, B, w)


def discreet_opening(model, bbar):
    maker, _ = legacy()
    X = np.array([model["xyz_m"][str(n)] for n in range(1, len(model["xyz_m"])+1)])
    n = len(X)*3
    elm = np.array(model["all_solid_elements"]) - 1
    idof = (3*elm[:, :, None]+np.arange(3)).reshape(len(elm), 24)
    K_el = stiffness(X[elm[0]], model["material"]["E_Pa"], model["material"]["nu"], maker.shape_derivative, bbar)
    # The deck uses shape-identical, aligned uniform rectangles within both half-prisms.
    loc = X[elm] - X[elm[:, :1]]
    if np.max(abs(loc-loc[0])) > 1e-14:
        raise ValueError("Requires the preserved uniform brick family")
    K = coo_matrix((np.tile(K_el.ravel(), len(elm)), (
        np.repeat(idof, 24, axis=1).ravel(), np.tile(idof, (1, 24)).ravel())), shape=(n, n)).tocsc()
    prescribed = [(i-1)*3+a for i, a in model["support_DOFS"]]
    ess = np.asarray(model["prescribed_displacements_m"])[-1]
    keep = np.setdiff1d(np.arange(n), prescribed)
    free_map = np.full(n, -1, dtype=int)
    free_map[keep] = np.arange(len(keep))
    applied = np.asarray(model["applied_forces_N_by_time"])[-1, 1:].ravel()
    scale = model["pressure_Pa"] * model["half_extent_x_m"] * model["extent_z_m"]
    rhs = applied[keep] - K[keep, :][:, prescribed] @ ess
    pairs = [p for p in model["contact_pairs"] if not p["shared_front"]]
    lo = np.array([p["lower"] for p in pairs]) - 1
    up = np.array([p["upper"] for p in pairs]) - 1
    i = free_map[lo*3+1]
    j = free_map[up*3+1]
    if min(min(i), min(j)) < 0:
        raise ValueError("Unexpected prescribed crack normal")
    B = np.zeros((len(pairs), len(keep)))
    B[np.arange(len(pairs)), i] = 1
    B[np.arange(len(pairs)), j] = -1
    sub = K[keep, :][:, keep]
    A = splu(sub)
    ufree = A.solve(rhs)
    D = A.solve(B.T)
    G = B @ D
    L = cholesky((G+G.T)/2, lower=True)
    f_contact, _ = nnls(L.T, solve_triangular(L, B @ ufree, lower=True))
    u = ufree-D@f_contact
    gap = -B@u
    residual = np.linalg.norm(sub@u+B.T@f_contact-rhs)/scale
    points = X[lo]
    expected = maker.field(points, 1, model["lengths"], model["reference_states"][-1])[0][:, 1] - maker.field(
        points, -1, model["lengths"], model["reference_states"][-1])[0][:, 1]
    area = np.asarray([p["basis_area_m2"] for p in pairs])
    error = float(np.sqrt(np.dot(area, (gap-expected)**2)/np.dot(area, expected**2)))
    l2_unconstrained = float(np.sqrt(np.dot(area, (-B@ufree-expected)**2)/np.dot(area, expected**2)))
    return dict(
        relative_opening_L2=error, relative_opening_L2_if_contact_removed=l2_unconstrained,
        active=np.flatnonzero(f_contact > 1e-10).tolist(), resultant_force_N=sum(f_contact),
        min_unconstrained_gap_m=min(-B@ufree), min_constrained_gap_m=min(gap), residual_over_force_scale=residual,
        complementarity_work_Nm=max(abs(gap*f_contact)), gap=gap, free_gap=-B@ufree,
        forces=f_contact, points=points, expected=expected,
    )


def main():
    folder = BASE / "BENCHMARKS/CRACK_PRISM"
    m = data(folder / "INPUT.json")
    native = {int(r["lower_node"]): r for r in rows(BASE / "CRACK_PRISM_INDEPENDENT_PAIR_FIELDS.csv") if float(r["time"]) == 3}
    bbar, full = (discreet_opening(m, flag) for flag in (True, False))
    result_rows = []
    for j, item in enumerate(p for p in m["contact_pairs"] if not p["shared_front"]):
        raw = native[item["lower"]]
        xyz = item["location_m"]
        result_rows.append(dict(
            lower=item["lower"], upper=item["upper"], x_mm=xyz[0]*1e3, z_mm=xyz[2]*1e3,
            exactly_zero_reference_gap=bool(bbar["expected"][j] == 0), reference_gap_m=bbar["expected"][j],
            native_status=raw["native_status"], native_normal_force_N=raw["native_force_N"],
            native_pair_gap_m=raw["matched_gap_m"], native_vertical_projected_gap_m=raw["realigned_projected_gap_m"],
            derived_Bbar_unconstrained_gap_m=bbar["free_gap"][j], derived_Bbar_normal_force_N=bbar["forces"][j],
            derived_Bbar_constrained_gap_m=bbar["gap"][j], derived_full_integration_unconstrained_gap_m=full["free_gap"][j],
            derived_full_integration_normal_force_N=full["forces"][j],
        ))
    table(HERE / "ORIGINAL_PRISM_PERIMETER_AUDIT.csv", result_rows)
    scalar = ("relative_opening_L2", "relative_opening_L2_if_contact_removed", "active", "resultant_force_N",
              "min_unconstrained_gap_m", "min_constrained_gap_m", "residual_over_force_scale", "complementarity_work_Nm")
    save(HERE / "ORIGINAL_PRISM_INDEPENDENT_DISCRETE_AUDIT.json", {
        "native_rst_sha256": sha(folder / "case.rst"),
        "native_active_pairs": [r for r in result_rows if int(r["native_status"]) >= 2],
        "Bbar": {k:bbar[k] for k in scalar}, "full_volumetric": {k:full[k] for k in scalar},
        "scope": "Independent B-bar and fully integrated Q1, fixed normal node-pair Signorini. Native curved-surface projection and exact active set are checked separately.",
    })
    print("B-bar", {k: bbar[k] for k in scalar}, "full", {k: full[k] for k in scalar})


if __name__ == "__main__":
    main()
