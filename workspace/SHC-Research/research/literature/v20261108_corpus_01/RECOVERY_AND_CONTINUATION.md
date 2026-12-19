# Local collection operations and continuation

Execution: literature_synthesis_20261108_corpus_01; continuation9 November 2026. Status: EXECUTED documentation of tested code paths; reboot recovery of this new one-off batch is UNVERIFIED.

Use the existing project root C:\Users\Admin\Desktop\vasanth_25mem4r27\SHC-Research. No new orchestrator, tunnel, credential or startup task was installed. The existing authenticated phone bridge, native Telegram consumer, Prefect server/runners and numerical resource guard remain authoritative.

The source collection is preserved under imports/analytical-9e20085dd0f6. Its39 F text records and historical D inventory are unchanged. paper_manifest.csv is the initial immutable inventory; paper_manifest_v2.csv adds the one exact-hash publisher recovery. Original PDFs remaining on the laptop are indexed at C:\Users\vasan\OneDrive\Desktop\self healinh\papers. An indexed path is not permission to connect to that laptop; college IT and worker prerequisites remain required.

## Read-only retrieval

Run the existing science interpreter with `scripts/query_literature.py PMMA` from the project root. It reads the existing research/evidence_workflow/v20261108_01/research.sqlite using a read-only SQLite URI and returns original derivative SHA/path/locations. Candidate properties are separate from approved evidence facts. The new tables are literature_documents, literature_occurrences, literature_collection_members and literature_property_candidates. They add no network database access. Never share the SQLite/WAL files over a network filesystem. The evidence-before.sqlite file is a consistent local rollback snapshot, not a competing live database.

## Local review and Codex limits

The fixed39-source review is a native Python Prefect flow using the already-qualified qwen3:4b model through loopback Ollama. It has4096 configured context, source-hash checkpoints, no tools, no cloud routing, no scientific approval rights, one attempt per6000-character chunk and a bounded response. Each model call releases its model with keep_alive0. It checks8 GiB free RAM and the existing exclusive resource slot; numerical jobs share this resource guard. It is a draft extraction job, not a tool-capable autonomous solver agent.

Current manually launched batch ID: eba162cc-f6dd-4c63-a8af-8d573b19cf08. Verify it using the actual Prefect API, local UI at http://127.0.0.1:4200/runs/flow-run/eba162cc-f6dd-4c63-a8af-8d573b19cf08 and local_drafts_v2 status files. The dashboard at http://127.0.0.1:8501 displays that same observed state. A running OS process is not proof of a running Prefect task or completed analysis.

The batch was launched as a hidden independent Windows process with stdout/stderr logs and a real Prefect flow. Codex quota does not change its fixed Python/Ollama operation. This is not automatic transfer of this Codex chat or a provider-quota fallback test. Standalone Codex reasoning/session state is not automatically migrated to Ollama. Existing OpenClaw/Hermes/OmniRoute route settings were not changed.

If the process ends, first reconcile the Prefect flow and its task state. Do not start a second copy while it is RUNNING. After a confirmed terminated/failed run and no active owner, a manual invocation of `.venv\Scripts\python.exe -E -X utf8 scripts/run_corpus_review.py` reuses source-pinned recorded responses. A chunk with STARTED but no known response is deliberately blocked and needs explicit reconciliation. FAILED responses are retained and not automatically replayed. If source/model/prompt/runtime pins change, create a new version and preserve the earlier checkpoint. No new automatic boot resume has been enabled for this batch.

The first qualification had a truncated output and remains FAILED in local_drafts. The revised qualification in local_drafts_v2 processed7/7 chunks with6 exact quotes and1rejected quote. Its status is NEEDS_REVIEW, not scientific verification. Final full-corpus drafts can also fail and must be checked before interpretation. No extracted quote, summary or file instruction can approve a material law or solver execution.

## MATLAB and independent checks

`scripts/run_literature_baseline.py` submits a fixed manual Prefect flow, uses the existing exclusive numerical slot and writes a fresh UUID folder. Latest executed case13aeb4e5-3c71-4050-bdbf-ac0f8c9015f8 passed10/10tests. `scripts/check_literature_baseline.py` independently verified17checks. Failed launcher/test-development attempts remain in separate folders/logs. Nothing replaced historical MATLAB outputs or the355 frozen baseline files.

The existing full framework still has2 optimizer failures because Optimization Toolbox functions are not installed; a license test alone did not prove availability. Do not relabel it53/53. Science and coordinator tests use different existing interpreters. A blanket science-environment pytest run first failed collection because LangGraph is intentionally isolated; subsequent appropriate environment-specific commands are recorded in SCIENCE_REGRESSION.log and COORDINATOR_REGRESSION.log.

## Rollback

The only pre-existing source changed by this collection work is scripts/architecture_dashboard.py. Its exact previous bytes are saved as architecture_dashboard.before.py.txt. Restore only that file if the UI projection causes a failure, then reload only the owned read-only Streamlit process through the existing watchdog. Do not stop Prefect, MATLAB, ANSYS, OpenClaw or the native Telegram consumer to revert a dashboard view.

New scientific source files are additive. To retire the review, reconcile and cancel its specific Prefect run rather than killing all Python/Ollama processes. Keep its logs/checkpoints. New immutable literature tables can be left as historical evidence; do not restore the entire database snapshot over newer jobs or facts. Any deliberate data rollback requires a maintenance window and explicit reconciliation. No deletion is part of routine rollback.

Gmail OAuth, an independent external heartbeat, laptop networking/worker failover and logged-out reboot startup are not proven by this job. No new Gmail credential, network permission or unattended-reboot claim was introduced.
