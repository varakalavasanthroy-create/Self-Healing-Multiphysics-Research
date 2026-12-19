# Separate capillary benchmark acceptance plan

Execution ID: master14_20261109. Date: 2026-11-09. Software: native Fluent 2026 R1 / installed PyFluent 0.43.0; no upgrade. Status: PROPOSED solution, EXECUTED capability checks. No target DCPD property adoption.

Input configuration: two-dimensional, vented planar slit; generic synthetic liquid rho=970 kg/m3, mu=0.004 Pa s, gamma=0.032 N/m; fixed static contact angle 60 degrees (measured through liquid, must verify Fluent phase ordering). Aperture h=10 micrometres, length L=1 mm, initial liquid front x0=0.1 mm; no gravity, reaction or deformation. These are benchmark fixtures, not measurements of the target formulation. Primary air, secondary synthetic liquid require distinct assigned materials. Air properties and pressure reference must be saved from actual setup, never assumed from a phase name.

Scientific question: does the native VOF implementation reproduce ideal capillary-dominated slit penetration with consistent phase volume and controlled mesh/time errors? This is separate from the finite capsule release problem.

Derivation: q per unit depth = h^3 DeltaP/(12 mu x), capillary DeltaP=2 gamma cos(theta)/h, and h dx/dt=q. Therefore x^2=x0^2+h gamma cos(theta)t/(3 mu). Assumptions: constant aperture, fully developed viscous liquid resistance, negligible gas resistance/inertia/entrance losses, constant wetting, unlimited upstream liquid reservoir, vented gas. If gas resistance or dynamic meniscus effects are appreciable, report discrepancy and amend the model with a separately reviewed derivation before comparison. No filling-efficiency or fracture-recovery conclusion follows.

At x0, the ideal speed is approximately 0.0666667 m/s; h-based Re approximately 0.161667 and Ca approximately 0.00833333. These are screening calculations, not proof that startup inertia/dynamic contact-angle effects vanish. Compare only after a demonstrable startup transient. Stop before the front approaches the outlet. Record liquid inventory, gas conditions and actual imposed inlet/outlet pressures.

Prespecify before the first solution:

1. Geometry/phase assignment: native positive cell volume and closed mesh; distinct primary/secondary materials; surface tension, wall adhesion and angle read back equal to configured values. A setter returning no exception is insufficient. Flat initial front must not be treated as an equilibrated curved meniscus.
2. Mesh family: refine both axial and transverse spacing. The old 120-by-8/16/32 fixed-axial mesh family alone is insufficient for moving-front convergence. Record cells and meniscus resolution. Use reviewed deterministic geometry, not agent-generated mesh commands.
3. Time family: three decreasing fixed steps at a common final physical time. Respect VOF CFL and capillary stability limits using the smallest cell dimension; document actual substeps. Reducing time steps only after a failed comparison cannot retroactively pass the original study.
4. Check bounded volume fraction within native numerical tolerance and absence of divergence. Resolve per-step continuity/velocity residuals before interpreting a completed time loop as converged.
5. Liquid-volume balance: initial inventory + time-integrated liquid boundary influx - outflux - final inventory. Relative residual <=0.1% against the larger of actual transported volume and initial inventory. Save phase-specific native fluxes; mixture flux alone cannot establish liquid conservation.
6. Front metric: use volume-equivalent penetration x=V_liquid/(h*unit_depth), and separately locate the alpha=0.5 interface. Report disagreement and any disconnected droplets/films; do not cherry-pick one tip pixel.
7. Proposed engineering targets: <=2% final-front change for finest/middle mesh and <=1% for finest/middle time step, <=5% analytical front deviation in the justified comparison interval, with residual/history evidence. These are prospective benchmark targets, not achieved results or universal standards. GCI only if asymptotic, monotonic, non-degenerate convergence supports it.
8. Require all checks above before calling the independent capillary benchmark numerically verified. Finite-supply capsule release is a subsequent stage with a conserved upstream inventory and a verified structural handoff.

Actual attempts: probe_01 read the positive mesh, enabled transient VOF, recorded supported settings and exited, zero iterations. probe_02 failed inspection at an unsupported cell-register attribute; it also read back surface tension disabled, so no capillary setup is accepted. probe_03 launch was refused by the existing RAM guard before a child solver started. Preserve all failures and repair through supported APIs, without weakening resource or ingestion controls.

Screening correction: the initial prose arithmetic used twice the correct front velocity. Before any time-step solution, it was corrected using an independent SI-only implementation and exact cos(60 degrees)=1/2 tests (INDEPENDENT_SCREEN.json, tests/test_capillary_screen.py). The governing slit equation was unchanged; no simulation result was fitted to this correction.
