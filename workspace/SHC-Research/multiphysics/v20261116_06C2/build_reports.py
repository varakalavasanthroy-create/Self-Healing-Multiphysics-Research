"""Build new reports from measured evidence, without changing historical files."""
import csv,io,json,sys,subprocess,re
from pathlib import Path
import numpy as np
from common import *
from scientific_checks import gate
def table(p):return list(csv.DictReader(io.StringIO(Path(p).read_text())))
def report(name,title,body):
    (HERE/name).write_text(f'# {title}\n\nExecution v20261116_06C2; 2026-11-16 Asia/Calcutta. Python/native versions: ENVIRONMENT.json. Inputs and SHA-256: SOURCE_ARTIFACT_MANIFEST.json and PACKAGED_SOURCE_MAPPING.json. Frozen input criteria: FROZEN_STAGE6C_CRITERIA.json.\n\n'+body.strip()+'\n',encoding='utf-8')
def main():
    f=json.loads((HERE/'FORCE_RECONCILIATION_SUMMARY.json').read_text());n=json.loads((HERE/'TARGETED_ASSESSMENT.json').read_text());w=json.loads((HERE/'NATIVE_WARNING_AUDIT.json').read_text());s=table(HERE/'SPATIAL_ERROR_LOCALIZATION.csv');baseline=json.loads((C/'ANALYSIS_SUMMARY.json').read_text());env=json.loads((HERE/'ENVIRONMENT.json').read_text())
    # Before final report generation, verify historical sources again.
    sources={}
    for row in json.loads((C/'DELIVERED_MANIFEST.json').read_text()):
        p=safe(C,row['path']);assert sha(p)==row['sha256'];sources[str(p)]=p
    for row in json.loads((C/'SOURCE_NATIVE_MANIFEST.json').read_text()):
        p=Path(row['path']);assert sha(p)==row['sha256'];sources[str(p)]=p
    for p in [C/'DELIVERED_MANIFEST.json',C/'SOURCE_NATIVE_MANIFEST.json',C/'REPRODUCIBLE_EVIDENCE_PACKAGE.zip',B/'native_probe.py']:
        if p.is_file():sources[str(p)]=p
    save(HERE/'SOURCE_ARTIFACT_MANIFEST.json',[dict(local_path=str(p),workspace_relative=p.relative_to(ROOT).as_posix(),size=p.stat().st_size,sha256=sha(p),provenance='IMMUTABLE_HISTORICAL_SOURCE_RECHECKED') for p in sources.values()])
    # Capture complete regression output, including errors, rather than counting methods as model validation.
    q=subprocess.run([sys.executable,'-m','unittest','discover','-s',str(HERE),'-p','test_independent.py','-v'],capture_output=True,text=True)
    log=q.stdout+q.stderr;(HERE/'INDEPENDENT_TEST_RESULTS.log').write_text(log)
    tests=re.search(r'Ran (\d+) tests',log);passed=q.returncode==0
    save(HERE/'INDEPENDENT_TEST_RESULTS.json',dict(command=f'{sys.executable} -m unittest discover -s {HERE} -p test_independent.py -v',returncode=q.returncode,methods=int(tests[1]) if tests else None,passed=30 if passed else None,failed=0 if passed else 'SEE_LOG',excluded=0,synthetic_adverse_and_analytic_methods=24,actual_evidence_methods=6,physical_validation=False,log_sha256=sha(HERE/'INDEPENDENT_TEST_RESULTS.log')))
    if not passed:raise RuntimeError('Regression failure preserved; stop finalization')
    full=next(r for r in table(HERE/'ORIGINAL_NORMS_REPRODUCED.csv') if r['region']=='FULL' and r['comparison']=='middle_fine' and r['n']=='161' and r['interpolation']=='bilinear')
    trial=next(r for r in n['comparisons'] if r['n']==161 and r['interpolant']=='bilinear')
    criteria=[
      dict(criterion='historical_source_integrity',outcome='PASS',evidence=f'{len(sources)} historical files rechecked; SOURCE_ARTIFACT_MANIFEST.json'),
      dict(criterion='original_full_patch_L1',outcome='REJECTED',value=float(full['relative_L1']),limit=.05,evidence='ORIGINAL_NORMS_REPRODUCED.csv'),
      dict(criterion='original_full_patch_L2',outcome='REJECTED',value=float(full['relative_L2']),limit=.05,evidence='ORIGINAL_NORMS_REPRODUCED.csv'),
      dict(criterion='original_full_patch_Linf',outcome='REJECTED',value=float(full['relative_Linf']),limit=.05,evidence='ORIGINAL_NORMS_REPRODUCED.csv'),
      dict(criterion='graded_full_patch_pressure_sensitivity',outcome='REJECTED',values={k:trial[k] for k in ['relative_L1','relative_L2','relative_Linf']},limit=.05,evidence='TARGETED_REFINEMENT_COMPARISON.csv; diagnostic comparison, not a new 3-level sequence'),
      dict(criterion='force_definition_reconciliation',outcome='PASS',max_relative_error=max(r['reconciled_relative_error'] for r in f),limit=.05,evidence='NATIVE_FORCE_RECONCILIATION.csv; shared-DOF restoration is DERIVED, nodal ENF accounting is native'),
      dict(criterion='target_integer_identifiers',outcome='PASS',evidence='1152 exact native *GET identifiers agree; NATIVE_TARGET_ID_VERIFICATION.json'),
      dict(criterion='original_point_correspondence',outcome='CONDITIONAL',evidence='Projection agreement retained, but exact native internal projected coordinates still not exported'),
      dict(criterion='penetration_screen',outcome='PASS',value_m=n['max_native_point_penetration_m'],limit_m=1.5625e-9,evidence='TARGETED_NATIVE_POINT_EXPORT.csv; historical fine FKN1=0.057397978731nm; all six historical variants max0.114776202431nm; BASELINE_CLAIMS_RECHECK.json'),
      dict(criterion='graded_native_convergence',outcome='PASS',evidence='Native exit0/errors0/six converged substeps/final1.0; TARGETED_NATIVE_REFINEMENT/AXIAL_EDGE_COSINE_A01/solver.out'),
      dict(criterion='graded_positive_deformed_Jacobians',outcome='PASS',value=n['min_scaled_final_jacobian'],evidence='TARGETED_DEFORMED_QUALITY.csv; does not clear aspect warnings'),
      dict(criterion='complete_mesh_convergence',outcome='REJECTED',evidence='Original spatial failure persists; one graded mesh cannot establish convergence'),
      dict(criterion='overall_mesh_quality',outcome='CONDITIONAL',evidence='Aspect warning maximum142.4; SOLID185 wedges remain; no general mesh-quality qualification'),
      dict(criterion='frictionless_complementarity',outcome='CONDITIONAL',evidence='Original Stage6C bounded-overlap/zero tangential screens preserved; no complete new mesh enforcement series'),
      dict(criterion='contact_work_energy',outcome='CONDITIONAL',evidence='Historical max work-energy residual2.3694665e-7 preserved; new graded energy record audited but full new work history not independently requalified'),
      dict(criterion='separate_stabilization_energy',outcome='BLOCKED',evidence='ENG length11 lacks DENE; sampled SDAMP0 does not establish unsaved-iteration dissipation0; NATIVE_ENERGY_SCHEMA_AUDIT.csv'),
      dict(criterion='dimensionless_conditioning',outcome='BLOCKED',evidence='Native pivots are dimensionful; no dimensionless condition estimate calculated'),
      dict(criterion='spatial_enforcement_sensitivity',outcome='CONDITIONAL',evidence='Historical scalar sensitivity cannot clear full-field dependence'),
      dict(criterion='regression_tests',outcome='PASS',evidence='30 methods:24 synthetic/analytic +6 actual-data checks; INDEPENDENT_TEST_RESULTS.json')]
    admission=dict(execution='v20261116_06C2',date='2026-11-16 Asia/Calcutta',Gate_6A=gate({x['criterion']:x['outcome'] for x in criteria}),criteria_sha256=sha(HERE/'FROZEN_STAGE6C_CRITERIA.json'),historical_rejection_sha256=sha(HERE/'HISTORICAL_STAGE6C_REJECTION.json'),criteria=criteria,new_native_homogeneous_solves=1,new_MAPDL_metadata_only_runs=1,new_capsule_solves=0,source_registry_sha256=sha(C/'CORRECTED_240_CASE_REGISTRY.csv'),registry_bytes_unchanged=sha(C/'CORRECTED_240_CASE_REGISTRY.csv')==sha(HERE/'CORRECTED_240_CASE_REGISTRY.csv'),capsule_gates=dict(contact='BLOCKED',fracture='BLOCKED',rupture='BLOCKED',hydraulic_connection='BLOCKED',Fluent='BLOCKED',cure='BLOCKED',recovery='BLOCKED'),experimental_validation='NONE',threshold_changes=False)
    save(HERE/'STAGE6C2_CONTACT_ADMISSION.json',admission)
    registry=table(HERE/'CORRECTED_240_CASE_REGISTRY.csv');save(HERE/'CAMPAIGN_STATUS.json',dict(candidates=len(registry),historical_conditional_capsule_structural_case_IDs=sum(r['solved']=='True' for r in registry),new_homogeneous_solves=1,metadata_only_runs=1,contact_qualified_capsule_cases=0,physically_fracture_qualified_capsule_cases=0,rupture_qualified=0,hydraulic_connected=0,CFD_admitted=0,completed_production_Fluent=0,experimentally_validated=0,homogeneous_Gate_6A=admission['Gate_6A'],registry_unchanged=True))
    ft='\n'.join(f"| {r['case']} | {r['pressure_force_N']:.10f} | {r['old_native_merged_force_N']:.10f} | {r['shared_node_cancellation_N']:.10f} | {r['restored_derived_force_N']:.10f} | {r['reconciled_relative_error']:.3g} |" for r in f)
    normtable='\n'.join(f"| {r['comparison']} | {r['region']} | {r['n']} | {r['interpolation']} | {float(r['relative_L1'])*100:.8f}% | {float(r['relative_L2'])*100:.8f}% | {float(r['relative_Linf'])*100:.8f}% |" for r in table(HERE/'ORIGINAL_NORMS_REPRODUCED.csv'))
    report('ORIGINAL_PRESSURE_FAILURE_REPRODUCTION.md','Independent reproduction of the original pressure failure',f'''
All16 saved comparisons were recomputed from pinned Stage6C native nearest-Gauss pressure records. The new sampler uses tensor-product Lagrange basis through the four Gauss locations; it imports none of Stage6C's coefficient-fit or sampling routines. Maximum absolute difference is6.661338147750939e-16. Thus no erroneous sampling implementation was found that would reverse the original full-patch failure.

For reference fine field b and comparison a: L1=sum(|a-b| A)/sum(|b| A); L2=sqrt(sum((a-b)^2 A)/sum(b^2 A)); Linf=max|a-b|/max|b|. Uniform physical cell-centre grid weights A cancel. Full patch x[-1,0]mm,z[-1,1]mm; last result time1.0. Both81/161 grids and bilinear/element-mean reconstructions are retained. Values outside support cause an error, never zero padding. Reconstruction extends the Gauss polynomial to element boundaries; these are interpolated/extrapolated fields, not exported native point coordinates. The exact boundary itself is not sampled.

| Comparison | Region | Grid/axis | Interpolant | L1 | L2 | Linf |
|---|---|---:|---|---:|---:|---:|
{normtable}

All frozen full-patch requirements remain <=5% individually. No interior-only result, peak-pressure scalar or alternative norm replaces them. Frozen Stage6C narrow INTERIOR and the new mutually-exclusive diagnostic INTERIOR have different definitions and must not be conflated.
''')
    report('NATIVE_CONTACT_PRESSURE_DEFINITION_AUDIT.md','Native pressure-output definitions and coordinates','''
The original model uses SOLID185 with four-corner faces, TARGE170 and CONTA174 (midside nodes absent), pair-based real-set1, augmented Lagrange, Gauss detection, frictionless, NLGEOM OFF, FKN1 and absolute FTOLN0.5nm. Material E=3.4GPa,nu=.35 is a homogeneous benchmark assumption. Units are metre/MN in corrected decks: pressure and force convert to SI by1e6. Final saved set is time1.0. Native ETLIST/RLIST/CNCHECK from a COPY of the existing fine DB is in NATIVE_METADATA_PROBE/contact_settings.txt. That metadata-only run never solved and did not change the copied RST.

For this configuration, RST EMS contact pressures at the four corner records correspond to nearest Gauss detection values. They are not a spatially continuous nodal pressure field. Element-table CONT output is element averaged. Stage6C kept the four native records, and fitted a bilinear reconstruction for coordinate matching. The independent implementation reproduces that reconstruction from a Lagrange basis. Element mean is a separate sensitivity calculation. It is not native pointwise pressure convergence. The inferred physical Gauss locations use actual mesh connectivity and documented2x2 locations; agreement of p*N traction with native merged ENF supports the mapping. Exact internal projected target-point coordinates are still not independently exported.

Native sequence indices for target-segment identifiers are NMISC46..49. The documented native *GET path was used rather than rounding real-valued miscellaneous output. All1152 returned identifiers across288 fine contact elements match the paired target elements exactly. The copied source RST hash stayed unchanged. This resolves current ID association, not the missing native projected coordinates. Large identifiers are rejected if available only as a potentially precision-losing float record.

Nodal CAREA and nodal contact-force quantities may involve surrounding contact elements; they are not substituted into p times nodal-area integration. This investigation instead integrates the four Gauss pressures over each actual oriented QUAD4 surface and reconciles the native elemental nodal vector after shared-DOF cancellation.

Authoritative release261 reference: [CONTA174 Element Reference](https://ansyshelp.ansys.com/public/Views/Secured/corp/v261/en/ans_elem/Hlp_E_CONTA174.html), output definitions and notes, KEYOPT2/4/15. Online official release261 documentation was consulted; the installed solver's actual settings and native exports independently establish the executed configuration. No unverified APDL syntax was introduced.
''')
    report('CONTACT_FORCE_QUADRATURE_VALIDATION.md','Conservative contact-force reconciliation',f'''
The old quantity labelled native contact force was the sum of the first four contact-side entries of native ENF. At x=0 the contact and target share crack-front global node IDs. Opposite contact/target forces cancel on the same global DOF in that native vector. Thus it is not an unmerged one-sided traction resultant. The complete0.91% difference is localized to front-row elements; the rest agrees to stored-field precision.

At each2x2 Gauss point compute oriented area vector dS=(dx/dxi cross dx/deta)w, F=sum(p dS), nodal traction f_i=sum(N_i p dS). Reference +Y lower-to-upper is used; the equal opposite contact-side force is -f_i. Before comparing to native ENF, zero the shared-node entries to represent cancellation, preserving nonshared entries and native contact/target action-reaction. A separate DERIVED restored one-sided total adds these cancelled contributions to the saved native-side sum. It must not be relabelled a newly exported native unmerged force.

| Mesh | Pressure quadrature N | Native merged-side N | Cancelled shared-node N | DERIVED restored N | Relative residual |
|---|---:|---:|---:|---:|---:|
{ft}

For fine mesh max native nodal-vector residual1.0515425162560543e-9N. Reference/deformed Fy integrals differ7.233061705136379e-9 relative. Actual deformed surface Jacobians and normals were evaluated separately; the solver uses NLGEOM OFF, so its reference geometry is the primary equivalent comparison. Free-body native reaction equilibrium is distinct from this contact-side internal resultant. Per-element paired action-reaction residuals are stored in NATIVE_FORCE_RECONCILIATION.csv. The graded trial's normalized full-body reaction imbalance is7.358064e-16. No global reaction total is asserted to equal contact force: the body also carries traction through its intact ligament.

The old10.04659708137N used lower-precision summation. Float64 accumulation of the same records gives10.04659714457N, a6.32e-8N accounting difference, far below the0.0914555N shared-DOF cancellation. No threshold was chosen to excuse that discrepancy. Conservative accounting explains it to3.36e-9 relative, inside the preserved5% force screen. This clears the force-definition discrepancy only. Spatial pressure remains rejected. Analytic constant/linear QUAD4 and rotated-vector tests independently verify the integration machinery.
''')
    regions=[r for r in s if r['comparison']=='middle_fine'];rt='\n'.join(f"| {r['region']} | {float(r['area_fraction'])*100:.5f}% | {float(r['fraction_of_total_squared_error'])*100:.5f}% | {float(r['relative_L1'])*100:.5f}% | {float(r['relative_L2'])*100:.5f}% | {float(r['relative_Linf'])*100:.5f}% |" for r in regions)
    report('CONTACT_EDGE_BEHAVIOUR_REPORT.md','Spatial-error localization and edge behavior',f'''
New diagnostic masks were recorded before evaluation: END |z|>.8mm, then FRONT x>-.1mm, BACK x<-.9mm, and INTERIOR remainder. They form a disjoint full-patch union. These bands diagnose geometry and cannot replace full-patch admission.

| Region | Area fraction | Squared-error share | L1 | L2 | Linf |
|---|---:|---:|---:|---:|---:|
{rt}

The edge bands contain80.8446% of middle-to-fine squared error. END alone contributes49.8682% on19.8758% of area. Contact faces are initially coincident across the entire fixed rectangular patch. Saved final Gauss samples are closed/sliding status2; the evidence does not establish a moving physical contact boundary. Pressure gradients and peak positions change with discretization.

Native pressure maximum occurs1.2113248654 axial cells from the end for all three uniform levels: physical distance605.662/302.831/201.887micrometres while dz500/250/166.667micrometres. This collapse is numerical boundary-layer evidence. Native p-KN*PENE is below9.82e-8 relative at the saved samples, consistent with negligible saved multiplier contribution and a penalty-dominated response. Shared front and constrained end/outer nodes have zero relative normal jump, whereas interior pressure requires small finite numerical overlap. The reconstructed profile therefore transitions and overshoots over mesh-dependent layers. This explains why similar maxima need not give coordinate-matched fields.

The hypothetical form p_h(d)=p_bulk f(d/h) illustrates how a shrinking layer can retain pointwise differences when h changes. It is a diagnostic explanation, not proof that a continuum contact singularity exists or that the frozen Linf requirement is impossible. No criterion is revised. Directly examining native samples avoids confusing interpolation-created overshoot with a measured pressure peak: native maxima are about7.80MPa; mapped Gauss-polynomial extrapolation can exceed them.

One justified axial grading trial refines the end layer4.89x at unchanged element count, but still gives full-patch L1=9.06018%,L2=19.62256%,Linf=71.35763% against the uniform fine mesh. This is a mesh-grading sensitivity comparison, not another consecutive level of the uniform series and not a completed graded convergence study. No second unplanned solve was launched.

Quality-error Pearson correlations0.27927/0.30562 for middle/fine underlying contact-face solids are modest and do not establish causation. All supported evaluated final Jacobians remain positive. High-aspect/wedge warnings are not dismissed. Three scientific figures and raw tables preserve full fields, profiles and correlation.
''')
    report('STABILIZATION_AND_CONDITIONING_AUDIT.md','Stabilization and conditioning evidence','''
Metadata records KEYOPT15=0, automatic stabilization may apply in the first load step. It is incorrect to claim stabilization was explicitly disabled. All saved closed detection points in the original3-mesh series have SDAMP=0 at the six saved substeps (NATIVE_STABILIZATION_SAMPLES.csv). This limits evidence to saved states. It does not prove no stabilization was used during unsaved nonlinear iterations.

Native ENG records were independently inspected for all24 mesh/substep combinations including the new graded case. Every available record has11 entries. The release261 binary schema identifies SENE as elastic strain energy and AENE as artificial hourglass energy; DENE is a different entry in the21-entry extension. These saved11-entry records have no separately identified DENE. NATIVE_ENERGY_SCHEMA_AUDIT.csv leaves DENE_J blank, not zero. Neither AENE nor contact work is silently converted to stabilization energy.

Historical maximum total work-energy residual2.3694665e-7 remains a useful total-energy check, not a separately measured damping-energy value. The new graded solve's ENG fields are archived, but a complete independent incremental external-work/contact-work audit was not repeated for that trial. Its total energy qualification is therefore conditional. Separate artificial stabilization dissipation remains BLOCKED until supported output/history or an independently justified bound is available. Supported future output must be planned explicitly; old binaries cannot supply absent entries.

Corrected MN-unit cases remove the huge numeric stiffness warning, but small force-reference warnings remain. Minimum pivots are0.377925467/0.152774659/0.09878005116 in the uniform cases and0.0909280956 in the graded case. They are dimensionful solver diagnostics, not condition numbers. No dimensionless conditioning improvement is established, no CNVTOL/MINREF/global setting changed.

Official schema: [ANSYS261 Results File Description](https://ansyshelp.ansys.com/public/Views/Secured/corp/v261/en/ans_prog/Hlp_P_INT1_2.html), ENG record11/21-entry layouts. Eligibility of contact stabilization and saved coefficients are interpreted with the release261 CONTA174 reference. Missing dissipation is preserved as a blocker.
''')
    warnrows='\n'.join(f"| {a['case']} | {a['native_error_count']} | {a['warning_message_count']} | {a['aspect_max']} | {a['converged_substeps']} |" for a in w)
    report('STAGE6C2_EXECUTION_AUDIT.md','Executed Stage6C2 diagnostic increment',f'''
Gate6A remains REJECTED. One new homogeneous native structural solve and one metadata-only MAPDL invocation completed. No capsule/G01, propagation, rupture, production CFD, MATLAB, cure or recovery operation was executed. Historical files and thresholds remain unchanged. The copied240-row registry is byte-identical to Stage6C, with four historical conditional capsule case IDs and zero capsule admission counts.

Environment: Python{env['python']}, NumPy{env['numpy']}, MAPDL2026R1. Native executable and launch options appear in each execution.json. Native headers identify an Academic Research license; successful startup/solve demonstrates availability for this invocation only, not future license entitlement. The preserved shared byte-range lock, active MATLAB/Fluent/ANSYS process check, >=8GB available RAM check,2CPU SMP,1024MB startup allocation and180s own-child timeout guard were used for both invocations. No user process was terminated and no license/global/network setting was changed. Exact RAM amount at launch was not separately persisted; the runner enforces its threshold.

Commands actually executed from SHC-Research (each starts `rtk proxy .venv\\Scripts\\python.exe`):

1. `multiphysics\\v20261116_06C2\\forensic.py`: historical hash verification, independent16-row reproduction, QUAD4 force integration and full-patch region diagnostics.
2. `multiphysics\\v20261116_06C2\\native_checks.py`: copied original fine DB/RST, read-only ETLIST/RLIST/CNCHECK and native *GET target IDs. No SOLVE. Copied RST unchanged. Raw native metadata commands/outputs in NATIVE_METADATA_PROBE.
3. `multiphysics\\v20261116_06C2\\edge_trial.py`: one planned nodal-z grading correction. PLAN.json and INPUT_MANIFEST.json were written before launch. New input SHA256 8c41d8ecdaab731bef97881691f085fefc52045cef2d4c7159a2ba45ce804de1.
4. `multiphysics\\v20261116_06C2\\diagnostics.py`: actual RST pressure/penetration/displacement/solid connectivity extraction, new deformed Jacobians and spatial comparisons.
5. `multiphysics\\v20261116_06C2\\energy_audit.py`: read-only ENG schema and native warnings for four mesh conditions,24 saved substeps.
6. `multiphysics\\v20261116_06C2\\prepare_portable.py`, `plot_diagnostics.py`, and `build_reports.py`: immutable source snapshots, three scientific plots,30-method tests and evidence-based reports. No native physics solve in these commands.

Both native invocations used exactly: `"C:/Program Files/ANSYS Inc/v261/ansys/bin/winx64/ANSYS261.exe" -b -smp -np 2 -m 1024 -j crack -i crack.inp -o solver.out` in their separate directories. NATIVE_METADATA_PROBE has status METADATA_ONLY_COMPLETED; the new graded solution is SOLVED_NOT_QUALIFIED. Six saved substeps converge to final time1.0; this is not pressure-field qualification.

| Native mesh condition | Errors | Warning records | Max aspect warning | Converged substeps |
|---|---:|---:|---:|---:|
{warnrows}

Warnings include SOLID185 wedges, high aspect ratios, shared front nodes, initially open pairs, small force-reference tolerance, intermediate-iteration penetration (middle/fine/graded), and CHECK/ESEL selection. Solver-suppressed repeated message markers are counted transparently; no warning was suppressed by this investigation. Native CINT/domain limitations from prior increments remain outside this compression diagnostic and unresolved for capsule fracture.

New graded maximum point penetration0.052906738nm vs original1.5625nm scientific limit; projection-gap residual1.76132e-18m; min evaluated scaled deformed Jacobian0.999656783; normalized full-body reaction imbalance7.35806e-16. Max aspect142.4 worsens relative to uniformfine91.7. Pressure failures remain. Historical scalar screens are not blanket model acceptance.

All generated files have execution/configuration provenance. Large native files omitted from the portable ZIP are indexed by exact path,size,SHA256; the new RST is included where package budget allows. No POSIX runtime was exercised; Windows clean-extraction replay is separately recorded. Regression success is software/numerical evidence, not experimental validation.
''')
    failures=[dict(id='PRESSURE_UNIFORM',status='REJECTED',reason='Full-patch L1=0.1273415320 L2=0.1748568425 Linf=0.5519863184; all>0.05',evidence='ORIGINAL_NORMS_REPRODUCED.csv'),dict(id='PRESSURE_GRADED',status='REJECTED',reason='Fine uniform vs one graded trial L1=0.0906018235 L2=0.1962255715 Linf=0.7135762765; no new convergence series',evidence='TARGETED_REFINEMENT_COMPARISON.csv'),dict(id='STABILIZATION_ENERGY',status='BLOCKED',reason='Native ENG11 entries lack separately identified DENE; saved SDAMP0 insufficient for unsaved-iteration history',evidence='NATIVE_ENERGY_SCHEMA_AUDIT.csv'),dict(id='ASPECT_WEDGE',status='CONDITIONAL',reason='New max aspect142.4; wedges; positive Jacobians do not clear pressure sensitivity',evidence='NATIVE_WARNING_AUDIT.json'),dict(id='PROJECTED_COORDS',status='CONDITIONAL',reason='Actual internal target projected coordinates not directly exported',evidence='NATIVE_CONTACT_PRESSURE_DEFINITION_AUDIT.md'),dict(id='CONDITIONING',status='BLOCKED',reason='No dimensionless condition estimate; native pivots dimensionful',evidence='STABILIZATION_AND_CONDITIONING_AUDIT.md'),dict(id='CAPSULE_PRODUCTION',status='BLOCKED',reason='Contact, heterogeneous fracture, intact ligament, rupture and topology gates not admitted',evidence='CORRECTED_240_CASE_REGISTRY.csv')]
    csvout('FAILURE_REGISTER.csv',failures)
    report('NEXT_EXECUTABLE_ACTIONS.md','Next permissible actions','''
First reproduce the package read-only, from SHC-Research:

```powershell
rtk proxy .venv\\Scripts\\python.exe multiphysics\\v20261116_06C2\\offline_verify.py --live-root .
```

This command checks package/source hashes, independently recomputes the original pressure norms, and rejects any unsupported Gate6A promotion. It starts no solver. For an extracted package, run `rtk proxy <python-with-numpy> offline_verify.py` from its root, without a live-root argument. The30-method suite is `rtk proxy <python> -m unittest discover -s . -p test_independent.py -v`.

Next scientific implementation step: in a fresh increment, derive and test an explicitly conservative contact-pressure trace and constrained-edge penalty-layer model using the saved native Gauss fields and shared-DOF accounting. Keep full-patch masks and all frozen limits. Document whether the observed mesh-cell-scale transition explains pointwise nonconvergence without asserting a physical singularity. Any proposed alternative Linf criterion requires explicit methodology review; do not retroactively use it for PASS.

Before any further native solve, create a new immutable plan for a genuinely nested, quality-controlled edge-refined mesh series (radial and axial changes designed together), preserve physical inputs and enforcement, quantify wedge/aspect changes, and request supported dissipation/work history output. The one cosine trial is not an accepted new baseline. Do not rerun it identically. A single additional mesh is not sufficient to claim convergence. Evaluate all original full-patch metrics and stop on failed quality or solve.

Exact projected-point coordinates and separate damping energy remain evidence tasks. Current absence must stay visible. Continue only homogeneous diagnosis. G01 ModeII/III contact, capsule fracture/rupture, Fluent, cure and recovery remain impermissible under current scientific gates. No process termination or global-setting change is authorized by this runbook.
''')
    claims=json.loads((HERE/'BASELINE_CLAIMS_RECHECK.json').read_text())
    with (HERE/'STAGE6C2_EXECUTION_AUDIT.md').open('a',encoding='utf-8') as out:
        out.write('\n## Baseline scope correction\n\nThe reported 0.057398 nm is the fine FKN=1 value. The middle FKN=1 maximum is 0.0574008861 nm. Across all six saved variants, the actual maximum is 0.1147762024 nm in the FKN=0.5 sensitivity run. All remain below 1.5625 nm. Native/reconstructed discrepancy 9.8852328e-18 m, tangential residual 3.9091465e-19 m, minimum scaled Jacobian 0.9970489217, maximum total work-energy residual 2.3694665e-7 and unit differences 1.9326103e-16 / 3.1472777e-16 were rechecked from hash-verified source fields/records. These aggregation checks do not provide missing native projected-point coordinates. See BASELINE_CLAIMS_RECHECK.json.\n\nThe original Stage6C 23-method suite was replayed read-only with Python -B and passed 23/23; its full output is HISTORICAL_STAGE6C_TEST_REPLAY.log. The separate new suite passed 30/30 (24 synthetic/analytic, six actual-data methods). No tests were excluded in these two suites. Earlier optimizer exclusions in other stages remain exclusions and are not included in these counts. The read-only replay writes logs only in the new increment.\n')
    report('README.md','Reproduction and provenance','''
The portable replay requires Python3.12 and NumPy. Full native field replay additionally uses the existing ansys-mapdl-reader,psutil,matplotlib environment. No new package dependency was installed. Snapshot source mapping records original local paths and package-relative equivalents. `offline_verify.py` uses safe package-relative paths and optional `--live-root` for original-workspace hashes. The raw new RST and all new native logs/decks are scientific evidence. Omitted DB/factorization files are indexed with actual paths,sizes,hashes; unavailable files are not recreated or represented as portable inputs.

Read-only replay: `rtk proxy <python> offline_verify.py`. Tests: `rtk proxy <python> -m unittest discover -s . -p test_independent.py -v`. Full original native extraction uses historical directory structure through `common.py` and scripts forensic.py/diagnostics.py/energy_audit.py; use those only in the original workspace or restore indexed originals. Offline replay does not require those large old binaries.

Do not rerun native launchers as verification: native_checks.py and edge_trial.py refuse existing attempt directories, and the resource guard blocks concurrent heavy applications. A genuinely new solve requires a new documented plan and unused attempt path. Hash manifests establish integrity, not physical validation. No experimental validation was performed. Gate6A REJECTED is preserved.
''')
    print('Generated reports, gate',admission['Gate_6A'],'source hashes',len(sources),'tests30; registry240 unchanged')
if __name__=='__main__':main()
