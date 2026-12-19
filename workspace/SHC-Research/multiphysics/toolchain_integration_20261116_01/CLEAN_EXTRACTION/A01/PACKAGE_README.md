# Reproducible integration package

Requires existing Python3.12 with NumPy for offline replay. No installation or account is needed for verification. Run `rtk proxy <python> -B verify_integration.py`; optional --live-root points to the original SHC-Research root. It hashes the package and scientific snapshots, verifies196 workbook/CSV cells and240 IDs, replays frozen pressure norms, checks source/code bindings and retains Gate6A REJECTED. It starts no server,solver,agent or network request.

Existing Prefect and LangGraph environments are needed only for separately authorized orchestration compatibility replay. No schedule or startup service was installed. Native solver binaries,DB/RST/CAS/DAT,credentials,.env,DPAPI,private config bodies,venvs,node_modules and Prefect home/cache files are omitted. The archive contains sanitized metadata,scripts,tests,small scientific source snapshots and native path/hash indices. Counts of hash/test success do not indicate experimental validation.

PACKAGE_VERIFICATION.json and PACKAGE_SHA256.json are post-seal sidecars to avoid checksum self-reference. Windows clean extraction is tested. POSIX runtime is not tested. The first diagnostic Prefect run lacks the later implementation binding and is retained as historical iteration; the final named run is bound by INPUT_MANIFEST.json and OUTPUT_MANIFEST.json.
