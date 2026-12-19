"""Verify a sealed cavity plus finite accessible blind slit on the G01 mesh."""

from collections import defaultdict, deque
import hashlib
import json
from pathlib import Path
import sys

import numpy as np
from scipy.integrate import quad
from scipy.optimize import brentq


HERE = Path(__file__).resolve().parent
BASE = HERE.parent
ROOT = BASE.parents[1]
MESH = BASE / "07_mesh"
V11 = ROOT / "multiphysics/WORKBENCH_MULTIPHYSICS_CAMPAIGN_v11"
sys.path.insert(0, str(MESH))
from check_hydraulic_connectivity import face_edges

# The mesh is in SI, but planar quadrature uses micrometres for numerical scale.
X_STOP_UM = -89.1
Z_HALF_UM = 8.0
INNER_RADIUS_UM = 88.2
GAP_AMPLITUDE_M = 20e-9


def sha256(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def shape(x, z):
    return (x-X_STOP_UM)/(-INNER_RADIUS_UM-X_STOP_UM) * (1 - (z/Z_HALF_UM)**2)


def constraints(point):
    x, z = np.moveaxis(point, -1, 0)
    return np.stack((x-X_STOP_UM, z+Z_HALF_UM, Z_HALF_UM-z), axis=-1)


def clip_triangle(points):
    polygon = list(points)
    for axis in range(3):
        old, polygon = polygon, []
        for left, right in zip(old, old[1:]+old[:1]):
            a, b = constraints(left)[axis], constraints(right)[axis]
            if a >= 0:
                polygon.append(left)
            if (a < 0) != (b < 0):
                polygon.append(left + (right-left)*(a/(a-b)))
    return np.asarray(polygon)


def positive_edge_interval(points):
    left, right = constraints(points)
    if (np.maximum(left, right) <= 0).any():
        return False
    lower, upper = 0., 1.
    for a, b in zip(left, right):
        if a < 0:
            lower = max(lower, a/(a-b))
        if b < 0:
            upper = min(upper, a/(a-b))
    return upper-lower > 1e-12


def cubic_tri_integral(points):
    # Four-point symmetric rule is exact for the degree-three aperture shape.
    d1, d2 = points[1:] - points[0]
    area = abs(d1[0]*d2[1] - d1[1]*d2[0])/2
    gauss = np.array([[1/3, 1/3, 1/3], [.6, .2, .2], [.2, .6, .2], [.2, .2, .6]]) @ points
    return area, float(area*np.dot(np.array([-27, 25, 25, 25])/48, shape(*gauss.T)))


def native_mesh_integral(level):
    source = MESH / level / "G01_SOLID_MESH.npz"
    source_hash = sha256(source)
    manifest = json.loads((source.parent / "MESH_VERIFICATION.json").read_text(encoding="utf8"))
    assert source_hash == manifest["SI_npz_sha256"]
    with np.load(source) as data:
        xyz = data["xyz"]*1e6
        shell = data["shell_cohesive_tri6"]-1
        cavity = data["cavity_tri6"]-1
        matrix = data["matrix_cohesive_tri6"]-1
    assert (abs(xyz[shell, 1]) < 1e-9).all()
    face_mids = (xyz[shell[:, :3]] + xyz[shell[:, [1, 2, 0]]])/2
    assert np.max(abs(face_mids - xyz[shell[:, 3:]])) < 1e-8
    xz = xyz[:, [0, 2]]
    candidate = np.nonzero(np.all(np.max(constraints(xz[shell[:, :3]]), axis=1)>0, axis=1))[0]
    integrals = {}
    edge_owners = defaultdict(list)
    for face_id in candidate:
        nodes = shell[face_id]
        polygon = clip_triangle(xz[nodes[:3]])
        integrations = [cubic_tri_integral(polygon[[0, i, i+1]]) for i in range(1, len(polygon)-1)]
        if not integrations:
            continue
        area, weighted_area = np.sum(integrations, axis=0)
        if weighted_area <= 1e-15:
            continue
        integrals[face_id] = (area, weighted_area)
        for edge in face_edges(nodes):
            if positive_edge_interval(xz[list(edge[:2])]):
                edge_owners[edge].append(face_id)
    touching_liquid = {owner for face in cavity for edge in face_edges(face) for owner in edge_owners.get(edge, ())}
    touching_matrix = {owner for face in matrix for edge in face_edges(face) for owner in edge_owners.get(edge, ())}
    assert touching_liquid
    assert not touching_matrix
    graph = defaultdict(set)
    for neighbors in edge_owners.values():
        if len(neighbors) == 2:
            left, right = neighbors
            graph[left].add(right)
            graph[right].add(left)
    reached = set(touching_liquid)
    queue = deque(touching_liquid)
    while queue:
        for neighbor in graph[queue.popleft()] - reached:
            reached.add(neighbor)
            queue.append(neighbor)
    area, weighted_area = np.sum([integrals[i] for i in sorted(reached)], axis=0)
    assert 0 < weighted_area < area < manifest["prospective_shell_TRI6_area_um2"]
    return {"mesh": level, "source_mesh_sha256": source_hash,
            "reachable_open_faces": len(reached), "mesh_faces_with_nonzero_manufactured_opening": len(integrals),
            "cavity_entrance_faces": len(touching_liquid), "reaches_outer_PMMA_epoxy_edge": False,
            "accessible_geometric_area_um2": float(area), "gap_weighted_area_um2": float(weighted_area),
            "accessible_slit_volume_m3": float(weighted_area*1e-12*GAP_AMPLITUDE_M)}


def source_eos():
    trace_path = V11 / "MATERIAL_FRACTURE_TRACEABILITY.json"
    trace = json.loads(trace_path.read_text(encoding="utf8"))
    fill = trace["liquid_core_evidence"]
    p0, gas = (fill[key] for key in ("conditional_model_initial_pressure_Pa", "conditional_model_gas_volume_fraction"))
    bulk = trace["retained_model_assignments"]["core_compressibility_bulk_modulus_Pa"]
    v10_plan = V11.with_name("WORKBENCH_MULTIPHYSICS_CAMPAIGN_v10") / "FULL_NEWTON_RETRY/MECHANICAL_V10_PLAN.json"
    inherited = json.loads(v10_plan.read_text(encoding="utf8"))
    assert (p0, gas, bulk) == tuple(inherited[key] for key in ("absolute_initial_pressure_Pa",
                                    "conditional_initial_gas_volume_fraction", "retained_liquid_bulk_modulus_Pa"))
    inp_path = V11 / "G01_COHESIVE_WORKBENCH/g01_v11_cz_reference.inp"
    eos_path = V11 / "read_g01_cohesive_native.py"
    table = [row.strip().split(",") for row in inp_path.read_text(encoding="ascii").splitlines() if row.startswith("TBPT,,")]
    volume = float(next(row[3] for row in table if float(row[2]) == p0))
    eos_source = eos_path.read_text(encoding="utf8")
    assert "gas*np.expm1(np.log(p0/p))" in eos_source
    return p0, gas, bulk, volume, {str(p.relative_to(ROOT)): sha256(p) for p in (trace_path, inp_path, eos_path, v10_plan)}


def pressure_work(delta_volume, p0, gas, bulk, baseline):
    def volume_change(pressure):
        return baseline*((1-gas)*np.expm1(-(pressure-p0)/bulk) - gas*(pressure-p0)/pressure)

    def compliance(pressure):
        return baseline*((1-gas)*np.exp(-(pressure-p0)/bulk)/bulk + gas*p0/pressure**2)

    def pressure(volume):
        return brentq(lambda p: volume_change(p)-volume, p0/2, p0, xtol=1e-9)

    end = pressure(delta_volume)
    absolute_work = quad(lambda p: p*compliance(p), end, p0, epsabs=1e-23)[0]
    reference_potential = quad(lambda p: (p0-p)*compliance(p), end, p0, epsabs=1e-23)[0]
    absolute_by_volume = quad(lambda t: pressure(delta_volume*t), 0., 1.)[0]*delta_volume
    potential_by_volume = quad(lambda t: p0-pressure(delta_volume*t), 0., 1.)[0]*delta_volume
    assert abs(absolute_work/absolute_by_volume-1.) < 1e-10
    assert abs(reference_potential/potential_by_volume-1.) < 1e-8
    assert abs((absolute_work+reference_potential)/(p0*delta_volume)-1.) < 1e-10
    assert abs(volume_change(end)/delta_volume-1.) < 1e-10
    return {"conditional_absolute_pressure_Pa": end, "pressure_increment_Pa": end-p0,
            "absolute_fluid_expansion_work_J": absolute_work,
            "positive_gauge_reference_potential_J": reference_potential,
            "absolute_work_relative_difference_two_integrations": abs(absolute_work/absolute_by_volume-1.),
            "gauge_potential_relative_difference_two_integrations": abs(reference_potential/potential_by_volume-1.)}


def main():
    out = HERE / "MANUFACTURED_ACCESSIBLE_SLIT_EOS.json"
    assert not out.exists()
    assert np.allclose(cubic_tri_integral(np.array([[-89.1, 0.], [-88.2, 0.], [-89.1, 8.]])),
                       [3.6, 1.08], rtol=0, atol=1e-12)
    p0, gas, bulk, baseline, sources = source_eos()
    exact_integral = quad(lambda z: (np.sqrt(INNER_RADIUS_UM**2-z*z)+X_STOP_UM)**2 *
                          (1.-(z/Z_HALF_UM)**2)/(2*(-INNER_RADIUS_UM-X_STOP_UM)), -Z_HALF_UM, Z_HALF_UM)[0]
    volumes = [native_mesh_integral(level) for level in ("coarse", "medium", "fine")]
    for result in volumes:
        result["relative_slit_volume_error_vs_analytic_circular_boundary"] = abs(result["gap_weighted_area_um2"]/exact_integral-1.)
        result.update(pressure_work(result["accessible_slit_volume_m3"], p0, gas, bulk, baseline))
    discrepancies = [result["relative_slit_volume_error_vs_analytic_circular_boundary"] for result in volumes]
    assert discrepancies[0] > discrepancies[1] > discrepancies[2] and discrepancies[0] < .005
    report = {"status": "MANUFACTURED_BLIND_SLIT_VOLUME_AND_PRESSURE_WORK_VERIFIED",
              "geometry": {"stop_x_um": X_STOP_UM, "absolute_z_max_um": Z_HALF_UM,
                           "maximum_prescribed_opening_m": GAP_AMPLITUDE_M,
                           "analytical_accessible_slit_volume_m3": exact_integral*GAP_AMPLITUDE_M*1e-12},
              "reference_eos": {"absolute_pressure_Pa": p0, "isothermal_gas_initial_volume_fraction": gas,
                                "liquid_bulk_modulus_Pa": bulk, "reference_control_volume_m3": baseline},
              "reference_evidence_sha256": sources, "results": volumes,
              "native_or_physical_admission": "NONE",
              "scope": "Manufactured finite blind slit filled by assumption and connected only to the cavity. "
                       "Fixed reservoir wall and closed mass, uniform pressure, isothermal phase-volume law. "
                       "No evidence that any actual PMMA seam opens, fills or retains uniform pressure. "
                       "No pressure-loading performance or native cavity implementation was tested."}
    with out.open("x", encoding="utf8") as stream:
        json.dump(report, stream, indent=2)
        stream.write("\n")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
