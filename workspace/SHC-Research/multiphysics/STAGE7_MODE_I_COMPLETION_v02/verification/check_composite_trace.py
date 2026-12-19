"""Independent polynomial, quadrature and virtual-work checks for composite TRI6 traces."""

import json
from pathlib import Path

import numpy as np
from scipy.linalg import eigh


HERE = Path(__file__).resolve().parent
PARENT_NODES = np.array([
    [1., 0., 0.], [0., 1., 0.], [0., 0., 1.],
    [.5, .5, 0.], [0., .5, .5], [.5, 0., .5],
])
GAUSS = np.array([[2/3, 1/6, 1/6], [1/6, 2/3, 1/6], [1/6, 1/6, 2/3]])
VERTICES = np.eye(3)


def shape(barycentric):
    vertex = barycentric * (2*barycentric-1)
    edge = 4*barycentric*barycentric[..., [1, 2, 0]]
    return np.concatenate((vertex, edge), axis=-1)


def children(triangles):
    a, b, c = triangles[:, 0], triangles[:, 1], triangles[:, 2]
    ab, bc, ca = (a+b)/2, (b+c)/2, (c+a)/2
    return np.stack((np.stack((a, ab, ca), axis=1), np.stack((ab, b, bc), axis=1),
                     np.stack((ca, bc, c), axis=1), np.stack((ab, bc, ca), axis=1)), axis=1).reshape(-1, 3, 3)


def exact_mass():
    x, weight = np.polynomial.legendre.leggauss(5)
    x, weight = (x+1)/2, weight/2
    first, second = np.meshgrid(x, x, indexing="ij")
    r, s = first.ravel(), ((1-first)*second).ravel()
    matrix = shape(np.column_stack((1-r-s, r, s)))
    weighted = 2*(np.outer(weight, weight)*(1-first)).ravel()
    return matrix.T @ (weighted[:, None]*matrix)


def main():
    np.testing.assert_array_equal(shape(PARENT_NODES), np.eye(6))
    mass = exact_mass()
    assert np.linalg.eigvalsh(mass).min() > 0
    np.testing.assert_allclose(mass.sum(), 1., atol=1e-14)
    triangles = VERTICES[None]
    rng = np.random.default_rng(91871)
    trial, virtual = rng.normal(size=(2, 6, 3))
    summary = []
    for level in range(4):
        physical_gauss = np.einsum("gn,fnk->fgk", GAUSS, triangles).reshape(-1, 3)
        operator = shape(physical_gauss)
        gram = operator.T @ operator/len(operator)
        eigenvalues = eigh(gram, mass, eigvals_only=True)
        rank = int(np.count_nonzero(eigenvalues > 1e-10))
        assert rank == (3 if level == 0 else 6)
        # Every child's quadratic nodal field is a restriction of the one
        # parent polynomial, so no side is given an independent displacement.
        child_nodes = np.einsum("gn,fnk->fgk", PARENT_NODES, triangles)
        transfer = shape(child_nodes)
        actual = np.einsum("gn,fnk->fgk", shape(GAUSS), transfer @ trial)
        expected = operator @ trial
        difference = float(np.max(np.abs(actual.reshape(-1, 3)-expected)))
        assert difference < 2e-14
        child_coordinates = transfer @ PARENT_NODES[:, 1:3]
        # Native geometry uses the same barycentric affine map.
        np.testing.assert_allclose(child_coordinates, child_nodes[..., 1:3], atol=1e-15)
        gradient = operator.T @ (expected/len(expected))
        analytic_virtual_work = np.sum(virtual*gradient)
        direct_virtual_work = np.sum((operator@virtual)*expected)/len(expected)
        np.testing.assert_allclose(analytic_virtual_work, direct_virtual_work, atol=1e-14)
        # Each auxiliary DOF has a unique unit coefficient before all parent
        # terms. This manufactured scalar CE block must have full row rank.
        one_child = transfer[0]
        constraint = np.column_stack((-one_child, np.eye(6)))
        assert np.linalg.matrix_rank(constraint) == 6
        residual = constraint @ np.r_[trial[:, 0], one_child@trial[:, 0]]
        assert np.max(abs(residual)) < 1e-14
        summary.append({
            "uniform_subdivision_level": level, "child_triangles": len(triangles),
            "integration_points": len(operator), "local_trace_rank": rank,
            "generalized_Gram_eigenvalues_vs_exact_L2_mass": eigenvalues.tolist(),
            "max_relative_Gram_energy_operator_error": float(np.max(abs(eigenvalues-1))),
            "polynomial_reproduction_max_abs_error": difference,
            "virtual_work_difference": float(analytic_virtual_work-direct_virtual_work),
            "scaled_CE_example_singular_values": np.linalg.svd(constraint, compute_uv=False).tolist(),
        })
        triangles = children(triangles)
    errors = [item["max_relative_Gram_energy_operator_error"] for item in summary]
    assert errors[1] < errors[0] and errors[2] < errors[1] and errors[3] < errors[2]
    data = {
        "status": "PASS_INDEPENDENT_COMPOSITE_TRACE_ALGEBRA",
        "scope": "Dimensionless scalar normal-trace quadrature on one reference triangle. Exact parent polynomial restriction, positive composite sampling rank and virtual work are verified. This does not qualify assembled finite-element stability, damage evolution or material calibration.",
        "native_CP_requirement": "Every degree in a CE must be free of coupled CP membership. Substitute existing rim primaries and convert the original rim CP relations to equivalent CE before assembling child interpolation constraints.",
        "levels": summary,
    }
    destination = HERE / "COMPOSITE_TRACE_ALGEBRA.json"
    with destination.open("x", encoding="utf8") as stream:
        json.dump(data, stream, indent=2, allow_nan=False)
        stream.write("\n")
    print(json.dumps(data, indent=2))


if __name__ == "__main__":
    main()
