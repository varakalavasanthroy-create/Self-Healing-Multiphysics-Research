# Stage 6C5 reproducibility

The sealed directory and ZIP contain the numeric exports, selected historical ASCII HBMAT matrices and maps, input decks, run logs, source hashes, figures, criteria and test source. The original path structure for copied historical evidence is under BASELINE_SNAPSHOT. The evidence manifest uses paths relative to the package and supports either Windows- or POSIX-form input path separators. The external native evidence index records names, local absolute paths, workspace-relative paths, byte counts and SHA-256 hashes of excluded native binaries. Scientific replay uses the saved ASCII and raw exported values.

## Verification

From the SHC-Research root with its existing Python environment and RTK installed, use this read-only command.

    rtk proxy .venv\Scripts\python.exe -B multiphysics\v20261118_06C5\verify.py --live-root .

On an extracted copy, use python -B verify.py with a compatible Python, NumPy, SciPy and ansys-mapdl-reader installed. There is no solver, network or orchestration call in the verifier. Live verification also checks the omitted evidence paths without opening proprietary binaries for calculation. Package replay runs 21 algebra/adverse and native-data checks. It reports 240 retained candidate IDs, REJECTED for the original gate, PROPOSED_NOT_APPROVED for the replacement and BLOCKED for Stage 6D. Toolchain versions are recorded in LOCAL_INFRASTRUCTURE_CHECK.json. Windows clean-extraction verification evidence is stored alongside the ZIP.

## Recomputing published calculations

On the original computer, use a fresh unused increment for any command that writes new results. The source code uses immutable output writes and the analysis scripts expect referenced historical folders beside the new increment. Verify the historical source manifest before recomputation. For the saved cylinder reconstruction, the original and current external RST/FULL files are accessible under the indexed paths. The five prior ASCII native matrices, the independent assembly and saved fields are sufficient to reproduce the sign, lifting and finite-system checks. The small flat and Hertz postprocessing reads native POST1 raw CSV artifacts. The cracked-prism calculation uses the native source RST and the original input manifest. Solver files needed for these advanced checks are available via the index when replaying against the live root. Full native reproduction requires ANSYS MAPDL 2026 R1 and a compatible authorized Mechanical license. The heavy-solver resource guard and scientific admission cannot be bypassed to reproduce the calculations.

Native and synthetic records retain distinct provenance. Structural benchmark execution, reference agreement, scientific qualification and experimental validation are separate fields. Stage 6D has no executable worker attached to the evidence package.
