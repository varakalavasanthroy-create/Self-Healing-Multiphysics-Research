
"""Read G01 PMMA bulk and interface demands from the previously verified native fields."""
import argparse
import csv
import hashlib
import json
from pathlib import Path
import sys

import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import spsolve

HERE = Path(__file__).resolve().parent
V09 = HERE.with_name("WORKBENCH_MULTIPHYSICS_CAMPAIGN_v09")
V08 = HERE.with_name("WORKBENCH_MULTIPHYSICS_CAMPAIGN_v08")
V05 = HERE.with_name("WORKBENCH_MULTIPHYSICS_CAMPAIGN_v05")
sys.path[:0] = [str(V09), str(V08), str(V05)]
from g01_l2_local_fracture import STAGE, TET10_FACES, field, file_record, gradients_and_volume, read_basis
from g01_local_diagnostics import EDGE_ORDER, VOLUME_RULE, shape_grad, tri_quadrature
from g01_partial_fill_basis_v09 import pressure_at


def load_json(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def require_source(path, pins):
    assert digest(path) == pins[path.relative_to(HERE.parents[1]).as_posix()]


def nodal_forces(xyz, connectivity, material, displacement, pmma):
    force = np.zeros((2, *xyz.shape))
    energies = np.zeros(2)
    raw_volume = np.zeros(2)
    midside_error = np.zeros(2)
    shell_stress, shell_strain, shell_weights = [], [], []
    for group, (E, nu) in enumerate(((3.4e9, .35), pmma)):
        subset = connectivity[material == group + 1]
        for i in range(0, len(subset), 10000):
            block = subset[i:i + 10000]
            positions = xyz[block]
            corners = positions[:, :4]
            mid = np.stack([(corners[:, a] + corners[:, b])/2 for a, b in EDGE_ORDER], axis=1)
            midside_error[group] = max(midside_error[group], np.max(np.abs(mid - positions[:, 4:])))
            grad, volume = gradients_and_volume(corners)
            assert np.all(volume > 0.) and np.isfinite(grad).all()
            raw_volume[group] += volume.sum()
            u = displacement[block]
            modulus, poisson = np.full(len(block), E), np.full(len(block), nu)
            node_force = np.zeros_like(u)
            for bary in VOLUME_RULE:
                du, stress, density = field(u, grad, bary, modulus, poisson)
                weight = volume/4.
                node_force += np.einsum("eij,eaj,e->eai", stress, shape_grad(grad, bary), weight)
                energies[group] += weight @ density
                if group:
                    shell_stress.append(np.linalg.eigvalsh(stress)[:, -1])
                    shell_strain.append(np.linalg.eigvalsh((du+du.transpose(0,2,1))/2.)[:, -1])
                    shell_weights.append(weight)
            np.add.at(force[group], block.ravel(), node_force.reshape(-1, 3))
    assert np.max(midside_error) < 3e-16
    return (force, energies, raw_volume, np.concatenate(shell_stress),
            np.concatenate(shell_strain), np.concatenate(shell_weights))


def match_faces(conn, material, cavity_faces):
    # Corners identify topology, and full faces verify quadratic node correspondence.
    shell_ids = np.flatnonzero(material == 2)
    shell = {}
    for local in TET10_FACES:
        for elt, face in zip(shell_ids, conn[shell_ids][:, local]):
            key = tuple(sorted(face[:3]))
            shell.setdefault(key, []).append((elt, face))
    boundary = {key: group[0] for key, group in shell.items() if len(group) == 1}
    assert all(len(group) <= 2 for group in shell.values())
    fluid = {tuple(sorted(face[:3])): face for face in cavity_faces}
    assert set(fluid) <= set(boundary)
    inner = [(ep, f) for key, (ep, f) in boundary.items() if key in fluid]
    for _, f in inner:
        assert set(f) == set(fluid[tuple(sorted(f[:3]))])
    outside = {key: group for key, group in boundary.items() if key not in fluid}
    epoxy = {}
    matrix_ids = np.flatnonzero(material == 1)
    for local in TET10_FACES:
        for elt, face in zip(matrix_ids, conn[matrix_ids][:, local]):
            key = tuple(sorted(face[:3]))
            if key in outside:
                assert key not in epoxy
                epoxy[key] = (elt, face)
    assert outside.keys() == epoxy.keys()
    pairs = []
    for key, (elt, face) in outside.items():
        peer, peer_face = epoxy[key]
        assert set(face) == set(peer_face)
        pairs.append((elt, face, peer))
    return pairs, inner


def surface(xyz, conn, pair):
    elem, face = pair
    p = xyz[face[:, :3]]
    changes = p[:, 1:] - p[:, :1]
    normals = np.cross(changes[:, 0], changes[:, 1])
    da = np.linalg.norm(normals, axis=1)
    direction = p.mean(axis=1) - xyz[conn[elem, :4]].mean(axis=1)
    normals *= np.sign(np.einsum("ei,ei->e", normals, direction))[:, None]/da[:, None]
    assert np.all(da > 0.) and np.all(np.einsum("ei,ei->e", normals, direction) > 0.)
    return p, normals, da / 2.


def side_values(xyz, conn, u, elements, face):
    local = conn[elements]
    compare = local[:, :4, None] == face[:, None, :3]
    assert compare.sum(axis=1).min() == compare.sum(axis=1).max() == 1
    local_corner = np.argmax(compare, axis=1)
    grad, _ = gradients_and_volume(xyz[local[:, :4]])
    return local_corner, grad, u[local]


def traction(side, bary, normal, properties):
    indices, grad, u = side
    tet_coords = np.zeros((len(indices), 4))
    tet_coords[np.arange(len(indices))[:, None], indices] = bary
    E, nu = (np.full(len(indices), v) for v in properties)
    _, sigma, _ = field(u, grad, tet_coords, E, nu)
    return np.einsum("eij,ej->ei", sigma, normal)


def normalized(a, axis=1):
    return np.linalg.norm(a, axis=axis)


def weighted_quantile(values, weights, prob):
    order = np.argsort(values)
    return float(np.interp(prob*weights.sum(), np.cumsum(weights[order]), values[order]))


def round_norm(value):
    return list(map(float, value))


def rms(v, w):
    return float(np.sqrt(np.dot(w, normalized(v)**2)/w.sum()))


def stress_summary(v, w):
    return {"max": float(v.max()), "p95": weighted_quantile(v, w, .95),
            "p99": weighted_quantile(v, w, .99), "mean": float(w@v/w.sum())}


def nodal_shape(bary):
    a, b, c = bary
    return np.array([a*(2*a-1), b*(2*b-1), c*(2*c-1), 4*a*b, 4*b*c, 4*c*a])


def audit(xyz, conn, mat, u, cavity_faces, cavity_b, gauge, *, pmma=(3.12e9, .37)):
    pairs, inner = match_faces(conn, mat, cavity_faces)
    shell, faces, matrix = (np.array(values) for values in zip(*pairs))
    interface_ids, inverse = np.unique(faces, return_inverse=True)
    indices = inverse.reshape(faces.shape)
    fluid_shell, fluid_faces = (np.array(values) for values in zip(*inner))
    assert not np.intersect1d(interface_ids, fluid_faces).size
    assert len(inner) == len(cavity_faces)
    xyz_face, n, area = surface(xyz, conn, (shell, faces))
    _, m, inner_area = surface(xyz, conn, (fluid_shell, fluid_faces))
    fo, energies, volumes, stress, strain, weight = nodal_forces(xyz, conn, mat, u, pmma)
    shell_forces = fo[1, interface_ids]
    matrix_forces = fo[0, interface_ids]
    inner_nodes = np.unique(fluid_faces)
    assert np.all(cavity_b[np.setdiff1d(np.arange(len(xyz)), inner_nodes)] == 0.)
    reference_forces = gauge*cavity_b[inner_nodes]
    inner_weak_error = normalized(fo[1, inner_nodes] - reference_forces, axis=None)/normalized(reference_forces, axis=None)
    bond_weak_error = normalized(shell_forces + matrix_forces, axis=None)/normalized(shell_forces, axis=None)
    assert max(inner_weak_error, bond_weak_error) < .015
    shell_surface = side_values(xyz, conn, u, shell, faces)
    matrix_surface = side_values(xyz, conn, u, matrix, faces)
    liquid_surface = side_values(xyz, conn, u, fluid_shell, fluid_faces)
    quadrature = tuple(tri_quadrature(3))
    shape = np.stack([nodal_shape(bary) for bary, _ in quadrature])
    mass = sum(w*np.outer(b, b) for b, (_, w) in zip(shape, quadrature))
    row = np.broadcast_to(indices[:, :, None], (len(faces), 6, 6)).ravel()
    col = np.broadcast_to(indices[:, None, :], (len(faces), 6, 6)).ravel()
    projector = coo_matrix(((area[:, None, None]*mass).ravel(), (row, col)),
                           shape=(len(interface_ids),)*2).tocsc()
    equilibrated = spsolve(projector, (shell_forces-matrix_forces)/2.)
    assert np.linalg.norm(projector@equilibrated-(shell_forces-matrix_forces)/2.)/np.linalg.norm(shell_forces) < 1e-11
    shell_tractions, epoxy, projected, tp, wi, wo = [], [], [], [], [], []
    for b, (bary, w) in zip(shape, quadrature):
        shell_tractions.append(traction(shell_surface, bary, n, pmma))
        epoxy.append(traction(matrix_surface, bary, n, (3.4e9,.35)))
        projected.append(np.einsum("a,eai->ei", b, equilibrated[indices]))
        tp.append(traction(liquid_surface, bary, m, pmma))
        wi.append(w*inner_area)
        wo.append(w*area)
    wall_shell, wall_epoxy, wall_projected, liq = (
        np.concatenate(values) for values in (shell_tractions, epoxy, projected, tp)
    )
    w_o, w_i = np.concatenate(wo), np.concatenate(wi)
    n_repeat, m_repeat = np.tile(n, (len(quadrature), 1)), np.tile(m, (len(quadrature), 1))
    # Both sides use the same normal, pointing from PMMA towards epoxy.
    tt = np.einsum("ei,ei->e", wall_projected, n_repeat)
    ts = normalized(wall_projected - tt[:, None]*n_repeat)
    inner_error = liq + gauge*m_repeat
    stats = {
        "bonded_face_count": len(faces), "bonded_node_count": len(interface_ids),
        "total_bonded_area_m2": float(area.sum()), "cavity_face_count": len(inner),
        "total_cavity_area_m2": float(inner_area.sum()),
        "PMMA_volume_m3": float(volumes[1]), "stored_PMMA_energy_J": float(energies[1]),
        "reconstructed_total_solid_energy_J": float(energies.sum()), "PMMA_gauss_principal_stress_Pa": stress_summary(stress, weight),
        "PMMA_gauss_principal_strain": stress_summary(strain, weight),
        "mean_weak_interface_nodal_force_mismatch_relative": float(bond_weak_error),
        "weak_cavity_nodal_force_mismatch_relative": float(inner_weak_error),
        "outer_raw_stress_traction_side_mismatch_RMS_Pa": rms(wall_shell-wall_epoxy, w_o),
        "outer_raw_Pmma_traction_RMS_Pa": rms(wall_shell,w_o),
        "outer_raw_epoxy_traction_RMS_Pa": rms(wall_epoxy,w_o),
        "inner_raw_traction_residual_RMS_Pa": rms(inner_error,w_i),
        "nominal_liquid_traction_absolute_Pa": abs(gauge),
        "outer_projected_tensile_normal_Pa": stress_summary(np.maximum(tt, 0), w_o),
        "outer_projected_signed_normal_Pa_min": float(tt.min()),
        "outer_projected_shear_Pa": stress_summary(ts, w_o),
        "raw_integrated_shell_external_force_N": round_norm(w_o@wall_shell+w_i@liq),
        "projected_integrated_shell_external_force_N": round_norm(w_o@wall_projected+w_i@(-gauge*m_repeat)),
    }
    tnormal_face = np.average(tt.reshape(len(quadrature), -1), axis=0,
                              weights=[w for _,w in quadrature])
    tshear_face = np.average(ts.reshape(len(quadrature), -1), axis=0,
                             weights=[w for _,w in quadrature])
    point_distance = xyz_face.mean(axis=1)
    # Qualification quantities remain the signed geometry and regional averages.
    return stats, np.column_stack([point_distance, n, area, tnormal_face, tshear_face])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-prefix", required=True)
    args = parser.parse_args()
    pins = {x["path"]: x["sha256"] for x in load_json(V09/"NATIVE_MANIFEST.json")["files"]}
    assert (V09/"G01_PARTIAL_FILL_BASIS_RESULTS.json").exists()
    evidence = load_json(V09/"G01_PARTIAL_FILL_BASIS_RESULTS.json")
    native = load_json(V09/"MECHANICAL_V09_READBACK.json")
    u_native = V09/"G01_V09_NATIVE_SOLID_U50.npz"
    require_source(u_native, pins)
    # These values tie the independently reconstructed stresses to the native model's verified assignments.
    deck = V09/"MECHANICAL_V09_PREVIEW.dat"
    require_source(deck,pins)
    deck_text = deck.read_text(encoding="utf-8")
    assert all(key in deck_text.upper() for key in ("MP,EX,2,3120000000", "MP,NUXY,2,0.37"))
    results = []
    for mesh_level in range(3):
        mesh = STAGE/"meshes"/f"L{mesh_level}"/"mesh.npz"
        sol = STAGE/"condensed_results"/f"L{mesh_level}_A01"/"solution.npz"
        require_source(mesh,pins)
        require_source(sol,pins)
        with np.load(mesh) as f, np.load(sol) as x:
            xyz, conn, material = f["xyz"], f["tet"]-1, f["material"]
            b, v0, fluid_faces = f["cavity_b"], float(f["volume_core"]), f["cavity_faces"]-1
            if mesh_level == 0:
                with np.load(u_native) as record:
                    np.testing.assert_array_equal(record["ids"], np.arange(1,len(xyz)+1))
                    u = record["displacement_m"]
                gauge = native["states"][-1]["native_HDSP_Pa"]
                records = [file_record(u_native), file_record(deck)]
                field_type = "V09_DIRECT_NATIVE_WORKBENCH_50NM"
            else:
                mh = digest(mesh)
                d, dr, _, _, _, _ = read_basis(mesh_level, "displacement", mh, len(xyz), x)
                p, pr, _, _, bp, _ = read_basis(mesh_level, "pressure", mh, len(xyz), x)
                hg = pressure_at(5., np.sum(b*d)/v0, np.sum(b*p)/(v0*bp))[0]
                gauge = hg - 101325.
                u = 5.*d+gauge*p/bp
                records = list(dr.values()) + list(pr.values())+[file_record(sol)]
                field_type = "ARCHIVED_NATIVE_SOLID_BASES_WITH_CONDITIONAL_CAVITY_CLOSURE"
            s, table = audit(xyz,conn,material,u,fluid_faces,b,gauge)
            row = {"mesh_level":mesh_level, "field_type":field_type, "pressure_gauge_Pa":gauge,
                   **s, "source_records":[file_record(mesh),*records]}
            if mesh_level == 0:
                row["terminal_native_solid_energy_relative_mismatch"] = abs(s["reconstructed_total_solid_energy_J"]/native["states"][-1]["solid_elastic_energy_J"]-1.)
                assert row["terminal_native_solid_energy_relative_mismatch"] < 1e-4
            results.append(row)
            with (HERE/f"{args.output_prefix}_L{mesh_level}_FACETS.csv").open("x",newline="",encoding="utf-8") as output:
                writer=csv.writer(output)
                writer.writerow(("x_m","y_m","z_m","nx","ny","nz","area_m2",
                                 "projected_normal_traction_face_average_Pa","projected_shear_traction_face_average_Pa"))
                writer.writerows(table)
            print(f"L{mesh_level}: {len(table)} conformal outer faces, equilibrium mismatch {s['mean_weak_interface_nodal_force_mismatch_relative']:.3e}, "
                  f"PMMA max Gauss tensile stress {s['PMMA_gauss_principal_stress_Pa']['max']:.6g} Pa",flush=True)
    report={"condition":"Same G01_C01_M1 epoxy–PMMA composite at 50 nm. V09 conditional 100 ppm isothermal core retained, rather than extrapolating loading.",
            "elastic_Pmma_E_Pa":3.12e9,"elastic_Pmma_nu":.37,
            "interpretation":"Independent displacement-based shell field recovery. Shared-node interface force continuity checks the actual bonded numerical model. Neither a bonded interface nor a continuous traction projection calibrates separation strength or predicts a through-wall crack.",
            "coordinate_frame":"Interface normals point from PMMA into epoxy; positive normal traction is tensile.",
            "representation":"One-sided quadrature stresses, exact weak force assembly for straight-sided TET10 linear elasticity, conservative face mass projection of balanced interface forces.",
            "meshes":results}
    with (HERE/f"{args.output_prefix}.json").open("x",encoding="utf-8") as output:
        json.dump(report,output,indent=2,allow_nan=False)
        output.write("\n")


if __name__=="__main__":
    main()
