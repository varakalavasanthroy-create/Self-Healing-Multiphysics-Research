# Next eligible checks

1. Review the proposed G01 opening-only stationary-window method for explicit approval. Pointwise crack-front work needs a dedicated near-tip resolution check against an independent displacement or interaction-integral measure. Approve the finite-window method only within its specified support and 10 nm loading.
2. Identify and match the target epoxy grade, hardener, cure and loading conditions. The current literature comparator is uncalibrated for G01. Physical initiation and any cohesive or XFEM propagation run require applicable resistance and constitutive evidence.
3. For independent A03, use the qualified 15 ns checkpoint. Establish a vent-local wall-wetting capillary balance and capture time-integrated explicit VOF face flux over a single step. The existing parent transfer is conservative, yet circular-test pressure agreement did not transfer into converged A03 transport. Use the two existing 16.5 ns failures to compare matched original-cell and resolved child-cell defects. Retain the frozen continuity and conservation requirements.

Verify the portable package from the project root without starting an engineering application.

```powershell
rtk proxy .venv\Scripts\python.exe -B multiphysics\WORKBENCH_MULTIPHYSICS_CAMPAIGN_v05\package_v05.py --verify multiphysics\WORKBENCH_MULTIPHYSICS_CAMPAIGN_v05\REPRODUCIBLE_EVIDENCE_PACKAGE.zip
```
