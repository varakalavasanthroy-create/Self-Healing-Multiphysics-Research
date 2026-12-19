# Next permissible actions

Execution v20261116_06C2; 2026-11-16 Asia/Calcutta. Python/native versions: ENVIRONMENT.json. Inputs and SHA-256: SOURCE_ARTIFACT_MANIFEST.json and PACKAGED_SOURCE_MAPPING.json. Frozen input criteria: FROZEN_STAGE6C_CRITERIA.json.

First reproduce the package read-only, from SHC-Research:

```powershell
rtk proxy .venv\Scripts\python.exe multiphysics\v20261116_06C2\offline_verify.py --live-root .
```

This command checks package/source hashes, independently recomputes the original pressure norms, and rejects any unsupported Gate6A promotion. It starts no solver. For an extracted package, run `rtk proxy <python-with-numpy> offline_verify.py` from its root, without a live-root argument. The30-method suite is `rtk proxy <python> -m unittest discover -s . -p test_independent.py -v`.

Next scientific implementation step: in a fresh increment, derive and test an explicitly conservative contact-pressure trace and constrained-edge penalty-layer model using the saved native Gauss fields and shared-DOF accounting. Keep full-patch masks and all frozen limits. Document whether the observed mesh-cell-scale transition explains pointwise nonconvergence without asserting a physical singularity. Any proposed alternative Linf criterion requires explicit methodology review; do not retroactively use it for PASS.

Before any further native solve, create a new immutable plan for a genuinely nested, quality-controlled edge-refined mesh series (radial and axial changes designed together), preserve physical inputs and enforcement, quantify wedge/aspect changes, and request supported dissipation/work history output. The one cosine trial is not an accepted new baseline. Do not rerun it identically. A single additional mesh is not sufficient to claim convergence. Evaluate all original full-patch metrics and stop on failed quality or solve.

Exact projected-point coordinates and separate damping energy remain evidence tasks. Current absence must stay visible. Continue only homogeneous diagnosis. G01 ModeII/III contact, capsule fracture/rupture, Fluent, cure and recovery remain impermissible under current scientific gates. No process termination or global-setting change is authorized by this runbook.
