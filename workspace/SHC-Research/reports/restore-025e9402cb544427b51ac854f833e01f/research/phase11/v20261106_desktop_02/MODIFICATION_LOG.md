Execution: `phase11_2fa4ec99-73e1-40cb-a4de-e9fc44bfa2e2`. Prepared: 2026-11-06T13:50:40.489328+00:00. MATLAB actual: 26.1.0.3346908 (R2026a) Update 5; historical baseline: 25.1.0.2973910 (R2025a) Update 1. Python: standard library. Input configuration: Frozen formal connected_consistent; OPEN PMMA/DCPD/epoxy target; synthetic inference/planning fixtures only.

# Change control

Existing research files modified: NONE within the frozen scientific baseline. Governing equations modified: NONE. All new work is in this version and newly added Phase11 preparation/execution scripts.

- The previously verified estimator, fixture exporter and six inference tests are copied byte-for-byte and re-executed. This is reuse, not an equation repair.
- The new statistical planning layer derives complete-data Fisher information and normal-approximation diagnostics. Its assumptions, dimensions, independent numerical implementation and tests are documented; no target count is selected. It does not alter shell/transport/reaction physics.
- New reference-volume invariance and all-censored rejection tests document existing mathematical contracts.
- The new parameter register explicitly distinguishes the formal100mm half-crack from the old1mm illustration, and published comparators from target evidence. Historical registers remain untouched.
- Published-page access limits and the grade/temperature of the manufacturer comparator are recorded. No new target property is adopted.

If a future governing equation changes, it still requires the user's eight change-control items: reason, evidence, derivation, dimensions, independent implementation, regression, before/after comparison and audit. No such physics change was necessary here.
