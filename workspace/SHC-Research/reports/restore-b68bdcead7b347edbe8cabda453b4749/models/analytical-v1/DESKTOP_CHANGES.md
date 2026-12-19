# Desktop working-copy changes

Upstream: immutable imported archive 9e20085dd0f6. Original source hashes are in UPSTREAM_SOURCE_HASHES.json.

1. `corrected_model/phase4/threeRegionModeKernels.m`: evaluate the documented k=[1,3,-2,-4] elasticity basis by direct formulas instead of generating functions through Symbolic Toolbox. No symbolic residual/fullSym objects are supplied. The historical symbolic verification runner requires the original symbolic implementation and licensed toolbox. Numerical equilibrium/pole tests and the 16 independent mechanics checks passed. The inherited nu=0 basis singularity remains outside supported use.
2. `framework/+shm/runStudy.m`: report solver status as NOT_EXECUTED_IN_THIS_RUN, avoiding the stale laptop assertion that solvers are unavailable.

Desktop wrapper, tests, Prefect integration and backups live outside the upstream source tree. Optimization tests requiring absent toolbox functions are explicitly excluded. New conditional numerical results are not physical validation.
