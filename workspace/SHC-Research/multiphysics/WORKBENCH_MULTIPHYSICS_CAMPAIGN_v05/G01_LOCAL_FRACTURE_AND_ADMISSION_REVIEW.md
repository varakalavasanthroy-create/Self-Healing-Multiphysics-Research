# G01 Mode I local fracture verification

## Model and stationary variation

The source solutions are the archived native coupled SOLID187 and HSFLD242 G01 Mode I models with the 1.5 GPa liquid bulk modulus and the original fixed tensile displacement. Provenance checks tie each native result to its deck, aperture, displacement and mesh. The near-front variation uses only epoxy tetrahedra. The inner shell and cavity geometry are stationary under the compact virtual shifts. The capsule and cavity still affect the solved displacements throughout the model. The front and adjacent faces use matched straight-sided quadratic tetrahedra. The archived L1 mesh increases front segments from 105 to 157, reducing segment length from 2.977 µm to 1.991 µm. [Sources and patch checks](G01_LOCAL_FRACTURE_DIAGNOSTICS.json)

For a unit virtual extension in positive x, assign scalar \(q_h\) to the movable vertices and interpolate it linearly inside each tetrahedron. Constrain the mid-side mesh coordinates to remain at the edge midpoints. For the sampled terminal displacement \(u_h\), compute the configurational flux \(F_j = \sigma_{ij}\partial_x u_i-W\delta_{jx}\) and normalize \(\int F\cdot\nabla q_h\,dV\) by \(\int_\mathrm{front}q_h\,d\ell\).

Elastic stress and displacement gradients are linear per affine element. The four-point volume rule integrates the quadratic flux exactly to arithmetic precision. The normalizer measures the rate of change in one crack-face area. The stationary derivative, at fixed displacement boundary values, uses the elastic energy of the equilibrated model with cavity energy included. The outer displacement and pressure-coupled interfaces are held fixed in the virtual variation. A separate secant from re-equilibrated native models provides the direct energy-method cross-check. Physical propagation requires its own constitutive law and material calibration. [Parks, stiffness derivative](https://ntrs.nasa.gov/citations/19750030856) · [Shih, Moran and Nakamura, domain integral](https://link.springer.com/article/10.1007/BF00034019)

## Traction recovery and integration sensitivity

Reconstruction directly from the incident element displacement gradient yields nonzero crack-face stress tractions before any stress extrapolation or averaging. At the central 5.25 µm-radius, 25 µm axial half-width window, the weighted RMS traction is 0.609 MPa on L0 and 0.617 MPa on L1. Averaging the vertex stresses using adjacent epoxy tets gives 0.615 and 0.601 MPa. At the free face and front nodes, the recomputed assembled force residual divided by the incident unassembled patch force norm is 9.68 × 10⁻¹² and 1.48 × 10⁻¹¹, respectively. The deck and geometry checks exclude applied forces, surface pressures, contact elements, constrained DOFs and cavity nodes from the checked patch. This identifies a strongly unresolved face stress in the piecewise polynomial solution despite tight weak equilibrium. Changing the face quadrature from order 5 to 8 changes the integrated traction work by at most 4.34 × 10⁻⁷ of the center domain value on either mesh. [Mesh and traction evidence](G01_LOCAL_FRACTURE_DISTRIBUTION.csv)

The matched physical bands in the central ±25 µm slice quantify the near-tip localization.

| Distance behind front | L0 direct traction RMS | L1 direct traction RMS |
| --- | ---: | ---: |
| 0–1 µm | 0.915 MPa | 0.945 MPa |
| 1–2 µm | 0.289 MPa | 0.339 MPa |
| 2–3 µm | 0.333 MPa | 0.0521 MPa |
| 3–4 µm | 0.0560 MPa | 0.0409 MPa |
| 4–5.25 µm | 0.0478 MPa | 0.0302 MPa |

The finer discretization reduces the inaccurate traction beyond the innermost elements. The band nearest the front still requires independent singular-field resolution for any pointwise stress-intensity interpretation. [Matched-band integration](G01_MATCHED_CRACK_FACE_BANDS.csv)

The elementwise divergence balance recovers \(G_h\) as the sum of the crack-face flux, opposing-face flux jumps and bulk divergence. This identity uses \(\nabla\cdot F = (\nabla\cdot\sigma)\cdot\partial_x u_h\) inside each homogeneous affine tetrahedron. In the center L1 window those terms are 0.84122, +0.87835 and −0.87145 mJ/m², respectively. The sum is 0.84813 mJ/m² and its residual against direct volume evaluation is 4.49 × 10⁻¹⁸ J/m². The physical boundary remains traction-free. Recovering the discrete derivative requires all three terms. [Configurational balance](G01_CONFIG_BALANCE.json)

## Spatial and mesh resolution

At the primary center window the discrete and continuous-weight domain estimates on L1 differ by 0.821%. The discrete L1 derivative agrees with the archived 25 nm fixed-field finite-difference derivative to 1.18 × 10⁻⁵ relative. The corresponding discrete L0 and L1 derivatives are 0.83226 and 0.84813 mJ/m². The largest difference between continuous and discrete weights in the 120 central-region comparisons is 5.039%, on L0 at radius 2.5 µm and half-width 12.5 µm. Across all 208 discrete windows at each mesh, the maximum matched L0-to-L1 change is 3.183%. At the primary radius of 5.25 µm and half-width of 25 µm, the change is at most 1.871%, and the L1 driving force ranges from 0.47445 to 0.84813 mJ/m². Maximum over-window L1 radial sensitivity is 1.912%, using radii of 2.5–5.25 µm. Changing the averaging half-width from 25 to 12.5 µm changes the L1 estimate at most 0.637% for the primary radius. These are measured sensitivities. An error bound requires an independently verified finer solution or a justified convergence estimator. [Along-front summary](G01_ALONG_FRONT_WINDOW_SUMMARY.json) · [Distribution and sensitivities](G01_ALONG_FRONT_WINDOW_J.png)

The primary window centers cover \(z=-120\) to \(+120\) µm. A 12.5 µm half-width extends the sampled centers to ±130 µm. The native front endpoints lie at ±156.282 µm and the smallest axial clearance of any evaluated support to an endpoint is 11.282 µm. The two-level center study confirms that L1 improves the median longest edge of the front-adjacent tets from 3.668 to 2.438 µm and the minimum absolute normalized corner Jacobian from 0.370 to 0.555. Across the full L1 discrete support the minimum absolute normalized corner Jacobian is 0.110. Every element touched by the geometry variation is epoxy. The nominal continuous weights are supported inside 5.25 µm of the crack front and at least 0.750 µm in x from the shell. Linear interpolation extends the discrete support through the neighboring epoxy tets and leaves all shell and cavity geometry fixed. [Mesh quality and support checks](G01_CONFIG_BALANCE.json)

At the checked paired material coordinates, the largest tangential displacement jump is 3.41% of normal opening on L0 and 4.07% on L1. This confirms opening-dominant kinematics without a mode energy decomposition. A deliberately restricted plane-strain crack-opening formula gives apparent center \(G\) of 0.398 mJ/m² at 0.5 µm behind the front on L1 and 0.743–0.745 mJ/m² at 3–5 µm. The latter interval remains about 12% below the local energy-window estimate. The radius sensitivity and discrepancy prevent a defensible pointwise asymptote calibration on the available geometry and meshes. [Kinematic screen](G01_OPENING_ASYMPTOTE_SCREEN.csv) · [NASA plane-strain reference, equation 31](https://ntrs.nasa.gov/api/citations/19730016164/downloads/19730016164.pdf)

## Admission recommendation

The archived gap evidence supports the opening-only approximation for the specified 10 nm relative tensile displacement at the four saved load states, their validated piecewise-linear interpolation and the independent mesh endpoints. The sign screening gives no trigger for an active-contact comparison for this opening case. The certificate applies to the represented face geometry and sampled equilibria. Unsaved nonlinear states, changed loading, closing, sliding and tearing require their own evaluation. [V04 signed-gap evidence](../WORKBENCH_MULTIPHYSICS_CAMPAIGN_v04/G01_PHYSICAL_GAP_HISTORY.json)

The local stationary energy method is suitable for scoped approval once the frozen paired native energy checks pass. That scope is the interior front-window average of this G01 model at the specified loading. Pointwise crack-front and endpoint fracture criteria remain unresolved. Approval is explicit and independent of the historic Gate 6A rejection. The intact ligament and lack of qualified matched epoxy damage and shell-interface parameters continue to gate any physical propagation, rupture or hydraulic coupling decision.

## Reproduction

Run from the research root with the checksummed native archives present. Use a fresh version directory alongside the V04 and native archive directories to retain the original outputs.

    rtk proxy .venv\Scripts\python.exe -B multiphysics\WORKBENCH_MULTIPHYSICS_CAMPAIGN_v05\g01_local_diagnostics.py
    rtk proxy .venv\Scripts\python.exe -B multiphysics\WORKBENCH_MULTIPHYSICS_CAMPAIGN_v05\g01_configurational_balance.py
    rtk proxy .venv\Scripts\python.exe -B multiphysics\WORKBENCH_MULTIPHYSICS_CAMPAIGN_v05\g01_along_front.py
    rtk proxy .venv\Scripts\python.exe -B multiphysics\WORKBENCH_MULTIPHYSICS_CAMPAIGN_v05\g01_face_band_diagnostics.py
    rtk proxy .venv\Scripts\python.exe -B multiphysics\WORKBENCH_MULTIPHYSICS_CAMPAIGN_v05\g01_crack_opening_asymptotic_screen.py
