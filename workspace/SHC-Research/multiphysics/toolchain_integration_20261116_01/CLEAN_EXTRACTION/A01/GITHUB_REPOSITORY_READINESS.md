# GitHub source-control readiness

Execution toolchain_integration_20261116_01; 2026-11-16 Asia/Calcutta. Python3.12.14; Prefect3.9.1; existing ANSYS261 and MATLABR2026a are not launched. Scientific/configuration inputs: SCIENTIFIC_SOURCE_MANIFEST.json, DISCOVERY_RAW.json and the canonical inventories.

Read-only Git audit found branch `main`, 48 indexed files and 48 tracked/index changes. HEAD verification returned128; no commit is claimed. One stored remote configuration entry was found; URLs are withheld rather than copied into the package. No remote network operation,commit,push,branch change or index modification occurred.

The existing .gitignore excludes .venv/.venv-runtime,results/logs/backups/reports,*.rst/*.rth/*.db,*.sqlite*,.env and*.exe. It does not comprehensively cover .venv-coordinator/.venv-monitor,private/DPAPI trees,*.cas.h5/*.dat.h5,MAPDL factorization/restart files or all large archives. The bounded scan found168 files >=50MiB; metadata only is recorded in SOURCE_CONTROL_SIZE_AND_RISK_AUDIT.json. Current source index is predominantly MATLAB project metadata, not a reviewed source-only research export. Do not run git add . against this workspace.

Prepare a separately reviewed source-only allowlist: analytical/worker/gate/test source, sanitized templates,scientific criteria,small derived tables,documentation and evidence manifests. Keep native RST/DB/CAS/DAT and large CAD/mesh archives in approved storage indexed by SHA256. Git LFS can be considered for deliberately selected shareable assets after review; no LFS initialization/configuration was performed or assumed. MATLAB .gitattributes may carry project-specific attributes and must be reviewed separately. Private deployment/configuration files must stay outside a public source tree.

PROPOSED_GITIGNORE_APPEND.txt is a review-only proposal in this increment. Existing .gitignore is unchanged. Review the already staged48-file index,unborn HEAD state,remote ownership,oversized source assets and confidential paths before authorizing any commit or upload. The connected GitHub plugin does not establish consent to publish this repository.
