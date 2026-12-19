# Capsule-healing execution: evidence and gates

Execution: capsule_healing_20261109_01. Date: 2026-11-09. Installed versions and observed resources: software_resource_audit.json. MATLAB execution records its exact installed version. All benchmark inputs: ../input_manifest.json. This packet extends the existing project, not the historical verified equations.

## Existing evidence inspected

The existing 39-identity corpus inventory, source-linked parameter register and research-gap analysis are reused. A local draft/extracted-text review is not a newly performed full-PDF scientific review. The copied parameter register retains original source paths, hashes and page references. See research/literature/v20261108_corpus_01 and research/literature/v20261109_master_01.

The target remains PMMA-shell/DCPD-core/epoxy in project records, but exact grade, shell population failure statistics, interface law and approved catalyst formulation are OPEN. Peng 2020 PMMA/n-octadecane modulus is not a PMMA/DCPD rupture measurement. Keller 2006 UF/DCPD mechanics are not PMMA properties. Neither may supply an arbitrary brittle threshold. The existing fixed-crack rupture median above matrix initiation is not a stable attainable operating load.

Consequently a computed crack-triggered shell rupture, curing law and quantitative recovered fracture resistance are BLOCKED by material evidence. An elastic solve cannot establish these stages. The user authorizes explicitly assumed benchmark properties and, after the independent flow gate, a pre-ruptured demonstration. Such results must remain synthetic numerical benchmarks.

## Analytical capillary model

For fully developed planar flow per unit out-of-plane depth, q = h^3 DeltaP/(12 mu x), DeltaP = 2 gamma cos(theta)/h and q = h dx/dt. Thus x^2 - x0^2 = h gamma cos(theta) t/(3 mu). The coefficient has dimensions m^2/s. Nonzero x0 is an initial liquid slug, not an equilibrium meniscus or finite capsule supply. An unlimited inlet is permitted only for this separate reservoir benchmark.

The vented gas has finite viscosity. Series liquid/gas pressure drops give dx/dt = h gamma cos(theta)/[6(mu_l x + mu_g(L-x))]. Integrating from x0 yields 6[(mu_l-mu_g)(x^2-x0^2)/2 + mu_g L(x-x0)] = h gamma cos(theta)t. MATLAB and independently written Python implement the stable positive root; equal-viscosity and zero-gas-viscosity limits are tested. No fitted offset or tuned contact angle is permitted.

This derivation neglects inertia, dynamic contact angle, entrance effects and contact-line discretization. Flat initial alpha is not an equilibrated meniscus. At the assumed fixture inputs, U0=0.06667 m/s, Re_h=0.1617, Ca=0.008333; these are screening values, not proof of negligible startup physics. A prospective comparison starts at 55 microseconds; inspect actual startup behaviour before accepting that interval. Do not move the interval to conceal disagreement.

## Native benchmark and prospective numerical gates

New domain: length 400 micrometres, aperture 10 micrometres, initial front 100 micrometres. Both inlet and outlet gauge pressure zero; upstream backfill is liquid, outlet backflow is gas. No gravity, reaction or moving walls. Primary air properties must be saved from native setup. Secondary liquid rho=970 kg/m3, mu=.004 Pa s, gamma=.032 N/m, static contact angle pi/3 radians: all ASSUMED synthetic fixtures, not target-grade measurements.

Refine (nx,ny)=(200,4),(400,8),(800,16). Pilot runs are capability/performance checks, not convergence studies. Production common final time is 0.0005 s, with at least 20 micrometres advance required for a meaningful test. Explicit VOF substeps and global dt must respect native CFL and surface-tension stability. A conservative capillary-wave screening estimate is sqrt((rho_l+rho_g) delta^3/(4 pi gamma)); it is not a universal sufficient stability criterion. Proposed global dt are 1e-7,4e-8,1e-8 s for the respective grids, subject to native stability checks; failed settings remain recorded.

Preserved prospective acceptance: liquid phase boundary-flux balance residual <=0.1%; fine/middle front difference <=2%; time-refinement difference <=1%; analytical comparison <=5%, with bounded alpha, actual physical times and residual evidence. Report displacement and x-squared increments too, so a large initial x0 cannot hide a poor advancing-front result. No criterion is relaxed after inspecting the solution. Native liquid integrals must match exported cell data before animation. Mixture mass flux alone is insufficient for liquid conservation. Do not use GCI if refinement is non-asymptotic or nonmonotonic.

## Structural-to-fluid gate

Existing real elastic result files may be reused and labelled with their original IDs; they do not contain shell damage or a computed rupture opening. A new finite-release case needs a separately checked pre-ruptured domain, finite initial inventory and an explicit gas replacement/vent path. A closed, incompressible, completely liquid-filled rigid cavity cannot silently empty through an unvented narrow neck. A 2D circular cavity is a cylindrical surrogate, not a spherical capsule. If an equivalent depth maps its inventory to a sphere, record that mapping and retain fixed depth across refinements.

## Animation contract

Only exported native cell fields and actual saved times may generate computed frames. No interpolated damage event, invented liquid front or fake contours. Geometry, elapsed physical time, alpha legend and synthetic fixture label remain visible. Video playback duration is independent of solver physical time. An unsupported fracture/cure/recovery sequence cannot be labelled an ANSYS result. Preserve failed runs and exact source hashes; no automatic solver replay after an unknown outcome.

Official implementation references consulted: [PyFluent solution variable API](https://fluent.docs.pyansys.com/version/dev/api/fields/solution_variables/solution_variables_contents.html), [Fluent VOF setup and sub-time stepping](https://ansyshelp.ansys.com/public/Views/Secured/corp/v252/en/flu_ug/flu_ug_sec_mphase_using_steps_vof.html), and installed generated v261 settings metadata. Generated native readback determines release-specific settings; older documentation is not silently treated as v261 execution proof.
