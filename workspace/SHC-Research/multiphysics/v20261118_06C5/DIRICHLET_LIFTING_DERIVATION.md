# Prescribed-displacement lifting in the original cylinder

Stage 6C5 · 18 November 2026 · ANSYS MAPDL 2026 R1 · native metre/meganewton system

The saved AUX2/HBMAT export contains 1,584 free solid displacement equations and 21 internal multiplier equations. It omits all 1,431 prescribed solid equations, including 456 nonzero values in the input. Those values include roundoff-size entries. The maximum imposed displacement is 1 µm. The original deck defines no externally applied nodal force.

Define the paired closure as $Bu=u_{n,\mathrm{lower}}-u_{n,\mathrm{upper}}$, with initial clearance $g$. Compression is positive for the force multiplier. On active rows, the linearized equations with free and prescribed displacements are

    K_ff u_f + B_f^T λ = f_f − K_fc u_c
    B_f u_f            = g   − B_c u_c
    R_c                = K_cf u_f + K_cc u_c + B_c^T λ − f_c

For the native generalized coordinates η, the coupling is $C_f^Tη$. The saved native columns determine the change of variables between η and the pressure coefficient on each active pair. That change uses the reference Q1 basis area and the observed column orientation. A nonzero contact tangent contribution to structural stiffness, stabilization force or nonzero multiplier diagonal would require additional terms. The saved pure-Lagrange multiplier block is zero. Its free structural block differs from the separate solid block by 7.91×10⁻¹¹ relative.

The original element cards, nodes, material and SOLID185 integration setting were copied verbatim into the separate solid-only deck. WRFULL,1 assembled the 3,015-equation matrix before essential-DOF elimination and terminated the solution sequence before solving. AUX2 then exported that matrix and its map. The reconstruction matched the saved RST displacements to the original constraints within 2.12×10⁻²² m. It compared the native ENF summation with the independently restored $Ku$ after checking the ENF direction on the known upper compression boundary. The relative difference was 4.63×10⁻⁸. [MAPDL 2026 R1 Command Reference, HBMAT and WRFULL](https://ansyshelp.ansys.com/public/Views/Secured/corp/v261/en/pdf/Ansys_Mechanical_APDL_Command_Reference.pdf)

| Check | Result |
| --- | ---: |
| Norm of $K_{fc}u_c$ | 23.8842701474 N |
| Saved reduced physical RHS norm | 2.5032×10⁻¹⁵ N |
| Maximum active $B_cu_c$ | 0 m |
| Maximum active gap equation RHS | 2.1431×10⁻¹⁹ m |
| Maximum active gap residual | 2.4074×10⁻³⁵ m |
| Free-equilibrium residual with zero lifting applications | 4.12034 |
| Free-equilibrium residual with one lifting application | 1.0387×10⁻¹⁴ |
| Free-equilibrium residual with two lifting applications | 4.12034 |
| Relative reconstructed support reaction error | 7.7058×10⁻¹⁵ |

The free residual is scaled by the larger of the native support-reaction and assembled internal nodal force norms. The saved near-zero RHS agrees with a nonlinear residual, while the total equilibrium force after elimination is the calculated lifting vector with its opposite sign. The released data preserve these vectors separately. The reduced matrix and its map do not contain the full coupled constrained columns, and HBMAT does not timestamp each Newton iteration. The independent solid assembly plus saved contact samples suffice for this final-state equilibrium reconstruction. A general coupled tangent lifting implementation, including nonzero contact tangent contributions on prescribed DOFs, would require additional evidence.

See [prescribed-displacement verification](PRESCRIBED_DISPLACEMENT_VERIFICATION.json), [equilibrium CSV](NATIVE_EQUILIBRIUM_RECONSTRUCTION.csv) and [partition vectors](LIFTING/PARTITION_VECTORS.json). Native force is converted from MN to N by 10⁶. Native stress is in MPa and converted to Pa by the same factor. A basis area in m² converts pressure to force. The benchmark uses the homogeneous solid with $E=3.4$ GPa and $\nu=0.35$.
