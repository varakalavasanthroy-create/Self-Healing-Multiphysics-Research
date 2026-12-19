"""Qualify only the native pure-opening INTER204 specimen against the prescribed law."""
from argparse import ArgumentParser
from pathlib import Path
import csv
import hashlib
import json
import re

import numpy as np

HERE = Path(__file__).resolve().parent
DEFAULT = HERE / "INTER204_VERIFICATION_02"


def hash_file(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def write_json(path, data):
    with path.open("x", encoding="utf8") as stream:
        json.dump(data, stream, indent=2, allow_nan=False)
        stream.write("\n")


def get_plan(folder):
    plan = json.loads((folder / "INTER204_VERIFICATION_PLAN.json").read_text(encoding="utf8"))
    for name, expected in plan["hashes"].items():
        assert hash_file(folder / name) == expected, name
    return plan


def blocks(deck, label):
    for start, line in enumerate(deck):
        if line.upper().startswith(label + ","):
            end = next(i for i in range(start + 2, len(deck)) if deck[i].strip().startswith(("-1", "N,UNBL")))
            yield deck[start:end]


def preflight(folder):
    plan = get_plan(folder)
    file = folder / "MECHANICAL_PREVIEW.dat"
    deck = file.read_text(encoding="ascii").splitlines()
    nblock, = blocks(deck, "NBLOCK")
    assert nblock[1].lower() == "(1i9,3e20.9e3)"
    node_ids = [int(line[:9]) for line in nblock[2:]]
    coords = np.array([[float(row[pos:pos + 20]) for pos in (9, 29, 49)] for row in nblock[2:]])
    assert node_ids == list(range(1, 21)), node_ids
    element_records = []
    for eblock in blocks(deck, "EBLOCK"):
        assert "COMPACT" in eblock[0].upper() and eblock[1] == "(21i9)" and len(eblock) == 3
        element_records.append(eblock[2].rstrip())
    serialized_tets = np.array([[int(row[pos:pos + 9]) for pos in range(0, len(row), 9)]
                                for row in element_records])
    assert serialized_tets.shape == (2, 11)
    assert serialized_tets[:, 0].tolist() == [1, 2]
    assert set(serialized_tets[:, 1:].ravel()) == set(node_ids)
    for face, opposite in (([1, 2, 3], [11, 13, 12]), ([5, 6, 7], [17, 16, 15])):
        assert np.array_equal(coords[np.array(face) - 1], coords[np.array(opposite) - 1])
    for row in serialized_tets:
        points = coords[row[1:5] - 1]
        assert np.linalg.det((points[1:, :] - points[0, :]).T) > 0
    a, b, c = coords[[0, 1, 2]]
    normal = np.cross(b - a, c - a)
    assert normal[1] > 0 and np.count_nonzero(normal) == 1
    assert np.isclose(np.linalg.norm(normal) / 2, plan["interface_area_m2"], rtol=1e-13, atol=0)
    canonical = "".join("\n" + re.sub(r"\s", "", line.split("!")[0]).upper() for line in deck)
    for witness in ("ET,90,INTER204", "TB,CZM,90,,,BILI", "EN,3,1,2,3,3,11,13,12,12",
                    "EMORE,5,6,3,7,17,16,12,15", "NSUBST,40,40,40", "D,1,UY,0",
                    "D,20,UY,%V11OPEN%", "D,20,UX,0", "NLGEOM,OFF"):
        assert "\n" + witness in canonical, witness
    for node in range(1, 21):
        assert "\nD," + str(node) + ",UY," + ("0" if node <= 10 else "%V11OPEN%") in canonical
        assert "\nD," + str(node) + ",UZ,0" in canonical
    for match in re.finditer(r"\nTBDATA,1,([^\n]+)", canonical):
        data = match[1].split(",")
        if len(data) == 5 and np.isclose(float(data[0]), plan["conditional_normal_traction_Pa"]):
            expected_end = plan["final_opening_m"]
            assert abs(float(data[1]) / expected_end - 1) < 1e-12
            assert float(data[2]) == -plan["conditional_normal_traction_Pa"]
            assert abs(float(data[3]) / expected_end - 1) < 1e-12
            assert abs(float(data[4]) / plan["initial_to_final_opening_ratio"] - 1) < 1e-12
            break
    else:
        raise AssertionError("Missing pinned law constants in Mechanical preview")
    for property_name, expected in (("EX", plan["matrix_E_Pa"]), ("NUXY", plan["matrix_nu"])):
        match = re.search(r"\nMP," + property_name + r",1,([^,\n]+)", canonical)
        assert match and np.isclose(float(match[1]), expected), property_name
    assert canonical.count("\nSOLVE") == 1
    out = {"status": "PASS", "sha256": hash_file(file), "elements_quadratic_SOLID187": 2, "nodes": 20,
           "calibrated_material_prediction": False, "expected_added_cohesive_elements": 1,
           "initial_interface_is_triangular_and_coincident": True, "capsule_stage_admission": False}
    write_json(folder / "MECHANICAL_PRE_SOLVE_RECEIPT.json", out)
    print(json.dumps(out, indent=2))


def force_curve(opening, peak, delta_peak, delta_end):
    history = np.maximum.accumulate(opening)
    if np.any(opening < -1e-19):
        raise ValueError("Compression is outside the tensile constitutive specimen.")
    virgin = np.maximum(0, np.minimum(history / delta_peak, (delta_end - history) / (delta_end - delta_peak)))
    return peak * virgin * np.divide(opening, history, out=np.zeros_like(opening), where=history > 0)


def plot_response(folder, opening, force, expected_force, area, times, peak_opening, peak_force):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, (response, timeline) = plt.subplots(1, 2, figsize=(10, 4.2), layout="constrained")
    response.plot(opening * 1e6, expected_force / area * 1e-6, color="#4b5868",
                  linewidth=1.7, label="Analytical law")
    response.plot(opening * 1e6, force / area * 1e-6, linestyle="none", marker="o",
                  color="#137a75", markersize=3, label="Native reaction / area")
    response.set(xlabel="Opening (µm)", ylabel="Normal traction (MPa)", title="Pure-opening law")
    response.legend(frameon=False)
    traction = force[1:] / area * 1e-6
    timeline.plot(times, traction, linewidth=1.6, color="#137a75")
    timeline.axvspan(.55, .75, facecolor="#dbc79a", alpha=.4, label="Unload and reload")
    law_stiffness = peak_force / peak_opening
    damage = 1 - np.divide(force[1:], law_stiffness * opening[1:],
                           out=np.ones_like(traction), where=opening[1:] > 0)
    inferred = timeline.twinx()
    inferred.plot(times, damage, color="#ad6036", linestyle=":", linewidth=1.4)
    inferred.set_ylabel("Damage inferred from unloading stiffness", color="#ad6036")
    timeline.set(xlabel="Load schedule coordinate", ylabel="Normal traction (MPa)", title="Native response history")
    timeline.legend(frameon=False, loc="upper right")
    for axis in (response, timeline):
        axis.grid(alpha=.2)
    fig.savefig(folder / "INTER204_NATIVE_TRACTION_SEPARATION.png", dpi=180)
    plt.close(fig)


def analysis(folder):
    from ansys.mapdl import reader

    plan = get_plan(folder)
    total = plan["native_substeps"]
    limits = plan["frozen_verification"]
    work = folder / "INTER204_Mode_I_Verification_files/dp0/SYS-1/MECH"
    rst, = work.glob("*.rst")
    solve_text = (work / "solve.out").read_text(errors="replace")
    success = [log for log in folder.glob("MECHANICAL_NATIVE_SOLVE*.log")
               if "Mechanical completion state: Solved" in log.read_text()]
    assert len(success) == 1
    assert "*** ERROR ***" not in solve_text
    result = reader.read_binary(rst)
    assert [90, 204] in result.mesh.ekey.tolist()
    assert set(result.mesh.enum) == {1, 2, 3}
    times = result.time_values
    assert len(times) == total == limits["expected_complete_substeps"]
    dt = 1 / total
    assert np.allclose(times, np.arange(1, total + 1) * dt, rtol=0, atol=1e-8)
    knots = np.asarray(plan["native_load_knots_time_s_and_opening_m"])
    target = np.interp(times, knots[:, 0], knots[:, 1])
    force_n = []
    gap_m = []
    balance_n = []
    tangent_n = []
    nonuniform_m = []
    for i in range(total):
        displacement_nodes, u = result.nodal_solution(i)
        displacement = dict(zip(displacement_nodes.tolist(), u))
        gaps = np.array([displacement[top][1] - displacement[bot][1] for bot, top in
                         zip([1, 2, 3, 5, 6, 7], [11, 13, 12, 17, 16, 15])])
        assert np.isfinite(gaps).all()
        gap_m.append(gaps.mean())
        nonuniform_m.append(np.ptp(gaps))
        RF, nodes, dof = result.nodal_reaction_forces(i)
        Ftop = RF[(nodes >= 11) & (dof == 2)].sum()
        Fbottom = RF[(nodes <= 10) & (dof == 2)].sum()
        force_n.append(float((Ftop - Fbottom) / 2))
        balance_n.append(float(Ftop + Fbottom))
        Fx = RF[(nodes >= 11) & (dof == 1)].sum()
        Fz = RF[(nodes >= 11) & (dof == 3)].sum()
        tangent_n.append(float(np.hypot(Fx, Fz)))
    opening = np.r_[0, gap_m]
    force = np.r_[0, force_n]
    area = plan["interface_area_m2"]
    peak = area * plan["conditional_normal_traction_Pa"]
    peak_opening = plan["peak_opening_m"]
    final_opening = plan["final_opening_m"]
    traction_ref = force_curve(opening, peak, peak_opening, final_opening) / area
    expected_force = force_curve(np.r_[0, target], peak, peak_opening, final_opening)
    integrated = float(np.trapezoid(force, opening) / area)
    discrepancy = float(abs(integrated / plan["normal_energy_J_per_m2"] - 1))
    law_error = float(np.max(np.abs(force - expected_force)) / peak)
    residual = float(np.max(np.abs(balance_n)) / peak)
    slip_force = float(np.max(np.abs(tangent_n)) / peak)
    disp_error = float(np.max(np.abs(np.asarray(gap_m) - target)))
    unload_start = np.flatnonzero(np.isclose(times, .55))[0] + 1
    unload_end = np.flatnonzero(np.isclose(times, .65))[0] + 1
    assert unload_end > unload_start
    native_damage = 1 - (force_n[unload_start - 1] / peak) * peak_opening / gap_m[unload_start - 1]
    checks = {
        "normal_force_curve": law_error <= limits["max_normal_reaction_error_over_peak"],
        "both_side_equilibrium": residual <= limits["max_force_balance_error_over_peak"],
        "work_over_full_separation": discrepancy <= limits["max_relative_total_energy_error"],
        "tangential_force": slip_force <= limits["max_tangential_reaction_over_peak"],
        "opening_input": disp_error <= limits["max_opening_error_m"],
        "uniform_translation": float(max(nonuniform_m)) <= limits["max_opening_error_m"],
        "unload_reduces_reaction": 0 < force[unload_end] < force[unload_start],
        "zero_traction_tail": abs(force[-1] / peak) <= limits["max_normal_reaction_error_over_peak"],
    }
    with (folder / "INTER204_NATIVE_TRACTION_SEPARATION.csv").open("x", newline="", encoding="utf8") as stream:
        csv_writer = csv.writer(stream)
        csv_writer.writerow(["set", "time_s", "native_opening_m", "imposed_opening_m",
                             "native_normal_reaction_N", "native_traction_Pa", "conditional_traction_law_Pa",
                             "force_balance_residual_N", "native_shear_reaction_N"])
        csv_writer.writerows(zip(range(1, total + 1), times, gap_m, target, force_n, force[1:] / area,
                                 traction_ref[1:], balance_n, tangent_n))
    report = {"status": "PASS_NATIVE_ELEMENT_CONSTITUTIVE_FIXTURE" if all(checks.values()) else "REJECTED_NATIVE_FIXTURE",
              "checks": {name: bool(value) for name, value in checks.items()}, "native_saved_sets": len(times),
              "peak_native_reaction_N": float(force.max()), "peak_native_traction_Pa": float(force.max() / area),
              "max_relative_normal_reaction_error_over_peak": law_error,
              "max_relative_residual_force_error_over_peak": residual,
              "max_relative_tangential_force_over_peak": slip_force, "max_opening_error_m": disp_error,
              "relative_total_energy_error": discrepancy, "observed_fracture_work_J_m2": integrated,
              "prescribed_conditional_fracture_work_J_m2": plan["normal_energy_J_per_m2"],
              "native_reaction_inferred_damage_at_half_opening": float(native_damage),
              "scope": "Native pure Mode I complete softening and unload verification. Damage inferred from reactions.",
              "G01_crack_propagation_or_Pmma_failure_inference": False,
              "native_hashes": {success[0].name: hash_file(success[0]), rst.relative_to(folder).as_posix(): hash_file(rst),
                                (work / "solve.out").relative_to(folder).as_posix(): hash_file(work / "solve.out")}}
    write_json(folder / "INTER204_NATIVE_LAW_VERIFICATION.json", report)
    plot_response(folder, opening, force, expected_force, area, times, peak_opening, peak)
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("preflight", "results"))
    parser.add_argument("--folder", type=Path, default=DEFAULT)
    args = parser.parse_args()
    (preflight if args.mode == "preflight" else analysis)(args.folder)
