"""Prepare and check an isolated native Workbench PMMA Mode I constitutive coupon."""

import argparse
import hashlib
import json
from pathlib import Path
import re
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
V11 = ROOT / "multiphysics/WORKBENCH_MULTIPHYSICS_CAMPAIGN_v11"
FIXTURE = V11 / "INTER204_VERIFICATION_02"
COUPON = HERE / "PMMA_MODE_I_COUPON"
LABEL = "Conditional bulk PMMA INTER204 pure Mode I coupon"
PAPER = "https://www.mdpi.com/2073-4360/15/11/2454"
DOCS = "https://ansyshelp.ansys.com/public/Views/Secured/corp/v261/en/ans_mat/cozonemats.html"
E, NU, STRENGTH, KI, ALPHA = 2.45e9, .400, 53.5e6, 1.62e6, 1e-5
sys.path.insert(0, str(V11))
from verify_inter204_native_v11 import analysis, force_curve, preflight


def digest(content):
    return hashlib.sha256(content).hexdigest()


def once(text, old, new):
    assert text.count(old) == 1, old
    return text.replace(old, new)


def stages():
    plan = json.loads((FIXTURE / "INTER204_VERIFICATION_PLAN.json").read_text(encoding="utf8"))
    receipt = json.loads((FIXTURE / "INTER204_NATIVE_LAW_VERIFICATION.json").read_text(encoding="utf8"))
    assert receipt["status"] == "PASS_NATIVE_ELEMENT_CONSTITUTIVE_FIXTURE"
    verified = {}
    for name, expected in plan["hashes"].items():
        verified[name] = (FIXTURE / name).read_bytes()
        assert digest(verified[name]) == expected, name
    gc = KI**2 * (1 - NU**2) / E
    end = 2 * gc / STRENGTH
    peak = ALPHA * end
    kn = STRENGTH / peak
    assert 0 < peak < end
    knots = [
        (0., 0.), (.20, peak / 2), (.30, peak), (.40, end / 4),
        (.55, end / 2), (.65, end / 4), (.75, end / 2), (.90, end), (1., end * 1.1),
    ]
    times = np.arange(41) / 40
    opening = np.interp(times, *np.array(knots).T)
    expected = force_curve(opening, STRENGTH, peak, end)
    assert np.isclose(expected.max(), STRENGTH, rtol=1e-12)
    assert np.isclose(np.trapezoid(expected, opening), gc, rtol=1e-12)
    assert expected[-1] == 0 and 0 < expected[26] < expected[22]

    cdb = verified["inter204_support.cdb"].decode("ascii")
    cdb = once(cdb, "3.400000000E+09,", f"{E:.9E},")
    cdb = once(cdb, "0.350000000    ,", f"{NU:.9f}    ,")
    snippet = verified["inter204_mode_I.inp"].decode("ascii")
    virgin = [STRENGTH, end, -STRENGTH, end, ALPHA]
    law_line = "TBDATA,1," + ",".join(f"{value:.17e}" for value in virgin)
    snippet, substitutions = re.subn(r"(?m)^TBDATA,1,[^\r\n]+", law_line, snippet)
    assert substitutions == 1
    for i, (old_knot, new_knot) in enumerate(zip(plan["native_load_knots_time_s_and_opening_m"], knots, strict=True), 1):
        assert old_knot[0] == new_knot[0]
        snippet = once(snippet, f"V11OPEN({i},1)={old_knot[1]:.17e}", f"V11OPEN({i},1)={new_knot[1]:.17e}")

    configure = (V11 / "configure_inter204.wbjn").read_text(encoding="utf8")
    configure = once(configure, repr(V11.as_posix()).replace("'", '"'), json.dumps(HERE.as_posix()))
    configure = once(configure, '"INTER204_VERIFICATION_02"', '"PMMA_MODE_I_COUPON"')
    configure = once(configure, 'source.DisplayText = "Quadratic tetrahedra supporting cohesive test"',
                     'source.DisplayText = "PMMA quadratic half-coupon solids"')
    mechanical = (V11 / "configure_inter204_mechanical.py").read_text(encoding="utf8")
    mechanical = once(mechanical, "INTER204 Mode I traction-separation and unloading",
                      "PMMA Mode I conditional traction-separation and unloading")
    solve = (V11 / "solve_inter204.wbjn").read_text(encoding="utf8")
    solve = once(solve, repr(V11.as_posix()).replace("'", '"'), json.dumps(HERE.as_posix()))
    solve = once(solve, '"INTER204_VERIFICATION_02"', '"PMMA_MODE_I_COUPON"')
    solve = once(solve, '"Mode I INTER204 law verification"', json.dumps(LABEL))
    solver = (V11 / "solve_inter204_mechanical.py").read_text(encoding="utf8")
    solver = once(solver, "root = os.path.dirname(os.path.dirname(os.path.dirname(here)))",
                  f"root = r{json.dumps(ROOT.as_posix())}")

    files = {
        "inter204_support.cdb": cdb.encode("ascii"),
        "inter204_mode_I.inp": snippet.encode("ascii"),
    }
    plan.update({
        "scope": "Kinematic pure Mode I coupon for the conditional bulk PMMA law only.",
        "physics_class": "CONDITIONAL_BULK_PMMA_CONSTITUTIVE_VERIFICATION",
        "label": LABEL,
        "matrix_E_Pa": E, "matrix_nu": NU,
        "conditional_KIc_Pa_sqrt_m": KI, "conditional_normal_traction_Pa": STRENGTH,
        "normal_energy_J_per_m2": gc, "plane_stress_Gc_comparator_J_per_m2": KI**2 / E,
        "initial_to_final_opening_ratio": ALPHA, "peak_opening_m": peak,
        "final_opening_m": end, "initial_normal_stiffness_Pa_per_m": kn,
        "tangential_placeholders": "Same initial stiffness and complete opening scale in a negative-C3 Mode I Card. No tangential jump imposed.",
        "native_load_knots_time_s_and_opening_m": knots,
        "offline_discrete_work_per_area_J_per_m2": float(np.trapezoid(expected, opening)),
        "cohesive_input_parameters": virgin,
        "bulk_pmma_source": {
            "publication": "Talebi et al., Polymers 2023, 15(11), 2454",
            "doi": "10.3390/polym15112454", "url": PAPER,
            "experimental_temperature": "Room temperature. Exact value not reported.",
            "loading_rate": "Not identified in the paper.",
            "property_uncertainty": {"E_standard_deviation_Pa": 50e6, "nu_standard_deviation": .003,
                                     "UTS_standard_deviation_Pa": .61e6, "KI_uncertainty": None},
            "source_scope": "Table 4 bulk tensile averages from three specimens. Section 3.2 used average measured fracture load of four 8 mm thick sharpened samples and a contour integral simulation to infer the Mode I toughness.",
            "parameter_limits": "Bulk tensile strength sets a conditional numerical peak. Plane-strain LEFM is a stated conversion. Initial stiffness is numerical. No qualification for the thin manufactured PMMA shell or epoxy-PMMA interface follows.",
        },
        "ansys_exact_bilinear_law_reference": DOCS,
        "source_file_sha256": {str((FIXTURE / name).relative_to(ROOT)): digest(raw)
                                for name, raw in verified.items()},
        "hashes": {name: digest(value) for name, value in files.items()},
    })
    COUPON.mkdir(exist_ok=False)
    files["INTER204_VERIFICATION_PLAN.json"] = (json.dumps(plan, indent=2, allow_nan=False) + "\n").encode("utf8")
    for name, raw in files.items():
        with (COUPON / name).open("xb") as stream:
            stream.write(raw)
    scripts = {"configure_pmma_coupon.wbjn": configure, "solve_pmma_coupon.wbjn": solve,
               "configure_inter204_mechanical.py": mechanical, "solve_inter204_mechanical.py": solver}
    for name, script in scripts.items():
        target = HERE / name
        compile(script, str(target), "exec")
        with target.open("x", encoding="utf8") as stream:
            stream.write(script)
    print(json.dumps({"status": "PASS_OFFLINE_PREPARATION", "T0_Pa": STRENGTH, "Gc_J_m2": gc,
                      "delta0_m": peak, "deltaf_m": end, "Kn_Pa_per_m": kn,
                      "native_solver_jobs_launched": 0}, indent=2))


def gated_readback():
    plan = json.loads((COUPON / "INTER204_VERIFICATION_PLAN.json").read_text(encoding="utf8"))
    assert plan["physics_class"] == "CONDITIONAL_BULK_PMMA_CONSTITUTIVE_VERIFICATION"
    assert np.isclose(plan["normal_energy_J_per_m2"], KI**2 * (1 - NU**2) / E)
    assert plan["conditional_normal_traction_Pa"] == STRENGTH
    analysis(COUPON)


if __name__ == "__main__":
    command = argparse.ArgumentParser(description=__doc__)
    command.add_argument("action", choices=("prepare", "preflight", "results"))
    options = command.parse_args()
    if options.action == "prepare":
        stages()
    elif options.action == "preflight":
        preflight(COUPON)
    else:
        gated_readback()
