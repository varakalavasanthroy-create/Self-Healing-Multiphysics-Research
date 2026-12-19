# Resolution and healing continuation — 2026-11-10

The original CFD01_L0_A07 acceptance record is preserved unchanged. Its
volume-equivalent liquid advance is1.755427um against the original4um screen.
The stage remains FAILED. Numerical evidence is not changed by an LLM verdict.

The earlier refined run changed grid, dt and partition together. At10us the
crack inventory differs substantially, so that comparison cannot establish
isolated mesh accuracy. No claim of converged capsule transport is warranted.

## Work launched

`scripts/isolated_time_diagnostic.py` submits a bounded Prefect workflow:
`d474552b-fb2e-44c7-8c3a-2a255185bc13`.

1. Reuse the qualified local qwen3:4b reviewer contract for four sequential
   science/MATLAB/structural/CFD reviews. No cloud or unrestricted tool execution.
2. Reuse the exact CFD01_L1 mesh and native solver source, checking their hashes.
3. Run CFD01_L1_A02 with2CPU, dt7.5ns,1200steps to9us; compare matching physical
   times with CFD01_L1_A01(dt5ns,2CPU). The7.5ns step is below the existing
   conservative capillary bound7.77482ns. No material or geometry tuning.
4. Independently integrate phase boundary flux, check saved inventories, and
   report common-time differences. Two time steps do not establish an order of
   accuracy or a convergence pass. The original4um screen is also reported.

Live authoritative receipt:
`14_numerical_verification/isolated_time_20261110_01/RESULT.json`.
Native solver evidence, when created:
`08_fluent_cases/CFD01_L1_A02/` and its corresponding DAT/field directories.
Do not describe this job as completed until the receipt and native output show it.
Solver failure stops the flow without retries or fabricated frames. The owned
Fluent inspection was closed to release the existing solver slot. Other user
applications and saved models are preserved.

## Scientific gates still open

|Stage|Status and required evidence|
|---|---|
|Mechanical shell rupture|BLOCKED: compatible matrix fracture resistance, capsule-shell failure/fracture calibration, matrix–shell interface strength/energy, loading conditions and uncertainty|
|Curing|BLOCKED: approved target DCPD/catalyst formulation, catalyst activity/location/loading, conversion–time–temperature and gel/rheology data|
|Mechanical recovery|BLOCKED: matched virgin/damaged/healed tests or calibrated healed material/interface law under equivalent loading|
|Other crack-flow cases|BLOCKED until upstream numerical acceptance; geometry files are not completed simulations|
|Physical validation|NOT ESTABLISHED; requires independent compatible measurements|

Passing an image, schema, conservation or two-cell screen cannot close these
gates. No new alias admitting CFD02–CFD05 is written by this diagnostic. No
mechanical rupture, curing or recovery output is manufactured. The request for
actual data paths/references is pending; independent numerical work continues.

Rollback: this adds a new script/report/run directory only. Original solver
sources, failed acceptance evidence and working service configurations remain
unchanged. Preserve any failed or incomplete new run as diagnostic evidence.
