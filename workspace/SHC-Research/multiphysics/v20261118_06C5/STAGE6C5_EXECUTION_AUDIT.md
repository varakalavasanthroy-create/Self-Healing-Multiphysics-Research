# Stage 6C5 execution audit

Run v20261118_06C5 · 18 November 2026 · [Decision and counts](REVISED_CONTACT_ADMISSION_PROPOSAL.json)

**Conclusion.** The saved cylinder's Dirichlet lifting and pressure-row elimination are numerically explained. The revised suite is Option B. Its separate flat tests passed within scope, and its Hertz and cracked-prism qualification checks failed. The original cylinder and every capsule release gate remain blocked or rejected as recorded in the preserved registry.

## Native execution and source integrity

The archived Stage 6C4_02 verifier was replayed read-only with the live source root. It checked 380 prior package paths, five actual exports, 18 prior operator methods, 34 earlier methods and 240 canonical candidates. Current calculations verified 89 initially pinned paths. The evidence index pins additional referenced artifacts and current native files excluded from the ZIP. Five saved FULL headers/matrices were reused via the already exported AUX2 ASCII files.

The licensed native executable was ANSYS261.exe from ANSYS 2026 R1, build 26.1 UP20260202. The license output reported Ansys Mechanical Enterprise Academic Research. The source mesh for original lifting retained the original SOLID185 setting and 768 elements. New tests used consistent metre/meganewton units. Benchmarks used homogeneous 3.4 GPa, Poisson ratio 0.35, and explicit frictionless contact. These are numerical reference specifications. They carry no assertion about the measured polymer specimen.

One guarded assembly used WRFULL,1 with the original solid-only model. Its 3,015-equation FULL and HBMAT are native. No finite-element solution was performed by this assembly. Exit was 0 with 99 native shape and wedge warnings. The original coupled cylinder was not rerun. The reconstructed force, lifting and reaction quantities are derived from the reassembled native solids, the original saved contact fields and the original native reduced operator. A first ENF comparison used the wrong force direction. It is archived under LIFTING/ANALYSIS_A01_RAW_ENF_SIGN, with the correction tested against the known upper compression direction.

| Diagnostic FE attempt, in native order | Exit | Warnings | Technical observation |
| --- | ---: | ---: | --- |
| HERTZ_N08 | 0 | 333 | Saved nominal full load fails equilibrium by 99.85% of the reference force. Output includes outer mesh aspect ratio, contact depth, force and moment scaling, and intermediate penetration warnings. |
| FLAT_CYCLE | 0 | 3 | Sliding remained valid. Default tensile chatter handling retained −4.25 N at the prescribed open checkpoint. |
| FLAT_CYCLE_TNOP | 0 | 3 | Initial correction wrote slot 23, which is SLTO. Native TNOP remained default. The failed attempt consumed one of the six permitted solves. |
| HERTZ_N08_EQUIL | 1 | 325 | Explicit force-scale threshold. Nonconvergence at TIME 0.486828125, last converged 0.486578125. The TIME 1 substep 999999 record is native debug output. |
| FLAT_CYCLE_TNOP24 | 0 | 3 | Absolute TNOP of 1 Pa and force convergence referenced to 1 N. Sliding and reopening pass the frozen flat checks at saved states. Warnings cover the intentionally open start, sparse pivoting memory and 125 nm penetration during a nonlinear iteration. |
| CRACK_PRISM | 0 | 1 | 576 solid hexes, 42 distinct unilateral contact constraints and a continuous ligament. Sparse pivot memory warning. Accepted nonlinear states with failed coarse opening-accuracy check. |

Two separate MAPDL POST1 processes issued no SOLVE command. A01 read two RSTs with a geometric database rebuilt from the saved decks. Its 551 warnings include repeated parameter/export notices, shape issues and the database mismatch advisory from reading a native file without its original DB. Native scalar RST reactions independently reproduce the POST1 target and support values. A02 restored the corrected flat result's native DB and matched RST. Its one ETABLE warning concerns an unsupported contact slot on a SOLID185 record. The export then reads the explicitly enumerated contact element IDs. Both POST1 operations verified the source input hashes before and after. A direct mixed-DOF Python RST displacement reader yielded inconsistent pilot displacement in rigid-target problems. The results use native POST1 for those displacements. The 3D prism's uniform three-displacement DOF layout was verified separately.

All nine native process invocations used the existing shared heavy-solver guard and were sequential. Diagnostic solve requests were pinned to the frozen criteria and allowed at most six attempts. The guard uses the project lock, active process checks, a minimum of 8 GiB available RAM and a 180 s timeout without killing the launched process. Requests used two CPU cores in SMP and 1,024 MB of initial solver memory. The assembly started with 19,165,249,536 bytes of available RAM on 28 logical CPUs. No user process was interrupted. Time receipts, exact native argv, working directories, license evidence, deck/criteria hashes, exit codes, warnings and native results are linked through the [attempt ledger](NATIVE_ATTEMPT_LEDGER.json), per-attempt START/EXECUTION records and native logs in the package. [Local environment](LOCAL_INFRASTRUCTURE_CHECK.json)

## Command record from the project root

The previous stage's verifier and the current replay ran in the existing project Python 3.12.14 environment. Native wrappers manage the path, lock, license evidence and version-specific working directory. Each native model used the same explicitly logged invocation parameters.

    "C:\Program Files\ANSYS Inc\v261\ansys\bin\winx64\ANSYS261.exe" -b -smp -np 2 -m 1024 -j case -i case.inp -o solver.out
    "C:\Program Files\ANSYS Inc\v261\ansys\bin\winx64\ANSYS261.exe" -b -smp -np 2 -m 1024 -j probe -i probe.inp -o probe.out

The following commands identify the historical audit runs and saved calculations. The solver wrapper rejects previously run directories. Use the read-only verifier for repeatability in the sealed directory.

    rtk proxy .venv\Scripts\python.exe -B multiphysics\v20261118_06C4_02\verify.py --live-root .
    rtk proxy .venv\Scripts\python.exe -B multiphysics\v20261118_06C5\prepare_lifting.py
    rtk proxy .venv\Scripts\python.exe -B multiphysics\v20261118_06C5\native.py ORIGINAL_SOLID_ONLY --assembly
    rtk proxy .venv\Scripts\python.exe -B multiphysics\v20261118_06C5\lifting.py
    rtk proxy .venv\Scripts\python.exe -B multiphysics\v20261118_06C5\define_suite.py
    rtk proxy .venv\Scripts\python.exe -B multiphysics\v20261118_06C5\native.py HERTZ_N08
    rtk proxy .venv\Scripts\python.exe -B multiphysics\v20261118_06C5\native.py FLAT_CYCLE
    rtk proxy .venv\Scripts\python.exe -B multiphysics\v20261118_06C5\native.py FLAT_CYCLE_TNOP
    rtk proxy .venv\Scripts\python.exe -B multiphysics\v20261118_06C5\native.py HERTZ_N08_EQUIL
    rtk proxy .venv\Scripts\python.exe -B multiphysics\v20261118_06C5\native_probe.py A01 HERTZ_N08 FLAT_CYCLE
    rtk proxy .venv\Scripts\python.exe -B multiphysics\v20261118_06C5\native.py FLAT_CYCLE_TNOP24
    rtk proxy .venv\Scripts\python.exe -B multiphysics\v20261118_06C5\native.py CRACK_PRISM
    rtk proxy .venv\Scripts\python.exe -B multiphysics\v20261118_06C5\native_probe.py A02 FLAT_CYCLE_TNOP24
    rtk proxy .venv\Scripts\python.exe -B multiphysics\v20261118_06C5\evaluate_basic_benchmarks.py HERTZ_N08
    rtk proxy .venv\Scripts\python.exe -B multiphysics\v20261118_06C5\evaluate_basic_benchmarks.py FLAT_CYCLE --probe A01
    rtk proxy .venv\Scripts\python.exe -B multiphysics\v20261118_06C5\evaluate_basic_benchmarks.py FLAT_CYCLE_TNOP24 --probe A02
    rtk proxy .venv\Scripts\python.exe -B multiphysics\v20261118_06C5\evaluate_cracked_benchmark.py
    rtk proxy .venv\Scripts\python.exe -B multiphysics\v20261118_06C5\verify_native_operators.py
    rtk proxy .venv\Scripts\python.exe -B multiphysics\v20261118_06C5\infrastructure.py
    rtk proxy .venv\Scripts\python.exe -B multiphysics\v20261118_06C5\pressure_allocation.py
    rtk proxy .venv\Scripts\python.exe -B multiphysics\v20261118_06C5\plots.py
    rtk proxy .venv\Scripts\python.exe -B multiphysics\v20261118_06C5\summarize_stage.py
    rtk proxy .venv\Scripts\python.exe -B multiphysics\v20261118_06C5\run_tests.py

Deck constructors and correction scripts are included with the resulting INPUT.json files. The first attempted assembly parser recognized EN but failed to include the original E element cards. It failed before any native execution. The corrected version verified the inherited topology and element count before assembly. The initial pressure Schur analysis attempted to invert the flat solid block without separating its three rigid-body modes. The final analysis reconstructs and projects the permitted rigid motions from the model and constraint geometry. The cracked-prism read-only evaluation switched from an unsupported SMC reader key to the saved EMS channel. A case-sensitive test pattern was corrected after its first test run, which is preserved. No failed scientific criterion was loosened. [Assembly preparation record](LIFTING_PREPARATION_DIAGNOSTIC.md) · [Tests](TEST_RESULTS.log)

## Toolchain and campaign

Reused shc_evidence and shc_local_scientific_agents in verified read-only STDIO calls. Checked the campaign through a sealed SQLite byte snapshot with immutable read mode and no side effects to the source or its sidecars. Prefect executed a short existing-loopback evidence flow with source, lifting and rejection checks. A read without authorization returned 200 for an earlier flow record. Heavy-worker dispatch remains disabled. Project and user configuration bytes were checked by hash. The package excludes the private snapshot, Prefect home, user configurations and large solver binaries. MATLAB, external plugins, and Fluent were not required for these calculations. The six reference attempts do not add capsule solves to the 240 candidates.

[Tool utilization](MCP_PLUGIN_SKILL_UTILIZATION.json) · [Verified support and interim failures](FAILURE_REGISTER.csv) · [Reproducibility](REPRODUCIBILITY.md)
