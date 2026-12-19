# Next safe command and scientific action

Execution toolchain_integration_20261116_01; 2026-11-16 Asia/Calcutta. Python3.12.14; Prefect3.9.1; existing ANSYS261 and MATLABR2026a are not launched. Scientific/configuration inputs: SCIENTIFIC_SOURCE_MANIFEST.json, DISCOVERY_RAW.json and the canonical inventories.

From SHC-Research, verify the sealed integration package without starting Prefect or any solver:

```powershell
rtk proxy .venv\Scripts\python.exe -B multiphysics\toolchain_integration_20261116_01\verify_integration.py --live-root .
```

Expected: package and snapshot hashes match,240 IDs/four historical conditional capsule IDs/zeroCFDadmissions, pressure norms12.7342/17.4857/55.1986%, Gate6A REJECTED, Stages7..14 BLOCKED, solver_launches0. A read-only verification PASS means integrity/replay success, never physical qualification. An extracted package can run `<python-with-numpy> -B verify_integration.py` without --live-root. No credentials/server connection are needed for this offline command.

The next scientific implementation is a new immutable increment analyzing conservative contact-pressure traces and constrained-edge penalty layers using saved native Gauss fields and shared-DOF cancellation. Stage6C2 already resolved the old force-total discrepancy and tested one nonqualifying cosine-graded mesh. Do not repeat that mesh unchanged or revert to claiming the discrepancy is unexplained. Design a genuinely nested,quality-controlled edge refinement series with supported dissipation history only after the diagnosis justifies another solve. Preserve whole-patch L1/L2/Linf <=5%, penetration and all other gates. Exact projected-point and stabilization-energy evidence remain tasks. Any change to Linf methodology requires explicit review,not retroactive PASS.

Tool improvements available without physics expansion: retain disabled native MCP candidates; use the fixed read-only SQLite worker rather than EvidenceStore retrieval; record headroom proxy as degraded; review-only proposed source-control exclusions. No new server,account connection,24/7 schedule,remote network,package installation or production job should be enabled by this runbook.
