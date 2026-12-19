# Installed native-interface findings

Execution ID: master14_20261109. Date: 2026-11-09. Software: Fluent26.1 / PyFluent0.43.0. Input configuration: fixed120-by-8 synthetic planar slit. Status: EXECUTED smoke; convergence/target validation NOT ESTABLISHED.

The successful fixed execution is `scripts/run_capillary_smoke_v2.py`, Prefect c489935a-50d6-49e1-96a0-b11ef3ad4d2c. The image exporter is `scripts/run_capillary_images_v2.py`, Prefect27a8653e-d027-4f31-aafd-22626a516dc1. Both outputs are immutable one-shot directories. Do not rerun these scripts to manufacture a new result or overwrite them; a reviewed new case/version is required.

Observed interface contracts:

- Assign distinct liquid/air materials before checking multiphase physics. A phase name alone is not a material definition.
- Set the phase-pair surface-tension method to constant and its nonzero coefficient before enabling surface tension and wall adhesion. Read back all three settings. Early setters without an active coefficient left the surface model disabled; wall adhesion then refused as inactive.
- The wall phase-pair angle value reads in radians. The successful synthetic60-degree fixture uses pi/3, not60.
- Cell-register creation and graphical named objects use different name handling. Explicit underscore names avoid relying on undocumented dash conversion. Cell register type is hexahedron, with min_point/max_point; region was not an allowed option.
- The local liquid inventory is initialized by patch.calculate_patch(domain='phase-2', registers=['initial_liquid'], variable='mp', value=1). Disabling volumetric patch smoothing permits an exact initial rectangular-volume check.
- Installed0.43 field names are exposed by fields.field_data.scalar_fields.allowed_values(). The old fields.field_info interface was unavailable.
- The accepted native volume query is results.report.volume_integrals.compute_volume_integral(cell_zones=['fluid'], cell_function='phase-2-vof', current_domain='mixture'). The generic volume-fraction name was refused. Net and fluid query values were retained raw and agree.
- The canonical fixed time-step setting is solution.run_calculation.parameters.time_step_size; the transient_controls alias used by the successful smoke is deprecated. Do not suppress diagnostics to hide compatibility warnings.
- Preserve the saved case/data before graphics export. The successful exporter read them in a new private native session, iterated zero steps and verified both input hashes unchanged.

Historical attempts are retained in probe_01 through probe_09, smoke_01 and visuals. Errors include unsupported attributes, inactive physics, a prelaunch indentation error, normalized register-name mismatches, an unavailable old field API and an invalid volume-field identifier. A launch refused by the RAM guard started no child solver; its later distinct Prefect retry ran only after resources recovered. The failed attempts are not scientific solution results.

The smoke solved ten steps to1e-7s and wrote native results. It did not integrate phase boundary fluxes, establish front accuracy, compare mesh/time families or validate DCPD. Native default residual convergence is separately recorded. Subsequent work must follow BENCHMARK_ACCEPTANCE_PLAN.md before a transport-verification claim.

All launches used the existing heavy-solver capacity1 and local lock, two native solver cores, loopback service binding and the existing RAM/disk guard. No simulation was restarted for the OpenClaw repair. No new schedule or public endpoint was created.
