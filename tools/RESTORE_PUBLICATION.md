# Verify and restore a downloaded publication

The helper verifies file bytes against SHA-256 catalogs and restores every cataloged original occurrence under its source root label. It combines files stored in Git with content-addressed release bundles. It runs entirely offline and never writes to the original source roots or the publication inputs.

Keep `restore_publication.py` and `package_research.py` together, for example under the publication's `tools/` directory. Python 3.10 or newer and native Git are required. The repository must include `catalogs/git_files.jsonl.gz`, `catalogs/directories.jsonl.gz`, and preferably `catalogs/source_roots.json` mapping source root labels to their original absolute locations.

An optional `catalogs/release_aliases.jsonl.gz` records additional original occurrences whose exact SHA-256 and size already exist in a Git or release-group occurrence. Each row contains `root_label`, `relative_path`, `sha256`, `size_bytes`, `created_ns`, `mtime_ns`, `source_root_label`, and `source_relative_path`. A source reference must name a directly cataloged Git/group file with matching SHA-256 and size. Alias chains, cycles, missing sources, duplicate destinations, and mismatched content identities are rejected. All alias ancestors must also be in the directory catalog. Aliases require no additional archived object or repeated release upload.

For each downloaded release batch, reconstruct its published directory structure, retaining `plan.json`, `file_catalog.jsonl`, and its `bundle00001/` directories containing `bundle_manifest.json`, `completion.json`, and every named ZIP part. Pass each batch's plan directory as a separate `--group`. The original filenames inside each batch must match its manifest; downloaded asset prefixes may need to be removed according to the repository's download catalog.

```powershell
python tools/restore_publication.py verify --repo . --group D:\downloaded\batch0001 --group D:\downloaded\batch0002
python tools/restore_publication.py restore --repo . --group D:\downloaded\batch0001 --group D:\downloaded\batch0002 --dest D:\new-research-restore
python tools/restore_publication.py restore --repo . --group D:\downloaded\batch0001 --dest D:\another-new-restore --restore-creation-times
```

`verify` reads every Git file and release bundle without extracting or creating output. An optional `--report D:\new-verification-report.json` creates a new report outside the original sources and publication inputs. A changed Git checkout file is accepted only if its size and SHA-256 exactly match the catalog. Otherwise, the helper reads the file directly from the captured immutable Git HEAD commit and verifies those bytes.

`restore` requires a destination that does not exist and whose parent already exists. The destination must be outside the publication repository, all supplied package groups, and all known original source roots. Original roots are read from `catalogs/source_roots.json` and inferred from package catalog source paths. Use repeated `--original-root D:\original-source-root` arguments when additional originals need protection. Input ancestors and new output paths are checked for symbolic links and Windows reparse points.

Source-path inference applies only when the physical path ends with the catalog's logical relative path, using the platform's case normalization. Generated sanitized copies and later captures often use a separate artifact layout, so mismatched paths do not create inferred drive-wide roots. Explicit original-root mappings and repository/group protections continue to apply.

Every original file is restored as `<destination>/<root_label>/<relative_path>`. Identical content at different original paths is copied to each occurrence, including occurrences in separate batches. Each bundle uses its own temporary object directory, so repeated content across batches cannot collide. Temporary object files are removed after that bundle's occurrences have been copied and verified; source files and downloaded bundles remain intact.

After all Git and release-group files have been restored, aliases are copied from their verified source occurrences in the new destination. Every copy is checked again against the alias SHA-256 and size, and receives that alias occurrence's own original creation/modification metadata. Per-path receipts identify `verified_content_alias` and retain its source root/path. Supply every group needed to materialize an alias source. Verification reports alias occurrence counts, logical bytes and unique referenced contents without counting additional archive objects; restoration includes aliases in `files_restored` and reports `alias_files_restored` separately.

The helper validates the combined file/directory namespace before creating the destination. It rejects traversal, absolute paths, alternate data streams, reserved Windows device aliases, trailing dots/spaces, case collisions, duplicate occurrences, and file/directory collisions. The directory catalog must contain metadata for every restored ancestor, including each source root as an empty relative path or `.`. Cataloged empty directories are also restored.

File modification times are applied after restoring each file. Directory modification times are applied from deepest to shallowest after all files have been restored. `--restore-creation-times` additionally sets original Windows creation times on the newly created files and directories using `SetFileTime`; Windows represents these times at 100 ns precision. On other systems, creation times remain in the metadata and are reported as unapplied. Every per-path receipt retains the original creation and modification nanoseconds, the observed destination times, and whether modification times were applied exactly.

A new metadata directory such as `__publication_restore_metadata__/` contains `restore_manifest.json`, `file_restore_metadata.jsonl`, and `directory_restore_metadata.jsonl`. It uses a different name if an original root already has that label. Unapplied creation dates and any timestamp precision differences are counted explicitly. If restoration stops, its partial new destination and incomplete receipt remain available for inspection. Choose another fresh destination to retry.

Alternate catalog locations can be provided with `--git-catalog`, `--directories`, `--source-roots`, and `--aliases`. The default alias catalog is optional when absent; an explicit `--aliases` path must exist. If the package tool is elsewhere, use `--package-tool D:\tools\package_research.py`.
