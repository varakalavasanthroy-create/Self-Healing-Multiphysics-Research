"""Audit the stationary G01 fracture driving force on native SOLID187 fields."""
import csv
from itertools import product
import json
from pathlib import Path
import re
import sys

import numpy as np
from numpy.polynomial.legendre import leggauss

HERE = Path(__file__).resolve().parent
V04 = HERE.with_name("WORKBENCH_MULTIPHYSICS_CAMPAIGN_v04")
sys.path.insert(0, str(V04))
from gap_local_j import BASE, CASE, EDGE_ORDER, STAGE, TET_FACES, Trace, field, shape_grad, sha

VOLUME_RULE = np.full((4, 4), .138196601125010515)
np.fill_diagonal(VOLUME_RULE, .5854101966249685)
RADII = np.array([2.5, 3.5, 4.5, 5.25]) * 1e-6
CENTERS = np.array([-45, -22.5, 0, 22.5, 45]) * 1e-6
HALF_AXIAL = np.array([12.5, 25, 40]) * 1e-6
PROFILES = tuple(product(RADII, CENTERS, HALF_AXIAL))
SOURCE_DOMAIN = V04 / "G01_LOCAL_DOMAIN_J.csv"
SOURCE_AREA = V04 / "G01_VIRTUAL_CRACK_AREA.csv"
E = 3.4e9
NU = .35


def check_deck(archive, protected, cavity):
    deck = (archive / "model.inp").read_text()
    analysis = deck.split("/POST1", 1)[0]
    assert re.search(r"(?mi)^MP,EX,1,3\.4e9$", analysis)
    assert re.search(r"(?mi)^MP,PRXY,1,\.35$", analysis)
    assert set(re.findall(r"(?mi)^ET,\d+,(\w+)", analysis)) == {"SOLID187", "HSFLD242"}
    assert not re.search(r"(?mi)^(F|SF|SFE|SFA|BF|BFE|SLOAD|ACEL|CP|CE|CEINTF)\s*,", analysis)
    fixed = np.array([int(m) - 1 for m in re.findall(r"(?mi)^D,(\d+),", analysis)])
    assert len(fixed) and not np.intersect1d(fixed, protected).size
    assert not np.intersect1d(cavity, protected).size


def weight(xyz, tip, profile):
    radius, center, half = profile
    r = np.hypot(xyz[..., 0] - tip, xyz[..., 1]) / radius
    z = (xyz[..., 2] - center) / half
    return np.clip(1 - r, 0, None)**3 * (1 + 3*r + 6*r*r) * np.clip(1 - z*z, 0, None)**3


def gradients_and_volume(vertices):
    jac = np.swapaxes(vertices[:, 1:] - vertices[:, :1], 1, 2)
    inv = np.linalg.inv(jac)
    return np.concatenate([-inv.sum(axis=1)[:, None, :], inv], axis=1), np.abs(np.linalg.det(jac))/6


def front_segments(trace):
    triangles = trace.lo_ids[:, :3]
    edges = np.concatenate([triangles[:, [a, b]] for a, b, _ in (
        (0, 1, 3), (1, 2, 4), (2, 0, 5))])
    edges = edges[np.all(np.abs(trace.xyz[edges, 0] - trace.front_x) < 1e-15, axis=1)]
    assert len(edges) == len(np.unique(np.sort(edges, axis=1), axis=0))
    assert np.abs(trace.xyz[edges, 1]).max() < 1e-15
    lengths = np.linalg.norm(trace.xyz[edges[:, 1]] - trace.xyz[edges[:, 0]], axis=1)
    assert np.isclose(lengths.sum(), trace.zhi - trace.zlo, rtol=1e-12)
    return edges, lengths


def discrete_area_derivative(coordinates, tip, c, u, epoxy, front, lengths, profiles=PROFILES):
    # F = sigma transpose @ partial_x(u) - W e_x.  Its four-point Gauss
    # average is exact for straight-sided quadratic displacement tetrahedra.
    qs = np.stack([weight(coordinates, tip, profile) for profile in profiles])
    mask = np.any(qs[:, c[:, :4]] != 0, axis=(0, 2))
    assert np.all(epoxy[mask])
    c = c[mask]
    vertices = coordinates[c[:, :4]]
    grad, volume = gradients_and_volume(vertices)
    properties = (np.full(len(c), E), np.full(len(c), NU))
    average_flux = np.zeros((len(c), 3))
    for bary in VOLUME_RULE:
        du, stress, energy_density = field(u[c], grad, bary, *properties)
        flux = np.einsum("eij,ei->ej", stress, du[:, :, 0])
        flux[:, 0] -= energy_density
        average_flux += flux/4
    density = np.einsum("ej,eaj,e->ea", average_flux, grad, volume)
    mesh_q = qs[:, c[:, :4]]
    total = np.einsum("fea,ea->f", mesh_q, density)
    measured_length = np.einsum("fna,n->f", qs[:, front], lengths/2)
    assert np.all(total > 0) and np.all(measured_length > 0)
    return total / measured_length, total, measured_length


def tri_quadrature(order):
    coords, weights = leggauss(order)
    coords, weights = (coords + 1)/2, weights/2
    for i, j in product(range(order), repeat=2):
        p, q = coords[[i, j]]
        yield np.array([(1-p)*(1-q), p, (1-p)*q]), weights[i] * weights[j] * (1-p)*2


def local_faces(trace, c, epoxy):
    xyz = trace.xyz
    candidates = (np.abs(xyz[c[:, :4], 1]).min(axis=1) < 1e-15)
    candidates &= np.max(xyz[c[:, :4], 0], axis=1) >= trace.front_x - RADII.max()
    faces_to_parent = {}
    for e in np.flatnonzero(candidates):
        for local in TET_FACES:
            nodes = c[e, list(local)]
            if np.max(np.abs(xyz[nodes, 1])) < 1e-15:
                key = tuple(sorted(nodes))
                faces_to_parent.setdefault(key, []).append(e)
    faces, parent, normal = [], [], []
    for side, sign in ((trace.lo_ids, 1), (trace.hi_ids, -1)):
        for face in side:
            if xyz[face[:3], 0].max() < trace.front_x - RADII.max():
                continue
            incident, = faces_to_parent[tuple(sorted(face[:3]))]
            assert epoxy[incident]
            opposite = np.setdiff1d(c[incident, :4], face[:3])
            assert len(opposite) == 1 and sign * xyz[opposite[0], 1] < 0
            faces.append(face)
            parent.append(incident)
            normal.append(sign)
    return np.array(faces), np.array(parent), np.array(normal)[:, None]


def assembled_patch_equilibrium(trace, c, epoxy, faces, cavity):
    coordinates = trace.xyz
    candidates = np.unique(faces)
    region = ((coordinates[candidates, 0] > trace.front_x - RADII.max()) &
              (np.abs(coordinates[candidates, 2]) < 70e-6))
    protected = candidates[region]
    check_deck(trace.path, protected, cavity)
    assert len(protected)
    scope = np.any(np.isin(c, protected), axis=1)
    assert np.all(epoxy[scope])
    selected = c[scope]
    grad, volume = gradients_and_volume(coordinates[selected[:, :4]])
    dofs = trace.base_u[selected]
    elements_forces = np.zeros_like(dofs)
    props = (np.full(len(selected), E), np.full(len(selected), NU))
    for bary in VOLUME_RULE:
        _, stress, _ = field(dofs, grad, bary, *props)
        elements_forces += np.einsum("ebj,eij,e->ebi", shape_grad(grad,bary), stress,volume)/4
    internal_forces = np.zeros_like(trace.xyz)
    magnitude = np.zeros(len(trace.xyz))
    np.add.at(internal_forces, selected.ravel(), elements_forces.reshape(-1,3))
    np.add.at(magnitude, selected.ravel(), np.linalg.norm(elements_forces,axis=2).ravel())
    # The local patch contains no applied loads, supports, cavity nodes or
    # contact elements. Internal nodal forces there equal the weak residual.
    norms = np.linalg.norm(internal_forces[protected], axis=1)
    return {
        "local_free_nodes": len(protected),
        "max_weak_residual_N": float(norms.max()),
        "l2_weak_residual_N": float(np.linalg.norm(norms)),
        "sum_node_residual_norm_N": float(norms.sum()),
        "sum_incident_force_norm_N": float(magnitude[protected].sum()),
        "ratio_to_unassembled_patch_force_norm": float(norms.sum()/magnitude[protected].sum()),
    }


def raw_and_averaged_faces(trace, c, epoxy, faces, parent, normal):
    xyz = trace.xyz
    corners = xyz[faces[:, :3]]
    area = np.linalg.norm(np.cross(corners[:, 1] - corners[:, 0], corners[:, 2] - corners[:, 0]), axis=1)/2
    assert np.all(area > 0)
    grad, _ = gradients_and_volume(xyz[c[parent, :4]])
    u = trace.base_u[c[parent]]
    gather = np.argmax(c[parent, :4, None] == faces[:, None, :3], axis=1)
    assert np.array_equal(np.take_along_axis(c[parent,:4], gather, axis=1), faces[:, :3])

    # This vertex averaging is a transparent stress-recovery alternative.
    # It provides a sensitivity check, without assuming it reproduces a
    # particular MAPDL or Mechanical nodal stress display.
    face_vertices = np.unique(faces[:, :3])
    incident = c[epoxy & np.any(np.isin(c[:, :4], face_vertices), axis=1)]
    igrad, _ = gradients_and_volume(xyz[incident[:, :4]])
    iprops = (np.full(len(incident), E), np.full(len(incident), NU))
    accumulated = np.zeros((len(xyz), 3))
    counts = np.zeros(len(xyz))
    for a, bary in enumerate(np.eye(4)):
        _, stress, _ = field(trace.base_u[incident], igrad, bary, *iprops)
        np.add.at(accumulated, incident[:, a], stress[:, :, 1])
        np.add.at(counts, incident[:, a], 1)
    assert np.all(counts[face_vertices] > 0)
    recovered = accumulated[faces[:, :3]] / counts[faces[:, :3], None]
    props = (np.full(len(parent), E), np.full(len(parent), NU))
    result = []
    for order in (5, 8):
        ax = np.zeros((len(PROFILES), 9))
        for tri_bary, w in tri_quadrature(order):
            bary = np.zeros((len(parent), 4))
            np.put_along_axis(bary, gather, np.broadcast_to(tri_bary, gather.shape), axis=1)
            du, stress, _ = field(u, grad, bary, *props)
            raw = stress[:, :, 1] * normal
            rec = np.einsum("a,eai->ei", tri_bary, recovered) * normal
            raw_work = np.einsum("ei,ei->e", raw, du[:, :, 0])
            rec_work = np.einsum("ei,ei->e", rec, du[:, :, 0])
            values = np.column_stack((np.ones(len(parent)), raw_work, abs(raw_work),
                                      rec_work, abs(rec_work), (raw**2).sum(axis=1),
                                      (rec**2).sum(axis=1), raw[:,1]**2,
                                      (raw[:,0]**2 + raw[:,2]**2)))
            qp = np.einsum("a,eaj->ej", tri_bary, corners)
            profile_w = np.stack([weight(qp, trace.front_x, q) for q in PROFILES])
            ax += np.einsum("fe,e,ej->fj", profile_w, area*w, values)
        result.append(ax)
    return result


def evaluate(level, name, domain):
    trace = Trace(BASE/name, level)
    with np.load(STAGE / "meshes" / f"L{level}" / "mesh.npz") as data:
        c = data["tet"] - 1
        epoxy = data["material"] == 1
        # Match the native HSFLD242 pressure face by its inner shell node set.
        cavity = data["cavity_nodes"] - 1
        assert np.array_equal(np.unique(data["cavity_faces"]) - 1, np.sort(cavity))
    xyz = trace.xyz
    midside_error = max(np.max(np.abs(xyz[c[:, k+4]] -
                                      (xyz[c[:, i]]+xyz[c[:, j]])/2))
                         for k, (i,j) in enumerate(EDGE_ORDER))
    assert midside_error < 3e-16
    segments, lengths = front_segments(trace)
    g, dU, lq = discrete_area_derivative(xyz, trace.front_x, c, trace.base_u, epoxy, segments, lengths)
    faces, parent, normal = local_faces(trace, c, epoxy)
    eq = assembled_patch_equilibrium(trace, c, epoxy, faces, cavity)
    coarse, fine = raw_and_averaged_faces(trace,c,epoxy,faces,parent,normal)
    v04 = {(round(float(row["radial_support_um"]),6),
            round(float(row["z_center_um"]),6),
            round(float(row["axial_half_width_um"]),6)): float(row["J_order7_J_m2"])
           for row in domain if int(row["mesh_level"]) == level}
    assert len(v04) == len(PROFILES)
    rows = []
    for i,(rad,center,half) in enumerate(PROFILES):
        a = fine[i]
        norm = half * 32/35
        domain_value = v04[tuple(round(x*1e6,6) for x in (rad,center,half))]
        rows.append(dict(level=level,radius_um=rad*1e6,front_center_um=center*1e6,
                         front_half_width_um=half*1e6,continuous_q_domain_J_J_m2=domain_value,
                         discrete_geometry_derivative_J_m2=float(g[i]),
                         discrete_energy_derivative_J_per_m=float(-dU[i]),
                         mesh_front_weight_integral_m=float(lq[i]),
                         discrete_minus_domain_fraction=float(g[i]/domain_value-1),
                         analytical_wall_traction_Pa=0.,
                         raw_FE_direct_face_traction_rms_Pa=float(np.sqrt(a[5]/a[0])),
                         adjacent_element_averaged_traction_rms_Pa=float(np.sqrt(a[6]/a[0])),
                         raw_FE_direct_normal_traction_rms_Pa=float(np.sqrt(a[7]/a[0])),
                         raw_FE_direct_shear_traction_rms_Pa=float(np.sqrt(a[8]/a[0])),
                         raw_FE_face_traction_work_J_m2=float(a[1]/norm),
                         raw_FE_abs_face_traction_work_J_m2=float(a[2]/norm),
                         averaged_face_traction_work_J_m2=float(a[3]/norm),
                         face_order8_minus_order5_work_fraction_of_J=float((a[1]-coarse[i,1])/norm/domain_value)))
    return rows, {"raw_face_count":len(faces), "shared_front_segment_count":len(segments),
                  "segment_length_m_min_median_max":list(map(float,np.quantile(lengths,[0,.5,1]))),
                  "midside_coordinate_check_max_m":float(midside_error),
                  "weak_equilibrium":eq, "source_hashes_SHA256":trace.sources,
                  "native_input_sha256":sha(trace.path/"model.inp")}


def main():
    with SOURCE_DOMAIN.open(newline="", encoding="utf8") as stream:
        domain = list(csv.DictReader(stream))
    rows, details = [], {}
    for level,name in CASE.items():
        values, details[str(level)] = evaluate(level,name,domain)
        rows.extend(values)
        print("Audited level",level,flush=True)
    with SOURCE_AREA.open(newline="", encoding="utf8") as stream:
        ref = {int(r["mesh_level"]): float(r["negative_energy_derivative_J_m2"]) for r in csv.DictReader(stream)
               if np.isclose(float(r["advance_amplitude_m"]),2.5e-8,rtol=0,atol=1e-15)}
    matched_center = [r for r in rows if np.isclose(r["radius_um"],5.25) and
                      np.isclose(r["front_center_um"],0) and np.isclose(r["front_half_width_um"],25)]
    assert len(matched_center) == 2
    for r in matched_center:
        r["derivative_vs_25nm_finite_difference_fraction"] = r["discrete_geometry_derivative_J_m2"]/ref[r["level"]]-1
        assert abs(r["derivative_vs_25nm_finite_difference_fraction"]) < .001
    coarse, fine = [np.array([r["discrete_geometry_derivative_J_m2"] for r in rows if r["level"]==level])
                    for level in (0,1)]
    summary = {
        "stage": "G01_C01_M1 terminal fixed displacement",
        "scope": "Matched V02 native SOLID187 fields. Direct elastic stress and finite-element shape derivative. All geometry weights touch only epoxy. Crack-front results are weighted windows.",
        "mesh": details,
        "profiles": len(rows),
        "matched_coarse_fine_max_fraction_of_fine": float(np.max(abs(coarse/fine-1))),
        "matched_coarse_fine_median_fraction_of_fine": float(np.median(abs(coarse/fine-1))),
        "absolute_discrete_vs_continuous_q_max_fraction": float(max(abs(r["discrete_minus_domain_fraction"]) for r in rows)),
        "centre":matched_center,
        "source_domain_csv_sha256":sha(SOURCE_DOMAIN),
        "source_finite_difference_csv_sha256":sha(SOURCE_AREA),
    }
    columns = [name for name in rows[0] if name != "derivative_vs_25nm_finite_difference_fraction"]
    with (HERE/"G01_LOCAL_FRACTURE_DISTRIBUTION.csv").open("x",newline="",encoding="utf8") as f:
        writer = csv.DictWriter(f, fieldnames=columns, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)
    encoded = json.dumps(summary,indent=2)
    with (HERE/"G01_LOCAL_FRACTURE_DIAGNOSTICS.json").open("x",encoding="utf8") as f:
        f.write(encoded+"\n")
    print(encoded)


if __name__ == "__main__":
    main()
