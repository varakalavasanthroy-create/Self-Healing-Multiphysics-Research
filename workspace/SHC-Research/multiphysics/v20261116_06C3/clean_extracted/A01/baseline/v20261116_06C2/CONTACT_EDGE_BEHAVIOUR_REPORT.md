# Spatial-error localization and edge behavior

Execution v20261116_06C2; 2026-11-16 Asia/Calcutta. Python/native versions: ENVIRONMENT.json. Inputs and SHA-256: SOURCE_ARTIFACT_MANIFEST.json and PACKAGED_SOURCE_MAPPING.json. Frozen input criteria: FROZEN_STAGE6C_CRITERIA.json.

New diagnostic masks were recorded before evaluation: END |z|>.8mm, then FRONT x>-.1mm, BACK x<-.9mm, and INTERIOR remainder. They form a disjoint full-patch union. These bands diagnose geometry and cannot replace full-patch admission.

| Region | Area fraction | Squared-error share | L1 | L2 | Linf |
|---|---:|---:|---:|---:|---:|
| FULL | 100.00000% | 100.00000% | 12.73415% | 17.48568% | 55.19863% |
| END | 19.87578% | 49.86825% | 31.96252% | 32.37614% | 55.19863% |
| FRONT | 7.96266% | 15.48945% | 22.98018% | 24.89358% | 41.74718% |
| BACK | 7.96266% | 15.48693% | 22.97949% | 24.89287% | 41.74590% |
| INTERIOR | 64.19891% | 19.15538% | 6.27704% | 9.13590% | 25.62433% |

The edge bands contain80.8446% of middle-to-fine squared error. END alone contributes49.8682% on19.8758% of area. Contact faces are initially coincident across the entire fixed rectangular patch. Saved final Gauss samples are closed/sliding status2; the evidence does not establish a moving physical contact boundary. Pressure gradients and peak positions change with discretization.

Native pressure maximum occurs1.2113248654 axial cells from the end for all three uniform levels: physical distance605.662/302.831/201.887micrometres while dz500/250/166.667micrometres. This collapse is numerical boundary-layer evidence. Native p-KN*PENE is below9.82e-8 relative at the saved samples, consistent with negligible saved multiplier contribution and a penalty-dominated response. Shared front and constrained end/outer nodes have zero relative normal jump, whereas interior pressure requires small finite numerical overlap. The reconstructed profile therefore transitions and overshoots over mesh-dependent layers. This explains why similar maxima need not give coordinate-matched fields.

The hypothetical form p_h(d)=p_bulk f(d/h) illustrates how a shrinking layer can retain pointwise differences when h changes. It is a diagnostic explanation, not proof that a continuum contact singularity exists or that the frozen Linf requirement is impossible. No criterion is revised. Directly examining native samples avoids confusing interpolation-created overshoot with a measured pressure peak: native maxima are about7.80MPa; mapped Gauss-polynomial extrapolation can exceed them.

One justified axial grading trial refines the end layer4.89x at unchanged element count, but still gives full-patch L1=9.06018%,L2=19.62256%,Linf=71.35763% against the uniform fine mesh. This is a mesh-grading sensitivity comparison, not another consecutive level of the uniform series and not a completed graded convergence study. No second unplanned solve was launched.

Quality-error Pearson correlations0.27927/0.30562 for middle/fine underlying contact-face solids are modest and do not establish causation. All supported evaluated final Jacobians remain positive. High-aspect/wedge warnings are not dismissed. Three scientific figures and raw tables preserve full fields, profiles and correlation.
