# Scientific and safety gates

| Stage | Completion evidence | Why not auto-approved |
|---|---|---|
| Paper inventory | File paths, hashes/metadata audited separately | Filenames are not paper analyses |
| Literature | PDF sections, exact DOI/page/table, material conditions | Abstract-only summaries can omit critical parameters |
| Physics | Model derivation, assumptions, dimensions, material law | LLM cannot approve uncalibrated fracture law |
| MATLAB | Actual `.m` execution log, tests, benchmark results | Code existence is not numerical correctness |
| Mechanical | Real solver log, mesh/load checks, `.rst` and V&V | Crack tip singularity, shell/cohesive calibration |
| Fluent | Native transient data, VOF transfer, conservation, mesh/time step | Native frames alone do not establish movement |
| Verification | Independently executed comparisons with thresholds justified | Numerical agreement ≠ experimental validation |
| Report | Figures generated from corresponding run IDs and sources | No fabricated recovery or unsupported confidence |

To enable a stage, update `config.json` manually with `"mode": "command"` and `"command": ["C:\\absolute\\path\\to\\python.exe", "C:\\audited\\script.py", ...]`. Stage execution is invoked from a per-job run directory, with `SHC_PROJECT_ROOT`, `SHC_RUN_DIR`, `SHC_JOB_ID` and `SHC_STAGE` environment variables. Programmatic success is recorded as EXECUTED_UNVERIFIED; scientific validity requires separate review. MATLAB/Mechanical/Fluent require explicit approval for each job/stage.

**Do not use this controller as a replacement for your existing Prefect server when the latter is recovered.** It is a small local fallback and integration bridge; when Prefect is healthy, configure its verified deployment launcher as a stage adapter or replace the fallback queue with Prefect under a single authoritative scheduler. Never run both scheduling the same scientific jobs simultaneously.
