# Seminar report quality check

## Deliverable checks

| Check | Verified outcome |
| --- | --- |
| Pagination | Exactly 10 numbered A4 portrait pages in the PDF rendered from the delivered DOCX. |
| Page order | Introduction 1–2, literature review 3–5, analytical and MATLAB methodology 6–7, FEA and CFD methodology 8, integrated methodology and proposed validation 9, references 10. |
| Identity | Title, student name and roll number, programme, department, institution and supervisor verified against the midterm slides. |
| References | Eight published journal papers, each with a DOI. The six principal papers remain critically reviewed. The text, table and paper figure captions use IEEE numbering. Figure-only credits and project documentation are recorded in the separate manifest. |
| Figures | Six sourced figures. Figures 1 and 2 show optical microscopy and SEM from Wang et al. Figure 3 reproduces Bbanerje’s published crack-tip coordinates. Figure 4 shows the coated-sphere geometry of Lendvai and Schneider. Figure 5 reproduces the NASA double-cantilever beam mesh. Figure 6 shows the experimental X-ray slices of McDonald et al. |
| Attribution | Captions credit the original authors, source figure numbers and applicable licences. The captions and manifest identify crops and scale bars. The converted Wikimedia graphic is supplied under its original CC BY-SA 3.0 licence. NASA’s catalogue identifies public use as permitted. |
| Project methods | The scientific workflow remains editable as text. The NASA mesh is identified as a published example. No project simulation results or validation-run outcomes appear. |
| Editability | All 120 native Word math objects were preserved, including nine numbered display equations. The comparison table remains editable. |
| Layout | The final render was inspected for image legibility, caption placement, equation integrity, overflow and reference wraps. |

## Editorial repository verification

All six requested local checkouts were matched again to their GitHub remotes and commit IDs. One consolidated editorial pass focused on source clarity, precise claims and readable sentences.

| Repository | Verified local commit | Role |
| --- | --- | --- |
| [blader/humanizer](https://github.com/blader/humanizer) | a32f24407364 | Reviewed repeated wording and generic transitions. |
| [harshaneel/humanize](https://github.com/harshaneel/humanize) | 9c3dec34dc8e | Reviewed sentence rhythm and consistent terminology. |
| [Aboudjem/humanizer-skill](https://github.com/Aboudjem/humanizer-skill) | ae6ce56474cd | Ran the local compare command with --check-facts. |
| [devswha/patina](https://github.com/devswha/patina) | 9ad44bcf45c6 | Reviewed meaning, numerical values and claim fidelity. |
| [lynote-ai/humanize-text](https://github.com/lynote-ai/humanize-text) | 3be99a5e83ce | Reviewed the provider-backed workflow and its implications for confidentiality and citation integrity. |
| [DadaNanjesha/AI-Text-Humanizer-App](https://github.com/DadaNanjesha/AI-Text-Humanizer-App) | eeea9f13805d | Reviewed automated synonym and voice changes for suitability in technical prose. |

The local fact-preservation comparison found zero missing hard tokens in the revised body. Intentional figure and bibliography changes were checked separately. The rewriting applications were evaluated through their local documentation and implementations. No manuscript text went to an external rewriting service.

Institutional similarity and AI-detection scores remain unmeasured. Figure attribution and the originality review are documented here and in the manifest. Institutional scores require the approved assessment tools.

## Full-body editorial revision

Reviewed every report section and edited 31 prose paragraphs for clarity, sentence rhythm and precise technical attribution. The bibliography, captions, six embedded figures, comparison table and all 120 Word math objects were preserved. The Aboudjem fact-preservation comparison returned zero missing hard tokens. The six GitHub remotes and commits listed above were checked again.

ZeroGPT was reviewed through its public website. The revised PDF contains 24,515 normalized text characters, above the checker’s displayed 15,000-character limit. Its terms require an authorized API or permission for automated use. The report was kept local and no ZeroGPT score was recorded. [Public checker](https://www.zerogpt.com/) · [Terms of use](https://www.zerogpt.com/terms-of-use)

## Targeted technical and PDF audit

The reported ZeroGPT result for the previous upload was 100% AI/GPT, as shown in the user's screenshot. No new scan was run. ZeroGPT's published terms require authorized API access or explicit permission for automated checks. [Terms of use](https://www.zerogpt.com/terms-of-use)

- Checked Wang et al. [4], section 2.2.1 and Fig. 2(g–i). The optical micrographs compare an unheated condition with heating at 60 °C for 30 or 60 minutes. The description and caption identify heat assistance and the separate conditions.
- Checked White et al. [1], Fig. 4 and its discussion. The representative specimen recovered about 75% of virgin fracture load. The average across four independently prepared specimens was 60%.
- Defined the conditioning event in the rupture probability, stated the wetting condition for the advancing-front flow law and clarified which assumptions affect the design ranking.
- Distinguished conversion estimated by calorimetry from gelation identified by rheometry.
- Ran the local Aboudjem GitHub repository’s fact-preservation comparison. It found zero missing hard tokens. The Word equations, citations and six figure assets were checked independently.
- Corrected the PDF extraction order so that the first page starts with the title and each page number follows the body text. The page numbers retain their original printed positions. A pixel comparison confirmed that the PDF reading-order repair preserved the rendered pages.

## Lynote local text diagnostic

The local Lynote checkout at commit 3be99a5e83ce returned a statistical heuristic score of 0.29755 on 25,331 extractable characters from all 10 PDF pages. Running page numbers were excluded. This component measures vocabulary repetition, sentence-length variation and words used once. The score expresses those surface patterns on a 0–1 scale and has no calibrated interpretation as a percentage of AI authorship. [Lynote repository and limitations](https://github.com/lynote-ai/humanize-text#responsible-use--limitations)

The bundled feedback workflow uses sentence-level scoring. Its statistical component returns 0.5 for a single sentence, so an average of that value and two nonnegative model scores is always positive. This check used the statistical component alone and kept the manuscript local.
