# Release, transport, candidate DCPD ROMP and mode-dependent recovery

This document describes executable functions in the `+shm` namespace. All SI inputs are explicit. **The chemistry and recovery coefficients used in examples are synthetic verification values, not fitted properties of the target PMMA/DCPD/epoxy system.** The old generic Kamal example remains a separate earlier numerical example; it is not substituted for ROMP here.

## 1. Physical scope and the causal interfaces

`shm.transport.aperture` accepts a normal displacement jump, measured residual gap, independently solved/measured dilation and connectivity. It enforces nonpenetration kinematically, but does not solve contact/friction. In smooth LEFM, only Mode I supplies normal separation; Mode-II sliding and Mode-III tearing are different components. A shear-loaded shell may rupture without creating a connected open crack. An intact shell, zero supply, closed neck or a nonpositive gap in the requested path gives a no-flow result. The no-connected-path result excludes local isolated pockets rather than claiming that no liquid can exist anywhere in a damaged specimen.

The transport model is a static, connected, one-front slit with a declared out-of-plane width B. A true rough fracture can have disconnected pockets and a hydraulic aperture different from geometric gap. Moving/sliding walls require Reynolds continuity with Couette transport; the derivation in the Mode-extension plan gives that equation, but this function does not solve those moving-wall terms. Use a verified Mechanical gap/contact history and resolved CFD where that approximation fails.

The upstream input is **available connected volume**, after separately declared losses. The `ruptured` logical is an explicit condition/event supplied by a verified model or observation; the function cannot infer rupture-neck geometry from a stress maximum. `runStudy` sets it true only to compute a clearly named **conditional-on-rupture** comparison and separately reports the assumed rupture probability. It does not claim every capsule ruptures.

## 2. Slit derivation and exact profile integration

For stationary no-slip walls y=±w/2, low-inertia Newtonian equilibrium gives

\[
\mu u_{,yy}=p_{,x},\quad
u=-\frac{p_{,x}}{2\mu}(w^2/4-y^2),\quad
Q=-\frac{Bw^3}{12\mu}p_{,x}.
\]

The geometric hydraulic resistance has units m^-3:

\[
R_g(L)=\int_{x_0}^{L}\frac{12}{Bw^3}\,dx,
\quad V(L)=B\int_{x_0}^{L}w\,dx.
\]

For a piecewise-linear segment of length s with endpoint gaps w0,w1,

\[
V_{seg}=Bs(w_0+w_1)/2,\qquad
R_{g,seg}=\frac{6s(w_0+w_1)}{Bw_0^2w_1^2}.
\]

These formulas are exact for the declared piecewise-linear geometry, including the constant-gap limit. For slope a and partial volume per width v, inversion uses the stable quadratic root

\[
s=\frac{2v}{w_0+\sqrt{w_0^2+2av}}.
\]

`profileGeometry` accumulates these integrals and returns position, front gap, distributed resistance and fixed-domain volume. No nominal constant-gap denominator is substituted for the full target crack volume.

For a developed cylindrical rupture neck, `ruptureNeckResistance` returns `8*l/(pi*r^4)`; the dynamic resistance is mu times that value. Zero radius returns Inf. This is a viscous-neck hypothesis, not a universal short-orifice discharge relation. Entrance resistance, a time-dependent fracture opening and inertia need separate data/models.

The flow law is

\[
Q=\frac{\max[p_s-p_g+2\gamma\cos\theta_a/w(L)-\rho g\Delta z,0]}
{\mu(T,\beta)[R_{g,in}+R_g(L)]},\quad \dot V=Q.
\]

The positive inlet resistance makes the initial viscous rate finite. Recession is excluded. At a constant gap and constant viscosity, an independent integral is

\[
t=\frac{\mu}{p_c}\left(BwR_{g,in}\ell+\frac{6\ell^2}{w^2}\right),\quad
p_c=2\gamma\cos\theta_a/w.
\]

The tapered `w=k*sqrt(x)` reference, derived in the earlier transport report, supplies an independent profile-refinement benchmark. Finite width, dynamic angle, surface contamination, non-Newtonian flow and inertia are outside this reduction. Check Reynolds/slenderness/capillary-time scales separately; a small capillary number alone does not justify every reduction.

## 3. Absolute gas pressure and finite supply

For vented gas, pressure stays at the declared initial ambient value. For a sealed downstream gas pocket,

\[
p_g(V)=p_{g0}\left(\frac{V_{g0}}{V_{g0}-V}\right)^\kappa.
\]

The driving law subtracts the rise above initial pressure; gauge and absolute quantities are not mixed. This benchmark requires positive residual gas for the entire allowed volume. It does not model gas dissolution or bubble nucleation.

A separately declared upstream gas-expansion reservoir uses

\[
p_s(V)=p_{s0}\left(\frac{V_{h0}}{V_{h0}+V}\right)^\kappa.
\]

That case needs positive initial headspace. A capsule completely full of liquid has no such initial gas space; its pressure/compliance/cavitation branch must be established instead of inserting artificial headspace. The vented option is a controlled connected-reservoir idealization, not an assertion that a breached capsule always vents freely.

`finiteReservoir` integrates normalized filled volume with `ode15s`, ends flow on supply exhaustion, target-domain filling, gelation or observation time, and continues chemistry afterward. It returns remaining liquid, flow, front, filling fraction, stop time and an independent time-quadrature flux check. At a discontinuous stop it stores left/right flux at the same event time, giving zero interval width across the jump. The algebraic ledger by itself is not counted as independent conservation evidence.

## 4. Candidate ROMP kinetics, not an epoxy model

For a specified metathesis catalyst formulation, the implemented candidate states are ROMP monomer conversion alpha, an independent network index beta, catalyst precursor cp, active catalyst ca and temperature T:

\[
\dot c_p=-k_a c_p,\quad \dot c_a=k_a c_p-k_d c_a,
\]
\[
\dot\alpha=k_p c_a(1-\alpha)^n,\qquad
\dot\beta=k_x c_a\max(\alpha-\beta,0),\qquad
k_j=A_j\exp[-E_j/(RT)].
\]

`ka,kd` have units s^-1; `kp,kx` have units m³/(mol*s); concentrations are mol/m³. Any measured induction delay is a separate explicit input, handled by splitting integration intervals. All activation energies are J/mol and T is K. There is no fitted default catalyst or rate constant. The equations preserve `0<=beta<=alpha<=1` in the continuous problem for admissible initial conditions. Beta is a network surrogate requiring independent calibration, not automatically DSC conversion or the actual crosslink fraction.

With constant active catalyst, n=1 and kp=kx=k, alpha0=beta0=0:

\[
\alpha=1-e^{-kc_at},\quad \beta=1-(1+kc_at)e^{-kc_at}.
\]

With catalyst loss only, ca=ca0 exp(-kd*t),

\[
\alpha=1-\exp\{-k_pc_{a0}(1-e^{-k_dt})/k_d\}.
\]

Both are independently tested. They verify integration and units, not suitability of this candidate for a particular DCPD grade. Multistep DCPD/G1 experiments motivate distinguishing ROMP from subsequent network reactions, but do not establish these candidate coefficients. [Özeroğlu and Özkan, 2025](https://doi.org/10.1021/acsapm.5c00740).

The target system may have catalyst dispersed in the matrix rather than premixed liquid. Dissolution, advection and deactivation then require a spatial catalyst/species balance; a homogeneous release-age clock cannot replace it. The present flow calculation assumes the connected liquid has a homogeneous catalyst/reaction history from t=0. Catalyst choice/generation, loading, morphology, inhibitor, isomer composition, aging and substrate contact must be recorded before target calibration.

The viscosity hypothesis is

\[
\mu=\mu_{ref}\exp\left[\frac{E_\mu}{R}(1/T-1/T_{ref})\right]
\left(\frac{\beta_g-\beta_0}{\beta_g-\beta}\right)^p
\]

before gel, and liquid mobility is zero at/after beta_g. `rompHistory` continues reaction after that event. No arbitrary finite viscosity cap is used. The measured rheological gel criterion must identify beta_g; it is not a universal DCPD gel time.

Optional lumped heat balance is

\[
\dot T=(H_1\dot\alpha+H_2\dot\beta)/c_p-(T-T_\infty)/\tau_T.
\]

H1/H2 are separately supplied J/kg contributions, cp J/(kg*K); do not count the same DSC heat twice. Inf thermalTime gives adiabatic conditions. Spatial heat transport and a justified Biot/lumped applicability check remain necessary when gradients matter. Chemical shrinkage is not included in the incompressible liquid-volume ledger.

## 5. Mechanical recovery and cohesive response

`bondedArea` integrates explicit wet/bonded masks with area weights; bonded points must be wet. It does not infer bonding from liquid volume. `modeDependentRecovery` implements the declared mean-area hypothesis

\[
G_{jc,h}=G_{jc,res}+f_b\eta_a\Delta G_{jc,\infty}
\left[\frac{\max(\beta-\beta_b,0)}{1-\beta_b}\right]^{q_j},\quad j=I,II,III.
\]

Every mode has its own energy and exponent. This homogenized closure does not solve stress redistribution or local fracture. Recovery ratios are not clipped at one. The K recovery relation is

\[
\eta_{K,I/II}=\sqrt{(E'_h/E'_v)\eta_{G,I/II}},\qquad
\eta_{K,III}=\sqrt{(\mu_h/\mu_v)\eta_{G,III}}.
\]

`proportionalCohesive` is a **fixed-direction** local bilinear law. For unit separation direction d and mode stiffness/strength Kj,Tj:

\[
K_{eff}=\sum K_jd_j^2,\quad
\delta_0=[\sum(K_jd_j/T_j)^2]^{-1/2},\quad
f_j=K_jd_j^2/K_{eff},
\]
\[
G_c=[\sum(f_j/G_{jc})^\eta]^{-1/\eta},\quad
\delta_f=2G_c/(K_{eff}\delta_0).
\]

This explicit power interaction is a calibration hypothesis, not a universal fracture surface. With maximum historical separation kappa,

\[
D=\frac{\delta_f(\kappa-\delta_0)}{\kappa(\delta_f-\delta_0)}
\]

between initiation and failure, clipped to zero/one outside that interval. Traction is `(1-D)*diag(K)*delta`. Monotone work equals the supplied Gc and unloading damage is irreversible; both are tested. Subtract the stress-free separation at bond birth before applying the law. Compression/contact/friction, changing loading directions and an evolving crack path require another model. Do not claim arbitrary nonproportional mixed-mode crack propagation from this local law.

## 6. Verification and sensitivity interpretation

The test suite covers profile integrals, constant/taper arrival, independent flux, finite supply, pressure/nonwetting limits, intact/closed cases, trapped gas, catalyst loss, alpha/beta analytical histories, induction, adiabatic heat, post-gel conversion, bonded area, mode-specific recovery, cohesive energy and shape/input errors. Actual execution records and failed attempts are in `results`, with the final outcome in `VALIDATION_REPORT.md`.

The 20-input central OAT study uses a declared 5% perturbation, fixed mixed loading and synthetic chemistry/healing. Its derivatives are conditional, local and response-specific. A zero effect on reservoir-limited extent need not mean zero effect on arrival time. Missing calibration and parameter correlations are not represented by OAT. The corrected original Monte Carlo still treats common unknown strengths as an explicitly labeled per-capsule mixture sensitivity; its sampling interval is not an experimental uncertainty bound.
