# V04 execution audit

All solver outputs are versioned within V04. Existing analysis sources are read-only dependencies. The portable archive omits large Workbench archives and MAPDL binaries, which are indexed by actual project-relative paths, sizes and SHA-256 hashes. The raw read-only MCP receipt with live process command lines remains local. Project inputs retain their original case IDs and checksums.

## MATLAB and independent checks

From the project root, the existing guarded Python worker invoked the installed MATLAB MCP tool `evaluate_matlab_code` to run `matlab_v04_reference();`. The command was `rtk proxy .venv/Scripts/python.exe -B multiphysics/WORKBENCH_MULTIPHYSICS_CAMPAIGN_v04/matlab_phase.py`. The MATLAB input preparation, source hashes and MCP receipts are in `matlab_prepare.py`, `MATLAB_INPUTS.json` and `MATLAB_MCP_03.json`. The MATLAB result explicitly separates the G01 geometry and ideal slit references.

The scoped Mechanical and Fluent MCP probes reported installed servers. Mechanical had no detected PyMechanical gRPC endpoint for the active Workbench sessions, and Fluent had no MCP-attached backend. The heavy executions used the native APIs below. The existing Prefect-backed gate worker was reused by executing its deterministic read-only function, with no schedules, server changes or automated heavy dispatch.

## Workbench and MAPDL

The open 2026 R1 Workbench project's G01 review system was reused. Its versioned copy contains the native coupled cavity analysis. The Workbench Command Window executed these journals in order via `execfile(<absolute path to journal>)`.

1. `open_v04.wbjn` copied the existing project into `G01_Mode_I_V04.wbpj` and added the native Mechanical APDL intake. `inspect_wb_apdl.wbjn` then identified the proper native options, and `configure_wb_apdl.wbjn` staged the two-core non-distributed local run.
2. `solve_v04.wbjn` verified the SHA-256 of both deck copies and ran the coupled model, set by `prepare_coupled.py` to four saved ramp steps. Launch free RAM was 16.57 GB. The monitor reports a 9.68 GB peak and native solution elapsed time of 126.54 s. Two warnings and zero errors were recorded. `archive_v04.wbjn` created the native .wbpz.
3. `prepare_native_area.py` sealed the same fixed-load G01 model with two prescribed crack-area perturbations and a predeclared 5% internal energy comparison. `solve_native_area.wbjn` created `G01_V04_Energy_Check.wbpj` and updated only the two new native Mechanical APDL systems. The resource guard checked free RAM before each call and the deck hashes again before each solve. `archive_native_area.wbjn` archived the combined project and both new RST files.
4. The native RST readers and in-process DPF were used by `mechanical_native_readback.py` and `native_area_readback.py`. Python excluded the HSFLD pressure dummy node from physical displacement statistics. `gap_common_projection.py --history <native gap_history.csv> --prefix G01_PHYSICAL_GAP_HISTORY` verified the saved and interpolated load-path fields. `gap_local_j.py` and `g01_virtual_area.py` computed independent diagnostic estimates on the archived L0/L1 native displacement fields.

The three native Workbench structural solves belong to one existing G01 candidate. The two area variants are stationary elastic benchmarks with prescribed crack geometry.

## Fluent

Both A03 runs used the installed Fluent 26.1 GUI with two double-precision processes through the bundled PyFluent API. The qualified 15 ns checkpoint case, data and terminal transcript were verified before launching each case. The shared lock was held during each solver call and idle campaign Fluent sessions were exited normally after native results were safely saved.

The process-local Python interpreter was `C:/Program Files/ANSYS Inc/v261/commonfiles/CPython/3_10/winx64/Release/python/python.exe` with `PYTHONPATH` set to the sibling `Ansys/PyFluentCore` directory.

- `fluent_css_restart.py` ran the 400-iteration continuum surface stress trial and saved the failed 16.5 ns case/data. The JSON scalar serialization issue was recovered from the native outputs by `fluent_probe_readback.py`.
- `fluent_css_restart.py --iteration-diagnostic` retained continuum surface force and ran up to 2,400 nonlinear iterations. The failed 16.5 ns native files and three Fluent contours were preserved.
- `fluent_static_interface.py --attempt 2` ran one separate 1.5 ns interval on the same mesh with a circular 30 µm liquid region and analytical initial pressure jump. The setup-only first attempt exposed the valid pressure patch token through the native API. The actual second attempt converged on residual but failed the predeclared pressure accuracy screen. That native initial and terminal pair is retained.

`fluent_interface_audit.py` compared the actual native interface across the retained historical states. `fluent_probe_readback.py` independently aligned phase and mixture face data, recalculated cellwise continuity and reconstructed both current trial results. Read-only package verification requires no solver or connection.
