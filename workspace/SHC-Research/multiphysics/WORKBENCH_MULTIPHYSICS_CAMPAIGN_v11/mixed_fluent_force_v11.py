"""Read native two-dimensional CFF triangles and quadrilaterals on identical force regions."""

import csv
from pathlib import Path
import sys

import h5py
import numpy as np
from scipy.spatial import cKDTree

HERE = Path(__file__).resolve().parent
V09_FORCE = HERE.with_name("WORKBENCH_MULTIPHYSICS_CAMPAIGN_v09") / "FLUENT_FORCE_BALANCE"
sys.path.insert(0, str(V09_FORCE))
from fluent_force_balance import (CASES, DT, GRADIENT_SCOPE, NATIVE_SCOPE, dataset, face_sum, lin_grad,
                                 native_data, regional_stats, build as previous_build)


def polygon_geometry(xyz, connectivity, owner, neighbor, n):
    faces = xyz[connectivity]
    midpoint = faces.mean(axis=1)
    degree = np.bincount(owner, minlength=n) + np.bincount(neighbor, minlength=n)
    assert np.all(np.isin(degree, [3, 4]))
    witness = np.zeros((n, 2))
    np.add.at(witness, owner, midpoint)
    np.add.at(witness, neighbor, midpoint[:len(neighbor)])
    witness /= degree[:, None]
    difference = faces[:, 1] - faces[:, 0]
    area_vector = np.column_stack((difference[:, 1], -difference[:, 0]))
    oriented = np.einsum("ij,ij->i", area_vector, midpoint - witness[owner])
    assert np.all(oriented != 0)
    area_vector *= np.sign(oriented)[:, None]
    area = np.zeros(n)
    moments = np.zeros((n, 2))
    for cells, edges, mid, normals in (
        (owner, faces, midpoint, area_vector),
        (neighbor, faces[:len(neighbor)], midpoint[:len(neighbor)], -area_vector[:len(neighbor)]),
    ):
        subarea = 0.5 * np.einsum("ij,ij->i", normals, mid - witness[cells])
        assert np.all(subarea > 0)
        subcenter = (edges[:, 0] + edges[:, 1] + witness[cells]) / 3
        np.add.at(area, cells, subarea)
        np.add.at(moments, cells, subarea[:, None] * subcenter)
    assert np.all(area > 0)
    centers = moments / area[:, None]
    assert np.max(np.abs(face_sum(area_vector, owner, neighbor, n))) < 1e-16
    return centers, area, area_vector, midpoint, degree


def mesh_data(stem):
    with h5py.File(str(stem) + ".cas.h5", "r") as hdf:
        mesh = hdf["meshes/1"]
        xyz = mesh["nodes/coords/1"][:]
        assert xyz.shape[1] == 2
        assert np.all(mesh["faces/nodes/1/nnodes"][:] == 2)
        conn = mesh["faces/nodes/1/nodes"][:].reshape(-1, 2).astype(int) - 1
        owner = dataset(mesh["faces/c0/1"], len(conn)).astype(int) - 1
        inner = mesh["faces/c1/1"]
        neighbor = dataset(inner, len(inner)).astype(int) - 1
        topology = mesh["cells/zoneTopology"]
        assert int(topology["minId"][0]) == 1
        n = int(topology["maxId"][0])
        faces = mesh["faces/zoneTopology"]
        names = faces["name"][0].decode().strip(";").split(";")
        zones = {name: (int(a) - 1, int(b)) for name, a, b in
                 zip(names, faces["minId"][:], faces["maxId"][:])}
        assert zones["interior"] == (0, len(neighbor))
    return owner, neighbor, zones, polygon_geometry(xyz, conn, owner, neighbor, n)


def build(stem, snapshot):
    c0, c1, zones, (xy, area, normal, mid, degrees) = mesh_data(stem)
    n = len(xy)
    fields = native_data(stem, n, len(normal))
    with np.load(snapshot) as sample:
        distance, order = cKDTree(sample["xy_m"]).query(xy)
        assert float(distance.max()) < 1e-15 and len(np.unique(order)) == n
        assert np.array_equal(fields["pressure"], sample["pressure_Pa"][order])
        assert np.array_equal(fields["alpha"], sample["alpha"][order])
        assert np.allclose(area, sample["volume_per_depth_m2"][order], rtol=1e-9, atol=1e-20)
        curvature = sample["phase2_SV_VOF_CURVATURE"][order]
        native_velocity = sample["velocity_m_s"][order]
    velocity = np.column_stack((fields["ux"], fields["uy"]))
    assert np.allclose(velocity, native_velocity, rtol=1e-12, atol=1e-14)
    pressure_force = face_sum(-normal * fields["pressure_face"][:, None], c0, c1, n) / area[:, None]
    net_force = pressure_force + fields["body_force"]
    momentum = (fields["density"][:, None] * velocity -
                fields["density_m1"][:, None] * np.column_stack((fields["ux_m1"], fields["uy_m1"]))) / DT
    transported = velocity[c0].copy()
    transported[:len(c1)] = (transported[:len(c1)] + velocity[c1]) / 2
    convection = face_sum(-fields["mix_flux"][:, None] * transported, c0, c1, n) / area[:, None]
    assert np.max(abs(fields["mix_flux"] - fields["gas_flux"] - fields["liq_flux"])) < 1e-11
    data = dict(xy_m=xy, area_m2=area, alpha=fields["alpha"], pressure_Pa=fields["pressure"],
                velocity_m_s=velocity, native_body_force=fields["body_force"], native_curvature_m_inv=curvature,
                pressure_gauss_N_m3=pressure_force, pressure_LS_N_m3=-lin_grad(xy, c0, c1, fields["pressure"]),
                vof_LS_m_inv=lin_grad(xy, c0, c1, fields["alpha"]), net_capillary_pressure_N_m3=net_force,
                momentum_accumulation_N_m3=momentum, momentum_convective_estimate_N_m3=convection,
                remainder_without_viscous_N_m3=net_force - momentum - convection)
    mask = (fields["alpha"] > .01) & (fields["alpha"] < .99) & (xy[:, 0] > -147e-6) & (xy[:, 0] < -91e-6)
    wall = abs(xy[:, 1]) > 8.5e-6
    left = xy[:, 0] < -117.5e-6
    regions = {name: mask & subregion for name, subregion in {
        "wall": wall, "interior": ~wall, "left_wall": left & wall, "right_wall": ~left & wall,
        "left_interior": left & ~wall, "right_interior": ~left & ~wall,
    }.items()}
    stats = regional_stats(data, regions)
    report = dict(cells=n, triangles=int((degrees == 3).sum()), quadrilaterals=int((degrees == 4).sum()),
                  centroid_registration_max_m=float(distance.max()), momentum_pressure_provenance=GRADIENT_SCOPE,
                  body_force_provenance=NATIVE_SCOPE, regions=stats)
    return data, report, regions, mid, fields["pressure_face"], zones


def verify_triangle_baseline():
    ref = CASES["V07_TWO"]
    old, old_report, _ = previous_build(ref / "endpoint", ref / "endpoint.npz")
    new, new_report, *_ = build(ref / "endpoint", ref / "endpoint.npz")
    for name in ("xy_m", "area_m2"):
        absolute_bound = 1e-18 if name == "xy_m" else 1e-24
        assert np.allclose(old[name], new[name], rtol=1e-12, atol=absolute_bound), name
    for name in ("left_wall", "right_wall", "interior"):
        for field in ("pressure_body_imbalance_ratio", "net_capillary_pressure_N_m3_rms"):
            assert np.isclose(old_report["regions"][name][field], new_report["regions"][name][field], rtol=1e-12)
    return new_report


def verify_polygon_operator():
    # A lower trapezoid topped by a triangle tests the mixed shared-face orientation.
    xyz = np.array([[0., 0.], [3., 0.], [2., 2.], [0., 2.], [1., 3.]])
    conn = np.array([[2, 3], [1, 0], [1, 2], [3, 0], [4, 2], [3, 4]])
    owner = np.array([0, 0, 0, 0, 1, 1])
    neighbor = np.array([1])
    xy, area, normals, midpoint, degree = polygon_geometry(xyz, conn, owner, neighbor, 2)
    assert np.array_equal(degree, [4, 3])
    assert np.allclose(area, [5., 1.], atol=1e-14)
    assert np.allclose(xy, [[19/15, 14/15], [1, 7/3]], atol=1e-14)
    gradient = np.array([2., -5.])
    face_values = 999. + midpoint @ gradient
    pressure_grad = face_sum(normals * face_values[:, None], owner, neighbor, 2) / area[:, None]
    assert np.allclose(pressure_grad, gradient, rtol=1e-12, atol=1e-12)


def export(folder, result):
    data, _, masks, faces, pressures, zones = result
    np.savez_compressed(folder / "MIXED_CELL_FORCE_FIELDS.npz", **data,
                        **{f"mask_{name}": selection for name, selection in masks.items()})
    with (folder / "NATIVE_WALL_FACE_PRESSURE.csv").open("x", newline="", encoding="utf8") as stream:
        out = csv.writer(stream)
        out.writerow(["fluent_face_id", "x_m", "y_m", "native_gauge_pressure_Pa"])
        a, b = zones["solid_wall"]
        out.writerows([i + 1, *faces[i], pressures[i]] for i in range(a, b))


if __name__ == "__main__":
    verify_polygon_operator()
    reference = verify_triangle_baseline()
    print("PASS mixed shared-face orientation and exact affine pressure gradient.")
    print(f"PASS V07 force diagnostic regression for {reference['cells']} triangular cells.")
