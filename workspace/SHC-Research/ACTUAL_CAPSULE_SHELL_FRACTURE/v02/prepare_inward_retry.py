"""Preserve the first solve and make a retry changing only the face winding."""

import hashlib
import json
from pathlib import Path
import re
from shutil import copyfile


HERE = Path(__file__).resolve().parent
OUT = HERE / "retry_inward"


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    with (HERE / "V11_NATIVE_HSFLD_ORIENTATION.json").open() as stream:
        basis = json.load(stream)
    assert basis["hsfld242_patch_count"] == basis["negative_outward_face_signed_corner_pyramids"] == 3702
    original_result = HERE / "Sealed_Blind_Slit_files/dp0/SYS-1/MECH/solve.out"
    assert "is negative or zero.  This is not allowed." in original_result.read_text(errors="replace")
    assert not list(OUT.iterdir())
    for name in ("configure_mechanical.py", "fixture_import.cdb", "SEALED_SLIT_READBACK.inp",
                 "g01_guarded_workbench_solve.py", "verify_fixture.py"):
        copyfile(HERE / name, OUT / name)
    for name in ("configure_fixture.wbjn", "solve_fixture.wbjn"):
        text = (HERE / name).read_text()
        new = text.replace('/v02"', '/v02/retry_inward"')
        assert new != text
        (OUT / name).write_text(new, encoding="ascii")

    original_plan = HERE / "FROZEN_NATIVE_ACCEPTANCE.json"
    plan = json.loads(original_plan.read_text())
    expected = plan["fixture"]["oriented_surface_face_nodes"]
    input_name = "SEALED_SLIT_COMMAND.inp"
    input_original = HERE / input_name
    assert digest(input_original) == plan["hashes"][input_name]
    raw = input_original.read_text()
    pattern = r"(?m)^E,(\d+),(\d+),(\d+),(\d+),$"
    assert [list(map(int, nodes)) for nodes in re.findall(pattern, raw)] == expected
    new = re.sub(pattern, lambda m: f"E,{m[1]},{m[4]},{m[3]},{m[2]},", raw)
    changed = [list(map(int, nodes)) for nodes in re.findall(pattern, new)]
    assert changed == [[a,d,c,b] for a,b,c,d in expected]
    (OUT / input_name).write_text(new, encoding="ascii", newline="\n")
    plan["fixture"]["oriented_surface_face_nodes"] = changed
    plan["hashes"][input_name] = digest(OUT / input_name)
    plan["orientation_retry"] = {"change": "reverse every native HSFLD242 surface's nodal winding",
                                 "first_attempt_frozen_sha256": digest(original_plan),
                                 "source_baseline_solve_sha256": digest(original_result),
                                 "native_orientation_evidence_sha256": digest(HERE / "V11_NATIVE_HSFLD_ORIENTATION.json")}
    (OUT / original_plan.name).write_text(json.dumps(plan, indent=2)+"\n", encoding="ascii", newline="\n")


if __name__ == "__main__":
    main()
