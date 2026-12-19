# G01 crack volume from native displacement fields

The original G01 crack has a geometric volume of **0.540682 pL** at **50 nm** support separation in the saved V11 result. Dividing by the 18,841.95 µm² reference crack area gives a mean equivalent aperture of **28.6957 nm**. The verified V11 ligament and PMMA shell remain intact. This result quantifies the volume between the existing external crack faces under load. The cavity has no demonstrated route to that volume.

## Source and method

DPF read the five displacement states directly from the archived, SHA-256-verified Workbench RST. The readback bound the crack-face pairs and split-front node identities to the historical L0 discretization. The V11 connectivity check confirmed the 3,702 hydrostatic fluid elements and 211 matrix-strip cohesive elements. All 1,055 stored matrix-strip facet-state damage-energy entries are zero. Where the RST omits an eliminated coupled node, the original prescribed identity supplies its displacement.

Quadratic face pairs were integrated with two independent geometric formulas. The first integrates the signed determinant of the sweep from one deformed surface to the other. The second integrates the boundary flux of the position vector divided by three using top and bottom faces and virtual ruled edge caps. Shared internal side faces cancel. The caps define a geometric measure at the crack boundary. They supply no physical walls, damage or fluid connection.

The tests recover known constant and quadratic openings, preserve volume under rigid translation and face orientation reversal, and return a negative signed measure when the faces cross. Four- and six-point quadrature in each integration direction agreed within **9.86 × 10⁻³² m³** in every saved state. The two formulas agree to the same maximum absolute difference. No loaded-state quadrature volume is negative. The independent V11 full-face separation certificate remains the basis for the loaded gap qualification. The unloaded reference retains its signed arithmetic residual of **−2.19 × 10⁻³⁷ m³**, consistent with numerical roundoff and the inherited unresolved strict sign check.

| Support separation | Capped geometric volume | Mean equivalent aperture |
| ---: | ---: | ---: |
| 12.5 nm | 0.134071 pL | 7.11554 nm |
| 25.0 nm | 0.268934 pL | 14.27316 nm |
| 37.5 nm | 0.404516 pL | 21.46893 nm |
| 50.0 nm | 0.540682 pL | 28.69566 nm |

At 50 nm, integrating only the normal opening over the original reference plane yields 0.540713 pL. The 0.00583% difference is the correction from the deformed geometry on this particular mesh and load. The cross-check quantifies integration and coordinate consistency. It provides no mesh, damage or physical model uncertainty estimate.

The disconnected volume also provides a negative control for fluid coupling. The inherited conditional equation of state recovered **44.962 kPa** using the native cavity-only volume, within **16.5 Pa** of the stored pressure. Deliberately adding the unrelated external crack volume to the cavity would instead give **25.273 kPa**, below the historical **30 kPa** screening floor. This is the consequence of an invalid transfer assumption. It supplies no pressure estimate for a real connected crack. [Negative-control calculation](DISCONNECTED_VOLUME_NEGATIVE_CONTROL.json)

The machine-readable output retains each face-pair volume and the input SHA-256 values. It can serve as a reference for future transfer verification when a structural result establishes an actual connected breach. It does not admit production CFD. [Saved-state decisions](G01_V11_EXTERNAL_CRACK_TRANSFER_DECISION.json) · [Volume and aperture data](G01_V11_EXTERNAL_CRACK_GEOMETRIC_VOLUME.csv) · [Plot](G01_V11_EXTERNAL_CRACK_GEOMETRIC_VOLUME.png)
