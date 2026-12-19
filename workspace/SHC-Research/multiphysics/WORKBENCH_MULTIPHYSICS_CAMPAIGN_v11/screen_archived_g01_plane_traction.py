"""Project saved V10 native fixed-crack stresses onto the V11 candidate cohesive strip."""

import json

import numpy as np

from audit_g01_cohesive_topology import HERE, load_model
from prepare_g01_cohesive_workbench import digest

V10 = HERE.with_name("WORKBENCH_MULTIPHYSICS_CAMPAIGN_v10")
EDGES = np.array([[0, 1], [1, 2], [2, 0], [0, 3], [1, 3], [2, 3]])
FACE_POINTS = np.array([[2/3,1/6,1/6], [1/6,2/3,1/6], [1/6,1/6,2/3]])


def prepare(xyz, conn, facets, element_ids):
    local = conn[element_ids]
    p = xyz[local[:, :4]]
    jac = np.swapaxes(p[:, 1:] - p[:, :1], 1, 2)
    gradients = np.linalg.inv(jac)
    g = np.concatenate((-gradients.sum(axis=1, keepdims=True), gradients), axis=1)
    mask = local[:, :4, None] == facets[:, None, :3]
    assert np.all(mask.sum(axis=1) == 1)
    points = np.einsum("nij,qj->nqi", mask, FACE_POINTS)
    assert np.allclose(points.sum(axis=2), 1)
    linear = (4*points[:, :, :, None] - 1) * g[:, None, :, :]
    i, j = EDGES.T
    edges = 4 * (points[:, :, i, None] * g[:, None, j, :] + points[:, :, j, None] * g[:, None, i, :])
    return local, np.concatenate((linear, edges), axis=2)


def stress(geometry, u, elastic, nu):
    nodes, derivative = geometry
    gradients = np.einsum("nki,nqkj->nqij", u[nodes], derivative)
    strain = (gradients + gradients.swapaxes(-1, -2)) / 2
    mu = elastic/(2*(1+nu))
    lam = elastic*nu/((1+nu)*(1-2*nu))
    traction = 2*mu*strain[:, :, :, 1]
    traction[:, :, 1] += lam*np.trace(strain, axis1=-2, axis2=-1)
    return traction


def main():
    from ansys.dpf import core as dpf

    native = json.loads((V10 / "G01_PMMA_SHELL_SENSITIVITY.json").read_text(encoding="utf8"))
    rst_pin, = [file for file in native["native_files"] if file["path"].endswith("/file.rst")]
    rst = V10 / rst_pin["path"]
    assert digest(rst) == rst_pin["sha256"]
    matlab = HERE / "MATLAB_V11_FRACTURE_SCREEN.json"
    material = json.loads(matlab.read_text(encoding="utf8"))
    topology = HERE / "G01_COHESIVE_FACETS.csv"
    table = np.loadtxt(topology, delimiter=",", skiprows=1)
    xyz, mat, conn = load_model()
    negative, positive = table[:, 1].astype(int), table[:, 2].astype(int)
    assert np.all(mat[negative] == 1) and np.all(mat[positive] == 1)
    area = table[:, 3]
    faces = table[:, 4:10].astype(int)
    geom = [prepare(xyz, conn, faces, elements) for elements in (negative, positive)]
    # A unit strain field checks the projection direction and exact quadratic gradient.
    e, nu = (material[key] for key in ("nominal_matrix_E_Pa", "nominal_matrix_nu"))
    lam = e*nu/((1+nu)*(1-2*nu))
    trial = np.zeros_like(xyz)
    trial[:, 1] = 1e-3*xyz[:, 1]
    for side in geom:
        check = stress(side, trial, e, nu)
        assert np.max(abs(check[:, :, [0,2]])) < 1e-7
        np.testing.assert_allclose(check[:, :, 1], 1e-3*(lam+e/(1+nu)), rtol=2e-13)

    server = dpf.start_local_server(ansys_path="C:/Program Files/ANSYS Inc/v261",
        config=dpf.AvailableServerConfigs.InProcessServer, as_global=False)
    model = dpf.Model(str(rst), server=server)
    strength = material["cohesive_law"]["sigma_n_Pa"]
    kn = material["cohesive_law"]["normal_stiffness_Pa_per_m"]
    report = []
    for row in native["states"]:
        result = model.results.displacement.on_time_scoping([int(row["set"])]).eval()[0]
        ids = np.asarray(result.scoping.ids)
        use = (ids > 0) & (ids < len(xyz))
        assert len(set(ids[use])) == len(xyz) - 1
        u = np.zeros_like(xyz)
        u[ids[use]] = np.asarray(result.data)[use]
        a, b = [stress(side, u, e, nu) for side in geom]
        combined = (a+b)/2
        signed_y = combined[:, :, 1]
        normal = np.maximum(signed_y, 0)
        shear = np.linalg.norm(combined[:, :, [0,2]], axis=-1)
        peak = max(a[:, :, 1].max(), b[:, :, 1].max())
        normal_rms_jump = np.sqrt(np.dot(area, np.mean((a[:, :, 1]-b[:, :, 1])**2, axis=1))/area.sum())
        report.append({
            "native_set": int(row["set"]), "support_separation_m": row["support_separation_m"],
            "normal_tension_peak_one_side_Pa": float(peak),
            "normal_tension_to_conditional_peak_law": float(peak/strength),
            "one_sided_normal_jump_RMS_Pa": float(normal_rms_jump),
            "signed_average_plane_normal_Pa": float(area @ signed_y.mean(axis=1)/area.sum()),
            "signed_normal_mean_force_on_plane_N": float(area @ signed_y.mean(axis=1)),
            "peak_average_shear_Pa": float(shear.max()),
            "nominal_predamage_opening_peak_from_averaged_fixed_crack_stress_m": float(normal.max()/kn),
        })
    out = {
        "scope": "V10 saved bound fixed-crack displacement gradients evaluated independently at three TRI6 facet samples on both V11 prospective plane faces. Sampling recovers neither physical cohesive response nor a pointwise upper bound.",
        "evaluated_facet_count": len(faces),
        "frozen_native_reference": rst_pin,
        "law_sha256": digest(matlab),
        "facets_sha256": digest(topology),
        "analytical_affine_normal_traction_check": True,
        "states": report,
    }
    with (HERE / "G01_ARCHIVED_TRACTION_ON_PROSPECTIVE_PLANE.json").open("x", encoding="utf8") as stream:
        json.dump(out, stream, indent=2)
        stream.write("\n")
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
