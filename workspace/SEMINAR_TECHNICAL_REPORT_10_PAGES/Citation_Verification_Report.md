# Citation verification report

The manuscript uses 16 peer-reviewed journal articles and 4 internal project records. Reference numbers follow each source’s first appearance in the report body. All listed references occur in the text or captions. The same set appears in the BibTeX file.

## Published evidence

| Ref. | Research evidence used | DOI verification |
|---:|---|---|
| 1 | A crack ruptures microcapsules. Contact of the released agent with an embedded catalyst triggers polymerization and bonds the crack faces. Fracture recovery was measured for their formulation. | [10.1038/35057232](https://doi.org/10.1038/35057232). Author abstract and NLM metadata, with DOI resolving to the Nature article. Crossref fields matched. |
| 2 | Virgin and healed fracture response can be quantified experimentally. The authors tested effects of catalyst and capsule size or concentration. | [10.1007/BF02412141](https://doi.org/10.1007/BF02412141). Springer publication record and author abstract. Crossref fields matched. |
| 7 | Tapered double-cantilever-beam tests distinguish altered virgin fracture toughness from healing after fracture. Both responses depended on capsule size and content. | [10.1023/B:JMSC.0000016173.73733.dc](https://doi.org/10.1023/B:JMSC.0000016173.73733.dc). Springer publication record and author abstract. Crossref fields matched. |
| 8 | For the studied epoxy system, at constant capsule weight fraction the delivered agent per crack area increased linearly with capsule diameter. Maximum measured recovery required enough agent to fill the crack. | [10.1016/j.polymer.2007.04.008](https://doi.org/10.1016/j.polymer.2007.04.008). Author institution's research record and author abstract, cross-checked against the published paper. Crossref fields matched. |
| 9 | Single-capsule compression plus shell theory estimated shell modulus and identified size-dependent failure behaviour. | [10.1007/s11340-006-9659-3](https://doi.org/10.1007/s11340-006-9659-3). Springer publication record and author abstract. Crossref fields matched. |
| 10 | Elastic fields around a stationary crack follow from the zero-angle notch limit. The leading Mode I crack-tip term provides the square-root singular scaling and angular dependence used for the applied field. | [10.1115/1.4011454](https://doi.org/10.1115/1.4011454). ASME DOI metadata and publisher-deposited abstract accessed through Crossref. ASME PDF endpoint returned access restriction. Crossref fields matched. |
| 11 | Elastic solutions for spherical inclusions and cavities under otherwise uniform remote loading support the cavity verification case. | [10.1115/1.4012173](https://doi.org/10.1115/1.4012173). ASME DOI metadata and publisher-deposited abstract accessed through Crossref. ASME PDF endpoint returned access restriction. Crossref fields matched. |
| 12 | Survival of independent weak links multiplies. Power-law cumulative hazard gives the Weibull distribution and size effect. | [10.1115/1.4010337](https://doi.org/10.1115/1.4010337). ASME publication record and original author paper, Eqs. (2)–(5). Crossref fields matched. |
| 13 | States the reference-volume form for uniform uniaxial tensile stress and integrates critical flaw density over the stressed volume. Effective-volume scaling follows at fixed failure probability. | [10.1016/j.jeurceramsoc.2005.08.021](https://doi.org/10.1016/j.jeurceramsoc.2005.08.021). Elsevier publication record, introduction and defect-statistics section. Crossref fields matched. |
| 14 | Introduces averaging of matrix stress and elastic energy for media containing misfitting inclusions. | [10.1016/0001-6160(73)90064-3](https://doi.org/10.1016/0001-6160(73)90064-3). Elsevier publication record and author abstract. Crossref fields matched. |
| 15 | Uses Eshelby inclusion solutions with matrix-phase averaging to compute isotropic spherical-inclusion concentration factors and effective bulk and shear moduli. | [10.1016/0020-7225(84)90033-8](https://doi.org/10.1016/0020-7225(84)90033-8). Elsevier publication record and author abstract, cross-checked with Rutgers research record and a later derivation of the spherical formula. Crossref fields matched. |
| 16 | Latin hypercube sampling stratifies each marginal input. The paper compares its estimator variance with simple random and stratified sampling. | [10.1080/00401706.1979.10489755](https://doi.org/10.1080/00401706.1979.10489755). Journal publication record and author paper hosted by the Carnegie Mellon Technometrics archive. Crossref fields matched. |
| 17 | Randomized one-factor-at-a-time elementary effects screen model inputs. Their spread reflects variable response across input space. | [10.1080/00401706.1991.10484804](https://doi.org/10.1080/00401706.1991.10484804). Journal publication record and author paper, Sec. 2, hosted by Carnegie Mellon. Crossref fields matched. |
| 18 | Explains first and total response variance effects and compares Monte Carlo estimators. Table 2 gives the squared-difference total-effect estimator attributed to Jansen. | [10.1016/j.cpc.2009.09.018](https://doi.org/10.1016/j.cpc.2009.09.018). Elsevier publication record, European Commission JRC repository and published article estimator table. Crossref fields matched. |
| 19 | Describes interval and right censoring and likelihood contributions as probabilities over the observed sets. | [10.1111/j.2517-6161.1976.tb01597.x](https://doi.org/10.1111/j.2517-6161.1976.tb01597.x). Royal Statistical Society publication record and original article. Crossref fields matched. |
| 20 | Uses differential scanning calorimetry to measure DCPD ROMP cure for several catalyst concentrations and reports conversion-dependent activation energy. | [10.1002/pola.10317](https://doi.org/10.1002/pola.10317). Wiley publication record and author abstract. Crossref fields matched. |

## Internal evidence

**[3] MATLAB Engineering Analysis of Self Healing Microcapsule Composites.** Governing equations, configured case, source audit, limitations and technical model stages. The report documents project calculations and verification. It supplies no independent physical validation.

- `MATLAB_ONLY_REPORT/MATLAB_ENGINEERING_REPORT.pdf`. SHA-256 `50874e5b57d22476eed7c1fe7965cb19555b9ec7c70a355fc22ef636f1c6b5de`.

**[4] Archived MATLAB Analytical Results.** Archived population convergence, sensitivity and design studies, source implementations and figures. The archival study used its own versions, sample budgets and design eligibility rules.

- `SHC-Research/imports/analytical-9e20085dd0f6`.
- `SHC-Research/imports/analytical-9e20085dd0f6/08_uncertainty_sensitivity_reliability/p7_monteCarloConvergence.csv`. SHA-256 `2490c4c8e77f99e512683d1ce21fb57e213f92e8a2c9a2a4b878eb9e7c51b2a3`.
- `SHC-Research/imports/analytical-9e20085dd0f6/08_uncertainty_sensitivity_reliability/p10_sobol.csv`. SHA-256 `03c7ec192007c8b0ad3d04c8cfbe9543966046820a91331939d2fa551e00a583`.
- `SHC-Research/imports/analytical-9e20085dd0f6/08_uncertainty_sensitivity_reliability/p10_morris.csv`. SHA-256 `fd3b349785adcec9a5e39191e47e2585d5922ced10d1bc7ffdd9b342172c3563`.
- `SHC-Research/imports/analytical-9e20085dd0f6/09_optimization_engineering_design/paretoObjectives.csv`. SHA-256 `57e22f9879dbaaa2a3170f1e4f67525559ce8489b214fdb943d39c30ccb6df7c`.

**[5] Accepted 18-Phase MATLAB Desktop Execution.** Accepted case configuration and saved elastic, synthetic fit, design screening, prediction and test results. The evidence supports numerical and software verification in the named execution. The synthetic fixtures do not supply calibrated material properties or measured recovery.

- `SHC-Research/results/matlab18/09745c7a-d259-4b67-aef0-2622db4f6605`.
- `SHC-Research/results/matlab18/09745c7a-d259-4b67-aef0-2622db4f6605/phase18_report.json`. SHA-256 `ba871fc6d48f11d74bced9d8b175958892f892f8597715f9a90f5941b33f8501`.
- `SHC-Research/results/matlab18/09745c7a-d259-4b67-aef0-2622db4f6605/verification/desktop_verification.json`. SHA-256 `e2a6f42fe595acee9bb25a283f60012330110b434a904b02fb8e6deae35618dd`.
- `SHC-Research/results/matlab18/09745c7a-d259-4b67-aef0-2622db4f6605/phase_04/phase_results.mat`. SHA-256 `9ccdd264b4ceaf73a255500c6e8df2338cf5364e2c92ff1b773fdadad19fa265`.
- `SHC-Research/results/matlab18/09745c7a-d259-4b67-aef0-2622db4f6605/phase_11/phase_summary.json`. SHA-256 `fa73b2f1928daa9ac63dd74400bea11f767bd645dad41b3c956054ecab590705`.
- `SHC-Research/results/matlab18/09745c7a-d259-4b67-aef0-2622db4f6605/phase_13/phase_summary.json`. SHA-256 `809259b1d6c62b7d548c1b47d992f074d47e1152666b4f5a1ef73ce141decf02`.
- `SHC-Research/results/matlab18/09745c7a-d259-4b67-aef0-2622db4f6605/phase_17/conditional_candidates.csv`. SHA-256 `b2f0e84d5b5813b7a19a609a5596c7d58efd907b406449381273fe6650f8a4e1`.
- `SHC-Research/results/matlab18/09745c7a-d259-4b67-aef0-2622db4f6605/phase_18/synthetic_heldout.csv`. SHA-256 `5036471e0800e6aa4d845043dc1af5ff5cb6bec73b3957063f821e46d2cb6068`.

**[6] MATLAB Results Image Atlas.** Original archived source plots and pre-existing report plots from saved MATLAB results. A figure's evidence scope comes from the associated version and result records, not from its presence in the atlas.

- `MATLAB_IMAGE_ATLAS/ti.pdf`. SHA-256 `81948fe2900198caa3a8457de121fea09279f1f4be70eda9a02a9375bb9e96bb`.
- `MATLAB_IMAGE_ATLAS/MATLAB_IMAGE_LOCATIONS.csv`. SHA-256 `563d18abb4f2d00a7b723ddcdadfe8a81d8aa6fa121057e4ac65113b94916e0f`.

## Attribution checks

- The engineering inputs, shell-stress peaks, archived sensitivity scores, design candidates, synthetic fitting values and software test results point to project records.
- The literature establishes the physical mechanisms and theoretical methods. The published toughness and capsule-compression observations belong to the formulations tested by those authors.
- Figure captions identify the project source. The workflow diagram is based on the project execution sequence. The scientific plots are original archived figures or pre-existing project report plots from saved arrays.
- Published figures are excluded. The annotated literature matrix records the limitations of each paper’s use.
