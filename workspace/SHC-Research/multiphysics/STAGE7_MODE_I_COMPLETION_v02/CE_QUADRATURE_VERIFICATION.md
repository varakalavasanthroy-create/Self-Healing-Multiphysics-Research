# Native verification of exact quadratic trace constraints

One Workbench Mechanical Static Structural solve compared the original G01 hotspot, a four-child trace, a directly prescribed sixteen-child trace and an identical sixteen-child trace enforced through linear constraint equations. The source displacement polynomial and the 39 MPa, 78.071691 J/m² provisional cohesive law came from the archived G01 result. The new child nodes evaluate the original quadratic trace and have no independent degrees of freedom. [Native result](CE_COUPON_03_RESULT.json)

The 288 scalar equations each have a unique slave term. Their right sides contain only parent degrees of freedom. Coordinate and displacement interpolation, rigid translations and virtual work were checked before dispatch. The native preview matched 104 imported solid-bound nodes, 14 supporting SOLID187 elements, 37 interface elements, all auxiliary command-created nodes and every constraint. The native worker held the established byte-zero solver lock with two cores and checked available memory and free space on C: and D:. [Preparation receipt](CE_COUPON_03_PREPARATION.json)

| Comparison | Native observation |
| --- | ---: |
| Largest recovered trace error | 6.87 × 10⁻²³ m |
| Direct sixteen-child versus constrained sixteen-child normal traction difference | 0 at saved output precision |
| Direct sixteen-child versus constrained sixteen-child separation difference | 0 at saved output precision |
| Relative external-work difference | 5.82 × 10⁻¹⁴ |
| Native damaged elements in the original triangle | 0 of 1 |
| Native damaged elements in the four-child trace | 2 of 4 |
| Native damaged elements in either sixteen-child trace | 5 of 16 |

All nine frozen coupon checks passed. The first native damage occurred at saved substep eight of twelve in both sixteen-child traces, and at substep ten in the four-child trace. The direct and constrained native damage patterns agreed at every saved state. These results validate the interpolation and force transfer on the prescribed quadratic trace. An equilibrated G01 comparison remains necessary.

The initial four-child preparation was preserved without native execution. The first extended import lacked the auxiliary nodes because External Model drops nodes unattached to imported solid elements. The accepted preparation imports the solid-bound nodes and creates auxiliary interface nodes through the supported Mechanical command object. The constitutive law, source trace and interface interpolation are preserved through that correction.

ANSYS specifies INTER204 with quadratic SOLID186 or SOLID187 elements. The degenerated INTER204 uses three integration points and provides no KEYOPT for replacing the integration rule. The enriched model retains the native element and uses sixteen child triangles on each unchanged parent trace. Its integration matrix differs from exact quadratic elastic work by at most 0.390625% in the dimensionless energy operator calculation. The independent Python and MATLAB analyses retain their separate scope. [ANSYS interface-element selection](https://ansyshelp.ansys.com/public/Views/Secured/corp/v261/en/ans_frac/strmodintdelam.html) · [ANSYS INTER204 reference](https://ansyshelp.ansys.com/public/Views/Secured/corp/v261/en/ans_elem/Hlp_E_INTER204.html) · [Constraint equation reference](https://ansyshelp.ansys.com/public/Views/Secured/corp/v261/en/ans_cmd/Hlp_C_CE.html) · [Independent matrix analysis](verification/COMPOSITE_TRACE_ALGEBRA.json)
