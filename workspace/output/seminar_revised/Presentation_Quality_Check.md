# Revised presentation quality check

## Deliverable and backup

- Revised PowerPoint: exactly **nine slides**; matching PDF: **nine pages**.
- Dedicated References slide is slide 9. Latest explicit nine-slide revision replaces the earlier eight-slide request; no separate institutional eight-slide limit was confirmed.
- Original eight-slide PPTX and PDF remain unchanged and are also copied into `Original_Backup` beside the revised deliverables. Their original SHA256 values were checked after revision.
- Revised PPTX SHA256: `9b41f257dcb64db296fd0a91d574e571f826807e34be70af9fcc3435d923f2ce`.
- Editable generation source updated in `build/seminar_revised/build_deck.mjs`; original generation source preserved in the backup folder.

## Content audit

- Student name, registration, programme, supervisor, department, institution and seminar title preserved from the existing deck.
- Slides 1–2 cover motivation, components, published DCPD–Grubbs ROMP example, conditional healing sequence and compact outline.
- Slide 3 is entirely text-only and labelled **Proposed research methodology**. It contains the problem, four objectives, Scope of Work for MATLAB/ANSYS Mechanical/ANSYS Fluent/curing and design/verification and validation, plus the complete proposed plain-text workflow.
- MATLAB, ANSYS Mechanical and ANSYS Fluent appear only on slide 3 as proposed research methods. No completed-run status, validated-performance claim or project results remain.
- Removed all project geometry, stress heatmaps, numerical parameters, equations, comparison columns and internal-source citations. Automated search found no [P], banned project numbers, internal reports, local implementation filenames, source paths or execution records in visible slide text.
- Slides 4–8 retain five individual Aim/Method/Findings literature reviews and relevance statements.
- White selected figures 1 and 4(a,b) remain original and are unaffected by the erratum to Fig.3(b). Up to 75% recovery is limited to the reported tests.
- Rule graph panels 3(a,b) retain original legends, axes, error bars and units. Fixed-weight-fraction liquid-delivery scaling remains explicit; no project geometry or volume-fraction equation remains.
- Ahangaran table has exactly two columns, containing only the published elastic-modulus range 2.386–3.495 GPa and hardness range 0.064–0.219 GPa. These ranges span reported formulation/run means, rather than universal material bounds. No nominal project modulus or calibration comparison remains. Elastic modulus is distinguished from fracture strength. Published SEM panels 1(b), 1(c) and nanoindentation Fig.4 retain scale bars and plot labels.
- Gilabert published **Fig.15 model setup** replaces the prior failure-result illustration. It shows the polymer microcapsule geometry; no local finite-element output or analytical equations appear.
- McDonald Fig.3(a,c), final loading stage, is enlarged into two complementary panels. Its solvent-based system remains distinct from DCPD-ROMP. Blue arrows identify unfilled crack; yellow marks further discharge. Red segmentation is filled crack, not a claim of verified mechanical recovery. Original scale bars, panel letters, scientific arrows and CC BY 4.0 attribution are retained.
- Slide 9 has complete author lists, verified volume/issue/page or article details and linked DOIs for all five papers. No internal or design-guideline reference appears in the slides.
- Scientific image counts by slide: [1, 1, 0, 2, 2, 2, 1, 2, 0]. Slides 3 and 9 intentionally contain no images.

## Appearance and technical validation

- Same conventional academic 16:9 layout, Office Theme, white backgrounds, black text, left-aligned headings and Times New Roman.
- Titles 32 pt, main title 36 pt; main narrative 22–25 pt; references 18 pt; source captions 14 pt. Administrative text, compact outline, some table cells, relevance and workflow text use 16–20 pt where necessary.
- All editable slide text and table cells encode Times New Roman. Actual PDF font metadata: TimesNewRomanPS-BoldMT, TimesNewRomanPSMT. No substitute font appears.
- No decorative shapes, cards, bars, icons, logos, animation or transitions. Only a native research table has borders; original research artwork retains meaningful scientific color.
- Titles, body, citations, captions and table remain editable. Original research figures are high-resolution image objects.
- First-party finalizer: package integrity, geometry, native table ownership, slide count, font policy and re-import checks all passed with zero findings.
- Microsoft PowerPoint 16.0 opened and exported the finalized deck to PDF and rendered all nine slides. Native text-bound audit found zero overflowing text boxes after corrections. Every slide was visually inspected individually; no visible collisions or clipping remain.
- No speaker notes or presenter script were generated; no notes-slide parts remain.

## Source checks and practical limits

- Bibliographic details checked against DOI-linked publisher records, publisher-deposited Crossref metadata and institution-maintained primary publication records. The CSV records complete citations, original figure identifiers, caption summaries, source URLs, official record URLs and reproduction status.
- All eleven scientific image objects derive from the five selected published research papers. No new/artificial microscopy, synthetic graph or project-generated image was inserted.
- McDonald images are CC BY 4.0; the isolated panels are identified as cropped and the licence is linked. White, Rule and Ahangaran retain publisher copyright; separate reproduction permission was not obtained. Gilabert's repository licence metadata and publisher-PDF copyright notice are distinguished in the CSV.
- The requested reference photograph `IMG_0143(1).jpeg` was not available in the workspace, Downloads or attachments searched. The existing presentation's academic template and the supplied written literature-review arrangement were preserved; exact photographic matching cannot be verified.
- The complete supplied Golden Rules and Ilegbusi guidelines were reviewed previously and their relevant guidance retained. The MIT technical-presentation page was checked again: https://mitcommlab.mit.edu/meche/commkit/technical-presentation/ . Design guidance is excluded from the seminar's reference list as requested.
- Slide 3 combines substantial required scope on one text-only slide, so its descriptions use concise phrases and its three-line workflow is 19.5 pt. The five reviews use the majority of their available lower area for original figures.
- Design timing target: **4 min 20 sec**, following the requested allocation. Actual duration depends on rehearsal; the bibliography is for consultation rather than reading all entries aloud. No timing labels appear on the slides.
