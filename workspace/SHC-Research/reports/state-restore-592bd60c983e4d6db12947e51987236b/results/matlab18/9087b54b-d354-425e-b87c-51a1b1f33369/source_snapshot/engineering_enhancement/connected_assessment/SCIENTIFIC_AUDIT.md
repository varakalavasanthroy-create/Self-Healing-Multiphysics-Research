# Connected analytical assessment and evidence audit

Review date: 6 November 2026. This revision reconciles the report screenshots with the implemented MATLAB model. It adds an executable connected assessment and a dashboard; earlier source/results are preserved. Scientific validation against matching experiments is **not established**. Equation consistency, source applicability and numerical verification are distinct assessments.

## Findings that correct the previous report and explanation

1. **The later stages already calculate.** `framework/+shm/runStudy.m` writes `seven_mode_cases.csv`, conditional transport histories and `synthetic_cure_recovery.csv`. A generic “not calculated” label hid these outputs. The new dashboard shows calculated conditional results alongside the unresolved target prediction.
2. **Stress amplification is calculated**, not necessarily measured as an independent input. The concentric three-region elasticity solver maps a local tensor into shell stresses. A specimen law `KI=Y sigma_infinity sqrt(pi a)` maps external matrix loading into that local field. Specify specimen geometry and capsule location. Do not confuse far-field stress, crack-tip stress and shell stress.
3. **120 MPa is Weibull characteristic stress, not deterministic fracture strength.** Deterministic strength remains unknown. A nonuniform shell requires a volume integral, not its maximum stress multiplied by the entire shell volume. The reference volume is fixed when comparing different sizes.
4. **78.072 J/m2 and 88.971 J/m2 are critical Mode-I energies inferred from KIc**, for plane strain/stress respectively. They are not applied G at the subcritical project loading. At KI=0.4213 MPa sqrt(m), applied plane-strain G is 45.809 J/m2.
5. **The earlier report prompt contained unsuitable generic equations.** Its `w0 sqrt(1-x/L)` was not the implemented behind-tip aperture. Its hydraulic-radius capillary expression did not define a compatible geometry. The corrected broad-slit equations below use full gap h and coordinate ell behind the tip.
6. **A linear sum GI/GIc+GII/GIIc+GIII/GIIIc is an assumed interaction law**, not automatically a validated mixed-mode criterion. The actual code requires a supplied critical-energy function and treats planar MTS separately; MTS is not a Mode-III propagation criterion.
7. **Thin pressure-vessel hoop stress is a benchmark, not the embedded-capsule solution.** At t/Ri=0.134, thin-shell accuracy needs checking; actual crack loading includes deviatoric stresses and compatible unknown liquid pressure. The full shell solver is retained.
8. **Filling is not recovery.** A liquid volume fraction does not establish bonded area, polymer conversion, adhesion or fracture resistance. The connected strip example derives wetted area from front position and then explicitly assumes a candidate bonding law.
9. **Rupture initiation does not define a hole.** The 2 micrometre neck, complete available core and vented conditions remain declared scenarios. Negative calculated core pressure may require cavitation; crack feedback/rough contact and postrupture pressure are not solved by intact linear elasticity.

## Connected mathematical framework

For an illustrative infinite central-crack specimen of half-length a, geometry Y and gross area A:

\[
K_I=Y\sigma_\infty\sqrt{\pi a},\quad F=\sigma_\infty A,\quad
\sigma^{loc}_{ij}(r,\theta)=\sum_{k=I}^{III}\frac{K_k}{\sqrt{2\pi r}}f^k_{ij}(\theta).
\]

The model solves isotropic small-strain Navier elasticity in the matrix and shell; continuity of displacement and traction holds at their interface. Liquid core has zero shear traction and pressure-volume closure `pc=-Kc DeltaVc/Vc`. The shell response is the sum of hydrostatic and rotated deviatoric solutions, followed by principal stress evaluation. It assumes locally uniform incident loading across the capsule, not a full evolving crack/capsule boundary-value solution.

\[
H=\frac1{V_0}\int_{V_s}\left(\frac{\langle\sigma_1(\mathbf x)\rangle_+}{\sigma_0}\right)^m dV,
\qquad P_f=1-e^{-H}.
\]

At fixed geometry and proportional load, `H(lambda)=lambda^m H(1)`, hence

\[
\lambda_{P_*}=\left[\frac{-\ln(1-P_*)}{H(1)}\right]^{1/m}.
\]

This is a probabilistic load quantile, not a load at which all capsules break. Compare its KI with matrix KIc before interpreting any fixed-crack extrapolation. A deterministic candidate instead uses a separately supplied tensile threshold; a propagation model further requires shell/interface fracture energy and flaw/cohesive laws.

For small-strain isotropic LEFM, `E'=E/(1-nu^2)` in plane strain, `E'=E` in plane stress and `mu=E/[2(1+nu)]`:

\[
G_I=K_I^2/E',\quad G_{II}=K_{II}^2/E',\quad G_{III}=K_{III}^2/(2\mu).
\]

At distance ell **behind** an opening crack tip:

\[
h(\ell)=\frac{8K_I}{E'}\sqrt{\frac{\ell}{2\pi}}.
\]

Pure smooth Mode II/III produces tangential displacement jumps and zero normal gap in this idealization. It can produce tensile shell stresses without a connected liquid path. Roughness-induced dilation requires another geometry/contact model.

With a measured or explicitly assumed neck of radius rn and length ln:

\[
\mathcal R_n=8l_n/(\pi r_n^4),\quad
\mathcal R_c(s)=\int_{\ell_0}^{s}\frac{12}{b h(\ell)^3}d\ell,
\quad V(s)=\int_{\ell_0}^{s}b h(\ell)d\ell.
\]

\[
\Delta p_\gamma=2\gamma\cos\theta/h(s),\qquad
\dot V=\frac{\langle\Delta p_{supply}-\Delta p_{gas}+\Delta p_\gamma-\rho g\Delta z\rangle_+}
{\mu(\beta,T)[\mathcal R_n+\mathcal R_c(s)]}.
\]

The solver limits V by available core and crack-domain volumes, stops flow at gel/closure/exhaustion, and continues cure afterward. A short-neck entrance correction, non-Newtonian/spatial reaction and capsule evacuation mechanics remain outside this approximation. Actual normal crack opening and venting must be checked. The position coordinate also assumes a specified connected strip from a released reservoir; this does not prove a real crack intersects the capsule.

Candidate parametric ROMP/network model, with concentrations mol/m3, rates ka/kd in 1/s and kp/kx in m3/(mol s):

\[
\dot c_p=-k_a c_p,\quad \dot c_a=k_a c_p-k_d c_a,
\quad\dot\alpha=k_p c_a(1-\alpha)^n,
\quad\dot\beta=k_x c_a\max(\alpha-\beta,0),
\quad k_j=A_j e^{-E_j/(RT)}.
\]

\[
\mu(\beta,T)=\mu_{ref}\exp\left[\frac{E_\mu}{R}(1/T-1/T_{ref})\right]
(1-\beta/\beta_g)^{-s},\quad \beta<\beta_g.
\]

Above gel the Newtonian liquid-flow model is stopped. Conversion and network index are different quantities; neither alone establishes adhesion. This ROMP law is an uncalibrated hypothesis, not a reproduction of a paper's fitted mechanism.

For this one-strip example, wetted area fraction is `(front-ell0)/(L-ell0)`. The candidate bond model is

\[
G_{c,i}^{h}=G_{c,i}^{res}+f_A\eta_{adh}\Delta G_{c,i}^{max}
\left[\frac{\max(\beta-\beta_b,0)}{1-\beta_b}\right]^{p_i},
\qquad \eta_{G,i}=G_{c,i}^{h}/G_{c,i}^{v}.
\]

Here fA is bonded/wettable area under a declared adhesion hypothesis, not volume filling. The example uses adhesion=1 as an optimistic synthetic assumption. It cannot identify target recovery. `etaK=sqrt((Eprime_h/Eprime_v) etaG)` for I/II; use the shear-modulus ratio for III. No generic scalar “overall recovery” is produced for unspecified mixity/history.

## Source audit and new defensible values

This review directly rechecked the uploaded F26 extraction, targeted F17 passages, actual MATLAB source, and the existing 39-paper applicability matrix. It does not claim a new equation-by-equation review of all PDFs. Existing review: [literature assessment](../LITERATURE_PARAMETER_REVIEW.md), [paper matrix](../PAPER_REVIEW_MATRIX.csv).

| Evidence | Exact use / limitation |
|---|---|
| Peng et al., 2020, DOI [10.1021/acs.langmuir.0c00399](https://doi.org/10.1021/acs.langmuir.0c00399), uploaded `research/PAPER_BY_PAPER_EXTRACTION/F26_la0c00399.pdf.md` lines 236 onward | 3.12 +/- 0.32 GPa shell average, 40.28 +/- 0.59 um diameter group, representative 2.38 um shell. Core is n-octadecane. These are not a paired calibrated PMMA/DCPD specimen; 70 MPa yield input is not tensile Weibull strength. |
| Uploaded F17, Scientific Reports DOI [10.1038/s41598-019-54242-7](https://doi.org/10.1038/s41598-019-54242-7) | Imaging motivates independently recording crack and released-liquid volumes. It does not validate this DCPD/catalyst chain or full core discharge. |
| [Shell 94% DCPD cargo sheet, revision 7, 12 May 2023, p2](https://www.shell.com/content/dam/shell/assets/en/business-functions/product/chemical/documents/v1/chs-dicyclopentadiene-94-pct-rev-7.pdf) | Dynamic viscosity 4 mPa s at 20 C = 0.004 Pa s: newly used in a separate nonreacting comparator. Density 965-980 kg/m3 is at **30 C**, not 20 C; no density-temperature law inferred. Melting range 10-15 C. This does not select the target grade. |
| [Mauldin et al. 2007](https://pmc.ncbi.nlm.nih.gov/articles/PMC2359848/) | UF/DCPD capsules, Epon/DETA and protected G1 differ from target. Catalyst dissolution, stereoisomer and coverage influence repair. Reported approximately 35% toughness recovery for one exo condition is a K-based result, not target etaG=35%. No kinetic constant or healing percentage imported. |
| [Ozeroglu and Ozkan 2025](https://pubs.acs.org/doi/full/10.1021/acsapm.5c00740) | Three exothermic processes and characterization support separating monomer conversion and network formation. Their mechanism and dynamic thermal fits do not identify the candidate ambient crack-site model's constants. |
| [Madbouly et al. 2025, DOI 10.1021/acsomega.5c09864](https://pmc.ncbi.nlm.nih.gov/articles/PMC12756721/) | External rheology reference: 0.04 wt% catalyst, 55 C, 1 rad/s crossover around 19.7 min = 1182 s. Stored as a separate literature benchmark, not target kinetic calibration. A single gel observation cannot identify catalyst, conversion and viscosity laws. |

The last source's printed `ln(tgel)=ln(A)+Ea/(RT)` has **positive** slope Ea/R versus 1/T, despite nearby prose saying negative. Reported approximate tgel values across temperature are not exact calibration data. Complex viscosity measured in oscillation is not automatically steady Newtonian slit viscosity. Preserve these distinctions rather than fitting an apparent exact curve from rounded prose.

## Research gaps: what can be calculated, transferred, or measured

| Input/output | Can be obtained now? | Target-specific requirement |
|---|---|---|
| Elastic crack fields, face jumps, G | Yes, analytically given loading/geometry | Actual specimen dimensions, load, rate, elastic properties |
| Shell amplification, pressure compatibility | Yes, three-region model | Check incident-field gradient, interface integrity and cavitation |
| D, t, PMMA E/nu | Provisional published working points | Paired target capsules; core and processing can change shell |
| Critical matrix load | Conditional quantiles from fixed Weibull law | Shell failure distribution or independently calibrated strength; actual specimen |
| Capsule fracture and debond competition | Candidate model forms available | Target shell/interface fracture energy, flaws and competing-path tests |
| Liquid viscosity/density | Grade/temperature-specific published comparators | Exact purchased blend, inhibitor, phase and temperature; later conversion dependence |
| Crack volume/opening | Analytical geometry scenarios available | Actual contact/roughness/deformation, crack-capsule connectivity |
| Neck opening and venting | Prescribed scenarios/bounds | Rupture video/tomography or resolved fracture/contact model |
| Surface tension/contact angle | Published comparator may guide a range | Actual liquid on actual fractured epoxy; advancing/receding wetting |
| Catalyst identity/loading/location | Must be **chosen**, not inferred | User/lab formulation decision plus survival/activity/accessibility evidence |
| ROMP constants, gel law | Published **specific formulations** provide benchmarks | DSC, spectroscopy and rheometry for selected formulation; fit identifiable combinations |
| I/II/III healed fracture energies | Hypothetical closure/bounds only | Matched interface/virgin/healed tests or independently validated cohesive data |

A directly matching validated external dataset could reduce new experiments; none was established in this scoped search. Experiments are necessary for target claims when transfer cannot be justified, not for every mathematical scenario calculation.

## Reproduction and dashboard logic

Run `runConnectedAssessment` in MATLAB, then `build_dashboard.py` in Python. Inspect `results/connected_results.json`, raw `.mat`, `dashboard.html`, and generated `RESULTS.md`.

Each stage reports independent fields: calculation status, provenance, assumptions, target calibration status, verification checks and remaining inputs. Explicit branches show intact (zero release), assumed connected rupture, closed shear path (zero flow) and a literature-viscosity reference. Target values stay unidentified while conditional calculations remain visible. No ANSYS solver is run, per the user's deferral. This new dashboard replaces the misleading screenshot logic; no editable source dashboard for the screenshots was provided.
