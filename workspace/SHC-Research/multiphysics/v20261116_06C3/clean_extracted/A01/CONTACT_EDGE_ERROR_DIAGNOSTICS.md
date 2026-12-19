# Pressure-trace and contact-edge diagnosis

Execution v20261116_06C3; 2026-11-16 Asia/Calcutta. Software: ENVIRONMENT.json. Native sources, units, material/BC and mesh provenance: NATIVE_EXPORT_MANIFEST.json and native_exports/*.json. Baseline hashes: BASELINE_SOURCE_MANIFEST.json. Predeclared limits: DIAGNOSTIC_PLAN.json.

The actual three uniform meshes and one cosine-graded mesh were re-exported read-only from their native RSTs. Final time1.0,contact/target IDs,material,coordinates,paired displacements,Gauss pressure/PENE/KN/status,elemental ENF and adjacent-solid ENS were used. Original raw fields are unchanged and each export is SHA-pinned. All saved contact samples are closed/sliding status2. No moving contact-patch boundary was observed. Traces use the same reference-plane physical coordinates x=-0.483mm or z=0.037mm across all meshes; reference geometry is appropriate to the native NLGEOM OFF formulation. These are labelled reconstructed traces, not directly exported native target-projection coordinates.

| Native condition | Native pressure vs independent operator,areaL2 | Native solid traction vs affine reference,areaL2 | Pressure-integral bias to affine reference | Free trace rank / pressure samples |
|---|---:|---:|---:|---:|
| compression_s1_fkn1 | 0.00501311% | 0.00374808% | -20.474673% | 21/128 |
| compression_s2_fkn1 | 0.00650835% | 0.00517428% | -10.568915% | 105/512 |
| compression_s3_fkn1 | 0.00770152% | 0.00623345% | -7.106079% | 253/1152 |
| AXIAL_EDGE_COSINE_A01 | 0.00895670% | 0.00722363% | -3.443494% | 253/1152 |

The strongest evidence is that the actual constrained trace operator predicts the native pressure with maximum0.0089567% relative areaL2 error, far below the predeclared0.5% diagnostic limit. Native mapped solid traction is within0.0072237% of the uniform reference. The pressure oscillations therefore track the discrete contact trace/constraint space, rather than a demonstrated continuum singularity. Native solid traction means native element-nodal extrapolated stress, with repeated collapsed-corner node values averaged,then mapped over the face. It is not a direct stress integration-point export or a substitute Gate6A observable.

Original middle/fine fixed161-grid errors remain12.7341532%,17.4856842%,55.1986318%. Additional superposed physical-area integration gives12.7254528%,17.4762064%,55.5492769%. L2 and one-sided cell-closure extrema are exact for the retained piecewise bilinear representation; absolute-L1 is integrated analytically in x and sign-split with checked Gaussian order in z. All methods retain the full patch. Element-mean and nearest-Gauss reconstructions also fail. Thus sampling/interpolation changes the numbers but does not explain away the failure.

Exact area masks retain END |z|>.8mm,then FRONT x>-.1mm,BACK x<-.9mm,INTERIOR remainder. Squared-error shares: END49.88207%;FRONT15.51986%;BACK15.51734%;INTERIOR19.08074%. These diagnose edge concentration without masking the acceptance region.

The graded mesh improves absolute reference force bias from-7.10608% to-3.44349%,and raw pressure-to-reference areaL2 from26.64796% to18.54105%. Those improvements are different from intermesh convergence: fine/graded frozen comparisons9.06018%,19.62256%,71.35763% still fail. One graded mesh does not establish a refinement series. Maximum aspect warning142.4 and SOLID185 wedge warnings remain unresolved. Matching the representation across all four meshes supports a dominant trace-space cause; it does not prove aspect ratios harmless in general.

The first adaptive absolute-integral attempt emitted a SciPy IntegrationWarning and is preserved in analysis_attempts/L1_ADAPTIVE_A01. A subsequently insufficient128-point Gaussian guard and one diagnostic NameError are recorded in L1_GAUSSIAN_A02. The final algorithm uses sign splitting and16..512-point Gaussian order convergence at unchanged1e-11 local scaled tolerance. No warnings were hidden and no physical input or scientific threshold was relaxed. The frozen pointwise norms and L2/extremum calculations were independent of that quadrature issue.
