# Stage4 execution audit

Execution v20261116_04;2026-11-16; Python3.12.14; MAPDL2026R1 Build26.1. Inputs: source/verification_parameters.json, CRITERIA.json and per-run manifest/input JSON.

RTK0.44.2 was verified installed and its token-output proxy purpose read from RTK.md. All work stayed in this fresh version. No old files or existing jobs were changed.

Portability: six Windows path/security tests;255 packaged and255 live hashes passed. WSL returned not-installed: POSIX execution remains UNTESTED. Windows-style separators now normalize safely on either host; absolute/drive/UNC/traversal and resolved-root escapes are rejected.

The native benchmark is capsule-free, not G01: exact Williams displacements on a1mm radius/2mm deep cylinder and ends, SOLID185 with documented tip prisms, E3.4GPa, nu.35, prescribed K scale421300Pa sqrt(m). Each family has three independently generated mesh levels. Shape/aspect/wedge warnings are preserved, not suppressed by changing limits. Inner contours1/2, outer6 and physical front ends were excluded prospectively.

The local installed help tree contains HelpViewer and helpNotInstalled.html, but no standalone CINT/Fracture Guide HTML/PDF was located by the recorded file search. Official release-matched command reference was used as fallback: https://ansyshelp.ansys.com/public/Views/Secured/corp/v261/en/ans_cmd/Hlp_C_CINT.html . CTNC+NORM is supported for the planar front; the automatic listing of the same front as an extension component is not alone proof of invalid input. New decks explicitly prescribe EDIR +X. CINT LIST runs in SOLU after SOLVE, not POST1.

Native activated-domain lists remain empty even with normal print restored. Independent structured radial-domain CSVs carry element IDs and material1 and are explicitly labelled reconstruction, not native sets. Native stress exports validate their IDs/materials; numerical reference agreement does not prove exact native domain membership. The conservative domain identity gate stops contact/near-capsule expansion.

{
  "execution_id": "v20261116_04",
  "utc": "2026-11-16T07:01:56.724957+00:00",
  "reference_criteria": "PASS",
  "activated_domain_identity": "BLOCKED",
  "overall": "BLOCKED",
  "reason": "Independent radial-domain element sets are explicit and homogeneous, but not proved identical to native CINT activated sets. Empty native element listings are not admission.",
  "contact_trials_admitted": false,
  "production_CFD_admitted": false,
  "physical_capsule_fracture_qualified": 0,
  "experimental_validation": "NONE"
}

Commands from SHC-Research: `rtk proxy .venv\Scripts\python.exe multiphysics\v20261116_04\run.py` (initial native series); `... retry_listing.py` (fresh instrumented repeats); `... assess.py` (independent comparison). Raw exit codes, warnings and command arrays are in execution.json. These run IDs refuse overwrite. The exact prior instruction prompt was not reconstructed from missing artifacts.

Next smallest native diagnostic: `rtk proxy .venv\Scripts\python.exe multiphysics\v20261116_04\probe_umm.py`. It creates unused I_L0_UMM_A03, changes only the numerical domain method, preserves criteria, and tests whether native UMM exposes activated sets. Executed as a diagnostic with exit 0; native lists remained empty and admission stayed BLOCKED.


## Final evidence reconciliation

UTC 2026-11-16T07:15:51.357571+00:00. Native attempts:26; twelve homogeneous mode/mesh conditions plus diagnostic/repeat attempts. All exit0/error0; warnings retained in native outputs. These are four benchmark loading families, not new capsule production cases. NATIVE_EXECUTIONS.json holds exact native command arrays and input/output hashes.

Explicit UMM and all-node/all-contour listings before/after SOLVE still contain headers only. The twelve actual RST meshes were independently read using PyMAPDL Reader: node/front coordinates, material IDs, element IDs and reconstructed-set radial/axial bounds passed. These checks do not recover CINT integration weights or prove native domain identity. The maximum finest-middle change is0.116394% for SIF and0.254536% for J; both lie within the unchanged prospective thresholds. Fine-mesh maximum reference errors over the four families are0.4162% SIF and0.5198% J. ModeII/III SIF errors are not monotonic, and no asymptotic convergence order is claimed.

Commands additionally completed: `rtk proxy .venv\Scripts\python.exe multiphysics\v20261116_04\probe_umm.py`; `... probe_all_domains.py`; `... verify_native_geometry.py`; `... finalize_stage4.py`. Test commands/cwd and exit codes: PYTHON_STAGE4_RESULTS.json. Six new path/security tests and four numerical-gate regression tests passed; four original Stage3 portable tests and four adverse geometry tests were reproduced unchanged with bytecode writes disabled. No new MATLAB solve was performed:99 prior passes and two optimizer exclusions remain historical evidence. No contact, near-capsule or Fluent execution was admitted.

All255 backup and255 live-original hashes, source pins, twelve RST topology exports, all recorded native output hashes, four capsule result references,240 canonical IDs and every workbook/CSV cell were checked. The workbook is a faithful unchanged status snapshot: its Summary still identifies Stage3; no new capsule statuses justify an edit. POSIX runtime execution is UNTESTED because WSL is absent.
