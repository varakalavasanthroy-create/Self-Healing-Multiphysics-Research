# Next safe command and scientifically justified action

Execution v20261116_06C3; 2026-11-16 Asia/Calcutta. Software: ENVIRONMENT.json. Native sources, units, material/BC and mesh provenance: NATIVE_EXPORT_MANIFEST.json and native_exports/*.json. Baseline hashes: BASELINE_SOURCE_MANIFEST.json. Predeclared limits: DIAGNOSTIC_PLAN.json.

From SHC-Research,run the completed evidence replay only:

```powershell
rtk proxy .venv\Scripts\python.exe -B multiphysics\v20261116_06C3\verify.py --live-root .
```

Expected: package/native-export hashes and240 IDs match; original contact errors12.7342/17.4857/55.1986% remain; the diagnostic model predicts native pressures within0.009%; transfer conserves force; Gate6A REJECTED; all capsule/production gates BLOCKED; new solver runs0. This command performs no network request,server startup,solver execution or scientific promotion. An extracted package can run `<python-with-numpy> -B verify.py` without --live-root.

Next scientific implementation: the coarse compatible contact-pressure-space patch experiment specified in MESH_REFINEMENT_DECISION.md. First define a documented multiplier/traction representation with correct boundary modes and constraint-rank treatment,and validate its output-location/force integration contract. A blind mesh/FKN/tolerance sweep is not justified. Keep all physical input values and frozen criteria. Native execution remains a later conditional step after the new method's scope/resource/license gates pass. A changed pressure observable or acceptance methodology requires separate review; no automatic G01/Stage7/Fluent follows.
