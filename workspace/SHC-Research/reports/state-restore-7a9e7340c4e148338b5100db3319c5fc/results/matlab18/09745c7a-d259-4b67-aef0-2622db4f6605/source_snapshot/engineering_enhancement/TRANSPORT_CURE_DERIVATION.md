# Release, transient crack flow, cure and mechanical recovery

Engineering enhancement study, 30 October 2026. This is a proposed model hierarchy and a set of independently testable equations. Unknown parameters remain calibration inputs. The accompanying MATLAB examples are separate from the original production model.

## 1. What the current model already contains

`phase6/TransportModel.m` already integrates distributed viscous resistance along `w(x)=k sqrt(x)`, limits transport by available reservoir volume, and verifies its integration against a closed-form time solution. Replacing it by the circular-tube Washburn law would remove useful physics. `phase5/releaseFraction.m` is an aperture-dependent evacuation fraction, not a time-dependent rupture/opening law. `phase8/healingCoverage.m` explicitly stops at volume filling because target-system cure kinetics are unavailable.

Five concrete changes are warranted:

1. Keep volumetric flow `Q [m^3/s]` distinct from flow per unit width `q [m^2/s]`. The existing `flowRate` expression has units of `q`, although some comments describe `Q`. The existing time law is dimensionally consistent because width cancels. Make the interface explicit before comparing a 3D Fluent volume flux.
2. Replace the zero-length viscous singularity only with a declared physical entrance/rupture-opening model, or retain the existing inverse-coordinate integration. An arbitrary nonzero starting length is not a measured rupture geometry.
3. Couple viscosity and wetting to temperature, conversion, formulation and, when supported, contact-line speed. Do not claim gelation is always irrelevant: the current `Da=t_flow/4931` result depends on an uncalibrated gel time and working-point geometry.
4. Add chemical conversion and bond development after filling; neither a volume ledger nor a fitted viscosity curve supplies a mechanical healing law.
5. Correct the population-volume estimator described in [the mechanics report](MECHANICS_DERIVATION.md). Numerical verification against an internally repeated formula does not detect normalization errors.

The existing ledger tolerance `1e-15*max(1,Vcore)` mixes a numerical unity with a dimensional volume. For `Vcore≈2.35e-14 m^3`, it permits about 4.3% relative volume error. Use a dimensionally consistent absolute-plus-relative criterion, and distinguish an algebraic ledger identity from an independent integral of inlet/outlet flux.

## 2. Start from the relevant liquid/gas equations

Let `chi` denote liquid volume fraction, `alpha` chemical conversion, `u` velocity, `p` mechanical pressure and `T` temperature. For two immiscible incompressible phases without phase change:

\[
\partial_t\chi+\nabla\cdot(\chi\mathbf u)=0,\qquad
\nabla\cdot\mathbf u=0,
\]
\[
\rho(\chi)=\chi\rho_l+(1-\chi)\rho_g,
\quad \mu=\mu(\chi,T,\alpha),
\]
\[
\partial_t(\rho\mathbf u)+\nabla\cdot(\rho\mathbf u\otimes\mathbf u)
=-\nabla p+\nabla\cdot[\mu(\nabla\mathbf u+\nabla\mathbf u^T)]
+\rho\mathbf g+\mathbf f_\gamma.
\]

With the interface normal directed from liquid to gas and positive curvature for a spherical liquid drop, the static normal-stress jump is `p_l-p_g=gamma*kappa`. A liquid meniscus wetting the walls of a crack is concave, so the capillary suction used below is `p_g-p_l>0`. Include tangential Marangoni stresses if `gamma(T,c)` varies along the interface. A constant surface-tension force is insufficient for strong temperature/concentration gradients.

No slip is appropriate away from the moving contact line. Contact-line motion requires a resolved/regularized wetting model; numerical interface thickness and a prescribed apparent angle are not molecular boundary conditions. For small angles and appropriate viscosity ratio, a candidate relation is

\[
\theta_d^3-\theta_e^3\simeq9\,Ca\ln(\ell_{macro}/\ell_{micro}),
\qquad Ca=\mu U/\gamma,
\]

with angles in radians. The microscopic cutoff and equilibrium/advancing angles require calibration. Do not fit them merely to reproduce a desired front position. The [2022 experimental/simulation comparison](https://pmc.ncbi.nlm.nih.gov/articles/PMC9317646/) illustrates why an advancing or dynamic angle can differ materially from a static sessile-drop value.

If gas is trapped, its density and pressure may change: use compressible gas continuity and an equation of state. The divergence-free mixture equations above apply to the stated incompressible-phase case, not to a compressing sealed gas pocket.

For miscible epoxy and amine, the gas/liquid boundary can still use VOF, but resin/hardener mixing needs species transport rather than two immiscible VOF labels:

\[
\partial_t c_j+\mathbf u\cdot\nabla c_j
=\nabla\cdot(D_j\nabla c_j)+\sum_r\nu_{jr}r_r.
\]

The local amine/epoxide equivalent ratio and catalyst availability must enter the reaction model. Two capsules releasing equal masses does not establish stoichiometric mixing.

## 3. Derive the reduced slit-flow model

Use `x` along the crack, `y` across its full aperture `w(x)`, and a constant out-of-plane width `B`. Assume Newtonian liquid, small slope, slowly varying aperture, negligible inertia, no slip, and locally developed flow. Stokes momentum becomes

\[
0=-\frac{dp}{dx}+\mu\frac{\partial^2u}{\partial y^2},
\qquad u(\pm w/2)=0.
\]

Integrating twice gives

\[
u(y)=-\frac{1}{2\mu}\frac{dp}{dx}
\left(\frac{w^2}{4}-y^2\right),
\]
\[
q=\int_{-w/2}^{w/2}u\,dy=-\frac{w^3}{12\mu}\frac{dp}{dx},
\qquad Q=Bq.
\]

For a stationary crack and incompressible liquid, `Q` is independent of `x` throughout the filled region `[x0,L]`. The hydraulic resistance is therefore

\[
R_h(L,t)=\int_{x_0}^{L}\frac{12\mu(x,t)}{B\,w(x,t)^3}\,dx,
\qquad [R_h]=\mathrm{Pa\,s/m^3}.
\]

Define a positive inlet/rupture-opening resistance `R_in`. Then

\[
Q=\frac{p_{supply}-p_g+\Delta p_c-\rho g\Delta z}
{R_{in}+R_h},
\qquad \dot L=\frac{Q}{B\,w(L)}.
\tag{1}
\]

For the wide slit, `Delta p_c=2 gamma cos(theta_d)/w(L)`. In a finite rectangular section, side curvature can add a term involving `1/B`; use the actual meniscus curvature or an appropriately derived wall-angle expression. Do not simultaneously impose this suction as a boundary pressure and enable a VOF surface force representing the same meniscus.

Equation (1) permits pressure-driven invasion of a nonwetting slit if the imposed pressure exceeds entry resistance. A universal `theta>=90 degrees => zero flow` gate is appropriate only for the purely capillary, unpressurized problem.

### 3.1 Constant aperture: a closed-form verification case

For full gap `w`, zero applied pressure and vented gas:

\[
Q=\frac{\Delta p_c}{R_{in}+12\mu\ell/(B w^3)},
\quad \ell=L-x_0.
\]

Integrating `dt/dell=Bw/Q`:

\[
t(\ell)=\frac{B w R_{in}\ell+6\mu\ell^2/w^2}{\Delta p_c}.
\tag{2}
\]

For `R_in=0`, this reduces to the planar Lucas-Washburn relation

\[
\ell^2=\frac{\gamma w\cos\theta}{3\mu}t.
\tag{3}
\]

The aperture is the **full gap**, not a tube radius. The coefficient changes if a circular capillary is substituted.

### 3.2 Tapered crack: preserve the existing distributed integral

For `w=k sqrt(x)` and spatially uniform viscosity:

\[
R_h=\frac{24\mu}{Bk^3}(x_0^{-1/2}-L^{-1/2}),
\]
\[
V(L)=\frac{2Bk}{3}(L^{3/2}-x_0^{3/2}),
\quad L(V)=\left(x_0^{3/2}+\frac{3V}{2Bk}\right)^{2/3}.
\]

Let `A=gamma cos(theta) k/(12 mu)`, with units `m^(3/2)/s`. With no inlet resistance:

\[
\frac{dt}{dL}=\frac{L(x_0^{-1/2}-L^{-1/2})}{A},
\]
\[
t(L)=\frac{\tfrac12 x_0^{-1/2}(L^2-x_0^2)
-\tfrac23(L^{3/2}-x_0^{3/2})}{A}.
\tag{4}
\]

This is the existing model's correct reduced result. A **constant** extra resistance adds

\[
t_{in}(L)=\frac{B k^2 R_{in}}{4\gamma\cos\theta}(L^2-x_0^2).
\tag{5}
\]

The MATLAB implementation writes `R_in=mu*inletResistanceGeometry`; substitute that product into (2) and (5). These formulas require constant viscosity and angle. For reacting fluid, time-dependent `mu(alpha,T)` belongs inside the coupled integration, not as an end-time correction multiplier.

### 3.3 Finite width and roughness

For a locally rectangular duct with `B>=w`, the fully developed Stokes correction is

\[
f=1-\frac{192w}{\pi^5 B}\sum_{n=1,3,5,\ldots}
\frac{\tanh(n\pi B/(2w))}{n^5},
\qquad R_h=\int\frac{12\mu}{B w^3 f}\,dx.
\]

The large-aspect-ratio approximation is `f≈1-0.630 w/B`. With the current `B=40.28 micrometers` and inlet gap about `5.21 micrometers`, this is approximately `0.918`. Thus 3D no-slip sidewalls can create about an 8% local mobility difference from the infinite-width slit before any physics error is present. This is a geometry-specific correction, not a universal capsule factor. Slowly varying geometry is assumed; evaluate the series or solve the actual 3D section if aspect ratios change substantially.

For rough apertures, a candidate tortuosity/constriction correction must be fitted to measured topography or pore-resolved simulations. Do not introduce an unexplained scalar multiplier. The `w^(-3)` resistance integral demonstrates why bottlenecks matter more than the arithmetic mean gap.

### 3.4 Startup inertia and moving walls

The singular zero-length viscous speed is not an infinite physical speed. For a constant-gap slug of length `ell`, a simple momentum balance gives

\[
\rho\frac{d(\ell\dot\ell)}{dt}+\frac{12\mu\ell\dot\ell}{w^2}=\Delta p_c.
\]

Writing `z=ell^2` and `tau=rho*w^2/(12 mu)` yields

\[
z=\frac{\Delta p_c w^2}{6\mu}
\{t-\tau[1-e^{-t/\tau}]\}.
\]

For `t>>tau`, (3) is recovered. A real inlet also has entrance inertia, and a changing aperture or wetting condition can reintroduce inertia later. The [2025 study on spatially varying capillary channels](https://pmc.ncbi.nlm.nih.gov/articles/PMC11888367/) discusses these regimes; the linked version is explicitly a **preprint**, not a peer-reviewed target-system calibration.

For deforming cracks, derive the Reynolds equation from mass conservation:

\[
\partial_t w+\partial_x q=s_v,
\qquad q=-\frac{w^3}{12\mu}\partial_xp
\]

for fixed `B`, no tangential wall motion, and distributed source `s_v`. With pressure-driven separation, couple wall opening to elasticity and cohesive traction. A rigid-gap ODE plus a scalar aperture multiplier cannot represent a hydraulic fracture.

## 4. Time-dependent release and the finite mass supply

For a resolved cylindrical opening of radius `r_h(t)` and length `l_h`, fully developed viscous neck flow is

\[
R_{neck}(t)=\frac{8\mu l_h}{\pi r_h(t)^4},
\qquad Q_{release}=\Delta p_{neck}/R_{neck}.
\]

This requires a long enough viscous neck. A thin opening has an additional entrance resistance, and inertial orifice flow may instead require `Q=C_d A_h sqrt(2 Delta p/rho)`. `C_d`, opening area and opening history are not supplied by the current model and must not be assigned generic water-orifice constants without checking Reynolds/Ohnesorge regime.

If the capsule opening and crack are in series with no storage at their junction, solve for one common `Q` using the sum of their resistances. Do not independently prescribe release and crack flow rates that violate continuity. If an intermediate pool exists:

\[
\dot V_r=-Q_{release},\quad
\dot V_{pool}=Q_{release}-Q_{crack}-Q_{loss},\quad
\dot V_{filled}=Q_{crack}.
\]

For constant density, verify

\[
V_{r,0}=V_r+V_{pool}+V_{filled}+V_{lost}.
\]

For cure shrinkage, evaporation or variable density, use **mass**, including material remaining on the shell and material escaping through boundaries. A mass-conservation assertion is not a substitute for those source terms.

For a trapped downstream gas volume, an initial screening law is `p_g V_g^kappa=constant`, with `V_g=V_g0-Vfilled`; `kappa=1` is isothermal. Use absolute pressure and stop before nonphysical zero gas volume. For a sealed capsule reservoir, withdrawing liquid can lower its internal pressure; downstream gas compression and upstream gas expansion are different effects. Neither is represented by an infinite pressure inlet.

The empirical `1-exp(-3w/R)` is a permissible disclosed fitting family for final evacuation, but its coefficient is uncalibrated. There is also a code/documentation mismatch in `releaseFraction.m`: the documentation states `etaMax*(1-exp(...))`, while the implementation caps `1-exp(...)` using `min(etaMax,...)`. These have different shapes whenever `etaMax<1`; decide the intended law before fitting.

## 5. Cure chemistry and rheology

**Choose the chemistry first.** DCPD normally requires an appropriate ROMP catalyst such as a Grubbs-type system. TETA is an epoxy hardener; DCPD plus TETA alone does not establish that ROMP mechanism. Endo/exo ratio, catalyst identity/concentration, inhibitor, oxygen/moisture, dissolution and temperature can change kinetics. [Mauldin et al.](https://pmc.ncbi.nlm.nih.gov/articles/PMC2359848/) directly demonstrate formulation-dependent repair kinetics. A generic gel time is therefore not a transferable material constant.

From baseline-corrected DSC heat release:

\[
\alpha(t)=\frac{\int_0^t\dot q_{reaction}(\tau)d\tau}{\Delta H_{total}},
\quad \dot\alpha=\dot q_{reaction}/\Delta H_{total}.
\]

A candidate Kamal-type model is

\[
\dot\alpha=[k_1(T)+k_2(T)\alpha^m](1-\alpha)^n,
\quad k_i=A_i\exp[-E_i/(RT)].
\tag{6}
\]

Units are `A_i [s^-1]`, `E_i [J/mol]`, `T [K]`, and dimensionless `alpha,m,n`. A pure autocatalytic law with `k1=0` and `alpha(0)=0` may remain at zero in the numerical solution; induction chemistry or a measured initial conversion is needed. Do not hide this by inserting an arbitrary numerical seed and presenting it as measured kinetics.

For ROMP, use catalyst-resolved kinetic measurements or an isoconversional `E(alpha)` when a fixed activation energy is inadequate. [Kessler and White's primary DCPD kinetics study](https://www.ideals.illinois.edu/items/292) finds catalyst dependence and conversion-dependent activation behavior; the publication is historical, despite a recent repository crawl timestamp.

A transparent candidate viscosity law before gel is

\[
\mu(T,\alpha)=\mu_{ref}\exp\left[\frac{E_\mu}{R}
\left(\frac1T-\frac1{T_{ref}}\right)\right]
\left(\frac{\alpha_g-\alpha_0}{\alpha_g-\alpha}\right)^p,
\quad \alpha<\alpha_g.
\tag{7}
\]

`alpha_g`, `p`, `E_mu` and the applicability range require rheometry/DSC calibration. Gelation arrests this liquid-flow approximation but does **not** terminate chemical conversion. Vitrification can require a diffusion limiter, for example `f_d=[1+exp(C(alpha-alpha_c(T)))]^-1`, only after fitting. A candidate glass-transition relation is

\[
\frac{T_g(\alpha)-T_{g0}}{T_{g\infty}-T_{g0}}
=\frac{\lambda\alpha}{1-(1-\lambda)\alpha}.
\]

Nonisothermal curing requires an energy balance:

\[
\rho c_p(\partial_t T+\mathbf u\cdot\nabla T)
=\nabla\cdot(k_T\nabla T)+\rho\Delta H_R\dot\alpha,
\]

with positive `Delta H_R` defined as released heat, and measured thermal contact/boundary conditions. The supplied code is isothermal; it does not simulate an exothermic reaction front.

The uploaded [Yang et al. 2026 paper](https://pmc.ncbi.nlm.nih.gov/articles/PMC12943695/) is relevant as a DSC/rheometry methodology example for a different high-performance epoxy formulation. Its printed kinetic coefficients and time-scale consistency require checking before numerical adoption; see [the parameter review](LITERATURE_PARAMETER_REVIEW.md). It is not a calibration for the present DCPD/PMMA system.

## 6. Convert chemical state into a mechanical claim

Volume fill `f_V=min(Vfilled/Vcrack,1)` does not determine wetted/bonded area, reaction stoichiometry, adhesion or local load transfer. Introduce a resolved or measured bonded-area indicator and a cure-dependent cohesive law. An example local healed traction is

\[
\mathbf t_h=(1-D_h)\,b(x)\,\eta_{mix}(x)\,
s(\alpha)\,\mathbf K_{h\infty}[\boldsymbol\delta-\boldsymbol\delta_{bond}],
\]

where `delta_bond` is the stress-free opening at bond formation. The cohesive fracture energy is the work `G_h=integral t_h ddelta`; strengths and fracture energies should be calibrated independently. A pre-existing damaged cohesive component and a newly bonded component need separate damage histories. Simply resetting all damage to zero on reaching a chosen conversion creates energy and stiffness without a constitutive basis.

A **mean-field modeling hypothesis**, suitable for later calibration, is

\[
G_{eff}(t)\approx G_{res}+f_{bond}\eta_{mix}G_{h\infty}
\left[\frac{\max(\alpha-\alpha_{bond},0)}{1-\alpha_{bond}}\right]^q.
\tag{8}
\]

This assumes an additive area-averaged cohesive energy and neglects stress redistribution, shrinkage and path changes. It must not be advertised as a universal healing law or used to replace a structural fracture analysis without validation.

Define the measured recovery metric explicitly:

\[
\eta_G=G_{c,h}/G_{c,v},\quad
\eta_K=K_{Ic,h}/K_{Ic,v},\quad
\eta_K=\sqrt{(E'_h/E'_v)\eta_G}.
\]

Only when the effective elastic factors are identical is `etaK=sqrt(etaG)`. A damaged-to-healed normalized measure `(Xh-Xd)/(Xv-Xd)` is different from `Xh/Xv`. Ratios can exceed one when toughening occurs; do not silently clip a mechanical recovery ratio because a volume fraction is bounded by one.

## 7. What the accompanying code actually solves

`simulateCapillaryCure.m` implements (1), (6), and (7) for an isothermal, homogeneous single liquid with a constant positive inlet resistance, a constant or square-root aperture, vented gas and an initially connected finite reservoir. It integrates normalized filled volume `s=Vfilled/Vavailable`, which avoids using an ODE absolute tolerance larger than a microcapsule's total volume. Events stop at reservoir exhaustion, the end of the modeled domain, or gel conversion.

`cureHistory.m` continues reaction after filling/gelation for an isothermal homogeneous sample. `healingEnergyClosure.m` implements the explicitly labeled hypothesis (8). `volumetricWeibull.m` and `populationArealDelivery.m` accompany the mechanics report. `capillaryCureDemo.m` includes a deliberately artificial fast-reaction case to exercise the event logic; its `A1=100 s^-1` is **not** a literature material constant.

These examples do not solve Navier-Stokes/VOF, spatial mixing, dynamic wetting, simultaneous evolving rupture, trapped-gas compression, shrinkage or full fluid-structure interaction. Those equations and the staged [ANSYS tutorial](ANSYS_SIMULATION_TUTORIAL.md) define the next models to construct and compare.

MATLAB verification covers independent constant/tapered analytical times, finite supply, integrated flux, pressure-driven nonwetting invasion, gel timing, post-gel conversion, uniform/compressive Weibull limits, the joint population estimator, and the distinction between energy and stress-intensity recovery. Test success establishes implementation consistency, not experimentally validated healing performance.
