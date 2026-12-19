# Stabilization and conditioning evidence

Execution v20261116_06C2; 2026-11-16 Asia/Calcutta. Python/native versions: ENVIRONMENT.json. Inputs and SHA-256: SOURCE_ARTIFACT_MANIFEST.json and PACKAGED_SOURCE_MAPPING.json. Frozen input criteria: FROZEN_STAGE6C_CRITERIA.json.

Metadata records KEYOPT15=0, automatic stabilization may apply in the first load step. It is incorrect to claim stabilization was explicitly disabled. All saved closed detection points in the original3-mesh series have SDAMP=0 at the six saved substeps (NATIVE_STABILIZATION_SAMPLES.csv). This limits evidence to saved states. It does not prove no stabilization was used during unsaved nonlinear iterations.

Native ENG records were independently inspected for all24 mesh/substep combinations including the new graded case. Every available record has11 entries. The release261 binary schema identifies SENE as elastic strain energy and AENE as artificial hourglass energy; DENE is a different entry in the21-entry extension. These saved11-entry records have no separately identified DENE. NATIVE_ENERGY_SCHEMA_AUDIT.csv leaves DENE_J blank, not zero. Neither AENE nor contact work is silently converted to stabilization energy.

Historical maximum total work-energy residual2.3694665e-7 remains a useful total-energy check, not a separately measured damping-energy value. The new graded solve's ENG fields are archived, but a complete independent incremental external-work/contact-work audit was not repeated for that trial. Its total energy qualification is therefore conditional. Separate artificial stabilization dissipation remains BLOCKED until supported output/history or an independently justified bound is available. Supported future output must be planned explicitly; old binaries cannot supply absent entries.

Corrected MN-unit cases remove the huge numeric stiffness warning, but small force-reference warnings remain. Minimum pivots are0.377925467/0.152774659/0.09878005116 in the uniform cases and0.0909280956 in the graded case. They are dimensionful solver diagnostics, not condition numbers. No dimensionless conditioning improvement is established, no CNVTOL/MINREF/global setting changed.

Official schema: [ANSYS261 Results File Description](https://ansyshelp.ansys.com/public/Views/Secured/corp/v261/en/ans_prog/Hlp_P_INT1_2.html), ENG record11/21-entry layouts. Eligibility of contact stabilization and saved coefficients are interpreted with the release261 CONTA174 reference. Missing dissipation is preserved as a blocker.
