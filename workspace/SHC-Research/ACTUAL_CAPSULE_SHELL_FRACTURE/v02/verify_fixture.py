"""Validate the Workbench preview or evaluate the native sealed-slit solution."""

import argparse
import csv
import hashlib
import json
from pathlib import Path
import re

import numpy as np
from scipy.integrate import quad
from scipy.optimize import brentq


HERE = Path(__file__).resolve().parent
PLAN = HERE / "FROZEN_NATIVE_ACCEPTANCE.json"


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write_exclusive(path, data):
    with (HERE / path).open("x", encoding="utf8") as stream:
        json.dump(data, stream, indent=2)
        stream.write("\n")


def semantic_records(raw):
    return [line.split("!")[0].strip().lower() for line in raw.splitlines()
            if line.strip() and not line.strip().startswith("!")]


def preview(plan):
    native = HERE / "MECHANICAL_PREVIEW.dat"
    text = native.read_text(encoding="ascii", errors="replace")
    for name, expected in plan["hashes"].items():
        assert digest(HERE / name) == expected
    lines = semantic_records(text)
    for src in ("SEALED_SLIT_COMMAND.inp", "SEALED_SLIT_READBACK.inp"):
        snippet = semantic_records((HERE / src).read_text())
        start = lines.index(snippet[0], lines.index(snippet[1])-1) if src.endswith("READBACK.inp") else next(
            i for i in range(len(lines)-4) if lines[i:i+5] == snippet[:5])
        assert lines[start:start+len(snippet)] == snippet, src
    native_fluid_faces = [list(map(int, m)) for m in re.findall(r"(?m)^e,(\d+),(\d+),(\d+),(\d+),$", "\n".join(lines))]
    assert native_fluid_faces == plan["fixture"]["oriented_surface_face_nodes"]
    assert lines.count("emore,121") == 18
    assert not any(re.match(r"^(dm?d,121|f,121|ealive\b|ekill\b|modopt\b)", line) for line in lines)
    assert lines.count("tb,fluid,242,1,81,pvdata") == 1
    assert lines.count("solve") == 1
    guard = HERE / "g01_guarded_workbench_solve.py"
    campaign = HERE.parent if HERE.name == "retry_inward" else HERE
    inherited = campaign.with_name("v01") / "05_cohesive_verification/solve_inter204_mechanical.py"
    assert guard.read_bytes() == inherited.read_bytes()
    write_exclusive("MECHANICAL_PRE_SOLVE_RECEIPT.json",
                    {"status": "PASS", "sha256": digest(native), "frozen_acceptance_sha256": digest(PLAN),
                     "guard_sha256": digest(guard), "hsfld242_faces": len(native_fluid_faces),
                     "topology": "closed oriented quadrilateral mesh with one pressure node",
                     "scope": "finite initially open blind slit, no changed topology"})


def results(plan):
    receipt = json.loads((HERE / "MECHANICAL_PRE_SOLVE_RECEIPT.json").read_text())
    assert digest(PLAN) == receipt["frozen_acceptance_sha256"]
    assert digest(HERE / "MECHANICAL_PREVIEW.dat") == receipt["sha256"]
    assert digest(HERE / "g01_guarded_workbench_solve.py") == receipt["guard_sha256"]
    workdir = HERE / "Sealed_Blind_Slit_files/dp0/SYS-1/MECH"
    raw = workdir / "sealed_slit_native.csv"
    if not raw.exists():
        candidates = list((HERE / "Sealed_Blind_Slit_files").rglob(raw.name))
        assert len(candidates) == 1
        raw = candidates[0]
        workdir = raw.parent
    with raw.open(newline="", encoding="ascii") as file:
        values = list(csv.DictReader(file))
    data = {k.strip(): np.array([float(v[k]) for v in values]) for k in values[0]}
    limits = plan["limits"]
    v0 = plan["fixture"]["reference_volume_m3"]
    area = plan["fixture"]["tip_dV_dStroke_m2"]
    p0 = plan["eos"]["absolute_reference_pressure_Pa"]
    gas = plan["eos"]["isothermal_initial_gas_volume_fraction"]
    bulk = plan["eos"]["liquid_bulk_modulus_Pa"]
    ts, stroke = np.transpose(plan["states"]["stroke_path_time_nm"])
    ds = data["stroke_m"]
    np.testing.assert_allclose(ds, np.interp(data["time"], ts, stroke)*1e-9, atol=1e-15, rtol=0.)
    nv = data["volume_m3"]
    volume_change = area*ds
    dv = nv-v0
    p_native = data["pressure_gauge_pa"]
    reactions = data["tip_reaction_N"]

    def eos_volume(p):
        return v0*((1-gas)*np.expm1(-(p-p0)/bulk) - gas*(p-p0)/p)

    def eos(v):
        return brentq(lambda p: eos_volume(p)-v, 81325., 121325.) - p0

    p_expected = np.array([eos(v) for v in volume_change])
    analytic_force = -p_expected*area
    def expected_potential(displacement):
        return -displacement*area*quad(lambda tau: eos(area*tau*displacement), 0.,1.)[0]

    work = np.cumsum(np.r_[0., (reactions[1:]+reactions[:-1])*0.5*np.diff(ds)])
    expected_work = np.array([expected_potential(u) for u in ds])
    mass = data["mass_kg"]
    assert np.isfinite(data["time"]).all() and len(ds) > 1
    assert np.max(abs(p_expected)) > 0. and np.max(abs(analytic_force)) > 0.
    measures = {
        "zero_flow_abs_max_kg_s": float(np.max(abs(data["mass_flow_kg_s"]))),
        "relative_native_mass_drift": float(np.max(abs(mass/mass[0]-1.))) if mass[0] > 0 else float("inf"),
        "reference_native_volume_relative_error": float(np.max(abs(data["volume0_m3"]/v0-1))),
        "delta_volume_relative_error_vs_exact_max_abs_delta": float(np.max(abs(dv-volume_change))/np.max(abs(volume_change))),
        "pressure_max_absolute_EOS_error_Pa": float(np.max(abs(p_native-p_expected))),
        "reaction_relative_max_error_vs_peak_gauge_force": float(np.max(abs(reactions-analytic_force))/np.max(abs(analytic_force))),
        "work_branch_relative_error_vs_gauge_potential": float(np.max(abs(work-expected_work))/np.max(expected_work)),
        "closed_cycle_work_relative_to_peak_gauge_potential": float(abs(work[-1])/np.max(expected_work)),
    }
    errors = workdir / "solve.out"
    markers = re.findall(r"NUMBER OF ERROR\s+MESSAGES ENCOUNTERED\s*=\s*(\d+)", errors.read_text(errors="replace"), re.I)
    measures["max_native_solver_errors"] = max(map(int, markers)) if markers else float("inf")
    checks = {name: value <= limits[name] for name, value in measures.items()}
    imax, imin = np.argmax(ds), np.argmin(ds)
    checks.update({"all_native_substeps": len(ds) == plan["states"]["substeps"],
                   "pressure_and_reaction_signs": bool(p_native[imax] < 0 < p_native[imin] and
                                                         reactions[imin] < 0 < reactions[imax]),
                   "no_topology_change": bool(np.all(plan["fixture"]["initial_aperture_m"]+ds > 0)),
                   "native_has_project_archive": (HERE / "Sealed_Blind_Slit.wbpz").is_file()})
    records = [{"time": float(time), "tip_stroke_m": float(d), "native_pressure_gauge_Pa": float(p),
                "reference_gauge_pressure_Pa": float(pe), "native_reaction_N": float(f), "reference_reaction_N": float(fe),
                "native_cavity_volume_m3": float(v), "reference_cavity_volume_m3": float(v0+de),
                "native_absolute_pressure_Pa": float(p0+p), "integrated_native_reaction_work_J": float(w),
                "reference_gauge_potential_J": float(we)} for time,d,p,pe,f,fe,v,de,w,we in
               zip(data["time"], ds, p_native, p_expected, reactions, analytic_force, nv, volume_change, work, expected_work)]
    with (HERE / "NATIVE_CAVITY_PRESSURE_WORK_COMPARISON.csv").open("x", newline="", encoding="utf8") as file:
        writer = csv.DictWriter(file, fieldnames=list(records[0]))
        writer.writeheader()
        writer.writerows(records)
    write_exclusive("NATIVE_CAVITY_VERIFICATION.json", {"status": "PASS_FIXED_TOPOLOGY" if all(checks.values())
                    else "FAILED_FIXED_TOPOLOGY", "scope": plan["gate_scope"],
                    "metrics": {key: val if np.isfinite(val) else None for key, val in measures.items()}, "checks": checks,
                    "opening_endpoint": records[imax], "closing_endpoint": records[imin],
                    "native_results": {str(path.relative_to(HERE)): digest(path) for path in
                                       (raw, errors, workdir / "file.rst")}, "physical_G01_gate_promoted": False})
    if not all(checks.values()):
        raise SystemExit("Native criteria failed. See NATIVE_CAVITY_VERIFICATION.json.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("preview", "results"))
    args = parser.parse_args()
    (preview if args.mode == "preview" else results)(json.loads(PLAN.read_text()))
