# Conservative contact-force reconciliation

Execution v20261116_06C2; 2026-11-16 Asia/Calcutta. Python/native versions: ENVIRONMENT.json. Inputs and SHA-256: SOURCE_ARTIFACT_MANIFEST.json and PACKAGED_SOURCE_MAPPING.json. Frozen input criteria: FROZEN_STAGE6C_CRITERIA.json.

The old quantity labelled native contact force was the sum of the first four contact-side entries of native ENF. At x=0 the contact and target share crack-front global node IDs. Opposite contact/target forces cancel on the same global DOF in that native vector. Thus it is not an unmerged one-sided traction resultant. The complete0.91% difference is localized to front-row elements; the rest agrees to stored-field precision.

At each2x2 Gauss point compute oriented area vector dS=(dx/dxi cross dx/deta)w, F=sum(p dS), nodal traction f_i=sum(N_i p dS). Reference +Y lower-to-upper is used; the equal opposite contact-side force is -f_i. Before comparing to native ENF, zero the shared-node entries to represent cancellation, preserving nonshared entries and native contact/target action-reaction. A separate DERIVED restored one-sided total adds these cancelled contributions to the saved native-side sum. It must not be relabelled a newly exported native unmerged force.

| Mesh | Pressure quadrature N | Native merged-side N | Cancelled shared-node N | DERIVED restored N | Relative residual |
|---|---:|---:|---:|---:|---:|
| compression_s1_fkn1 | 8.6790603930 | 8.4319559336 | 0.2471044941 | 8.6790604276 | 3.99e-09 |
| compression_s2_fkn1 | 9.7601332256 | 9.6264085285 | 0.1337246884 | 9.7601332170 | 8.84e-10 |
| compression_s3_fkn1 | 10.1380526631 | 10.0465971446 | 0.0914555526 | 10.1380526971 | 3.36e-09 |

For fine mesh max native nodal-vector residual1.0515425162560543e-9N. Reference/deformed Fy integrals differ7.233061705136379e-9 relative. Actual deformed surface Jacobians and normals were evaluated separately; the solver uses NLGEOM OFF, so its reference geometry is the primary equivalent comparison. Free-body native reaction equilibrium is distinct from this contact-side internal resultant. Per-element paired action-reaction residuals are stored in NATIVE_FORCE_RECONCILIATION.csv. The graded trial's normalized full-body reaction imbalance is7.358064e-16. No global reaction total is asserted to equal contact force: the body also carries traction through its intact ligament.

The old10.04659708137N used lower-precision summation. Float64 accumulation of the same records gives10.04659714457N, a6.32e-8N accounting difference, far below the0.0914555N shared-DOF cancellation. No threshold was chosen to excuse that discrepancy. Conservative accounting explains it to3.36e-9 relative, inside the preserved5% force screen. This clears the force-definition discrepancy only. Spatial pressure remains rejected. Analytic constant/linear QUAD4 and rotated-vector tests independently verify the integration machinery.
