"""Check V11 saved Fluent fields and decisions without opening Fluent."""

import hashlib
import json
from pathlib import Path

import numpy as np

from mixed_fluent_force_v11 import build, mesh_data, native_data, verify_polygon_operator, verify_triangle_baseline

HERE = Path(__file__).resolve().parent
RUN = HERE / "WALL_ALIGNED_FIXTURE/NATIVE_01"
ROOT = HERE.parents[1]


def checksum(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(path):
    return json.loads(path.read_text(encoding="utf8"))


def check():
    verify_polygon_operator()
    baseline = verify_triangle_baseline()
    saved = read(RUN / "EXECUTION.json")
    plan = read(RUN / "PLAN.json")
    for name, expected in saved["native_file_sha256"].items():
        assert checksum(RUN / name) == expected, name
    old_proof = read(HERE.with_name("WORKBENCH_MULTIPHYSICS_CAMPAIGN_v10") / "FLUENT_V10_READ_ONLY_GATE.json")
    for record in old_proof["hashed_native_evidence"]:
        evidence = ROOT / record["path"]
        assert checksum(evidence) == record["sha256"], evidence
    start, end, display = (RUN / name for name in ("initial", "endpoint", "endpoint_with_contours"))
    a, b, c = (mesh_data(stem) for stem in (start, end, display))
    for j in (0, 1):
        assert np.array_equal(a[j], b[j]) and np.array_equal(b[j], c[j])
    assert a[2] == b[2] == c[2]
    for initial, final, figure in zip(a[3], b[3], c[3]):
        assert np.array_equal(initial, final) and np.array_equal(final, figure)
    raw = native_data(end, len(b[3][0]), len(b[0]))
    with_display = native_data(display, len(c[3][0]), len(c[0]))
    assert all(np.array_equal(raw[key], with_display[key]) for key in raw)
    _, observed, *_ = build(end, RUN / "endpoint.npz")
    assert observed["triangles"] == 15005 and observed["quadrilaterals"] == 24
    key = "net_capillary_pressure_N_m3_rms"
    for region in ("left_wall", "right_wall", "interior"):
        fraction = observed["regions"][region][key] / baseline["regions"][region][key] - 1
        assert abs(fraction - saved["relative_force_rms_changes"][region]) < 1e-12
    assert saved["terminal"]["residuals"][0] <= plan["continuity_momentum_limit"]
    assert saved["checks"]["lower_left_wall_force_rms"] is False
    assert saved["checks"]["lower_right_wall_force_rms"] is False
    assert saved["fixture_decision"] == "REJECTED_ONE_STEP_SCREEN"
    assert saved["A03_checkpoint_s"] == 15e-9 and saved["A03_time_advanced_s"] == 0
    print(json.dumps({"native_field_hashes": "PASS", "mixed_operator_and_V07": "PASS",
                      "same_native_topology_and_flow_in_graphical_save": "PASS",
                      "V11_wall_screen": saved["fixture_decision"], "A03_time_advanced_s": 0}))


if __name__ == "__main__":
    check()
