Execution: architecture_f_20261108_01. Generated: 2026-11-08T16:11:46.118241+00:00.

Software: MATLAB R2026a Update5; ANSYS2026R1; Python3.12.14 science /3.12.10 isolated coordinator. Exact versions, source hashes and input configurations are in LOCAL_COMPATIBILITY.json, COORDINATOR_REQUIREMENTS.lock.txt and each raw execution record. No experimental target calibration is claimed.

# Reversible rollback

Before this task,485 existing source/model/docs/config files were hashed and CRC/content-verified in the approved HDD backup:

`D:\SHC-Research-Backups\Architecture-F\source-before-934a0ccdf91f4db39b1b178f367a6466.zip`

Snapshot SHA256: `87292bb9477480895dfed9578bd502ec979feb1b090770404841edd56f8d381d`. SOURCE_BASELINE.json contains each original hash and four original deployment IDs. The older scientific verification outputs, original MATLAB project and original simulation evidence were not replaced.

Changed pre-existing files:

- shc/phone_jobs.py
- scripts/phone_dashboard.py
- scripts/phone_service.py
- scripts/watchdog.py

The phone config addition is separately preserved in phone-config.before.json. New files are listed by the final CHANGE_MANIFEST.json; private coordinator/source/runtime and database snapshots are in the Architecture-F backup index. Existing AI-routing DPAPI/n8n application backups remain separate, not falsely replaced by this source snapshot.

Rollback order: wait for all numerical tasks and native notifications to reach reconciled terminal states; disable only architecture_f/private/runtime.json enabled flag; stop only the idle scripts/serve_architecture.py owned process tree; pause only the two added deployments, retaining their logs/history; restore only the changed pre-existing files from the verified source snapshot and phone config from its before copy; restart the idle phone bridge/dashboard through the existing watchdog; confirm original four deployment IDs, authorization and loopback health. Keep new source/results as an archived version rather than deleting historical evidence.

Never replace a live registry/checkpoint/Prefect SQLite main file alone. Restore an offline verified backup on the same local host, preserve original files under a versioned name, validate integrity_check and source hashes, then start readers. DPAPI material is tied to the original Windows user/machine protection; an offline archive is not a guarantee of credential portability. A new machine requires fresh supported sign-ins and license review.

The new coordinator can be disabled without uninstalling the working software. Rebuilding it requires independent Python3.12.10, the exact hash-locked wheel set and the private SQLite runtime/loader hashes, followed by tests. Existing qwen3:4b weights may remain unloaded on disk; removing them is unnecessary for rollback. No global Python, router, OpenClaw or security setting was changed.
