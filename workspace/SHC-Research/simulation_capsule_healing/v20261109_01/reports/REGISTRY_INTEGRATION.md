# Numerical evidence in the existing research registry

Execution capsule_healing_20261109_01; date2026-11-09. Python3.12.14/SQLite, Fluent2026R1, MATLAB26.1.0.3346908. Input configuration: ../input_manifest.json. This is an actual numerical observation import, not a new job submission or target calibration.

The existing local database `research/evidence_workflow/v20261108_01/research.sqlite` now contains one additive `scientific_run_records` row: `capsule_healing_20261109_01:coarse_01`, linked to actual completed Prefect run `d07664e1-7037-4838-b12d-4102d94330cf`. It records actual execution timestamps, explicit synthetic-input classification, numerical metrics and SHA256 references to the native case/data, field output, solver/mesh source snapshots, MATLAB tests, comparison and media. Original accepted paper, fact and job table counts were unchanged. No competing database or network WAL was introduced.

`shc.healing_registry.retrieve(record_id)` returns the original supporting artifact paths/hashes and verifies their current integrity. It cannot classify these measurements as experimental validation. The adapter refuses target-validation promotion, preserves immutable records, detects changed artifacts and rejects paths outside the workspace. Two registry tests passed; the original48model/geometry/admission checks also passed. These50Python checks and5MATLAB checks are distinct from native convergence and physical validation.

The read-only dashboard shows the existing-registry integrity observation for the completed coarse case. This does not grant a local model write access or arbitrary solver access. The currently running refinement remains authoritative in Prefect; its result files are not claimed to be complete or already registered.
