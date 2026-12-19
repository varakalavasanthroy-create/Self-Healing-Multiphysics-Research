Increment v20261118_06C4_02; 2026-11-18T07:26:28.178214+00:00. Native source/manifests: SOURCE_MANIFEST.json, NATIVE_MATRIX_EXPORTS/*/SOURCE_PINS.json. This increment exports saved matrices; it does not re-solve models. Experimental validation NONE.

Existing v20261118_06C4 was found complete and read-only verified first:227file hashes,240 canonical IDs,34tests and native-pressure replay passed. It remains immutable. Its8prior solves and2POST1 probes are historical, not new executions.

Actual commands from SHC-Research, prefix `rtk proxy .venv\Scripts\python.exe -B multiphysics\v20261118_06C4_02\`:
1. prepare.py: validates oldZIP hash, snapshots small portable evidence, pins relevant old native/source hashes, freezes no-SOLVE diagnostic plan. Prior verification log is retained.
2. native_export.py A01: one guarded ANSYS AUX2 process exports AL_GAUSS and PURE_LM_NODAL via FILEAUX2 and HBMAT. No RESUME,/SOLU,SOLVE,SAVE or WRFULL command. Actual command: ANSYS261.exe -b -smp -np2 -m1024 -j matrix -i export.inp -o export.out (actual argument boundaries and absolute executable are in PRELAUNCH.json).
3. analyze_native.py: strict RSA Harwell-Boeing reader, native equation-map checks, pressure-coordinate conversion, independent total-load equilibrium and all-eigenpair analysis of two coarse native systems.
4. native_export.py A02: second guarded AUX2 process exports saved N8,N12 and original-cylinder matrices. No model re-solve. Both native exports finish exit0/errors0/warnings0; original solve warnings remain in old solver evidence.
5. analyze_refinements.py: N8analysis passes; default ARPACK LM,k2 fails for N12 after2001iterations,0/2eigenvectors. Failure retained in NUMERICAL_FAILURE_A01.json. No native result changed and no native solve rerun.
6. resume_analysis.py: processes original cylinder and missing N12 only; separate LA/SA extrema,ncv64,maxiter600 retains tol1e-10 and required residual1e-8. It succeeds; no threshold relaxation. Large matrices use sparse extrema; full inertia is not asserted there.
7. native_stability.py: three finite indicators from native blocks plus independently integrated norms. classify_original.py: actual row-to-interface/pressure correspondence,45pairs/21active/24missing.
8. test_operators.py:16 analytical, adverse and actual-native checks; original34test suite is replayed separately. Test runner logs exact results.
9. security_and_workflow.py: source/configuration hashes,loopback checks and manual evidence-only Prefect flow. No database MCP invocation,scientific SQLite write,solver callback,schedule,credential read or global change.
10. reports.py,plots.py,verify.py,seal.py: source-bound reports, immutable package and clean extracted verification.

Resource guards: shared heavy-solver byte lock,active MATLAB/Fluent/ANSYS process check,minimum8GiB available RAM,2SMP CPUs,1024MB requested database,180s deadline. No user process terminated. Export-only runs acquired normal installed licenses; no license/global setting changed. Native inputs and outputs remain hash-pinned. No MATLAB,Fluent,capsule contact,propagation,rupture,cure or recovery computation.
