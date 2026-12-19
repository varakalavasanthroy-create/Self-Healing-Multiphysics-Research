"""Build a versioned, evidence-linked acceptance record; never run a solver."""
import csv,json,platform,sys
from pathlib import Path
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'research/literature/v20261109_master_01'
OLD=ROOT/'research/literature/v20261108_corpus_01'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def main():
    review=read(OUT/'FULL_CORPUS_REVIEW_RESULT.json'); excerpts=read(OUT/'EXCERPT_IMPORT_39_PAPERS.json')
    recovery=read(OUT/'SOURCE_RECOVERY_RESULT.json'); math=read(OLD/'POST_REVIEW_MATH_RESULT.json')
    if review['papers_processed']!=39 or not review['all_source_coverage_verified']:raise RuntimeError('Corpus coverage gate failed')
    rows=[
      (1,'Locate and audit research files','EXECUTED','39 indexed, distinct historical records; all readable text derivatives; archive and hash inventory executed','paper_manifest_v3.csv','34 exact historical PDFs remain unavailable; 32 indexed publications have no recovered PDF bytes'),
      (2,'Deep paper analysis','NEEDS_REVIEW','39 bounded local text-draft reviews, 345 source regions, 236 exact excerpt candidates; no failed chunks','FULL_CORPUS_REVIEW_RESULT.json; reviews/','Original page/equation review incomplete; 109 inexact excerpts rejected; zero accepted excerpts for D37-D39; F20 mixed-article scan needs segmentation; F25 secondary note'),
      (3,'Additional literature','EXECUTED','Publisher retrieval and Crossref checks recorded; 7 publication PDFs recovered, 5 exact historical hashes','RECOVERY_LOG.json; SOURCE_RECOVERY_RESULT.json','Two publication revisions differ; one exact PDF refused active-content ingestion; one retrieval failed; incomplete correction/retraction checks'),
      (4,'Scientific knowledge database','EXECUTED','Existing local WAL database reused; 20 property candidates and 236 exact excerpt candidates, none target-approved','EXCERPT_IMPORT_39_PAPERS.json; ../v20261108_corpus_01/PARAMETER_EVIDENCE_REGISTER.csv','Review candidates before numerical adoption; original supporting location required; no network WAL access'),
      (5,'Physical model selection','NEEDS_REVIEW','Geometry and slit equations independently verified; competing micromechanics/fracture/chemistry assumptions documented','../v20261108_corpus_01/PHYSICS_MODEL_SELECTION.md','Target shell failure, interface, wetting and catalyst evidence insufficient for approved coupled target model'),
      (6,'MATLAB framework','VERIFIED','Fresh geometry/supply/slit suite 10/10, independent checker 17/17; existing source preserved','../v20261108_corpus_01/POST_REVIEW_MATH_RESULT.json','Verification scope is code and synthetic mathematics; legacy framework 51/53 with two optimizer dependency failures; no target physical validation'),
      (7,'ANSYS Mechanical','EXECUTED','Native homogeneous-limit RVE three meshes and intact cell cross-check exist with RST/CDB/DPF outputs','../../agent_execution/v20261108_01/FINAL_RESULT.json','Homogeneous RVE limit and intact cell do not establish crack-triggered rupture; calibrated nonlinear interface/failure laws missing'),
      (8,'ANSYS Fluent','NEEDS_REVIEW','Native steady slit benchmark executed; separate transient VOF capability probe executed with zero iterations','capillary/probe_01/execution.json; ../../agent_execution/v20261108_01/FINAL_RESULT.json','No executed capillary moving-front mesh/time-step study or finite-capsule release; capability inspection is not a solution'),
      (9,'Independent V&V','NEEDS_REVIEW','Code checks, independent scalar comparison and three-grid steady benchmark are recorded separately','../v20261108_corpus_01/INDEPENDENT_CHECKS.json','Independent physical validation NOT ESTABLISHED; no target fracture recovery dataset; no GCI forced on roundoff/nonmonotonic outputs'),
      (10,'Multi-agent architecture','EXECUTED','Bounded seven-role proposals, Prefect numerical execution, typed review gates and source-backed retrieval preserved','../../architecture_f/v20261108_01/','Local Qwen qualified for bounded draft JSON only; general tools/vision unverified or failed; Codex quota handoff not demonstrated'),
      (11,'Hardware and execution control','EXECUTED','Heavy-job capacity one, local OS locks, memory/disk guard, fixed two-core solver launches','../../../workflows/evidence_research.py','Laptop access, software license and private network remain unverified pending IT approval; unattended reboot recovery not proven'),
      (12,'Mobile dashboard','NEEDS_REVIEW','Existing three views extended with true corpus/Prefect observations and fixed output downloads','../../../scripts/architecture_dashboard.py','Read-only first-party views; visual reload proof tracked separately; no new public access'),
      (13,'Output structure','EXECUTED','Existing structure retained; manifests, drafts, source reproductions, MATLAB/solver evidence and runbooks linked','MASTER14_ACCEPTANCE_REPORT.md','No invented experimental datasets, target optimization or solver result files'),
      (14,'Execution order and quality gates','EXECUTED','Independent available work continued; failed and blocked stages preserved rather than promoted','PART_REQUIREMENTS_MATRIX.csv','Full scientific completion remains NEEDS_REVIEW/BLOCKED at evidence-dependent gates')]
    with (OUT/'PART_REQUIREMENTS_MATRIX.csv').open('x',newline='',encoding='utf-8') as f:
        w=csv.writer(f);w.writerow(['part','requirement','status','executed_evidence','relative_evidence_paths','remaining_gate']);w.writerows(rows)
    stamp=datetime.now(timezone.utc).isoformat()
    header=f'''# Master 14-part acceptance record

Execution identifier: master14_20261109. Generated UTC: {stamp}. Client date: 2026-11-09.
Software: Python {platform.python_version()}; MATLAB R2026a Update 5 (26.1.0.3346908); native ANSYS 2026 R1; existing Prefect 3.9.1 and Qwen3:4b. No upgrades performed.
Input configuration: 39 hash-pinned preserved text derivatives; source recovery manifest v3; bounded local draft model context 4096, no tools, no cloud routing; synthetic geometry/slit fixture; existing native elastic/steady slit benchmarks. Historical R2025a records remain historical.

Overall status: **NEEDS_REVIEW — not a physically validated self-healing system.** All 14 requested areas are accounted for below. A listed executed subtask does not close its remaining scientific gate.

## Executed research and calculation evidence

- {review['papers_processed']}/39 local text records processed across {review['source_regions_processed']} consecutive source regions; full region coverage/hash checks passed. Local draft generation completed under Prefect `eba162cc-f6dd-4c63-a8af-8d573b19cf08`. 39 individual records are in `reviews/`. These are source-linked drafts, not independent full-original-PDF reviews.
- {excerpts['excerpt_candidates']} exact excerpts stored as immutable **unapproved candidates**. {review['inexact_excerpts_rejected']} inexact draft excerpts rejected. D37-D39 produced no accepted exact excerpt; their summaries cannot support property adoption. Original pages remain unverified unless explicitly inspected.
- {recovery['total_publications_with_pdf_bytes']} indexed publications have publisher PDF bytes; {recovery['total_exact_hash_original_pdfs']} match the original historical hash. D29/D39 have revision differences; D30 active-content parser refusal preserved. Original source files were not replaced.
- 20 manually extracted property candidates remain NOT_APPROVED for the target formulation. PMMA/n-octadecane shell data, UF/DCPD measurements and epoxy/amine curing data are distinguished.
- Fresh MATLAB case `{math['case_id']}`, Prefect `{math['prefect_run_id']}`: **{math['tests_passed']}/10 MATLAB tests and {math['independent_checks']}/17 independent Python checks passed**. Scope: geometry, ideal supply opportunity and synthetic finite-reservoir slit mathematics. A volume-capacity ratio is not mechanical healing efficiency.
- Corrected RVE relationship: `L = D*(pi/(6*Vf))^(1/3)`. D=180 micrometres and Vf=0.10 gives L=312.5638247 micrometres. Core fraction `(1-2*t/D)^3` requires `0<2*t<D`; one complete central sphere requires Vf<=pi/6.
- Native three-mesh homogeneous-limit structural RVE and steady single-phase Fluent slit evidence exist in `research/agent_execution/v20261108_01`. Fine steady flow error 0.1954116%, fine-middle change 0.5816338%, relative inlet/outlet mass imbalance approximately 9.48e-15. This is a steady pressure-driven benchmark, not capillary filling or physical validation.
- Native transient VOF capability probe Prefect `786ed95f-8f29-4b14-99cc-c93499f10a36` completed and the owned solver exited. **Zero iterations; no capillary result claimed.**
- Appropriate science regression: 106 passed (`SCIENCE_REGRESSION.log`). Coordinator tests are separately isolated; no blanket combined-environment test claim.

## Scientific findings that prevent false completion

D07, source page 4 equations 4/5 and page 8 Table 2: recomputation with heating rate in K/min reproduces the numerical prefactor scale per minute; converting heating rate to K/s changes the prefactor by 60. The publication labels the prefactor 1/s while also defining time in minutes. `D07_KINETIC_REPRODUCTION.json` records the discrepancy; no silent correction or adoption. This is an epoxy/amine study, not target DCPD ROMP kinetics.

D13, source page 4 Table 1: published Young moduli and tensile strengths versus capsule loading are preserved in `D13_MECHANICAL_DATA.csv`. The system uses UF-shell/DCPD capsules, not PMMA shells. Published electrical repair is not Mode I/II/III fracture-energy recovery. The loading mass basis, standard-deviation/interval meaning and mechanical replicate count must not be invented.

PMMA shell inversion data from D27 use n-octadecane cores. Adopted Poisson ratio and PMMA yield strength in that paper are not measured capsule failure statistics. Representative shell thickness cannot be paired arbitrarily with another size group's mean diameter. Bulk properties do not establish Weibull shell failure.

Target calibration, actual propagating-crack activation, DCPD/target-surface wetting, approved catalyst formulation and independently measured mode-specific recovery remain open. Existing fixed-crack 50% rupture quantile above matrix initiation is not an attainable stable operating load.

## All requested parts

| Part | Scope | Status | Remaining gate |
|---|---|---|---|
'''
    header+='\n'.join(f'| {n} | {name} | {status} | {gate} |' for n,name,status,evidence,path,gate in rows)
    header+='''

## Acceptance decisions and continuation

1. Accept inventory, hash-pinned local draft coverage and mathematical code checks within their explicit scope. Do not approve material transfer automatically.
2. Review original equations, material formulation and page-level citations before selecting target mechanical/chemical laws. Recover missing original PDFs through permitted access; do not weaken the PDF active-content guard.
3. Preserve the existing homogeneous elastic and steady-flow solver outputs. The next independent numerical task is a separate synthetic, vented, capillary moving-front benchmark with prespecified mesh/time/mass criteria. Finite capsule supply and structural coupling remain later gates.
4. Run nonlinear rupture/debonding only after evidence-backed failure/interface parameters and a reviewed input manifest exist. No arbitrary cohesive law or catalyst will be selected.
5. Robust design optimization and predictive fracture recovery require the relevant calibrated parameters and independent validation dataset. Existing finite-grid candidates remain conditional historical screens.

## Operational limitations

Prefect is the only numerical scheduler. Existing solver work is independent of AI routing; no automatic duplicate resubmission after unknown outcomes. Local Qwen can continue bounded source-draft jobs under fixed code; it is not a verified general tool agent and does not resume standalone Codex chats. Authorized primary-provider quota fallback/recovery is not proved by these jobs.

Zotero metadata-only RIS for 32 new records is prepared; native Zotero exposed no window and its local API was unavailable. Import is BLOCKED, not reported completed. Unattended n8n Gmail OAuth remains unconfigured. Telegram confirmed health-job records exist; generic receipt/cache-hook handling still requires a fresh native phone test before declaring every message path repaired. Memory search provider `none` selects supported local keyword mode; no OpenAI embedding key was requested or stored.

College IT approval for laptop networking and an external heartbeat is absent. Neither was enabled. Existing login watchdog is preserved; unattended reboot and laptop failover are UNVERIFIED. No public service exposure or new automatic startup was introduced.

## Recovery and rollback

See `RECOVERY_AND_ROLLBACK.md`, the prior corpus `RECOVERY_AND_CONTINUATION.md`, stored Prefect IDs and raw failed attempts. Rollback only changed dashboard/read-only status source from named snapshots after stopping its owned UI process. Do not restore a stale database over newer records, remove historical output, terminate unrelated solvers or rerun an unknown job. The source and database evidence are additive and local.
'''
    (OUT/'MASTER14_ACCEPTANCE_REPORT.md').write_text(header,encoding='utf-8')
    (OUT/'RECOVERY_AND_ROLLBACK.md').write_text(f'''# Recovery and rollback

Execution: master14_20261109. UTC: {stamp}. Software and input configuration: see MASTER14_ACCEPTANCE_REPORT.md.
Status: EXECUTED documentation; reboot/laptop fault tests UNVERIFIED.

1. Query actual Prefect run IDs before any replay: paper eba162cc-f6dd-4c63-a8af-8d573b19cf08; MATLAB ee1bda53-51cd-43b1-a650-c6191041dbf3; native capability 786ed95f-8f29-4b14-99cc-c93499f10a36. Completed is not running. An unknown outcome requires reconciliation with child process and artifacts; do not resubmit automatically.
2. Preserve 39 local draft directories, exact source hashes, original PDF versions, failed parser/solver records and historical verification baseline. Use scripts/query_literature.py for read-only retrieval, not direct remote WAL access.
3. The bounded local review job and fixed MATLAB batch ran outside Codex tool loops. After a Codex limit, already submitted numerical jobs can finish. New scientific decisions remain gated; no claim that a standalone Codex session transfers to Ollama.
4. Existing scripts/watchdog.py starts missing authorized services after login. It must not kill live numerical jobs. A UI reload may terminate only the identified project Streamlit process; do not restart Prefect, MATLAB or ANSYS to refresh a dashboard.
5. Dashboard source backup: architecture_dashboard.before-master14.py.txt. Restore it only if the read-only UI change is faulty; keep new reports/source data. The existing UI may be restarted under the existing watchdog. Never overwrite the evidence database with an old copy to roll back a UI.
6. Use SQLite backup API for a consistent database checkpoint. Verify backup ZIP entry CRC and SHA-256; preserve a manifest and restore only to a new empty folder for checking. Check all 355 frozen baseline files before acceptance.
7. Target measurements, formulation approval, laptop IT authorization and unattended Gmail OAuth remain separate requirements. Do not add keys to chat, disable Windows firewall or expose loopback APIs.
8. Latest test/artifact records are authoritative only within their scope. Successful code or mesh checks do not establish experimental validation or authorize a new physical law.
''',encoding='utf-8')
    print(json.dumps({'parts_recorded':len(rows),'draft_records':review['papers_processed'],'status':'NEEDS_REVIEW','report':str(OUT/'MASTER14_ACCEPTANCE_REPORT.md')}))
if __name__=='__main__':main()
