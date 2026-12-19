"""Verify the precision-preserving readback without promoting downstream G01 gates."""

import argparse
from collections import Counter
import csv
from hashlib import file_digest
import json
from math import fsum
from pathlib import Path
import re

import numpy as np
from ansys.mapdl import reader
from scipy.integrate import quad
from scipy.optimize import brentq

from verify_fixture import preview


HERE = Path(__file__).resolve().parent
PLAN = HERE / "FROZEN_NATIVE_ACCEPTANCE.json"
BASE = HERE.with_name("v02") / "retry_inward"
SOURCE_PLAN = BASE / PLAN.name
MECH = Path("Sealed_Blind_Slit_files/dp0/SYS-1/MECH")


def digest(path):
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def read_table(path, integer_fields=()):
    with path.open(newline="", encoding="ascii") as stream:
        rows = list(csv.DictReader(stream))
    return {key: np.array([float(row[key]) for row in rows], dtype=np.float64)
            if key not in integer_fields else np.array([int(float(row[key])) for row in rows])
            for key in rows[0]}


def check_plan(plan):
    base = json.loads(SOURCE_PLAN.read_text())
    assert digest(SOURCE_PLAN) == plan["v03_change"]["v02_frozen_plan_sha256"]
    for key in ("fixture", "eos", "states", "limits", "gate_scope"):
        assert plan[key] == base[key], key
    for filename, sha in plan["hashes"].items():
        assert digest(HERE / filename) == sha
    density = f'MP,DENS,242,{plan["v03_change"]["density_kg_m3"]}'
    changed = (HERE / "SEALED_SLIT_COMMAND.inp").read_text().splitlines()
    original = (BASE / "SEALED_SLIT_COMMAND.inp").read_text().splitlines()
    assert changed.count(density) == 1
    assert [line for line in changed if line != density] == original


def closed_triangles(faces, nodes):
    directed = Counter()
    triangles = []
    lookup = {int(n): i for i, n in enumerate(nodes)}
    for a, b, c, d in faces:
        directed.update(((a, b), (b, c), (c, d), (d, a)))
        triangles.extend(((lookup[a], lookup[b], lookup[c]), (lookup[a], lookup[c], lookup[d])))
    assert len(directed) == 4 * len(faces)
    assert all(count == directed[(b, a)] == 1 for (a, b), count in directed.items())
    return np.asarray(triangles)


def tetra_terms(coords, triangles, origin):
    vertices = (coords - origin)[triangles]
    # The solver element follows inward face winding. Reverse its signed integral.
    return -np.einsum("ij,ij->i", vertices[:, 0], np.cross(vertices[:, 1], vertices[:, 2])) / 6.


def geometry_readback(plan, hdr, raw_path, rst_path):
    faces = plan["fixture"]["oriented_surface_face_nodes"]
    native = reader.read_binary(rst_path)
    fluid = [list(row[10:]) for row in native.mesh.elem if row[1] == 242]
    pressure_node = plan["fixture"]["hydrostatic_pressure_node"]
    # ANSYS stores unused higher-order edge nodes as four zero placeholders.
    assert all(len(row) == 9 and row[4:8] == [0, 0, 0, 0] for row in fluid)
    assert Counter(tuple(row[:4] + row[-1:]) for row in fluid) == Counter(tuple(row + [pressure_node]) for row in faces)
    assert np.allclose(native.time_values, hdr["time"], rtol=0, atol=1e-13)
    tab = read_table(raw_path, ("set", "node"))
    nodes = np.array(sorted({i for face in faces for i in face}))
    native_xyz = dict(zip(native.mesh.nnum, native.mesh.nodes))
    reference = np.array([native_xyz[i] for i in nodes])
    assert reference.dtype == np.float64
    coordinates = np.stack([tab[key] for key in ("x_m", "y_m", "z_m")], axis=-1)
    assert np.array_equal(tab["node"], np.tile(nodes, len(hdr["set"])))
    assert np.array_equal(tab["set"], np.repeat(hdr["set"], len(nodes)))
    assert np.isfinite(coordinates).all()
    positions = coordinates.reshape(len(hdr["set"]), len(nodes), 3)
    expected_displacements = np.zeros_like(positions)
    expected_displacements[:, np.isin(nodes, plan["fixture"]["tip_nodes"]), 1] = hdr["stroke_m"][:, None]
    np.testing.assert_allclose(positions - reference, expected_displacements, rtol=0, atol=1e-15)
    triangles = closed_triangles(faces, nodes)
    indices = {int(n): k for k, n in enumerate(nodes)}
    quad = positions[:, [[indices[n] for n in face] for face in faces], :]
    normals = np.cross(quad[:, :, 1] - quad[:, :, 0], quad[:, :, 2] - quad[:, :, 0])
    areas = np.linalg.norm(normals, axis=-1)
    assert np.min(areas) > 0.
    planarity = np.abs(np.einsum("sfi,sfi->sf", normals, quad[:, :, 3] - quad[:, :, 0])) / areas
    assert np.max(planarity) <= 1e-15, "Quadrilateral surface is no longer planar"
    origin = reference.mean(axis=0)
    terms0 = tetra_terms(reference, triangles, origin)
    v0 = fsum(terms0)
    assert v0 > 0
    changes = np.array([fsum(tetra_terms(xyz, triangles, origin) - terms0) for xyz in positions])
    return v0, changes, len(nodes), len(fluid)


def results(plan, replay=False):
    receipt = json.loads((HERE / "MECHANICAL_PRE_SOLVE_RECEIPT.json").read_text())
    assert digest(PLAN) == receipt["frozen_acceptance_sha256"]
    assert digest(HERE / "MECHANICAL_PREVIEW.dat") == receipt["sha256"]
    assert digest(HERE / "g01_guarded_workbench_solve.py") == receipt["guard_sha256"]
    assert "Mechanical completion state: Solved" in (HERE / "MECHANICAL_NATIVE_SOLVE.log").read_text()
    workdir = HERE / MECH
    raw = workdir / "sealed_slit_native.csv"
    geo_file = workdir / "sealed_slit_native_geometry.csv"
    rst = workdir / "file.rst"
    data = read_table(raw, ("set",))
    assert np.array_equal(data["set"], np.arange(1, plan["states"]["substeps"] + 1))
    volumes = data["volume_m3"]
    measured_mass = data["mass_kg"]
    v0, delta_geometric, nodes, faces = geometry_readback(plan, data, geo_file, rst)
    reference_volume = plan["fixture"]["reference_volume_m3"]
    area = plan["fixture"]["tip_dV_dStroke_m2"]
    limits = plan["limits"]
    p0 = plan["eos"]["absolute_reference_pressure_Pa"]
    gas = plan["eos"]["isothermal_initial_gas_volume_fraction"]
    bulk = plan["eos"]["liquid_bulk_modulus_Pa"]
    ds = data["stroke_m"]
    time = data["time"]
    ts, stroke = np.transpose(plan["states"]["stroke_path_time_nm"])
    np.testing.assert_allclose(ds, np.interp(time, ts, stroke) * 1e-9, atol=1e-15, rtol=0.)
    expected_delta = area * ds
    delta_scale = np.max(abs(expected_delta))
    assert np.all(v0 + delta_geometric > 0)
    pressure = data["pressure_gauge_pa"]
    reactions = data["tip_reaction_N"]
    initial_mass = reference_volume * plan["v03_change"]["density_kg_m3"]

    def eos_volume(p):
        return reference_volume * ((1 - gas) * np.expm1(-(p - p0) / bulk) - gas * (p - p0) / p)

    def eos(v):
        return brentq(lambda p: eos_volume(p) - v, 81325., 121325.) - p0

    pressure_ref = np.array([eos(v) for v in expected_delta])
    force_ref = -pressure_ref * area
    work_ref = np.array([-d * area * quad(lambda tau: eos(area * tau * d), 0., 1.)[0] for d in ds])
    work = np.cumsum(np.r_[0., (reactions[1:] + reactions[:-1]) * 0.5 * np.diff(ds)])
    log = workdir / "solve.out"
    error_matches = re.findall(r"NUMBER OF ERROR\s+MESSAGES ENCOUNTERED\s*=\s*(\d+)", log.read_text(errors="replace"), re.I)
    native_mass_positive = bool(np.isfinite(measured_mass).all() and min(measured_mass) > 0.)
    reported_mass_drift = float(np.max(abs(measured_mass / measured_mass[0] - 1.))) if native_mass_positive else None
    ulp = float(np.spacing(np.float32(measured_mass[0]))) if native_mass_positive else None
    total_volume_at_fixed_mass = reference_volume + eos_volume(p0 + pressure)
    mass_interpretation = float(np.max(abs((delta_geometric - eos_volume(p0 + pressure)) / total_volume_at_fixed_mass)))
    metrics = {
        "zero_flow_abs_max_kg_s": float(np.max(abs(data["mass_flow_kg_s"]))),
        "relative_native_mass_drift": reported_mass_drift,
        "reference_native_volume_relative_error": float(np.max(abs(data["volume0_m3"] / reference_volume - 1.))),
        "delta_volume_relative_error_vs_exact_max_abs_delta": float(np.max(abs(delta_geometric - expected_delta)) / delta_scale),
        "pressure_max_absolute_EOS_error_Pa": float(np.max(abs(pressure - pressure_ref))),
        "reaction_relative_max_error_vs_peak_gauge_force": float(np.max(abs(reactions - force_ref)) / np.max(abs(force_ref))),
        "work_branch_relative_error_vs_gauge_potential": float(np.max(abs(work - work_ref)) / np.max(work_ref)),
        "closed_cycle_work_relative_to_peak_gauge_potential": float(abs(work[-1]) / np.max(work_ref)),
        "max_native_solver_errors": max(map(int, error_matches)) if error_matches else None,
    }
    checks = {name: value is not None and value <= limits[name] for name, value in metrics.items()}
    checks.update({
        "native_has_project_archive": (HERE / "Sealed_Blind_Slit.wbpz").is_file(),
        "pressure_and_reaction_signs": bool(pressure[np.argmax(ds)] < 0 < pressure[np.argmin(ds)]
                                            and reactions[np.argmin(ds)] < 0 < reactions[np.argmax(ds)]),
        "observed_native_density_assignment": bool(native_mass_positive and np.isclose(
            measured_mass[0], initial_mass, atol=0, rtol=1e-6)),
        "unchanged_positive_aperture": bool(np.min(ds) + plan["fixture"]["initial_aperture_m"] > 0),
    })
    precision = {
        "geometry_initial_volume_m3": v0,
        "raw_TVOL_relative_increment_error": float(np.max(abs(volumes - reference_volume - expected_delta)) / delta_scale),
        "raw_TVOL_original_limit": limits["delta_volume_relative_error_vs_exact_max_abs_delta"],
        "raw_TVOL_float32_matches_geometry": int(np.sum(volumes.astype(np.float32) == (v0 + delta_geometric).astype(np.float32))),
        "reference_mass_kg_from_density_and_initial_volume": initial_mass,
        "initial_native_TMAS_kg": float(measured_mass[0]),
        "native_mass_float32_ULP_kg": ulp,
        "native_mass_float32_ULP_relative": ulp / measured_mass[0] if ulp is not None else None,
        "pressure_geometry_EOS_mass_equivalent_residual": mass_interpretation,
        "mass_precision_note": "Zero drift of native TMAS at reporting resolution. The independent EOS residual tests pressure-volume consistency at fixed nominal mass, not high-precision measurement of the native TMAS state.",
    }
    precision["mass_precision_resolves_frozen_tolerance"] = bool(
        ulp is not None and precision["native_mass_float32_ULP_relative"] <= limits["relative_native_mass_drift"])
    precision["raw_TVOL_unchanged_criterion_passes"] = precision["raw_TVOL_relative_increment_error"] <= precision["raw_TVOL_original_limit"]
    passed = all(checks.values())
    status = "FAIL_FIXED_TOPOLOGY" if not passed else (
        "PASS_FIXED_TOPOLOGY" if precision["mass_precision_resolves_frozen_tolerance"]
        else "FIXED_TOPOLOGY_GEOMETRY_PRESSURE_WORK_PASS_MASS_DRIFT_PRECISION_OPEN")
    paths = (PLAN, raw, geo_file, rst, log, HERE / "Sealed_Blind_Slit.wbpz", HERE / "MECHANICAL_NATIVE_SOLVE.log")
    result = {"status": status, "checks_at_available_reporting_precision": checks,
              "frozen_v02_limits_unchanged": limits, "metrics": metrics, "precision": precision,
              "saved_states": len(ds), "orientation_and_geometry": {"closed": True, "nodes": nodes, "faces": faces},
              "v02_preserved": True, "physical_G01_gate_promoted": False,
              "native_evidence": [{"path": path.relative_to(HERE).as_posix(), "bytes": path.stat().st_size,
                                  "sha256": digest(path)} for path in paths]}
    decision_path = HERE / "NATIVE_FIXED_TOPOLOGY_DECISION.json"
    table_path = HERE / "NATIVE_GEOMETRY_PRESSURE_MASS_WORK.csv"
    columns = ("time", "stroke_m", "deformed_geometry_delta_volume_m3", "reference_delta_volume_m3",
               "raw_TVOL_m3", "raw_TMAS_kg", "pressure_gauge_Pa", "reference_pressure_gauge_Pa",
               "native_tip_reaction_N", "reference_tip_reaction_N", "integrated_work_J", "reference_gauge_potential_J")
    samples = np.column_stack((time, ds, delta_geometric, expected_delta, volumes, measured_mass, pressure,
                               pressure_ref, reactions, force_ref, work, work_ref))
    if replay:
        assert json.loads(decision_path.read_text()) == result
        old = read_table(table_path)
        assert list(old) == list(columns)
        np.testing.assert_array_equal(np.column_stack([old[name] for name in columns]), samples)
    else:
        with decision_path.open("x", encoding="utf-8") as stream:
            json.dump(result, stream, indent=2, allow_nan=False)
            stream.write("\n")
        with table_path.open("x", encoding="utf-8", newline="") as stream:
            table = csv.writer(stream)
            table.writerow(columns)
            table.writerows(samples)
    print(json.dumps({"status": status, "metrics": metrics, "precision": precision}, indent=2))
    if not passed:
        raise SystemExit("Frozen available-data verification failed.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("preview", "results", "replay"))
    arguments = parser.parse_args()
    frozen = json.loads(PLAN.read_text())
    check_plan(frozen)
    if arguments.mode == "preview":
        preview(frozen)
    else:
        results(frozen, replay=arguments.mode == "replay")
