# Initial test findings — preserved

The first run of18 new methods produced16 passes and2 failures.

1. Pure infinitesimal rotation gave1.1863835465623727e-13 N/m numerical residue. The test incorrectly demanded an absolute1e-20 N/m despite the predeclared normalized1e-10 invariant criterion. It now evaluates the residue normalized by the reference FE J; the scientific criterion is unchanged. This is floating-point cancellation, not an admitted physical nonzero J.
2. A NaN inserted outside the selected domain was not rejected because integration only inspected its selected final sum. `integrate` now checks all supplied G/stress/W/dV arrays for finite values before selection. The failing corruption test is retained.

No reference-error, mesh, contour, energy-release or field-equivalence threshold was changed. These are implementation/test corrections before gate assessment, not suppressed failures.
