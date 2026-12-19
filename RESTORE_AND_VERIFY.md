# Restore and verify the research archive

The publication has two storage layers: Git for selected source files and documents, and GitHub Releases for bounded archive parts containing large native evidence. `PUBLICATION_STATUS.json` distinguishes transfer in progress from verified completion.

The original research workspace is represented by the root label `working_research`; the native archive drive is `research_backups`. Original relative paths remain unchanged under those labels. The source-root catalog records the original locations for provenance and prevents the restore helper from writing over them.

Every retained occurrence has a SHA-256 checksum, byte size, creation date and modification date. Duplicate content can share a stored object while retaining separate original paths. Additional occurrences referencing an already stored object are listed in `catalogs/release_aliases.jsonl.gz` when present. Dates are original filesystem metadata, not invented historical Git commits.

## Download

Clone this private repository using an account with access. Download the release parts and metadata listed in `catalogs/releases/`. Recreate each published batch layout:

```text
batch-name/
  plan.json
  file_catalog.jsonl
  bundle00001/
    bundle_manifest.json
    completion.json
    bundle00001.zip.part00001
    ...
  bundle00002/
    ...
```

A batch can span several Releases, one per bundle. Shared `plan.json` and `file_catalog.jsonl` metadata is identical across that batch's releases. Download every bundle required by the plan. Parts are not independent ZIP files; the helper reads them in manifest order without requiring an additional full-size joined copy.

## Verify and restore

Use Python 3.10 or newer and native Git. Keep `tools/restore_publication.py` beside `tools/package_research.py`.

```powershell
python tools/restore_publication.py verify --repo . --group D:\downloads\batch0001_clean --group D:\downloads\batch0002
python tools/restore_publication.py restore --repo . --group D:\downloads\batch0001_clean --group D:\downloads\batch0002 --dest D:\fresh-research-restore --restore-creation-times
```

Use the actual batch names in the release catalog, with one `--group` for each. The restore destination must be a new directory outside the original source roots, repository and downloaded bundles. Verification reads data without modifying it. Restoration verifies all content, recreates each original occurrence and applies modification dates; Windows creation-date restoration is optional and records any differences. Empty research directories and original directory dates are restored from the directory catalog.

If Git checkout settings altered a file's bytes, the helper uses the captured Git HEAD blob only when its size and SHA-256 match the catalog. Original native file formats are preserved. Absolute paths or research junctions inside a native engineering project may require supported application relinking on a different machine; publication does not silently rewrite their model definitions.

Credentials, protected private application state and generated dependency environments/caches are retained locally. Consult the publication coverage and hold reports for exact omissions. A sanitized archive is explicitly identified as a derivative, with its original archive provenance and omitted members recorded; it must not be mistaken for the byte-identical original archive.

Research qualification remains defined by the preserved scientific evidence. Upload and checksum verification do not establish physical validation, crack propagation, capsule rupture or experimental agreement.
