"""Fixed-field energy derivative on native tetrahedra after a virtual straight-front extension."""
import csv
import json

import numpy as np

from gap_local_j import CASE, BASE, HERE, STAGE, NATIVE_VOLUME_QUAD, Trace, field


def elastic_energy(vertices, material, displacement, original_sign):
    edge = np.swapaxes(vertices[:, 1:] - vertices[:, :1], 1, 2)
    determinant = np.linalg.det(edge)
    assert np.array_equal(np.sign(determinant), original_sign)
    inverse = np.linalg.inv(edge)
    gradients = np.concatenate([-inverse.sum(axis=1)[:, None, :], inverse], axis=1)
    energy = 0.
    for bary in NATIVE_VOLUME_QUAD:
        density = field(displacement, gradients, bary, 3.4e9*np.ones(len(material)),
                        .35*np.ones(len(material)))[2]
        energy += np.dot(density, abs(determinant)) / 24
    return float(energy), determinant


def areas(vertices):
    return np.linalg.norm(np.cross(vertices[:, 1] - vertices[:, 0],
                                   vertices[:, 2] - vertices[:, 0]), axis=1) / 2


def evaluate(level, entry):
    trace = Trace(BASE / entry, level)
    with np.load(STAGE / "meshes" / f"L{level}" / "mesh.npz") as mesh:
        c = mesh["tet"] - 1
        material = mesh["material"]
    xyz = trace.xyz
    radial = np.hypot(xyz[:, 0] - trace.front_x, xyz[:, 1]) / 5.25e-6
    axial = abs(xyz[:, 2]) / 25e-6
    q = np.clip(1 - radial, 0, None)**3 * (1 + 3*radial + 6*radial**2)
    q *= np.clip(1 - axial**2, 0, None)**3
    region = np.any(q[c[:, :4]] != 0, axis=1)
    assert np.all(material[region] == 1)
    c, material = c[region], material[region]
    vertices = xyz[c[:, :4]]
    edge = np.swapaxes(vertices[:, 1:] - vertices[:, :1], 1, 2)
    initial_det = np.linalg.det(edge)
    sign = np.sign(initial_det)
    displacement = trace.base_u[c]
    rows = []
    for advance in (.025e-6, .05e-6, .1e-6, .2e-6):
        result = []
        for step in (-advance, advance):
            altered = xyz.copy()
            altered[:, 0] += q * step
            energy, determinant = elastic_energy(altered[c[:, :4]], material, displacement, sign)
            physical_area = [float(areas(altered[side[:, :3]]).sum())
                             for side in (trace.hi_ids, trace.lo_ids)]
            assert abs(physical_area[0] - physical_area[1]) < 1e-19
            result.append((energy, physical_area[0], float((determinant / initial_det).min())))
        minus, plus = result
        delta_area = plus[1] - minus[1]
        assert delta_area > 0
        rows.append({"mesh_level": level, "advance_amplitude_m": advance,
                     "central_crack_area_difference_m2": delta_area,
                     "crack_area_difference_relative_to_continuous_q": delta_area / (2 * advance * 25e-6 * 32/35),
                     "fixed_field_elastic_energy_difference_J": plus[0] - minus[0],
                     "negative_energy_derivative_J_m2": (minus[0] - plus[0]) / delta_area,
                     "minimum_determinant_ratio": min(minus[2], plus[2]),
                     "epoxy_elements_with_moved_vertices": int(region.sum())})
    return rows


def main():
    rows = [row for level, entry in CASE.items() for row in evaluate(level, entry)]
    source = json.loads((HERE / "G01_LOCAL_DOMAIN_J.json").read_text())
    for row in rows:
        domain = next(x for x in source["z0_25um_profiles"]
                      if x["mesh_level"] == row["mesh_level"] and x["radial_support_um"] == 5.25)
        row["continuous_domain_j_J_m2"] = domain["J_order7_J_m2"]
        row["virtual_vs_domain_relative"] = (row["negative_energy_derivative_J_m2"]
                                              / row["continuous_domain_j_J_m2"] - 1)
    with (HERE / "G01_VIRTUAL_CRACK_AREA.csv").open("x", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    print(json.dumps(rows, indent=2))


if __name__ == "__main__":
    main()
