"""Mode-I interaction integrals on archived stationary ANSYS G01 basis fields."""
from __future__ import annotations

import csv
import hashlib
from itertools import product
import json
from pathlib import Path
import sys

import numpy as np
from numpy.polynomial.legendre import leggauss

HERE = Path(__file__).resolve().parent
MULTIPHYSICS = HERE.parent.parent
V08 = MULTIPHYSICS / "WORKBENCH_MULTIPHYSICS_CAMPAIGN_v08"
V04 = MULTIPHYSICS / "WORKBENCH_MULTIPHYSICS_CAMPAIGN_v04"
sys.path[:0] = [str(V08), str(V04)]

from gap_local_j import EDGE_ORDER, field, quad, weight_and_gradient
from g01_l2_local_fracture import E, NU, STAGE, gradients_and_volume


E_PLANE = E / (1.0 - NU**2)
SHEAR = E / (2.0 * (1.0 + NU))
LAME = E * NU / ((1.0 + NU) * (1.0 - 2.0 * NU))
AUX_K = 2000.0  # Pa sqrt(m). Normalization is linear in this arbitrary value.
ORDERS = (5, 9)
PROFILES_UM = tuple(product((2.5, 3.5, 4.5, 5.25), (-30.0, 0.0, 30.0), (12.5, 25.0)))


def digest(path):
    with path.open("rb") as handle:
        return hashlib.file_digest(handle, "sha256").hexdigest()


def auxiliary(points, tip, intensity=AUX_K):
    """Williams mode-I leading displacement, displacement gradient and stress."""
    delta = points[:, :2] - [tip, 0.0]
    radius = np.linalg.norm(delta, axis=1)
    assert np.all(radius > 0.0)
    theta = np.arctan2(delta[:, 1], delta[:, 0])
    ct, st = np.cos(theta), np.sin(theta)
    ch, sh = np.cos(theta / 2), np.sin(theta / 2)
    angular = 3 - 4 * NU - ct
    radial = intensity / (2 * SHEAR) * np.sqrt(radius / (2 * np.pi))
    u_xy = radial[:, None] * np.column_stack((ch, sh)) * angular[:, None]
    u = np.column_stack((u_xy, np.zeros_like(radius)))
    dr = u_xy / (2 * radius[:, None])
    dt = radial[:, None] * np.column_stack(
        (-0.5 * sh * angular + ch * st, 0.5 * ch * angular + sh * st)
    )
    gradient = np.zeros((len(points), 3, 3))
    gradient[:, :2, 0] = dr * ct[:, None] - dt * (st / radius)[:, None]
    gradient[:, :2, 1] = dr * st[:, None] + dt * (ct / radius)[:, None]
    strain = (gradient + gradient.swapaxes(1, 2)) / 2
    stress = 2 * SHEAR * strain + LAME * np.trace(strain, axis1=1, axis2=2)[:, None, None] * np.eye(3)
    return u, gradient, stress


def flux(gradient_1, stress_1, gradient_2, stress_2):
    result = (
        np.einsum("eij,ei->ej", stress_1, gradient_2[:, :, 0])
        + np.einsum("eij,ei->ej", stress_2, gradient_1[:, :, 0])
    )
    result[:, 0] -= np.einsum("eij,eij->e", stress_1, gradient_2)
    return result


def analytic_tests():
    points = np.array([[2e-6, 5e-7, 0.0], [-2e-6, 8e-7, 0.0], [3.0e-6, -1.2e-6, 2.1e-6]])
    _, gradient, _ = auxiliary(points, 0.0)
    ds = 1e-10
    for dim in range(3):
        shift = np.eye(3)[dim] * ds
        observed = (auxiliary(points + shift, 0.0)[0] - auxiliary(points - shift, 0.0)[0]) / (2 * ds)
        np.testing.assert_allclose(observed, gradient[:, :, dim], rtol=1e-7, atol=1e-10)
    faces = np.array([[-1.0e-6, 0.0, 1.0e-6], [-1.0e-6, -0.0, 3.0e-6]])
    _, _, stress = auxiliary(faces, 0.0)
    np.testing.assert_allclose(stress[:, :, 1], 0, atol=1e-9)
    r_max = 5.25e-6
    half = 25e-6
    a, wg = leggauss(16)
    theta = a * np.pi
    measured = 0.0
    for rad, wr in zip((1+a)*r_max/2, wg*r_max/2):
        for z, wz in zip(a*half, wg*half):
            positions = np.column_stack((rad*np.cos(theta), rad*np.sin(theta), np.full_like(theta,z)))
            _, d, s = auxiliary(positions, 0.0)
            use, _, dq = weight_and_gradient(positions, 0.0, (r_max, 0.0, half))
            projected_flux = np.einsum("ej,ej->e", flux(d[use],s[use],d[use],s[use]), dq)
            measured += np.sum(projected_flux * wg[use]) * rad * wr * wz * np.pi
    k_self = measured / (half * 32 / 35) * E_PLANE / (2 * AUX_K)
    np.testing.assert_allclose(k_self, AUX_K, rtol=2e-14)
    return {"exact_mode_I_recovered_intensity_Pa_sqrt_m": float(k_self),
            "prescribed_auxiliary_intensity_Pa_sqrt_m": AUX_K,
            "auxiliary_finite_difference_gradient_verified": True,
            "auxiliary_crack_face_traction_verified": True}


def evaluate(level, native, v08_windows, *, actual_u_override=None, profiles_um=PROFILES_UM):
    mesh_path = STAGE / "meshes" / f"L{level}" / "mesh.npz"
    source_path = STAGE / "condensed_results" / f"L{level}_A01" / "solution.npz"
    evidence = {Path(r["path"]).name:r for r in native["source_records"]}
    for path in (mesh_path, source_path):
        spec = evidence[path.name]
        assert path.stat().st_size == spec["bytes"] and digest(path) == spec["sha256"]
    with np.load(mesh_path) as mesh, np.load(source_path) as result:
        coords, tet = mesh["xyz"], mesh["tet"] - 1
        tip = float(mesh["tip_m"])
        material = mesh["material"]
        actual_u = result["u_m"] if actual_u_override is None else np.asarray(actual_u_override)
        assert np.isfinite(actual_u).all() and actual_u.shape == coords.shape
        assert len(coords) == native["solid_nodes"]
        assert np.all(np.isfinite(coords))
    x = coords[tet[:,:4]]
    shell_edge = x[material != 1, :, 0].min()
    lo, hi = x.min(axis=1), x.max(axis=1)
    tets_used = np.zeros(len(tet), dtype=bool)
    profiles = [tuple(um * 1e-6 for um in profile) for profile in profiles_um]
    for radius, z0, half in profiles:
        assert tip+radius < shell_edge
        assert coords[:,2].min() < z0-half < z0+half < coords[:,2].max()
        selected = ((hi[:,0] > tip-radius) & (lo[:,0] < tip+radius)
                    & (hi[:,1] > -radius) & (lo[:,1] < radius)
                    & (hi[:,2] > z0-half) & (lo[:,2] < z0+half))
        assert np.all(material[selected]==1)
        tets_used |= selected
    x, tet = x[tets_used], tet[tets_used]
    for index, (i,j) in enumerate(EDGE_ORDER, 4):
        np.testing.assert_allclose(coords[tet[:,index]], (x[:,i]+x[:,j])/2, rtol=0, atol=3e-16)
    gradients, volumes = gradients_and_volume(x)
    assert volumes.min() > 0.0
    u_el = actual_u[tet]
    e_el, nu_el = np.full(len(tet), E), np.full(len(tet), NU)
    values = {}
    for order in ORDERS:
        mixed = np.zeros(len(profiles))
        native_j = np.zeros(len(profiles))
        exact_k = np.zeros(len(profiles))
        for bary, fraction in quad(order):
            pos = np.einsum("a,eaj->ej", bary, x)
            # All actual TRI6 crack facets are represented by the original
            # straight-sided SOLID187 tetrahedra with separate crack-face DOFs.
            d, s, w = field(u_el, gradients, bary, e_el, nu_el)
            _, d_aux, s_aux = auxiliary(pos, tip)
            actual_mixed = flux(d,s,d_aux,s_aux)
            aux_mixed = flux(d_aux,s_aux,d_aux,s_aux)
            actual_j_flux = np.einsum("eij,ei->ej",s,d[:,:,0])
            actual_j_flux[:,0] -= w
            weighted_volume = fraction * volumes
            for j, profile in enumerate(profiles):
                use, _, dq = weight_and_gradient(pos, tip, profile)
                form = dq * weighted_volume[use,None]
                mixed[j] += np.sum(actual_mixed[use] * form)
                native_j[j] += np.sum(actual_j_flux[use] * form)
                exact_k[j] += np.sum(aux_mixed[use] * form)
        weights_on_front = np.array([half * 32 / 35 for _,_,half in profiles])
        values[order] = {"k": mixed / weights_on_front * E_PLANE / (2 * AUX_K),
                         "j": native_j / weights_on_front,
                         "aux": exact_k / weights_on_front * E_PLANE / (2 * AUX_K)}
    low, high = (values[o] for o in ORDERS)
    rows = []
    for i, (radius,z0,half) in enumerate(profiles_um):
        k = high["k"][i]
        g = k**2 / E_PLANE
        j = high["j"][i]
        rows.append({
            "level":level, "radius_um":radius, "center_um":z0, "axial_half_width_um":half,
            "interaction_KI_Pa_sqrt_m":float(k), "interaction_KI_energy_J_m2":float(g),
            "continuous_q_total_J_J_m2":float(j),
            "interaction_KI_energy_to_total_J_minus_1":float(g/j-1),
            "V08_discrete_q_total_J_J_m2":v08_windows.get((level,radius,z0,half)),
            "lower_quadrature_KI_Pa_sqrt_m":float(low["k"][i]),
            "lower_quadrature_J_J_m2":float(low["j"][i]),
            "KI_quadrature_relative_change":float(abs(k/low["k"][i]-1)),
            "J_quadrature_relative_change":float(abs(j/low["j"][i]-1)),
            "exact_auxiliary_field_recovery_error":float(abs(high["aux"][i]/AUX_K-1)),
        })
    assert all(row["interaction_KI_Pa_sqrt_m"] > 0 and row["continuous_q_total_J_J_m2"] > 0 for row in rows)
    return rows, {"support_tets":int(len(tet)),"minimum_shell_clearance_m":float(shell_edge-tip-max(p[0] for p in profiles))}


def main():
    analytic = analytic_tests()
    source = V08 / "G01_L2_LOCAL_FRACTURE.json"
    prior = json.loads(source.read_text(encoding="utf-8"))
    table = V08 / "G01_L2_LOCAL_FRACTURE_WINDOWS.csv"
    with table.open(encoding="utf-8", newline="") as stream:
        v08_windows = {(int(r["mesh_level"]),float(r["radius_um"]),float(r["center_um"]),float(r["half_width_um"])):
                       float(r["G_J_m2"]) for r in csv.DictReader(stream)}
    records, layouts = [], {}
    for level in range(3):
        rows, layout = evaluate(level, prior["levels"][level], v08_windows)
        records.extend(rows)
        layouts[str(level)] = layout
        print(f"Verified L{level} {len(rows)} bounded epoxy-only windows over {layout['support_tets']} tetrahedra", flush=True)
    central = [r for r in records if r["center_um"]==0 and r["axial_half_width_um"]==25 and r["radius_um"]==5.25]
    scale = lambda data,key: [min(r[key] for r in data), max(r[key] for r in data)]
    fine = [row for row in records if row["level"]==2]
    summary = {
        "scope":"Stationary numerical check of a weighted local interaction integral, 10 nm archived G01_C01_M1 opening. No moving crack, material law transfer, endpoint SIF or pointwise admission.",
        "quadrature_orders": ORDERS, "analytic_self_tests": analytic, "layouts":layouts,
        "central_5p25um_25um":central,
        "fine_KI_quadrature_relative_change_min_max":scale(fine,"KI_quadrature_relative_change"),
        "fine_J_quadrature_relative_change_min_max":scale(fine,"J_quadrature_relative_change"),
        "fine_exact_auxiliary_recovery_error_min_max":scale(fine,"exact_auxiliary_field_recovery_error"),
        "fine_interaction_energy_to_J_relative_difference_min_max":scale(fine,"interaction_KI_energy_to_total_J_minus_1"),
        "sources":[{"path":str(p.relative_to(MULTIPHYSICS)).replace(chr(92),"/"),"sha256":digest(p)}
                   for p in (source,table,V04/"gap_local_j.py",V08/"g01_l2_local_fracture.py")],
    }
    with (HERE/"G01_INTERACTION_INTEGRAL_V09.csv").open("x",encoding="utf-8",newline="") as stream:
        writer = csv.DictWriter(stream,fieldnames=list(records[0]))
        writer.writeheader()
        writer.writerows(records)
    with (HERE/"G01_INTERACTION_INTEGRAL_V09.json").open("x",encoding="utf-8") as stream:
        json.dump(summary,stream,indent=2)
        stream.write("\n")


if __name__ == "__main__":
    main()
