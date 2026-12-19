# Independent Mechanical and Fluent verification package

Prepared 30 October 2026. **Inputs and generator checks exist; no Mechanical or Fluent solver result is claimed.** The inspected `C:/Program Files/ANSYS Inc` contains `Shared Files` and no release solver directory. This limited installation check is not a claim that every possible remote installation was searched. MATLAB/PDE calculations elsewhere in the project remain a different source of evidence.

## Delivered files and execution boundary

`../ansys/generate_cases.py` generates actual MAPDL meshes, material assignments, loads, solves and quantity exports. `verification_parameters.json` contains existing verification working points, with their uncalibrated status. `generated_examples/` contains one intact-capsule deck and seven 3D crack decks. These examples are generated inputs, not completed analyses. The complete mesh/domain/front study is generated with:

```powershell
& '<usable-python.exe>' engineering_enhancement/framework/ansys/verify_generator.py
& '<usable-python.exe>' engineering_enhancement/framework/ansys/generate_cases.py --output engineering_enhancement/framework/ansys/generated_study
```

The default full study generates 9 capsule cases and 84 capsule-free 3D cases: three meshes, two radii, two front-length/radius ratios, seven loading families. Generation does not launch ANSYS. A solver operator must first inspect mesh quality and crack-extension directions, confirm installed element/CINT support and license, and run each deck in its own directory. Retain the exact solver invocation, version, `.out`, `.err`, `.rst`, hardware and elapsed time. A nonempty CSV does not establish a valid solve.

This replaces the *use* of the legacy ANSYS deck for new studies, while preserving the original source. That old exporter leaves materials unassigned by region, meshes only once after overwriting `ESIZE`, applies all-boundary pressure and symmetry, gives the liquid artificial shear support, and comments on exports without writing them. The original promoted file presence to `feaValidated=true`; the separate corrected copy now keeps readiness/validation false and labels any imported data unverified. Use the new generator and independent result review for new cases.

## A. Intact three-region capsule, pressure-only liquid

Geometry is a quarter meridional annulus, revolved about global Y: X is cylindrical radius, Y axial position, Z hoop direction. The shell occupies `a<=R<=b`, matrix `b<=R<=Rdom`; shared shell/matrix nodes implement perfect bonding. Every element receives material 2 (PMMA) or 1 (epoxy) explicitly. PLANE183 has `KEYOPT(3)=1`; symmetry is `UX=0` only on X=0 and `UY=0` only on Y=0. No liquid solid elements are created. The three regions are retained physically as elastic matrix, elastic shell and uniform core pressure/volume response.

For the existing ahead-tip Mode I reference, let `p=KI/sqrt(2*pi*d)`. In the crack frame the remote tensor is `diag(p,p,2*nu_m*p)`. Align the axisymmetric Y axis with the third principal direction. With `H=(2*p+2*nu_m*p)/3` and `S=2*nu_m*p-H`, the required tensor is the sum of hydrostatic `H*I` and deviatoric `diag(-S/2,S,-S/2)` in radial/axial/hoop order.

The outer boundary uses the **matrix affine strain**, not the analytical capsule response: hydrostatic strain `H/(3*K_m)` in every direction; deviatoric radial strain `-S/(4*mu_m)` and axial strain `S/(2*mu_m)`. This approximates the infinite-domain load and therefore needs the explicit domain study. The corresponding remote traction is `t=sigma*n`, not scalar pressure: `t_X=p*n_X`, `t_Y=2*nu_m*p*n_Y`. Normal/tangential components depend on polar angle. Prescribing affine displacement avoids an incorrect scalar-traction substitute; do not prescribe both on the same DOF.

The hydrostatic core closure is obtained from ANSYS's own displacement response:

1. Solve A with hydrostatic exterior displacement and zero cavity traction; integrate cavity volume strain `epsA`.
2. Solve B with exterior fixed and cavity pressure of 1 Pa; integrate volume strain per Pa `epsB`.
3. Compute `pfluid=-Kcore*epsA/(1+Kcore*epsB)` and solve the hydrostatic case with that pressure.
4. Solve the deviatoric case with zero inner traction. Its n=2 volume change vanishes in the continuum spherical problem; check its numerical residual with refinement.

Here pressure is positive in compression and volume expansion is positive. The cavity force is consistently integrated as `int 2*pi*X*N*(-dY/dxi,dX/dxi) dxi`, pointing from liquid into solid for positive pressure. The same load vector contracts with actual nodal displacement to give `DeltaV` by virtual work. The modeled half-core reference volume is `2*pi*a^3/3`. This is a linear discrete fluid-volume closure, not a nearly incompressible elastic core or a calibrated FSI model.

Exported `liquid_residual.csv` checks `pfluid+Kcore*DeltaV/V`. Hydrostatic tension can predict negative gauge pressure. **Initial absolute pressure, vapor pressure and cavitation/nucleation behavior are missing.** A negative gauge result cannot be accepted as physically sustainable without that information; a cavitating core requires a changed constitutive branch. Initial pressure/prestress, compressible gas, finite deformation, leakage and rupture are outside this benchmark.

`hydro_stress.csv` and `deviator_stress.csv` contain actual ETABLE **element means** with material ID and all four axisymmetric stress components. Displacement CSVs contain actual nodal displacement. `review_results.py` sums matching stress tensors before computing principal/max-shear stress; it does not add scalar peak stresses. No nodally averaged/integration-point maximum is implied. Element means may underestimate peaks; use refinement and, for final rupture probability, release-supported integration-point extraction and shell-volume quadrature. Radial tractions at element centres are diagnostics; independent inner/outer interface traces remain required for a quantitative continuity claim.

This capsule deck verifies a locally uniform **Mode I tensor specialization**. It does not validate a cracked specimen, arbitrary rotated mixed tensor, capsule rupture or transport. General tensor verification needs six independent symmetric basis loads and rotation checks against the enhanced MATLAB model; arbitrary crack/capsule geometry needs a 3D fluid-pressure cavity or staged linear hydrostatic/deviatoric construction with a checked volume constraint.

## B. Real 3D capsule-free crack inputs for all seven families

The generator supplies families I, II, III, I-II, I-III, II-III and I-II-III. Positive components use the same reference amplitude to exercise signs; these equal-amplitude combinations are verification choices, not measured material loading ratios. Repeat signed amplitudes and unequal ratios before interpreting general behavior.

The solid is a cracked circular cylinder. Local X points ahead of the tip, Y is crack normal, Z the straight front. The slit is X<0,Y=0. Coincident face nodes behind the front are deliberately distinct; only the tip line is shared. SOLID185 has explicitly assigned isotropic matrix material, positive-volume bricks and documented prism degeneration at the tip. These are linear elements without quarter-point singularity; convergence must establish whether a finer or quadratic singular mesh is needed.

Boundary displacements are independently specified leading LEFM fields on the outer cylinder and both end planes. They are not MATLAB shell stresses. For `A=sqrt(r/(2*pi))/(2*mu)`, `s=sin(theta/2)`, `c=cos(theta/2)`, `kappa=3-4*nu`:

```
ux=A*[KI*c*(kappa-1+2*s^2)+KII*s*(kappa+1+2*c^2)]
uy=A*[KI*s*(kappa+1-2*c^2)-KII*c*(kappa-1-2*s^2)]
uz=2*KIII/mu*sqrt(r/(2*pi))*s
```

The exact field is independent of Z; in-plane response is plane strain and Mode III has anti-plane warping. Prescribed ends intentionally reproduce this manufactured 3D benchmark; they are not free specimen surfaces. No 2D element is used to claim Mode III verification.

Crack-front and local normal definitions feed two CINT objects: `SIFS` with plane-strain auxiliary fields and `JINT`. Six contours are exported at interior front nodes using actual `*GET,CINT,...,DTYPE,K1/K2/K3/JINT`. Inspect `CINT,PLOT` in the installed solver before accepting the extension direction/sign. The expected reference is

`G=(KI^2+KII^2)/Eprime + KIII^2/(2*mu)`, `Eprime=E/(1-nu^2)`.

Compare actual signed K, J, displacements and stresses at nonsingular matched coordinates. Compare unwanted modes against the applied K-vector norm rather than dividing by zero. Reject the innermost discretization-sensitive contours; require a plateau of outer contours wholly inside the homogeneous matrix and away from boundaries. CINT interaction integrals require isotropic elasticity and a single material within their integration region; contact or a shell/interface crossing the domain prevents the simple homogeneous interpretation. [ANSYS CINT command and restrictions](https://ansyshelp.ansys.com/public/Views/Secured/corp/v252/en/ans_cmd/Hlp_C_CINT.html).

The study varies radial/angular/front meshes, cylinder radius and front length. Because both outer and end data are the exact leading field, a radius change with geometrically scaled mesh is mainly a scale-consistency check, **not evidence of physical specimen boundary independence**. For a finite loaded specimen, hold the near-tip mesh/load geometry fixed while enlarging outer boundaries and front length; compare its central front region with this benchmark. Report mesh, contour and physical-domain errors separately. A proposed initial 2% target for each chosen nonsingular observable is an engineering target, not a material constant or a passed result.

## C. Explicit crack/capsule/failure study after B

Use a finite specimen matched to an actual experiment. Remove the capsule first and verify its K/J/compliance; then insert the PMMA shell/liquid-pressure cavity, check material assignment and retain the same loading. Sweep standoff, lateral offset, `b/d`, mode mixity and both shear signs. A planar crack approaching a sphere is generally not axisymmetric.

Export the full stress tensor, principal stress/strain, maximum shear, shell displacement, interface normal/tangential traction, predicted initiation location/orientation, and shell-volume hazard integral using the actual reference volume. Compare complete tensors with the local-uniform analytical limit at large standoff. Near the capsule quantify its stress-gradient error rather than imposing the distant-field approximation.

Perfect bonding cannot predict debonding. Introduce separate calibrated matrix/shell interface and shell fracture mechanisms; a predefined cohesive seam restricts the path. Maximum tensile stress, maximum shear and Weibull tension are alternative testable initiation laws; select using PMMA capsule failure evidence. An initiation flag does not create a rupture hole. Resolve/open a measured or mechanically computed neck before CFD. Contact/friction and roughness require an independent calibration and invalidate simple contact-free CINT contours if they enter the integration domain.

## D. Fluent nonreacting transport specification

`../ansys/fluent_nonreacting_spec.json` is a solver-neutral, deliberately incomplete physical case sheet. Missing measured inputs are null. No release-specific TUI commands are invented. Configure its settings through the actual installed Fluent interface or a journal recorded in that release; retain the journal and resolved case/data files.

Build named regions for finite capsule, actual neck, connected crack gap and gas escape path. Patch finite liquid/gas volumes and record their integrated initial masses. A rigid completely liquid-filled sealed capsule cannot drain freely without gas replacement or shell compliance. An atmospheric liquid pressure inlet supplies unlimited liquid and therefore belongs only to the separately named Washburn benchmark. For the finite capsule use the actual air ingress/vent, initial gas pocket/compressibility or compliant cavity, and include all retained liquid in the ledger.

Mode II/III sliding is not a gap. Import deformed normal separation/contact/connectivity; return `NO_FLOW_DOMAIN` for a closed pure-shear case. Roughness dilation, mixed Mode I or a local capsule cavity must be demonstrated rather than inserted as a positive numerical floor. Verify neck dimensions and evaluate sidewall resistance for finite crack depth.

Start transient, laminar, isothermal air/liquid VOF, with actual density, viscosity, tension, contact angle and consistent absolute/gauge pressure. Use the supported interface-reconstruction and pressure/surface-tension treatment in the installed release. Compare vented and sealed/compressible-gas branches. Check a static interface first: sphere `Delta p=2*gamma/R`; 2D cylinder `Delta p=gamma/R`. Then compare broad-slit filling after inertial startup:

`L^2-L0^2=gamma*w*cos(theta)*t/(3*mu)` for full gap w.

Use the same initial wetted length, volume, gas pressure and geometry in the reference. For no-slip finite-width channels either include rectangular-duct resistance or use a truly 2D benchmark. Refine gap/neck/interface meshes and time step independently; initial trial of 8/16/32 cells through the smallest resolved positive gap and interface Courant <=0.25 is a study proposal, not universal certification. Refine iterations per step as well as residuals. [ANSYS VOF theory](https://ansyshelp.ansys.com/public/Views/Secured/corp/v252/en/flu_th/flu_th_sec_vof.html).

Export actual time, front definition/position, gas/liquid pressure, velocity/neck flow, reservoir/neck/crack liquid masses and cumulative boundary mass fluxes. Compute `M0+Min-Mout-Mstored` independently and normalize by actual supplied mass; refine until both fronts and mass residual converge. Record whether front means an alpha=0.5 contour or liquid-volume-equivalent length; they need not coincide in films/branching. Add measured ROMP conversion/rheology/energy only after nonreacting verification; gelled flow and post-gel reaction require separate descriptions.

## Evidence status

`generator_verification.json` records genuinely executed **input-generator checks**: material tags, mesh orientation, pressure resultant/volume quadrature, seven-family displacement jumps and open crack topology. It explicitly excludes MAPDL parsing/runtime and solver convergence. No solver output or measurement row is supplied. External prerequisites remain a usable ANSYS installation/license, checked cases, target-system materials/chemistry and independent measured data. [PLANE183 coordinate/output definition](https://ansyshelp.ansys.com/public/Views/Secured/corp/v252/en/ans_elem/Hlp_E_PLANE183.html), [SOLID185 prism requirements](https://ansyshelp.ansys.com/public/Views/Secured/corp/v252/en/ans_elem/Hlp_E_SOLID185.html), [official result retrieval](https://ansyshelp.ansys.com/public/Views/Secured/corp/v252/en/ans_cmd/Hlp_C_GET.html).
