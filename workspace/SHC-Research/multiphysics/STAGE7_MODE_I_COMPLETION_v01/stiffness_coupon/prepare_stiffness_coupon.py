"""Prepare the V11 pure opening coupon with half the initial cohesive stiffness."""

import hashlib
import json
from pathlib import Path
import runpy


HERE = Path(__file__).resolve().parent
V11 = HERE.parents[1] / "WORKBENCH_MULTIPHYSICS_CAMPAIGN_v11"
BASELINE = V11 / "INTER204_VERIFICATION_02"
NEW_ALPHA = 5e-5


def digest(data):
    return hashlib.sha256(data).hexdigest()


def write(name, data):
    with (HERE / name).open("xb") as stream:
        stream.write(data)


def reroute(text, old, new):
    assert text.count(old) == 1, old
    return text.replace(old, new, 1)


def main():
    plan_path = BASELINE / "INTER204_VERIFICATION_PLAN.json"
    plan = json.loads(plan_path.read_text(encoding="utf8"))
    native_result = BASELINE / "INTER204_NATIVE_LAW_VERIFICATION.json"
    baseline_result = json.loads(native_result.read_text(encoding="utf8"))
    assert baseline_result["status"] == "PASS_NATIVE_ELEMENT_CONSTITUTIVE_FIXTURE"
    old_alpha = plan["initial_to_final_opening_ratio"]
    assert NEW_ALPHA == 2 * old_alpha
    mesh = (BASELINE / "inter204_support.cdb").read_bytes()
    assert digest(mesh) == plan["hashes"]["inter204_support.cdb"]
    generator = V11 / "prepare_inter204_verification.py"
    original_snippet = (BASELINE / "inter204_mode_I.inp").read_bytes()
    assert digest(original_snippet) == plan["hashes"]["inter204_mode_I.inp"]
    native_commands = runpy.run_path(str(generator))["native_commands"]
    knots = plan["native_load_knots_time_s_and_opening_m"]
    assert (native_commands(knots) + "\n").encode("ascii") == original_snippet
    native_commands.__globals__["ALPHA"] = NEW_ALPHA
    for knot in knots[1:3]:
        knot[1] *= NEW_ALPHA / old_alpha
    new_snippet = (native_commands(knots) + "\n").encode("ascii")
    changed = [old for old, new in zip(original_snippet.splitlines(), new_snippet.splitlines(), strict=True)
               if old != new]
    assert [line.split(b"=")[0].split(b",1,")[0] for line in changed] == [
        b"TBDATA", b"V11OPEN(2,1)", b"V11OPEN(3,1)"]

    plan.pop("first_attempt_cdb_sha256")
    plan.pop("first_attempt_blocked_file_rejection")
    plan["initial_to_final_opening_ratio"] = NEW_ALPHA
    plan["peak_opening_m"] = NEW_ALPHA * plan["final_opening_m"]
    plan["hashes"]["inter204_mode_I.inp"] = digest(new_snippet)
    plan["baseline_sources"] = {p.relative_to(HERE.parents[1]).as_posix(): digest(p.read_bytes()) for p in
                                (plan_path, native_result, generator, V11 / "verify_inter204_native_v11.py",
                                 V11 / "configure_inter204.wbjn", V11 / "configure_inter204_mechanical.py",
                                 V11 / "solve_inter204.wbjn", V11 / "solve_inter204_mechanical.py")}
    plan["change"] = "Halve initial normal stiffness and rematch the two ramp knots at half-onset and onset."
    plan["initial_normal_stiffness_Pa_per_m"] = plan["conditional_normal_traction_Pa"] / plan["peak_opening_m"]
    plan["target_material_calibration"] = False
    write("inter204_support.cdb", mesh)
    write("inter204_mode_I.inp", new_snippet)
    write("INTER204_VERIFICATION_PLAN.json", (json.dumps(plan, indent=2) + "\n").encode("utf8"))

    configure = (V11 / "configure_inter204.wbjn").read_text(encoding="utf8")
    configure = reroute(configure, 'folder = os.path.join(here, "INTER204_VERIFICATION_02")',
                        'folder = os.path.dirname(os.path.abspath(__file__))')
    # The Workbench journal script host does not guarantee __file__ is set.
    configure = configure.replace('folder = os.path.dirname(os.path.abspath(__file__))',
                                  'folder = r"' + HERE.as_posix() + '"')
    write("configure_coupon.wbjn", configure.encode("utf8"))

    solve = (V11 / "solve_inter204.wbjn").read_text(encoding="utf8")
    solve = reroute(solve, 'folder = os.path.join(here, "INTER204_VERIFICATION_02")',
                    'folder = r"' + HERE.as_posix() + '"')
    solve = reroute(solve, '        model.Edit(Interactive=True)\n',
                    '        # Reopen the configured analysis using native Workbench batch automation.\n')
    solve = reroute(solve, '+ here + "/solve_inter204_mechanical.py', '+ folder + "/solve_coupon_mechanical.py')
    write("solve_coupon.wbjn", solve.encode("utf8"))

    guarded_solve = (V11 / "solve_inter204_mechanical.py").read_text(encoding="utf8")
    guarded_solve = reroute(guarded_solve, "root = os.path.dirname(os.path.dirname(os.path.dirname(here)))",
                            'root = os.path.abspath(os.path.join(here, "..", "..", ".."))')
    write("solve_coupon_mechanical.py", guarded_solve.encode("utf8"))
    print(json.dumps(plan, indent=2))


if __name__ == "__main__":
    main()
