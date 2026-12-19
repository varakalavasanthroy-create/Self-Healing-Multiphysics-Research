
"""Verify the V09 Fluent output ledger without launching software."""
import json
from pathlib import Path
from fluent_force_balance import CASES,HERE,ROOT,digest,read,write

trial=HERE/"MODIFIED_PRESSURE_01"
execution=read(trial/"EXECUTION.json")
for key,p in {**CASES,"V09_MODIFIED_PRESSURE":trial}.items():
    ledger=read(p/"EXECUTION.json")
    assert all(digest(p/name)==sha for name,sha in ledger["native_file_sha256"].items())
    print(key,"native endpoints hash-verified")
q=read(HERE/"NATIVE_FORCE_SEMANTICS.json")
assert q["native_body_force_equals_reconstructed_density_weighted_CSF_to_numerical_precision"]
assert q["native_P_gradient_equals_pressure_face_Gauss_to_numerical_precision"]
for region in ("wall","interior"):
    r=q["regions"][region]
    assert r["native_pressure_gauss_difference_rms_N_m3"] < 1e-3
    assert r["reconstructed_capillary_source_difference_rms_N_m3"] < 1e-5
assert execution["terminal"]["passed"]
assert max(execution["endpoint"]["absolute_relative_jump_errors"]) <= .05
d=read(HERE/"FLUENT_A03_ADMISSION.json")
assert d["screen"]=="REJECTED_FOR_A03_TRANSFER"
assert d["checks"]["left_wall_force_mismatch_reduced"] is False
assert d["checks"]["right_wall_force_mismatch_reduced"] is False
a=read(HERE/"A03_ACCEPTED_FORCE_READBACK.json")
assert all(digest(ROOT/path)==sha for path,sha in a["checkpoint_sha256"].items())
assert a["read_only_native_accepted_time_s"]==15e-9 and d["A03_steps_advanced"]==0
assert len(read(HERE/"DISCRETE_PRESSURE_FORCE_COMPATIBILITY.json")["results"])==12
print("PASS native CSF/pressure semantics and rejected A03 transfer decision")
