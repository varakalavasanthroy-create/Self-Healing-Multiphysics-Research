# Primary literature acquisition and scientific applicability review

Execution: lit_20261107_01. Date: 2026-11-07. Software: Python version recorded in FILE_MANIFEST.json; pypdf extraction, XML ElementTree, Poppler page rendering. Configuration: public sources in collect.py and public Figshare article 28945549 in analyze.py. Scope: literature evidence acquisition and compatibility assessment, not target-formulation calibration.

## Delivered evidence

Downloaded **four primary articles in full text**: two PDFs and two structured XML articles, plus one supplementary PDF. The PDF articles are 12 and 11 pages. Original downloaded bytes are retained with SHA-256 hashes. XML preserves figures, captions, bibliographic metadata and table structures; plain-text extracts are convenience copies. Three relevant PDF pages were rendered and visually inspected: kinetics PDF pages 3 and 6, and fibre PDF page 3. Other pages were text-inspected; complete visual review of every page has not been performed.

NUMERICAL_EXTRACTION.csv contains **42 traceable records** with source DOI, table/figure/page locator, original units, conditions, evidence status and target-use restrictions. These are reported values and fitted coefficients, not individual laboratory observations. The fatigue article's three tables are also preserved in epoxy_fatigue.xml.tables.json. No target parameter register or historical model file was changed.

## 1. Contact-limited DCPD polymerization

Özeroğlu and Özkan, *ACS Applied Polymer Materials* (2025), 7, 6250–6261. DOI: [10.1021/acsapm.5c00740](https://doi.org/10.1021/acsapm.5c00740). Full PDF retrieved from the authors' institutional repository. Supplement retrieved from [ACS Figshare article 28945549](https://acs.figshare.com/articles/journal_contribution/28945549) through its public API. Preserve the supplement's CC BY-NC 4.0 license and attribution; the main article identifies CC BY 4.0.

**Material and procedure.** Stabilized commercial endo-DCPD and first-generation Grubbs catalyst; contact-limited DSC with approximately 9.12 mass% catalyst, unlike a low-loading fully dissolved catalyst system. The chemical identity, inhibitor and catalyst arrangement matter. This does not specify or approve our target formulation.

**Extracted evidence.** Table 2, printed page 6252, reports total heats of 141.93, 146.33 and 148.54 J/g for heating rates 5, 10 and 15 °C/min. Three resolved thermal peaks motivate examining multistep kinetics instead of treating one illustrative reaction constant as experimentally established. The supplement explicitly describes simultaneous fitting across all three heating rates (S-10); agreement with these same curves is therefore fitting evidence, **not held-out validation**.

**Reuse audit.** Table 3, printed page 6255, labels pre-exponential factors as s^-1. Literal evaluation of its first-process A and activation energy gives k(333 K) = 2.805e-8 s^-1. That calculation is not itself a polymerization-time prediction because the conversion factors also enter the differential equation, but it flags a serious scale/parameterization question. Do not silently exponentiate A or reinterpret it as ln(A). The supplement's fitting expressions on S-8 also require an algebraic/dimensional audit against the intended kinetic equation. Published contribution coefficients sum to 1.94; they cannot automatically be interpreted as normalized reaction fractions. These findings block direct import of the printed parameter table into the existing ROMP fixture.

**Useful next step.** Obtain author raw DSC time/temperature/heat-flow series and clarify normalization and prefactor conventions. Predefine which heating rate or independent batch will be held out before refitting. Published graphics can support later digitization with explicit coordinate uncertainty, but no graphical digitization was represented as raw instrument data in this run.

## 2. DCPD rheokinetics with second-generation catalyst

Madbouly et al., *ACS Omega* (2025), 10, 63359–63368. DOI: [10.1021/acsomega.5c09864](https://doi.org/10.1021/acsomega.5c09864). Full-text XML downloaded through [Europe PMC](https://europepmc.org/articles/PMC12756721). No numeric table was present in this XML; selected numbers were extracted from prose and figure captions, not invented from plots.

**Applicability.** DCPD with second-generation catalyst at four catalyst loadings, parallel-plate oscillatory rheometry. It is a chemistry/rheology comparator, not PMMA capsule, wetting or crack-transport validation. A single-frequency G'/G'' crossover is an operational gel criterion; do not equate it automatically to the frequency-independent Winter–Chambon critical gel criterion or a measured conversion threshold.

**Numerical findings.** Figure 1 reports an approximately 19.7 min crossover at 55 °C, 0.04 wt% catalyst and 1 rad/s: 1182 s after unit conversion. That does not replace the existing illustrative gel-time fixture. Reported complex viscosity is an oscillatory quantity and cannot be inserted as a steady slit-flow viscosity without a constitutive justification. Materials-section liquid viscosity is a stated property rather than a new measurement demonstrated by those time-sweep curves.

**Internal consistency concerns.** The written gel-time Arrhenius equation has a positive Ea/R slope versus 1/T, whereas nearby prose calls the slope negative. Approximate prose gel times of 50 min at 40 °C and 5 min at 60 °C imply a two-point effective Ea of about 99.9 kJ/mol, compared with the paper's reported 79.3 ± 1.0 kJ/mol. This is a screening discrepancy, not proof the fitted result is wrong: rounded narrative values are not the underlying regression data, and the meaning of the reported ± value is not established here. Obtain numerical figure data before fitting or judging accuracy. A cross-paper validation against the G1 study above would confound catalyst generation, loading and contact method.

## 3. PMMA/DCPD core-shell fibres

Stajcic et al., *Coatings* (2025), 15, 727. DOI: [10.3390/coatings15060727](https://doi.org/10.3390/coatings15060727). Public publisher PDF downloaded, CC BY 4.0.

**Critical formulation distinction.** Page 3 specifies coaxial fibres, a core mixture DMF:DCPD = 90:10 by volume, and first-generation catalyst in the PMMA shell at 5 wt%. This is neither a spherical capsule nor a neat DCPD core. SEM/FTIR methodology and spatial chemical tracking are relevant to a future shell-integrity and polymerization-observation protocol. Solvent, catalyst location and fibre geometry prevent transfer of release volume, shell failure probability or liquid compatibility directly to our target capsules.

This paper is a useful PMMA/DCPD chemistry/morphology precedent. It does not establish a target capsule Weibull distribution, epoxy crack activation probability, Mode I/II/III recovery or long-term storage compatibility. A microscopy-visible reaction or structural closure is not a fracture-energy recovery measurement.

## 4. UF/DCPD capsules in epoxy: tensile and fatigue response

Pandey et al., *Materials* (2023), 16, 5191. DOI: [10.3390/ma16145191](https://doi.org/10.3390/ma16145191). Full-text XML downloaded through [Europe PMC](https://europepmc.org/articles/PMC10384437).

This study has an epoxy matrix and DCPD core but **urea-formaldehyde shells**. Its tensile/fatigue results are useful for planning matrix-property-penalty measurements, not for identifying PMMA shell strength or healed critical fracture energies. Fatigue life under cycling is not interchangeable with G_Ic, G_IIc or G_IIIc.

Table 1 explicitly prints nanometres for capsule diameters; the abstract and discussion also use this scale. Preserve that unit rather than assuming a micrometre typographical error. Independent scale checking against original calibrated microscopy is still required before using geometry quantitatively. Table 2 reports aggregate fatigue life and confidence information; these are not per-specimen histories. The data availability statement says underlying data are available on request and not publicly available because of pending publications. No author contact was initiated. Mechanistic assertions in a discussion do not independently establish activation or cure energetics.

## Cross-paper compatibility decision

All four articles are admitted as **component/method evidence**, with the restrictions above. None is admitted as a complete PMMA-shell/DCPD-core/epoxy target calibration dataset. No compatible calibration/independent-validation pair has been established. Neither catalyst selection nor catalyst loading was changed in the project.

| Target question | What this collection contributes | Remaining evidence gate |
|---|---|---|
| PMMA shell rupture | Fibre morphology/chemical methods | Same-formulation single-capsule rupture loads, dimensions, survivors, loading rate and uncertainty |
| Activation during crack propagation | Epoxy capsule-system comparison | Spatially registered crack/capsule/debond/rupture observations under loading |
| DCPD wetting and delivery | Formulation distinctions and viscosity cautions | Target-grade viscosity, surface tension, epoxy/PMMA contact angles, aperture and time-resolved mass balance |
| ROMP/rheology | Public multistep DSC paper, supplement and rheology benchmarks | Approved chemistry, raw numerical histories, parameterization audit and independent batch |
| Mode-dependent recovery | Tensile/fatigue penalty context | Matched virgin/healed critical fracture-energy experiments separately by mode |

## Phase impact and next work

Phase 12: no target wetting/transport calibration justified yet. Phase 13: literature benchmark evidence improved substantially, but printed kinetic parameters must clear the audit before reuse. Phase 14: tensile and fatigue results do not close the mode-specific fracture recovery gate. Phase 15: quoted literature variability cannot be called our target posterior uncertainty. Phase 16: retain provenance classifications and do not populate measured target inputs with these comparator values. Phase 17: manufacturing optimization remains gated. Phase 18: no genuinely independent target validation claim is supported by this collection.

The most valuable immediate acquisition is target capsule-level rupture data and approved-formulation DSC/rheology histories, followed by crack filling and matched fracture data. For author requests, seek original CSV instrument exports, specimen/batch identifiers, calibration records, censoring and uncertainty definitions. No message was sent to authors in this task.

## Execution and checks

collect.py validates PDF signatures and XML parsing, records HTTP outcomes, source URLs and hashes. Initial supplementary landing-page acquisition returned HTML and was correctly rejected as a PDF; analyze.py then successfully retrieved the actual supplement through the public Figshare API, verified its publisher-supplied MD5 and retained its metadata. The stereoisomer article XML request returned HTTP 500 and is recorded as a failed download, not analyzed evidence.

analyze.py extracts 42 records and runs three assertions on record count and arithmetic identities; INDEPENDENT_CHECKS.json retains SI conversions and diagnostic calculations. These are acquisition/arithmetic checks, not MATLAB regression tests or experimental validation. The existing MATLAB framework was not changed or rerun. FILE_MANIFEST.json records the resulting files and hashes. Frozen historical evidence was not edited.

Reproduce in this directory with the bundled Python interpreter: run collect.py, then analyze.py. Network responses may change; keep this version intact and use a new version directory for later acquisition. Analyze.py requires public internet access for supplementary retrieval. Neither script runs downloaded code or changes networking, startup tasks or solver configurations.
