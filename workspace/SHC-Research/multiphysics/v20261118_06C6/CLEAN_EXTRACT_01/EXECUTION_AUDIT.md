# Stage 6C6 execution audit

Version v20261118_06C6 · 2026-11-18T13:01:13.840865+00:00 · Windows-11-10.0.26300-SP0 · Python 3.12.14

Verified the prior sealed Stage 6C5 package against its live hashes and reused the lifting, uniform compression and flat sliding evidence. Compiled 11 native diagnostics in three families. The exact command, working directory, input/result hash, exit, license and warning count are logged per run. The native version is ANSYS MAPDL 2026 R1, build 26.1 UP20260202. The installed Ansys Mechanical Enterprise Academic Research license checked out in every recorded solve. The guard used the existing project solver lock, live process scan, 8 GiB minimum free RAM, two SMP threads and the original 180 s deadline without terminating any user process.

| Attempt | Native solve directives | Exit | Warnings | Wall time (s) |
| --- | ---: | ---: | ---: | ---: |
| HERTZ_AL_N08 | 1 | 0 | 12 | 26.5 |
| HERTZ_AL_N16 | 1 | 0 | 11 | 54.1 |
| HERTZ_AL_N32 | 1 | 0 | 11 | 178.9 |
| PRISM_H2 | 1 | 0 | 2 | 166.7 |
| FRACTURE_I_C | 1 | 0 | 1 | 26.8 |
| FRACTURE_II_C | 2 | 0 | 2 | 36.8 |
| PRISM_H3_OPEN | 1 | 0 | 1 | 103.0 |
| FRACTURE_I_L | 1 | 0 | 1 | 28.0 |
| FRACTURE_I_R | 1 | 0 | 1 | 26.8 |
| FRACTURE_II_L | 2 | 0 | 2 | 36.5 |
| FRACTURE_II_R | 2 | 0 | 2 | 36.7 |

Native Hertz decks exported the raw history and final native pressure in POST1 after each solve. Substrate ENF and support reactions were verified independently from RST. The native axisymmetric Hertz solves preserve a pilot meridional rotation constraint. Full radial symmetry balances the physical 3D overturning moment. Their native warnings include initially open contact and overpenetration during Newton iterations. The prism and fracture solves carry sparse pivoting warnings. The closed-shear preload also printed intermediate overpenetration warnings. The accepted saved fields, work relations and force balances are checked in their respective output tables.

An initial legacy module-loading attempt reloaded compiled dependencies. Replacing only the necessary temporary module aliases corrected it before prism preparation. One prism postprocessor initially underallocated the array for native internal multiplier node IDs. It was corrected against native node numbering with no new solve. An initial 2D fracture postprocessor read the sliding slot as penetration. The erroneous intermediate output is preserved under INITIAL_2D_SLOT_DIAGNOSTIC. The corrected calculations use the dimension-specific CONTA175 output mappings on the same accepted RST files. No frozen threshold was changed. [CONTA175 Table 175.4](https://ansyshelp.ansys.com/public/views/secured/corp/v261/en/ans_elem/Hlp_E_CONTA175.html)

## Exact reproduction routes

The native executable and common command are preserved under NATIVE/*/START.json. Every attempt runs in its own directory with the guarded arguments.

    ANSYS261.exe -b -smp -np 2 -m 1024 -j case -i case.inp -o solver.out

On the Windows project root, the worker command was:

    rtk proxy .venv\Scripts\python.exe -B multiphysics\v20261118_06C6\guarded_mapdl.py CASE

The four final fracture endpoint cases were executed in sequence through run_fracture_pairs.py. hertz_results.py, prism_audit.py, prism_results.py and fracture_results.py replay the numerical checks from the recorded outputs. The worker refuses to overwrite existing evidence. No new capsule, Stage 6D, Stage 7, release, Fluent or experimental result is claimed.

[Native attempt ledger](NATIVE_EXECUTION_LEDGER.csv) · [Frozen run plan](RUN_PLAN.json) · [Toolchain checks](MCP_PLUGIN_SKILL_UTILIZATION.json)
