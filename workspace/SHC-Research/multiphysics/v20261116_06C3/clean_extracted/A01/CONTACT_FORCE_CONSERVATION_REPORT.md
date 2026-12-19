# Force accounting,spatial transfer and reference bias

Execution v20261116_06C3; 2026-11-16 Asia/Calcutta. Software: ENVIRONMENT.json. Native sources, units, material/BC and mesh provenance: NATIVE_EXPORT_MANIFEST.json and native_exports/*.json. Baseline hashes: BASELINE_SOURCE_MANIFEST.json. Predeclared limits: DIAGNOSTIC_PLAN.json.

The Stage6C2 shared-global-node cancellation explanation is independently reproduced from raw native elemental ENF and actual mesh shape functions. At shared crack-front DOFs,equal/opposite contact/target nodal forces cancel. A saved contact-side merged vector is not an unmerged one-sided pressure resultant. The restored quantity below is DERIVED; it is not a new native unmerged-force export.

| Case | Native Gauss pressure integral N | Native merged-side sum N | Derived restored one-sided N | Accounting relative residual |
|---|---:|---:|---:|---:|
| compression_s1_fkn1 | 8.6790603930 | 8.4319559885 | 8.6790604826 | 1.03e-08 |
| compression_s2_fkn1 | 9.7601332256 | 9.6264085373 | 9.7601332258 | 1.9e-11 |
| compression_s3_fkn1 | 10.1380526631 | 10.0465971022 | 10.1380526548 | 8.19e-10 |
| AXIAL_EDGE_COSINE_A01 | 10.5377717310 | 10.4427101575 | 10.5377717078 | 2.2e-09 |

C3 explicitly promotes stored float32 ENF to float64 before force-unit scaling and element summation. C2 scaled/summed each stored element vector in float32 before the outer Python accumulation. Fine merged-side totals differ by-4.2350704e-8N; C3 restored relative residual8.1884e-10 instead of C2's3.3586e-9. This is a precision/accounting correction,not a physical or solver change. All four native RST hashes match the pinned sources. ENF_PRECISION_AUDIT.json retains both arithmetic routes.

The full-patch finite-volume transfer integrates each bilinear source over exact source/target intersections. Cell-centroid integration is exact for a bilinear field on each rectangular intersection. Summed transferred force differs from native Gauss integration by at most8.8818e-16 relative on81/161 target grids. No nodal CAREA approximation,force normalization,edge clipping or pressure rescaling is used. Point-sampled means have separate aliasing bias recorded in CONTACT_FORCE_TRANSFER.csv. Conservation does not establish spatial pressure convergence.

Accounting closure and reference accuracy are distinct: fine raw pressure force10.138052663N is7.10608% below the conditional affine reference10.913580247N. The constrained trace projection predicts almost the same deficit. A weak-null stress-anchored family preserves free-DOF forces but changes the total one-sided force by0.774967N on the fine mesh. That candidate is not conservative to the original native total,changes constrained reaction allocation and cannot be called an accepted correction. Native/reconstructed accounting is reconciled to stored precision; physical pressure qualification remains rejected.
