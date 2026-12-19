# Bounded scholarly discovery adapter

Execution: `scholarly_discovery_20261108_01`. Local date:2026-11-08, Asia/Calcutta. Python version and exact UTC execution times are in SCHOLARLY_DISCOVERY_VERIFICATION.json. Configuration: public capsule_mechanics topic, first page, at most three records, zero retries, no credential or external account.

The adapter permits only three predefined public research topics derived from the user request. It sends no manuscript, file contents, private measurements, email address or credentials. Only the official api.openalex.org/works and api.crossref.org/works endpoints can be selected. Redirects are refused. Responses have a2MiB bound. Discovered records remain UNREVIEWED_BIBLIOGRAPHIC_METADATA; the adapter never follows full-text links, inserts properties or approves target-material transfer.

EvidenceStore.reserve_search supplies the existing SQLite anti-loop ledger. Repeated normalized queries are not transmitted again, even after failure. Each provider has a fixed three-search budget in this project version. Failed/unfinished attempts require review; the adapter has no retry timer, scheduler or automatic budget reset. Prefect remains the sole numerical scientific-job scheduler. Searches do not reserve or restart solver jobs.

## Verified execution

Both providers returned HTTP200 and three metadata records for the precise question `PMMA microcapsule epoxy crack interaction`. The repeat OpenAlex invocation returned DUPLICATE_QUERY_NOT_REPLAYED with request_sent=false. Six controlled guard tests passed. Original response bytes, hashes, URLs and timestamps are retained under sources/discovery. These results do not establish that any returned paper has been downloaded or scientifically assessed.

Current [official OpenAlex authentication documentation](https://help.openalex.org/api/authentication/) (updated2026-11-03) permits basic first-page no-key use; a free verified key increases the daily budget and is required for cursor paging. No key was requested and no account or paid service was created. HTTP401/403 would be recorded as AUTHORIZATION_REQUIRED and stopped. HTTP429, malformed metadata and network errors are recorded for review without bypass or automatic retry.

## Usage

Run from the existing SHC-Research project using its .venv Python:

```
python research/evidence_workflow/v20261108_01/integrations/scholarly_discovery.py --source openalex --topic capsule_mechanics --approved-public-query
```

This particular query is already reserved and now returns its duplicate guard. Other approved topic presets are wetting_transport and healing_recovery. Source may be openalex or crossref. No free-form query, arbitrary URL, API key or file-upload argument exists.

Run controlled tests:

```
python -m unittest discover -s research/evidence_workflow/v20261108_01/integrations -p test_scholarly_discovery.py -v
```

## Zotero handoff

sources/accepted_evidence.ris contains the three separately verified accepted papers, exported with the existing zotero_export.py adapter. Its three DOI identities and source IDs are retained. This is metadata interchange only: import with Zotero File > Import. No live library write, library synchronization, attachment import or Zotero database access was performed.

## Recovery and rollback

Disable use by omitting this adapter invocation; no service/startup setting was changed. Retain raw responses and the search ledger when diagnosing a failed attempt. Do not clear reservations to force a replay without a documented review. Existing research evidence and solver-job state were not rewritten. A crash after query reservation intentionally prevents unattended duplicate requests; its uncertain outcome needs reconciliation before any new attempt.
