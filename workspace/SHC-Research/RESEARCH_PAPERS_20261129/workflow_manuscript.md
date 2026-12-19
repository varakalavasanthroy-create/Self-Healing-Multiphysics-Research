# Evidence Traceability for a 240 Case Self Healing Composite Campaign

## Abstract

Computational studies of capsule-based self-healing combine three different claims about failure, transport and recovery. A solver result can support one claim while leaving others open. We describe an evidence-traceability procedure applied to a MATLAB, ANSYS Mechanical and Fluent campaign for a proposed epoxy composite with polymethyl methacrylate (PMMA) microcapsules. The procedure records execution, numerical acceptance and physical validation at the level of the case and quantity. Replaying the source-pinned register confirmed 240 unique identities from 12 legacy configurations, five crack definitions and four nominal loading modes. Seven hashes identify distinct capsule definitions under the original normalization. Four rows contain conditional structural execution and 236 contain none. The campaign admitted zero case-specific capsule fractures, connected breaches, production CFD runs or experimental validations. Two worked examples show why recording a case as solved is insufficient. The full-patch contact pressure differences were 12.73%, 17.49% and 55.20% against a frozen 5% limit. In a separate sealed-slit test, all 40 reported native volumes equaled the exact geometrical values rounded to single precision. Their precision still could not resolve the required increment. The method provides a practical way to identify the next informative experiment without recasting failed or manufactured data as evidence of healing.

**Keywords** self-healing composites, research reproducibility, numerical verification, scientific data provenance, multiphysics coupling

## 1 Introduction

Capsule-mediated repair requires a crack to interact with a capsule, a path for the released liquid, and chemistry that can produce a mechanically effective repair. White et al. established the physical feasibility of an encapsulated repair mechanism in a specific epoxy, monomer and catalyst system [1]. Its result motivates a model of repair while leaving the behavior of a proposed PMMA capsule and unidentified target formulations open. In a computational campaign, the distinction matters most at the handoffs. For example, a positive opening in a manufactured fluid domain establishes geometry for a transport benchmark. A prediction of activation also needs failure and aperture from the appropriate structural case. The same experimental observable cannot be claimed from these two starting points.

Source identifiers and explicit states make such boundaries auditable. Scientific data stewardship guidance recommends metadata and provenance that allow researchers and software to interpret and reuse records [2]. Numerical grid-convergence practice also requires evidence of accuracy at the relevant output and comparison scale [3]. We put both principles into practice by treating each published claim as a property of a defined calculation and its acceptance condition. The contribution is a case-level reconciliation of a research campaign with both successful controls and retained failures. It provides a reproducible way to track whether a benchmark can support a stage transition.

![Twelve legacy CAD configurations from the existing parametric library. The views document the study geometry choices and illustrate repeat capsule families. They do not show fracture or hydraulic connection in a solved case.](../microcapsule_geometry_library/comparisons/twelve_designs.png)

## 2 Methods

### 2.1 Definition and normalization of cases

The original grid defines a case identity by legacy geometry identifier, crack definition and nominal loading. The replay constructs the full Cartesian product and requires equality with the set of registry identifiers. It also checks uniqueness and verifies the complete registry against the prior SHA-256 record. Definitions retained across geometries include repeat spherical and prolate families, distinct clusters and a prescribed-open fluid preparation. Geometry identifiers preserve this history. The seven capsule-definition hashes group selected parameters under the original normalization. The grouping implies neither exact CAD equivalence nor independence of the twelve configurations. A nominal loading designation specifies the requested loading family and leaves the actual local mode mixture to be determined from the mechanical solution.

### 2.2 Evidence classes and transitions

Each case carries distinct fields for structural execution, numerical qualification, contact, fracture, rupture, hydraulic connectivity, CFD, curing, mechanical recovery and experimental validation. The evidence record for a claim identifies the model, data path, output definition, units, comparison reference and acceptance limit. Retained failures are read with the same identity as successes. We use three levels of cross-linking. A control verifies a narrowly defined method. A matched numerical comparison measures agreement for a specified geometry and boundary condition. A case transition requires evidence about that case, including its relevant upstream sources. Experimental validation additionally requires independent measurements for an applicable physical system.

The aperture handoff has independent geometric and numerical checks. A manufacturing fixture can supply positive apertures and connectivity for testing the transfer contract. A production input also needs the surface pairs and topology from a qualified structural source. At corresponding face samples, a signed normal projection defines a local opening. With local area weights, positive paired openings yield a discrete volume estimate. The fluid domain must preserve this volume within its verified transfer tolerance and retain a face-connected path to the core. Distance between nominal crack planes alone does not establish a breach. The transition record retains the source mesh, units, coordinate frame and resolution information together with the native structural state.

### 2.3 Manuscript evidence and source coverage

The manuscript collection retains the earlier seminar, analytical, structural, fluid, literature and image records in a common index. Numerical claims use pinned data or source code at the identified configuration. Images in the manuscripts represent a small set of claim-linked CAD views, solver fields and derived comparisons. The supplementary catalog records the provenance of selected imagery and indexes the remaining research image files. The organization adapts the outline, literature, writing and refinement roles from PaperOrchestra [4]. The repository's local Markdown loader is used for manuscript assembly. External backends were excluded from the local workflow used for project materials.

## 3 Results

### 3.1 Reconciliation of the case grid

Replaying the register recovered exactly 240 unique identities. The four conditionally executed records were G01_C01_M1 through G01_C01_M4. These records share a legacy geometry and crack definition, so four executions do not provide coverage of four capsule geometries. The remaining 236 identities were retained with no structural execution. Earlier records include different core compressibility variants. Their results cannot be pooled without preserving the corresponding input identity.

![Structural execution across the 240 source-pinned case identities. Each loading block contains crack definitions C01 through C05. The four filled cells identify conditional executions of G01 C01, one for each nominal loading mode. The plot counts executions and has no qualification colors.](figures/candidate_execution_matrix.png)

| Recorded observation | Count | Scientific meaning |
| --- | ---: | --- |
| Unique registered case identities | 240 | Complete coverage of the defined candidate grid |
| Conditional structural executions | 4 | Conditional results limited to the recorded configurations |
| No structural execution | 236 | Geometry and load labels are available without a finished native structural case |
| Fracture admitted, connected breach, or production CFD | 0 each | No recorded case passed any of these transitions |
| Target experimental validation | 0 | Independent measurements remain necessary |

The 39 literature records are indexed as a separate evidence type. Their earlier extraction log reports 236 exact excerpt candidates, with 109 inexact draft excerpts rejected. Those figures describe review operations. They provide no basis for treating the extracted values as calibrated properties for the target shell, interface or healing chemistry.

### 3.2 Scope of a successful method and a rejected case

The original homogeneous contact benchmark provides a direct check on separating execution from acceptance. Its full-patch L1, L2 and L∞ differences were 12.7342%, 17.4857% and 55.1986%. Each exceeds the corresponding 5% limit. An alternative bounded Mode I opening-only calculation used a distinct stationary configuration and validation basis. The register records its restricted scope alongside the rejected original contact case, so later analysis can reuse a verified open-crack calculation without conferring contact qualification on the original cylinder or on Modes II, III or mixed loading.

The manufactured sealed-slit fixture illustrates a different error source. After reversal of the hydrostatic element face winding, Mechanical completed all 40 saved states. The largest pressure difference was 0.382 Pa and the reaction-work comparison differed by 0.0183%. The tiny change in volume was scaled by its own peak increment of 1.8 × 10⁻¹⁷ m³, distinct from the absolute cavity volume of approximately 2.80024 × 10⁻¹² m³. The highest absolute error after single-precision output was 0.59185% of the required increment and exceeded the 0.01% frozen criterion. Independent replay found exact agreement with single-precision rounding at all reported states. The stored mass was unobservable because the fixture lacked the density assignment. These results identify a measurement limitation and an input omission while preserving the failed acceptance decision. Correcting the reporting path should be a separate numerical verification before using such outputs to judge a physical model.

### 3.3 Readiness across the research sequence

| Stage | Evidence supported by the record | Scope of the next claim |
| --- | --- | --- |
| 1 Analytical formulation | Spherical elasticity and rigid-slit formulas have scoped tests | Nonspherical fracture and target material calibration remain conditional |
| 2 Structural execution | Four conditional registered cases and reference calculations | Case-level acceptance under matched loading |
| 3 Reproducibility | Versioned runs, native-result indexes and case register integrity | Continued native provenance for later runs |
| 4 Homogeneous fracture | Reference benchmark results within verified scopes | Heterogeneous front and interface effects |
| 5 Energy release | Stationary weighted windows within verified cases | Pointwise and advancing crack accuracy |
| 6 Contact and opening | Original contact benchmark rejected. Stationary Mode I scope retained | Validation of active-contact and shear configurations |
| 7 Matrix crack growth | Conditional fixed-path load study without admitted growth | Calibrated physical propagation law |
| 8 Shell rupture | Pure Mode I bulk PMMA numerical law verified | Representative thin-sphere and bonded-interface calibration |
| 9 Hydraulic coupling | Manufactured connectivity and blind-slit pressure-work diagnostics | Actual computed breach with transferable aperture and mass observability |
| 10 Transient transport | Independent prescribed-aperture controls and retained failed states | Accepted transient continuation and production geometry |
| 11 Crack filling | Conditional prescribed-geometry results | Qualified field resolution and matched wetting characteristics |
| 12 Curing | Literature and scaling checks | Matched formulation, catalyst and kinetics evidence |
| 13 Mechanical recovery | Required observable and comparator defined | Matched healed-material response and reload evidence |
| 14 Experimental validation | Conditional sensitivities and literature comparators | Independent target experiments before design optimization claims |

## 4 Discussion

The register prevents a common form of evidence leakage. A constituent method may pass under controlled assumptions, yet a downstream case can fail because it asks a different question. The coupon verifies the programmed traction-separation curve under prescribed relative displacement. It leaves the thin curved PMMA shell response and bonded interface law open. A small global fluid residual can coexist with inadequate spatial resolution at the liquid front. A technically correct file transfer can also carry an inapplicable source field. Preserving configuration-level provenance makes each failure actionable. Material calibration, field extraction precision and insufficient interface resolution call for different experiments.

The workflow also preserves a distinction between analytical opportunity and performance. The volume of liquid in a capsule limits possible filling but does not determine release, wetting, cure rate, stiffness or fracture-energy recovery. Likewise, geometry inventories and mode labels provide coverage of the candidate design space without demonstrating a response across that space. The present analysis therefore supports workflow and verification claims. It supplies no population statistics for capsule failure or optimal shell design. The companion mechanics and fluid studies give the detailed native evidence and assumptions behind their respective acceptance results.

## 5 Conclusions

The evidence replay verified a complete 240-identity register and preserved the scope of its four conditional structural cases. Two retained failures show how numerical acceptance rules carry information beyond a solver completion flag. Full-patch pressure comparison exposes a failed field-level qualification. The sealed-slit case exposes finite precision in a small volume increment and the absence of an observable mass term. The major unresolved transition is still a native, calibrated prediction of a connected PMMA shell breach. The register tracks that requirement without assigning production transport or experimental recovery to its substitute benchmarks.

## Data and software availability

The case-analysis script, machine-readable registry replay summary, stage map and image catalog accompany the manuscripts. Principal project sources are the [Stage 1 execution and case definition](../multiphysics/v20261115_01/ANALYSIS_AND_RUN_STATUS.md), [39-document literature acceptance record](../research/literature/v20261109_master_01/MASTER14_ACCEPTANCE_REPORT.md), [native-admission and registry verification](../ACTUAL_CAPSULE_SHELL_FRACTURE/v01/20_validation/SCIENTIFIC_ADMISSION_STATUS.json), [original 240-case register](../ACTUAL_CAPSULE_SHELL_FRACTURE/v01/20_validation/UPDATED_240_CASE_REGISTRY.csv), and [sealed-slit frozen decision](../ACTUAL_CAPSULE_SHELL_FRACTURE/v02/NATIVE_SEALED_SLIT_DECISION.json). Large native binaries are identified by source paths and file manifests on the research workstation. Publication author affiliations, disclosure and funding declarations are pending author confirmation.

## References

[1] White SR, Sottos NR, Geubelle PH, Moore JS, Kessler MR, Sriram SR, Brown EN, Viswanathan S. Autonomic healing of polymer composites. Nature. 2001;409:794–797. [DOI](https://doi.org/10.1038/35057232)

[2] Wilkinson MD, Dumontier M, Aalbersberg IJJ, et al. The FAIR Guiding Principles for scientific data management and stewardship. Scientific Data. 2016;3:160018. [DOI](https://doi.org/10.1038/sdata.2016.18)

[3] Celik IB, Ghia U, Roache PJ, Freitas CJ, Coleman H, Raad PE. Procedure for estimation and reporting of uncertainty due to discretization in CFD applications. Journal of Fluids Engineering. 2008;130:078001. [DOI](https://doi.org/10.1115/1.2960953)

[4] Song Y, Song Y, Pfister T, Yoon J. PaperOrchestra: A multi-agent framework for automated AI research paper writing. arXiv. 2026;2604.05018. [DOI](https://doi.org/10.48550/arXiv.2604.05018)
