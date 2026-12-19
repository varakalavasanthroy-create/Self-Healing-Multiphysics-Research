# Physics, evidence and advancement gates

Execution ID: advanced_multiphysics/v20261109_01. Date: 2026-11-10. Software/configuration: ANSYS 2026 R1, MATLAB R2026a Update 5; conditional SI fixtures in native manifests and `matlab_before/checks.json`. Experimental validation: NOT ESTABLISHED.

## Evidence actually inspected

| Source | Source location and material | Usable conclusion | Transfer restriction |
|---|---|---|---|
| McDonald et al., 2019, DOI 10.1038/s41598-019-54242-7 | Authorized CWI PDF, 8 pages; checked pp.4–6, Figures 3–4 and Methods. UF / EPON862 in ethyl phenylacetate; EPON828/DETA matrix | Direct observation motivates tracking capsule depletion, connected cracks and filling separately. Reported released inventory and triangular geometry reproduce approximately 3.36 mm supported width | Different shell/core chemistry. No PMMA/DCPD rupture distribution or fracture-recovery calibration |
| Wang et al., 2019, DOI 10.3390/app9194098 | Existing D13 PDF, pp.3–4, Table 1; UF/DCPD in modified E51/polyamide epoxy | Records composition dependence; neat-matrix E = 2.67 ± 0.03 GPa and strength = 51.6 ± 2.7 MPa are source-specific values | Table summarizes prior work; uncertainty type not inferred. Electrical breakdown recovery is not fracture toughness recovery |
| Peng et al., DOI 10.1021/acs.langmuir.0c00399 | Existing F26 text derivative; original figure/table visual verification unavailable in this increment. PMMA/n-octadecane | Shell E = 3.12 ± 0.32 GPa was a fitted micromechanical result under source conditions | Not DCPD. Adopted nu/yield constants are not calibrated shell Weibull statistics. Diameter and representative thickness used by the old fixture are not a measured joint population |

The new McDonald PDF is [CWI authorized repository full text](https://ir.cwi.nl/pub/29114/29114.pdf); the full article is also available at [PubMed Central](https://pmc.ncbi.nlm.nih.gov/articles/PMC6883056/). Its original checksum, checked page images and database retrieval proof are in `literature/`. The derived inventory calculation uses V = 2.32e8 micrometres3, a = 2.3 mm and opening = 60 micrometres: width = 2V/(a*opening) = 3.36231884 mm. This reproduces an ideal geometric capacity, not coverage, adhesion or strength recovery.

Additional requested references were identified through publisher records: [White et al., Nature 2001](https://www.nature.com/articles/35057232); [Gao et al., DOI 10.1002/pc.26083](https://4spepublications.onlinelibrary.wiley.com/doi/10.1002/pc.26083); and [Pittala et al., World Journal of Engineering, DOI 10.1108/WJE-12-2019-0359](https://www.emerald.com/wje/article-abstract/18/3/373/385625/Numerical-investigation-into-effect-of-self?redirectedFrom=fulltext). Full-text analysis of these three was not completed here. Abstract pressure-failure numbers are not adopted as measured PMMA shell fracture laws.

## Analytical equations retained and independently checked

1. Sphere volume = pi D^3/6; core volume = pi(D−2t)^3/6; shell volume = their difference. Require D > 0, 0 < 2t < D. One full sphere in a cube requires L = D[pi/(6Vf)]^(1/3). Non-overlapping simple cubic placement also requires L >= D, hence Vf <= pi/6 for this particular one-sphere cell. This is not a universal packing bound for arbitrary arrangements.
2. Isotropic fracture energy: G = (KI^2 + KII^2)/E' + KIII^2/(2mu), mu = E/[2(1+nu)], E' = E/(1−nu^2) for the plane-strain leading field used here. K has units Pa sqrt(m), so K^2/E has units Pa m = J/m2. MATLAB and Python evaluate the energy independently; native CINT supplies K and J.
3. Thin-wall formulas cannot replace the current thick-shell elasticity without a model-form comparison. The intact fixture has t/R = 0.11817, so it is not automatically a thin membrane. Its perfectly bonded interfaces and pressure–volume liquid closure are assumptions; no threshold turns elastic stress into a rupture event.
4. Planar slit, fully developed Newtonian flow: q per unit width = h^3 Delta p/(12 mu x); capillary pressure = 2 gamma cos(theta)/h; q = h dx/dt. Thus x^2 − x0^2 = h gamma cos(theta)t/(3mu) when gas resistance, inertia, losses, dynamic wetting and finite supply are negligible. The factor has units m2/s. The zero-x0 formula is not applied to the actual x0 = 100 micrometre initialization.
5. For vented gas viscous resistance in a finite slit, [mu_g L(x−x0) + (mu_l−mu_g)(x^2−x0^2)/2] = h gamma cos(theta)t/6. The executed MATLAB comparator includes this idealized correction. It does not model contact-line microphysics, entry transients or reservoir depletion.
6. eta_G, eta_K and stiffness recovery are distinct. No numerical healing efficiency is calculated here. Independent recovery needs matched virgin/damaged/healed specimens and compatible healed material or cohesive calibration.

## Solver applicability

[ANSYS 2026 R1 CINT documentation](https://ansyshelp.ansys.com/public/Views/Secured/corp/v261/en/ans_cmd/Hlp_C_CINT.html) supports interaction-integral stress-intensity and J extraction for applicable formulations. The executed fixture is isotropic linear elastic and uses a defined local crack basis. It does not establish nonlinear cohesive laws, J validity after arbitrary inelasticity, crack growth or shell failure.

[SMART limitations for 2026 R1](https://ansyshelp.ansys.com/public/Views/Secured/corp/v261/en/wb_sim/ds_SMART_Limit.html) restrict the supported propagation formulation, including mixed I/II growth and straight Mode I for the J-based criterion. Mode III CINT extraction in this project is not evidence that SMART can propagate a Mode III crack. A calibrated interface approach would constrain the admissible path and must be identified as such.

The actual Fluent case uses transient laminar two-phase VOF, wall adhesion, surface tension, PRESTO pressure, PISO and geometric interface reconstruction. [Official VOF setup guidance](https://ansyshelp.ansys.com/public/Views/Secured/corp/v252/en/flu_ug/flu_ug_sec_mphase_using_steps_vof.html) and [multiphase solution guidance](https://ansyshelp.ansys.com/public/Views/Secured/corp/v242/en/flu_ug/flu_ug_sec_multiphase_solution.html) motivate a controlled stability investigation of implicit body-force treatment and relaxation. Those documented options are hypotheses for a future study, not an established cause or fix for this case. Numerical settings were not tuned to match the analytical answer.

Material Designer could be assessed with a separately qualified user-defined RVE; see the [official guide](https://ansyshelp.ansys.com/public/Views/Secured/corp/v261/en/pdf/Material_Designer_Users_Guide.pdf). Installed folders do not prove entitlement. Material Designer, ACP, ACCS, LS-DYNA and System Coupling license use remains UNVERIFIED. ACP fiber criteria are not applicable to the isotropic shell. No dynamic loading evidence justifies LS-DYNA here. Manufacturing cure tools do not supply missing healing ROMP kinetics.

## Required data and independent advancement gates

| Gate | Missing evidence or test | Independent work still possible |
|---|---|---|
| Target formulation | Exact epoxy grade/cure, PMMA shell processing, healing-agent grade/composition and approved catalyst/loading/location | Complete original-PDF recovery and page-checked extraction; retain material-specific records |
| Matrix fracture | Compatible KIc/GIc, mixed-mode resistance, loading rate and specimen conditions | Improve fixed-crack front/domain studies and qualify element aspect ratios |
| Shell activation | Actual shell strength distribution, censoring, defect population and crack-triggered observations | Benchmark intact pressure loading and shell/solid discretizations separately; no inferred rupture |
| Interface damage | Shell–matrix strength, fracture energy and mixed-mode law; shell–core adhesion where needed | Compare candidate mechanisms and define measurement protocol; do not assign arbitrary cohesive values |
| Core pressure | Initial absolute pressure, compressibility and cavitation limit | Examine mathematical closure; flag negative-pressure physical admissibility |
| Capillary verification | Stable fine mesh to common time, meaningful advance, mesh and time-step independence, contact-angle implementation checks | One controlled numerical setting change at a time with unchanged acceptance metrics; preserve failed runs |
| Finite capsule release | Connected pre-ruptured geometry, measured wetting/viscosity and conserved finite inventory; valid upstream aperture/opening | Inspect existing G12 geometry without calling it predicted rupture |
| Sequential mapping | Explicit coordinate transform, surfaces, aperture, topology, inventory and time stamps from actual structural failure | Prepare schema and conservation checks; no automatic topology-changing FSI claim |
| ROMP cure | Approved catalyst formulation; DSC/FTIR conversion and rheology across relevant temperature | Source review and experiment design; keep illustrative kinetics synthetic |
| Recovery | Independent matched mechanical measurements and calibrated healed-region/interface law | Define mode-specific comparison; no conversion of filled volume to recovered toughness |
| Uncertainty/optimization | Joint parameter distributions and validated feasible domain | Preserve previous OAT/finite-grid studies as conditional; no posterior intervals or robust optimum invented |

Any future mesh/time-step acceptance tolerance must be chosen from the desired predictive resolution and numerical error budget before observing new outcomes. Keep solver convergence, spatial/time verification, analytical agreement and experimental validation as separate database fields. The current inherited gates are software checks, not a blanket publication certification.
