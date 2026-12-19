# Literature and parameter integration review

Reviewed 30 October 2026. This is a source-applicability assessment for the existing PMMA-shell/healing-agent/epoxy model. It does not promote every value found in a paper into a calibrated model input.

## Coverage and source identity

All 39 files in `research/PAPER_BY_PAPER_EXTRACTION` were screened for identity, material system, and relevance. Fifteen received targeted extracted-text review; 24 received title/abstract and relevance screening. Original PDF pages were additionally checked for the two curing papers discussed below. This is not a claim that all equations in all 39 original PDFs were independently re-derived or experimentally verified.

The accompanying [paper review matrix](PAPER_REVIEW_MATRIX.csv) records every paper and its review depth. `Fxx` and `Dxx` are different identifier systems. Filename matching against `01_literature/full_corpus/MASTER_PDF_INVENTORY.csv` gives, for example, F26=D27, F29=D30, F30=D31, F31=D26, F38=D39, and F39=D38. Joining these tables by the numerical suffix alone would attach some parameters to the wrong article.

The corpus spans polymer, concrete, coatings, dental networks, fibre laminates and intrinsic-healing elastomers. F25/D25 is a compiled literature-search document, not a primary experimental paper. Its numerical recommendations require verification against the cited primary source. Reviews F32/D32 and F33/D33 are useful discovery maps, not independent calibration datasets.

## Values that can be retained, bounded, or measured

The current configuration below refers to the actual `config/ProjectConfig.m` in the sibling MATLAB project. A value matching a source is distinct from a validated transfer between material systems.

| Quantity | Current model or source value | Evidence and conditions | Integration decision |
|---|---|---|---|
| Shell elastic modulus | Model 3.12 GPa; source average 3.12 +/- 0.32 GPa | Peng et al., n-octadecane@PMMA; microcompression/model fit averaged over the tested capsules | Defensible provisional modulus; not a measured DCPD-loaded shell property or a diameter-independent law |
| Capsule diameter | Model 40.28 micrometres; source group 40.28 +/- 0.59 micrometres | One of three tested Peng diameter groups | Usable geometric working point; population CV=0.25 is not derived from this group's uncertainty |
| Shell thickness | Model 2.38 micrometres | Peng Fig. 3c representative SEM cross-section; same-diameter group in Fig. 4c instead has 2.64/2.80/2.92 micrometres | A real source value, but not a proven joint measurement with the selected diameter/modulus |
| Shell Poisson ratio | 0.37 | Peng FE input cited from earlier PMMA literature | Literature input, not a new microcapsule measurement |
| PMMA yield stress | 70 MPa in Peng's FE example | Small-displacement compression with an elastic-perfectly-plastic shell | A comparator for yielding; it is not a Weibull characteristic tensile strength or shell fracture toughness |
| UF shell modulus | 3.7 +/- 0.2 GPa | Keller and Sottos, UF/DCPD capsules under compression | Do not replace PMMA modulus with this different polymer's value |
| Weibull sigma0 and m | Model ranges 40-400 MPa and 1.5-8; nominal 120 MPa and 4 | Declared unmeasured sensitivity parameters DG-01/02 | Retain as sensitivity inputs until failure statistics are measured |
| Fluid viscosity | Model 0.008 Pa s | Declared DG-14 working point | Measure the actual grade/blend versus temperature and conversion |
| Surface tension/contact angle | Model 0.032 N/m and 25 degrees | Declared DG-12/13 working points | Measure liquid-air tension and advancing angle on the actual freshly fractured epoxy surface |
| Gel time | Model 4931 s | Configuration value; no demonstrated universal target-system calibration | Require resin/catalyst/temperature-specific gel-time evidence |
| Matrix E, nu, KIc | Model 3.40 GPa, 0.35, 0.55 MPa sqrt(m) | Existing baseline inputs; not measurements newly established here | Preserve baseline for verification; characterize the actual cured matrix and loading rate before prediction |
| Diameter/thickness correlation | Model 0.6 | User-supplied copula sensitivity input | Measure paired D/t specimens; do not treat a fitted sampling algorithm as evidence that 0.6 is physical |

Peng's source explicitly reports **all-capsule average** modulus, a representative 2.38 micrometre thickness, and three diameter groups. Combining these into a single measured triplet would overstate the evidence. The core was n-octadecane, so core compressibility, plasticization, synthesis and temperature can affect transfer to the proposed healing chemistry. The same paper finds shell modulus changes with capsule size, supporting a future fitted `E_shell(D,T,rate)` relation only after obtaining the underlying joint measurements. [Peng et al., Langmuir 2020](https://doi.org/10.1021/acs.langmuir.0c00399), local F26 lines 236-259 and 267 onward.

For comparison, Keller and Sottos studied much thinner UF shells, about 175 +/- 33 nm for their capsules, and a different diameter range. Their measured failure loads and shell modulus support a compression-test calibration method, not numerical PMMA rupture constants. [Keller and Sottos, Experimental Mechanics 2006](https://doi.org/10.1007/s11340-006-9659-3), local F30 abstract, manufacture section and conclusion.

## The chemistry branch must be chosen before fitting kinetics

For DCPD, the classic healing reaction is ruthenium-catalysed ring-opening metathesis polymerization. TETA is an amine hardener for suitable epoxy systems; DCPD plus TETA alone is not the classic DCPD/Grubbs healing formulation. The reviewed dual-capsule epoxy paper uses DGEBA/o-cresyl glycidyl ether and **POPTA**, not TETA. Its reported capsule mass ratio is formulation-specific and includes shell/core fractions. [Jin et al., Advanced Materials 2014](https://doi.org/10.1002/adma.201303179), local F23.

Track reactive equivalents, not just capsule counts: for an epoxy/amine branch compare epoxy equivalents `m_epoxy/EEW` with amine-hydrogen equivalents `m_amine/AHEW`, using released core masses and measured core fractions. For a DCPD branch track active catalyst concentration, catalyst dissolution/deactivation and the endo/exo composition instead.

DCPD phase behaviour is also grade-specific. Mauldin et al. report neat endo-DCPD melting at 32.5 degrees C, a commercially supplied endo product freezing near 15 degrees C, and their exo-rich blend remaining liquid below -50 degrees C. Thus a single 292.15 K solid/liquid cutoff cannot represent all DCPD grades. Their exo sample was an 85:15 exo:endo blend; it is not evidence for an arbitrary commercial blend. [Mauldin et al., J. R. Soc. Interface 2007](https://pmc.ncbi.nlm.nih.gov/articles/PMC2359848/). Record isomer ratio, purity/inhibitor, temperature and measured physical state with every fluid dataset.

## Two uploaded cure datasets need source-critical treatment

### ER220 epoxy: useful model form, unresolved printed time scale

Yang et al. (2026), F29/D30, study ER220: multifunctional tetra-/trifunctional epoxy, PES toughener, DDS curing agent and dicyandiamide accelerator. This is neither DCPD/Grubbs nor the proposed epoxy/TETA formulation. Original PDF page 10, Tables 5-6, was visually checked; the authors report:

\[
A=42597.69843,\qquad E_a=66221.604\ {\rm J\,mol^{-1}},\qquad m=0.277702,\quad n=0.883722.
\]

The table does **not print a unit for A**. Equation (27) prints

\[
\dot\alpha=42597.69843\exp(-7965.07143/T)
\alpha^{0.277702}(1-\alpha)^{0.883772}.
\]

Its exponent 0.883772 differs slightly from the table's 0.883722. More significantly, Figure 5c/d labels time in **seconds** and shows near-full isothermal cure within roughly 60-150 seconds. This does not reproduce from the printed equation if its rate is interpreted per second. At 180 degrees C, the printed Arrhenius coefficient is 0.00099024/s. Since

\[
\max_{0\le\alpha\le1}\alpha^m(1-\alpha)^n
=\left({m\over m+n}\right)^m\left({n\over m+n}\right)^n=0.527906,
\]

the maximum possible conversion increase in 150 seconds is only 0.0784. This is an independent consistency bound, not a fitted correction. Do not silently change seconds to minutes, multiply A by 60, or adopt these values as target calibration. Reproduce the source's isothermal trace or obtain author clarification first. A purely autocatalytic law also requires an independently defined initial conversion/initiation mechanism; arbitrary seeding changes its early-time prediction.

The same paper's rheology is clearer: Figure 1 uses time in **minutes**. Its isothermal fit is

\[
\mu(T,t_s)=7.029\times10^{-7}
\exp\!\left[{6480.8\over T}+
\exp\!\left(30.757-{12904\over T}\right){t_s\over60}\right]\ {\rm Pa\,s}.
\]

Here T is kelvin; the fitted growth rate is per minute. Measurements were made around 75-97.5 degrees C for ER220. The factor `t_s/60` is a legitimate unit conversion for that fit. Extrapolating it to ambient-temperature DCPD would be a material and temperature extrapolation, not parameter integration. Do not confuse the dimensional viscosity-growth rate with the dimensionless cure reaction order n. [Yang et al., DOI 10.3390/molecules31040640](https://pmc.ncbi.nlm.nih.gov/articles/PMC12943695/); original PDF pages 3-4 and 9-11. [Checked page 10](evidence_previews/yang_2026_page10.png), [checked rheology page 3](evidence_previews/yang_2026_page3.png).

### DGEBA/TETA: a closer epoxy branch, still a formulation-specific example

Nascimento et al. use 13 parts TETA per 100 parts DGEBA by mass and compare plain resin with 20 vol% mallow fibres. Their first-order/Avrami-n=1 representation uses time in minutes. Table 1 reports plain-resin rates of 0.0050/min at 25 degrees C and 0.2039/min at 80 degrees C, with corresponding half-times 138.68 and 3.40 minutes.

There is another printed inconsistency: the original page-5 table labels its pre-exponential column `min^-1 x 10^5` and gives plain-resin Z=1.080, whereas the conclusion gives Z=1.08 x 10^8/min. The latter reproduces the tabulated rate at 25 degrees C with E=58.97 kJ/mol; 1.08 x 10^5/min gives a rate 1000 times smaller. The fibre-composite value approximately 8.036 x 10^5/min is consistent with its own rate/E values. Preserve the disagreement in the evidence register rather than copying the shared header indiscriminately. Convert a verified rate from /min to /s by dividing by 60. [Nascimento et al., Materials 2019](https://doi.org/10.3390/ma12233939); local F27 and [checked original page 5](evidence_previews/nascimento_2019_page5.png).

## What recent primary work adds

Kushwaha and Arockiarajan's 2026 study combines experiments and a progressive damage/healing modelling framework for PMMA epoxy/hardener microcapsules. It is relevant to connecting capsule populations with bulk recovery, but its CNT-modified cores, parent matrix and measured efficiencies do not calibrate the current DCPD system. It also means the project's novelty should be stated as a particular proposed coupling and calibration, rather than absence of any integrated framework. [Composites Science and Technology, 10.1016/j.compscitech.2026.111640](https://doi.org/10.1016/j.compscitech.2026.111640).

Lee et al.'s 2024 pDCPD system uses a thermally latent Ru catalyst and Cu(I) activation chemistry in a dual-capsule arrangement. It demonstrates that catalyst survival and activation are explicit design variables; it does not establish a universal DCPD gel time. [Advanced Materials, 10.1002/adma.202309662](https://advanced.onlinelibrary.wiley.com/doi/10.1002/adma.202309662).

## Measurements that would close the predictive gaps

1. Obtain paired D/t measurements and single-capsule load-to-failure tests on the **actual** PMMA/core formulation. Fit modulus and failure separately, with stress fields from the appropriate compression/crack-loading model. Report the Weibull reference volume or area and uncertainty; do not identify it from an assumed yield stress.
2. Measure viscosity versus temperature and conversion, surface tension, advancing/receding contact angles, density and phase state for the exact released liquid on the cured/fractured substrate. Record gas venting and any retained core pressure.
3. Measure rupture-hole opening and released volume versus aperture/time, including residual liquid and losses. Tomography F17 motivates observing this sequence rather than assuming complete evacuation.
4. Fit DSC/rheometry to the selected reaction branch, including actual catalyst concentration or reactive-equivalent ratio. Separate cure onset, gelation and vitrification; verify an isothermal history not used for fitting.
5. Measure healed layer modulus, adhesion and mode-I/mode-II fracture energies versus cure and waiting time. Use matched virgin/damaged/healed specimens and state whether the reported efficiency is a stiffness, toughness, energy or strength ratio.

The uploaded literature supplies defensible model forms and some provisional elastic/geometric values. It does **not** supply a fully calibrated PMMA/epoxy/DCPD shell-failure distribution, contact-angle law, release-opening law and healing-constitutive law as a compatible single dataset. Those gaps should remain explicit inputs to sensitivity studies until the listed measurements exist.
