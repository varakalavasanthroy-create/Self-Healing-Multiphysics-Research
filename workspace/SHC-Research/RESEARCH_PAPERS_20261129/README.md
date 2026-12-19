# Self healing composite research manuscripts

The collection contains three papers for author review. Each has an editable Word draft, a matching PDF and Markdown source. The manuscripts use the saved MATLAB, Mechanical, Fluent, CAD, material, literature and admission records. Their scientific claims are confined to the available evidence. Author names, affiliations, funding, disclosure and journal formatting remain to be supplied by the authors.

| Manuscript | Central result |
| --- | --- |
| **Stationary fracture and sealed cavity work** | Verified intact and stationary numerical behavior, a passed independent cohesive coupon and a failed sealed-slit volume and mass check. G01 shell rupture and hydraulic connection remain open. |
| **Capillary entry into a prescribed crack** | Archived CFD conserves total liquid while undershooting its original filling-resolution target. Checks of signed native phase flux, matched comparisons and local wall force identify the remaining uncertainty. |
| **Evidence traceability for a 240 case campaign** | A source-pinned replay confirms 240 identities, four conditional structural executions and zero admitted fractures, breaches, production CFD runs or physical validations. |

## Source coverage

The workspace-wide inventory spans 18 research and presentation scopes. It contains 120,296 file entries and 13,643 folder entries, including 13,902 standalone images or visual sources. The embedded index contains 176,726 PDF raster object references and archive image-member entries. Repeated references and representations remain visible. These counts are an inventory of the source collection. Claim-level review concentrates on matched analyses, signed decisions, cited literature and the eleven manuscript figures. The data catalogs identify files that are too large to duplicate. They also record credential and runtime exclusions, archived-path restoration and exceptions where embedded images could not be enumerated.

- `supplement/FILE_INVENTORY.csv` and `supplement/FOLDER_INVENTORY.csv` locate the complete inventoried corpus.
- `supplement/STANDALONE_IMAGE_INDEX.csv` and `supplement/EMBEDDED_IMAGE_INDEX.csv` locate original imagery.
- `supplement/SCIENTIFIC_ADMISSION_CROSSWALK.csv` retains the evidence-backed status of all fourteen stages.
- `supplement/EVIDENCE_ANCHOR_HASHES.csv` records the strongest source hashes. Manuscript figure provenance, exact local source-link checks and the candidate replay appear alongside it.

Paths in the source inventories are relative to the workstation directory containing `SHC-Research`. The evidence package embeds the manuscript figures and indexes the large native files by source path. A raw field or archive remains authoritative where the figures present reductions or derived quantities.

## PaperOrchestra workflow

The writing pipeline adapts the pinned PaperOrchestra sequence. Separate research writers drafted the structural and fluid studies against local sources. The integrative manuscript reconciled case identifiers and compared validation boundaries. The refinement pass checked numeric claims, audited citations and source links, and generated matched editable and fixed-layout copies. `build_papers.py` actually invokes the downloaded upstream `utils/common_utils.py` Markdown loader. The pinned README and selected methods, prompt and input-processing sources are included under `paper_orchestra_reference/`. The upstream model-backed CLI requires a provider account and sends materials to the chosen model endpoint. This local adaptation uses its workflow and loader, with the local manuscripts and figures kept in this workspace. [PaperOrchestra source at the pinned revision](https://github.com/google-research/paper-orchestra/tree/d9bae997e793a015ed38bb1605be9eb58c00284f)

The original engineering, seminar, MATLAB and manuscript materials remain in place. No new physical experiment or engineering solver run was performed for these drafts.
