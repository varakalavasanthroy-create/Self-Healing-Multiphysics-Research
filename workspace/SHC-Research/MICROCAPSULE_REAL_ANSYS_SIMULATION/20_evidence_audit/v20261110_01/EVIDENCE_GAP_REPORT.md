# Material evidence-gap report

Execution 51cb3832-d8e7-468a-86f2-c861fc86837e; UTC 2026-11-10T11:43:33.442022+00:00; Python 3.12.14. Existing workspace and database retained. Status: **source audit EXECUTED; target calibration BLOCKED; prescribed-opening CFD DEMONSTRATION continues independently**.

## Actual corpus and review coverage

The existing manifest contains 39 publication records. All39 local text derivatives were read for indexing and their hashes reverified. 7 records have recovered PDF bytes; 5 match the historical PDF hashes. This does not mean39 complete original PDFs have been scientifically reviewed. Existing per-paper model drafts remain NEEDS_REVIEW. The collection includes concrete, elastomer, laminate and other-shell studies; it is not39 measurements of one PMMA/DCPD/epoxy formulation.

The existing evidence-workflow database was opened read-only: 3 source papers and 4 facts, with all pinned source hashes rechecked. No competing database or silently approved parameter record was created. See CORPUS_REAUDIT.csv and EXISTING_DATABASE_READBACK.json.

## Properties checked and transfer limits

- D27/Peng2020 concerns PMMA containing n-octadecane. Its local derivative reports fitted shell modulus3.12+/-0.32GPa under short microcompression at22degC. The representative2.38um shell is not a joint population with the40.28um diameter group. The70MPa yield input was adopted, not a measured rupture distribution. Original-PDF visual verification remains pending. Existing IDs and this limitation are preserved in EXISTING_PROPERTY_REAUDIT.csv.
- D13/Wang2019 PDF4 Table1 was rendered and visually checked. At0wt% capsules it reports E2.67+/-0.03GPa and tensile strength51.6+/-2.7MPa. The source is a different epoxy/UF system, and the uncertainty type and underlying table measurement provenance are not inferred. Scratch/electrical repair is not fracture-energy recovery.
- Stajcic2025 PDF3 was rendered and checked. It uses PMMA CM205 coaxial fibres,5wt% first-generation Grubbs catalyst in the shell and DMF:DCPD90:10 core. This is solvent-rich fibre chemistry, not a spherical capsule filled with neat DCPD. No catalyst identity/loading is approved for the target.
- The existing Madbouly2025 original XML was inspected at its experimental and rheology sections. It reports DCPD viscosity1mPa s at20degC, distinct from the current4mPa s demonstration fixture. Neither value is silently selected for the target. Its approximately19.7min modulus crossover at55degC and0.04wt% G2 converts to1182s; it is not a universal gel time or a complete conversion law. Bulk postcure mechanics cannot supply a crack-wall adhesion or healed cohesive law.
- The prior D07 kinetic reproduction flags an approximately60-fold time-unit discrepancy and concerns an epoxy/BGE system, not DCPD ROMP. It remains unsuitable as automatic target kinetics.

SOURCE_PROPERTY_CANDIDATES.csv retains units, conditions, exact PDF/XML locations, source hashes, uncertainty and evidence type for7 checked candidates. EVIDENCE_GAP_MATRIX.csv covers all six requested property families. None is promoted to a target calibration.

## Additional primary literature

Ahangaran et al.2019, DOI10.1016/j.polymertesting.2018.11.041, studies PMMA-shell epoxy/mercaptan healing. Publisher/author-repository metadata and abstract were checked. The linked repository PDF returned403; full-text and exact property tables were not reviewed or downloaded. The system is a useful PMMA comparator but is chemically different from DCPD ROMP. Its abstract recovery claim is not imported as a target material law. A related PMMA micromechanics paper was recorded as a lead with unavailable full text. ADDITIONAL_SEARCH_LOG.csv records these limits. No paywall/access control was bypassed.

No Zotero, PaperQA2, Docling or OpenAlex MCP tool is exposed in this active session. Existing extracted sources, the local evidence database and legitimate primary-source web pages were used. No application was reinstalled merely to increase tool count.

## Model decision and independent Fluent execution

There is currently no defensible complete target rupture/cure/recovery calibration package to submit for approval. These three physical predictions remain BLOCKED. Any future proposal must specify one joint material formulation, compatible measured parameters and an independent validation dataset before execution.

The finite-inventory prescribed-opening Fluent calculation remains independently executable. CFD01_L1_A02 is controlled by Prefect diagnostic d474552b-fb2e-44c7-8c3a-2a255185bc13; its status must be read from ../../14_numerical_verification/isolated_time_20261110_01/RESULT.json, not inferred from this report. The original CFD01_L0_A07 resolution failure is preserved. The ongoing same-mesh time comparison can diagnose numerical sensitivity; it does not establish physical validation. Subsequent zigzag/curved/random runs depend on numerical adequacy of the straight benchmark, not on obtaining a rupture or cure law. No downstream case is marked completed before actual solve, conservation and saved-state evidence exist.

## Reproducibility

Run scripts/audit_material_evidence.py only with a new output version; it refuses overwriting this report. Originals, existing property IDs, database facts and successful simulations remain unchanged. All outputs in this increment are reports/CSVs/receipts and source-page renderings. No material value or governing equation was changed.
