# Reproduction and provenance

Execution v20261116_06C2; 2026-11-16 Asia/Calcutta. Python/native versions: ENVIRONMENT.json. Inputs and SHA-256: SOURCE_ARTIFACT_MANIFEST.json and PACKAGED_SOURCE_MAPPING.json. Frozen input criteria: FROZEN_STAGE6C_CRITERIA.json.

The portable replay requires Python3.12 and NumPy. Full native field replay additionally uses the existing ansys-mapdl-reader,psutil,matplotlib environment. No new package dependency was installed. Snapshot source mapping records original local paths and package-relative equivalents. `offline_verify.py` uses safe package-relative paths and optional `--live-root` for original-workspace hashes. The raw new RST and all new native logs/decks are scientific evidence. Omitted DB/factorization files are indexed with actual paths,sizes,hashes; unavailable files are not recreated or represented as portable inputs.

Read-only replay: `rtk proxy <python> offline_verify.py`. Tests: `rtk proxy <python> -m unittest discover -s . -p test_independent.py -v`. Full original native extraction uses historical directory structure through `common.py` and scripts forensic.py/diagnostics.py/energy_audit.py; use those only in the original workspace or restore indexed originals. Offline replay does not require those large old binaries.

Do not rerun native launchers as verification: native_checks.py and edge_trial.py refuse existing attempt directories, and the resource guard blocks concurrent heavy applications. A genuinely new solve requires a new documented plan and unused attempt path. Hash manifests establish integrity, not physical validation. No experimental validation was performed. Gate6A REJECTED is preserved.
