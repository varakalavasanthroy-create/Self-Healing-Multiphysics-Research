"""Test spatial sampling of the saved G01 opening field on nested triangles."""

import json

from ansys.dpf import core as dpf
import numpy as np

from diagnose_projected_gap import child_interpolation
from read_refined_native import HERE, NATIVE_DIR, PLAN_NAME, TRI3, face_extrema, read_json, sha, source_geometry, tri6_shape


def exact_shape_inner_product():
    roots, weights = np.polynomial.legendre.leggauss(5)
    roots, weights = (roots+1)/2, weights/2
    x, eta = np.meshgrid(roots, roots, indexing="ij")
    area_weights = 2*(weights[:, None]*weights*(1-x)).ravel()
    y = (1-x)*eta
    x, y = x.ravel(), y.ravel()
    shape = tri6_shape(np.column_stack((1-x-y, x, y)))
    return np.einsum("pi,p,pj->ij", shape, area_weights, shape)


def main():
    plan = read_json(HERE / PLAN_NAME)
    readback = read_json(HERE / "REFINED_NATIVE_READBACK.json")
    rst = NATIVE_DIR / "G01_Mode_I_Matched_Refinement_files/dp0/SYS-1/MECH/file.rst"
    pins = {entry["path"]: entry["sha256"] for entry in readback["sources"]}
    expected = pins[rst.as_posix()]
    assert sha(rst) == expected
    ids, lower, upper, ties, _, areas = source_geometry(plan)
    onset = plan["law_C1_to_C5"][1]*plan["law_C1_to_C5"][4]
    server = dpf.start_local_server(
        ansys_path="C:/Program Files/ANSYS Inc/v261",
        config=dpf.AvailableServerConfigs.InProcessServer, as_global=False,
    )
    model = dpf.Model(str(rst), server=server)
    field = model.results.displacement.on_time_scoping([5]).eval()[0]
    u = np.full(max(upper.max(), np.max(field.scoping.ids))+1, np.nan)
    u[field.scoping.ids] = field.data[:, 1]
    for first, second in ties:
        if np.isnan(u[second]):
            u[second] = u[first]
    local = (u[upper]-u[lower])/onset
    exact = np.array([face_extrema(row)[1] for row in local])
    worst = np.argmax(exact)
    assert int(ids[worst]) == readback["states"][-1]["argmax_element"]

    shape = tri6_shape(TRI3)
    mass = exact_shape_inner_product()
    np.testing.assert_allclose(np.ones(6) @ mass @ np.ones(6), 1., atol=1e-14)
    assert np.linalg.eigvalsh(mass).min() > 0
    coupling = np.linalg.solve(mass, shape.T)
    point_values = local @ shape.T
    visible = np.linalg.solve(shape @ coupling, point_values.T).T @ coupling.T
    missed = local-visible
    np.testing.assert_allclose(missed @ shape.T, 0., atol=1e-13)
    np.testing.assert_allclose(np.einsum("fi,ij,fj->f", missed, mass, visible), 0., atol=1e-13)
    full_sq = np.einsum("fi,ij,fj->f", local, mass, local)
    miss_sq = np.einsum("fi,ij,fj->f", missed, mass, missed)
    children = child_interpolation()
    samples = []
    refined = local[:, None, :]
    for level in range(5):
        values = refined @ shape.T
        samples.append({
            "uniform_subdivision_level": level,
            "points_per_original_facet": int(values.shape[1]*values.shape[2]),
            "peak_sampled_opening_m": float(values.max()*onset),
            "peak_sampled_opening_in_exact_peak_facet_m": float(values[worst].max()*onset),
            "original_facets_with_any_sample_above_onset": int((values.max(axis=(1,2)) > 1).sum()),
        })
        if level < 4:
            refined = np.einsum("cnm,ftm->ftcn", children, refined).reshape(len(ids), -1, 6)
    result = {
        "status": "FIXED_DISPLACEMENT_QUADRATURE_SENSITIVITY_MEASURED",
        "method": "Registered native global normal displacement jump. Child quadrature samples on an unchanged saved polynomial. The decomposition is in the planar triangular L2 product and concerns the local sampling operator, not the assembled model stiffness.",
        "terminal_support_separation_m": 50e-9, "peak_facet_id": int(ids[worst]),
        "local_3_point_sampling_rank": int(np.linalg.matrix_rank(shape)), "local_TRI6_space_dimension": 6,
        "peak_facet_L2_norm_fraction_invisible_to_3_point_sampling": float(np.sqrt(miss_sq[worst]/full_sq[worst])),
        "full_plane_L2_norm_fraction_invisible_to_3_point_sampling": float(np.sqrt((areas @ miss_sq)/(areas @ full_sq))),
        "states": samples, "native_RST_sha256": expected,
        "no_new_equilibrium_solution": True, "no_physical_growth_admission": True,
    }
    with (HERE / "REFINED_QUADRATURE_SPATIAL_SENSITIVITY.json").open("x", encoding="utf8") as stream:
        json.dump(result, stream, indent=2, allow_nan=False)
        stream.write("\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
