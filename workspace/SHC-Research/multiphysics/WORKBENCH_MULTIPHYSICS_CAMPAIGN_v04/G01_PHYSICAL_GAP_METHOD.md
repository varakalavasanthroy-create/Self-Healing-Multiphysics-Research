# G01 Mode I common-projection gap

The L0 and L1 checks use the archived native POST1 displacements, the hashed native RSTs and the original quadratic triangular face maps. They describe the represented finite-element surfaces. Local discretization error, fracture-front singularity convergence and physical load-path uncertainty are separate.

## Continuous geometric screen

The two crack skins are parameterized over the same conforming rectangular reference plane. The topology check confirms planar positions, straight-sided quadratic reference faces, common edge nodes, a simple rectangular boundary and the expected disk Euler characteristic. Let a point on either reference skin be (p=(x,z)). Its deformed horizontal coordinates are (F_s(p)=p+u_{s,xz}(p)). Its height is (h_s(p)=u_{s,y}(p)), since the undeformed crack lies in (y=0).

The displacement gradients are affine within each quadratic triangle. The maximum Frobenius norm of their values at the three corners therefore bounds the in-plane gradient over the triangle. The same vertex test bounds the height-gradient norm. Taking the largest value over all triangles bounds increments along any line segment in the convex reference rectangle. The observed in-plane Lipschitz bounds are below 0.00022 across both deformed meshes. The maps are injective, since (lVert F_s(p')-F_s(p)Vertge (1-L_{s,xz})lVert p'-pVert).

For a point (q) in both deformed projected domains, let (F_mathrm{upper}(p)=q) and (F_mathrm{lower}(p')=q). The reference-plane offset is bounded by (lVert p-p'Vert le lVert u_{mathrm{upper},xz}(p)-u_{mathrm{lower},xz}(p)Vert/(1-L_{mathrm{lower},xz})). The resulting vertical gap is bounded below by the matched-parameter vertical difference minus (L_{mathrm{lower},y}/(1-L_{mathrm{lower},xz})) times the local tangential displacement difference. The implementation uses the larger factor obtained by exchanging the two skins.

The matched differences are written in a quadratic triangular Bernstein basis. Its weights are nonnegative and sum to one. If each opening coefficient exceeds the factor times the corresponding tangential coefficient's norm, the whole triangle has nonnegative gap on the shared projected domain. A 2 fm engineering arithmetic allowance is deducted from positive controls. Equal native node IDs across the shared crack front give exact zero differences, including the quadratic edge controls. The numerics are an engineering bound with floating-point allowance and no directed-rounding implementation.

## Physical coordinates and normals

The tabulated common points span the interior with additional logarithmic spacing starting 2 nm behind the undeformed crack front. Each skin is independently inverted at every common deformed ((x,z)) point. Differentiating the quadratic interpolation and applying the inverse in-plane deformation gradient gives the deformed surface normals. They are both oriented toward positive (y) for comparison. The vertical separation projected on the lower normal has the same sign as vertical separation because its (y) component is strictly positive.

| Retained state | TRI6 faces | Interior sample gap range | Conservative continuum minimum | Smallest positive guarded Bernstein control |
|---|---:|---:|---:|---:|
| L0 terminal | 836 | 0.001355 to 8.304284 nm | 0 at shared front | 0.876525 nm |
| L1 terminal | 1,507 | 0.001701 to 8.317719 nm | 0 at shared front | 0.748586 nm |

No negative gap was found across 8,829 shared physical points. All native triangles passed the sign certificate. A control value is a polynomial coefficient, so the smallest positive control does not imply a uniform gap floor near the bonded front. The roundtrip residuals of the inverted samples were below floating-point resolution for the retained fields. The per-sample arithmetic allowance is 2 fm.

Across identical projected points the L1–L0 gap difference is 0.028394 nm RMS and 0.213874 nm maximum. The relative RMS difference is 0.533%. Within 0.5 µm of the reference front the maximum difference is 0.091207 nm. The two-mesh comparison is a sensitivity measurement rather than a bound on finite-element error. The sign certificate applies independently to each mesh. It also applies to the parts of the deformed faces whose projected domains overlap. A new nonlinear path requires separately verified saved substeps and, where relevant, contact-active verification.

The new historical-terminal sign certificate does not trigger the matched frictionless comparison under the projection arithmetic screen. Any failed sign certificate at a native substep remains a trigger. This assessment supports contact review within its computational scope. It leaves fracture qualification and Stage 6D approval separate.
