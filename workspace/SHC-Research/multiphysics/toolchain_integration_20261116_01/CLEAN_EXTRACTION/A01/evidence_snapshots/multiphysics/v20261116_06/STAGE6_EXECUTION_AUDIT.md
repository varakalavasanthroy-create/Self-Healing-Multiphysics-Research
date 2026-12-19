# Actual execution and failed gate

Stage6 v20261116_06;2026-11-16; Python3.12; MAPDL2026R1 Build26.1. Inputs/hashes: NATIVE_EXECUTION_MANIFEST.json.

Two native attempts completed: opening_s1_fkn1 and compression_s1_fkn1. Exact native command/cwd/PID/exits are in their execution.json. Python commands from SHC-Research: `rtk proxy .venv\Scripts\python.exe multiphysics\v20261116_06\run_contact.py`; compression used generate("compression") and solve from that module; `... finish.py` extracts and audits. Stage5 verify_package.py passed1050 files; recompute.py wrote the new STAGE5_REPLAY. No MATLAB, G01 contact, shear benchmark or Fluent run was executed.

Compression native maximum element-mean penetration=1.24644685684e-08m vs frozen tolerance=1.5625e-09m. This is a lower bound on maximum point penetration and already fails. Opening pressure is zero in the native table. Native status,pressure,gap,penetration,slide/friction and independently reconstructed jumps are exported. Reactions are separately checked. Pressure times reference face area is reported as a derived resultant; it is NOT called a full free-body balance because intact-ligament traction also carries load.

No capsule expansion or mesh/FKN campaign after failure. Native warnings include high-aspect solids, shared tip contact/target nodes, initially open pairs and large stiffness accuracy warning. Full raw .err retained, including default solver-labelled suppressed duplicate messages; no warning limit or shape guard was changed. FKN/FTOLN must be investigated together with conditioning and penetration before qualification; changing acceptance thresholds is not permitted.
