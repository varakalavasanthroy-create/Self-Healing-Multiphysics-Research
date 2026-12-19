# Publication strategy and eight-deliverable map

Prepared 30 October 2026. The immediate product is an audited, executable and mathematically verified research framework with unexecuted commercial-solver inputs. A paper claiming experimentally validated Mode I-II-III healing is premature until the mode-resolved measurements in `EXPERIMENTAL_VALIDATION_PLAN.md` exist.

## Research objective and claim boundary

Predict the sequence from signed fracture loading to capsule stress/failure, finite liquid release, connected crack transport, formulation-specific ROMP and recovered mode-dependent interface resistance for epoxy/PMMA/DCPD. Keep uncertainty and the distinction between rupture, liquid access, filling, conversion, bonding and mechanical recovery throughout.

Proposed contribution statement, pending a wider novelty review and experiments:

> A three-region, pressure-only liquid-core framework couples complete mode-resolved capsule loading to independently determined hydraulic accessibility, finite-supply transport and mode-dependent healed-interface properties, with explicit verification and missing-data gates.

This is a proposed coupling and experimental hypothesis. LEFM, shell elasticity, Weibull statistics, homogenization, capillary flow, ROMP and cohesive laws are established methods. The framework must improve a measurable prediction over simpler baselines to establish a research contribution. A 2026 PMMA-capsule study already combines analytical/3D progressive modelling and Mode I/II experiments; its different epoxy/amine chemistry cannot be used as evidence that integrated or shear-mode healing is new. [Kushwaha and Arockiarajan](https://www.sciencedirect.com/science/article/abs/pii/S0266353826001259).

## Testable questions and comparisons

| Question | Competing models or controls | Evidence needed |
|---|---|---|
| Does signed mode mixity change PMMA shell failure location/probability? | Full tensor versus scalar Mode I coefficient; tensile-Weibull versus shear/mixed failure; solid-core surrogate versus pressure-only liquid | Six tensor basis/rotation verification, held-out rupture statistics and imaged initiation |
| Can pure shear rupture a capsule yet fail to heal? | Closed smooth crack versus measured roughness dilation, initial gap or mixed opening | Mode partition, actual gap/connectivity, release and front imaging, no-flow controls |
| When is a local uniform capsule field adequate? | Rotated three-region solution versus explicit 3D crack/capsule | Standoff/offset/size sweeps and converged tensor/interface comparisons |
| What limits liquid delivery? | Infinite versus finite reservoir; no neck versus measured neck; vented versus trapped gas | Released/retained liquid ledger, neck pressure/flow and front histories |
| Does chemistry rather than filling limit recovery? | Filling-only closure versus measured ROMP/gel/adhesion; no-catalyst and injected-agent controls | Conversion/rheology, bonded-area maps, independent GIc,h/GIIc,h/GIIIc,h |
| Does a three-mode law outperform equal-energy shear assumptions? | Independent GIIc/GIIIc versus collapsed shear/BK assumptions | Separate mode data and held-out I-III/II-III/I-II-III predictions |

Measure effect sizes and prediction errors with uncertainty. Do not advertise a parameter sweep or MATLAB reimplementation alone as a new physical discovery. Do not infer three-dimensional crack-path prediction from a fixed cohesive seam or original-plane G criterion.

## Required deliverables in the user's order

| Deliverable | Concrete project record | Publication use and outstanding gate |
|---|---|---|
| 1. Existing project audit | `../../phase1_audit/` inventory, dependency/evidence/classification records; originals retained | Audit methods/supplement; baseline errors and unsupported validation labels must remain visible |
| 2. Corrected scientific formulation | Framework mechanics/transport/cure/healing derivations and documented assumptions | Theory: exact geometry/population/Weibull/pressure/COD/chemistry distinctions |
| 3. Independent I/II/III derivations | Signed 3D fields, face jumps, G relation and independent checks | Theory plus field/energy verification; no shear-as-aperture substitution |
| 4. Mixed-mode framework | Full tensor capsule response, energy/mixity and bounded initiation/cohesive criteria | Separate proposed failure/recovery closures from established mechanics |
| 5. MATLAB enhancement | Separate `framework/` package, actual test logs and provenance | Reproducibility appendix; only executed tests may be described as passed |
| 6. ANSYS implementation | `ANSYS_ALL_MODES.md`, actual generated MAPDL cases, Fluent physical specification, genuine generator-check report | Numerical verification methods; commercial solver runs remain unexecuted |
| 7. Research validation report | Mathematical/numerical/experimental evidence matrix, sensitivity and uncertainty, external requirements | Results/limitations; target-system experiments and commercial solver output still required |
| 8. Publication strategy | This document plus `LITERATURE_UPDATE.md` and `EXPERIMENTAL_VALIDATION_PLAN.md` | Claim scope, comparisons, figures/tables and staged manuscript route |

## Figures and tables to produce from actual evidence

1. Architecture/causal graph with separate gates for shell failure, hydraulic access, conversion, bonding and fracture recovery; show missing measurements without simulated evidence bars.
2. Signed I/II/III stress/displacement fields, traction-free face checks, energy identity and radius scaling; label analytical calculations.
3. Exact shell-pressure and liquid-volume benchmarks; tensor rotation/basis checks and mesh/quadrature convergence; distinguish input checks from solver results.
4. Explicit 3D capsule-free K/J field/contour/mesh/front study for all seven families once ANSYS is run; include error values and domains rather than only contours.
5. Capsule shell principal/shear stress, rupture location and standoff/offset approximation error; show only actual simulations and measured initiation when available.
6. Release/access map for closed pure shear and measured dilation/opening; paired surface/contact images and reservoir/neck/gas mass ledger.
7. Nonreacting flow front/pressure/volume and independent mesh/time refinement; then chemistry-specific measured and predicted conversion/rheology/gel/post-gel response.
8. Separate virgin/damaged/healed GIc, GIIc, GIIIc with confidence intervals; mixed-mode critical surface and held-out predictions. Label each recovery ratio and modulus convention.

Tables: evidence/parameter applicability with material chemistry; corrected-versus-original equations and numerical effects; solver version/mesh/boundary assumptions; executed-test and unexecuted-case matrix; calibration/held-out specimen and uncertainty register; mode-resolved recovery metrics; comparison to primary literature. Do not make nonexistent data look like plotted zero values. Header-only templates remain empty until measurements exist.

## Manuscript structure and staged publication route

Suggested full paper structure: introduction/gap bounded by primary literature; audited three-region theory; signed fracture and rupture mechanics; contact/access and finite transport; formulation-specific chemistry/recovery; numerical and experimental methods; verification; independent predictions/experiments; uncertainty/limitations; conclusions restricted to observed results; code/data supplement.

A computational methods manuscript is possible earlier if independent analytical/numerical benchmarks and a clear methodological contribution are sufficient for its chosen scope. Its title/abstract must say computational verification and proposed coupling, without experimental or commercial-solver validation. An integrated experimental paper follows only after M0–M5 gates pass. Journal selection should follow the final contribution and evidence: fracture-mechanics venues for a defensible mode/contact result; composite-material venues for measured capsule/laminate recovery; polymer venues for resolved target-system ROMP/interface mechanisms. Check current journal scope, data policies and article requirements when choosing a venue; no acceptance or priority claim is made here.

The immediate evidence-limited result may be that shear-induced rupture does not guarantee connected fluid access or mechanical recovery. That is a scientifically useful outcome when demonstrated quantitatively with uncertainty and controls, and should not be hidden by an arbitrary positive gap or a filling-equals-healing closure.
