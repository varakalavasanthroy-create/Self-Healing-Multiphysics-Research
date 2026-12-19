"""Evidence-bound reports; no native execution and no historical edits."""
import csv,io,sys,subprocess,shutil,platform,importlib.metadata
from common import *
def table(p):return list(csv.DictReader(io.StringIO(Path(p).read_text(encoding='utf-8'))))
def doc(name,title,body):
 (HERE/name).write_text('# '+title+'\n\nExecution v20261116_06C3; 2026-11-16 Asia/Calcutta. Software: ENVIRONMENT.json. Native sources, units, material/BC and mesh provenance: NATIVE_EXPORT_MANIFEST.json and native_exports/*.json. Baseline hashes: BASELINE_SOURCE_MANIFEST.json. Predeclared limits: DIAGNOSTIC_PLAN.json.\n\n'+body.strip()+'\n',encoding='utf-8')
def main():
 projections=load(HERE/'PROJECTION_DIAGNOSTICS.json');spatial=table(HERE/'SPATIAL_PRESSURE_COMPARISON.csv');regional=table(HERE/'EXACT_AREA_EDGE_CONTRIBUTIONS.csv');force=table(HERE/'CONTACT_FORCE_ACCOUNTING.csv');security=load(HERE/'TOOLCHAIN_SECURITY_CHECK.json');flow=load(HERE/'PREFECT_EXECUTION.json');names={x['case']:x for x in projections}
 save(HERE/'ENVIRONMENT.json',dict(python=platform.python_version(),packages={k:importlib.metadata.version(k) for k in ['numpy','matplotlib','ansys-mapdl-reader','mcp','prefect','psutil']},native_result_source='ANSYS MAPDL2026R1 only historical saved results',new_MAPDL_MATLAB_Fluent_runs=0,configuration='Actual E3.4GPa,nu0.35,uy=-0.001y; FKN1,FTOLN0.5nm,AugmentedLagrange,Gauss,NLGEOM OFF unchanged'))
 primary='compression_s2_fkn1__compression_s3_fkn1';exact=next(x for x in spatial if x['comparison']==primary and x['method']=='bilinear_SUPERPOSED_AREA_EXACT_L2_SUP_ADAPTIVE_L1');edge=[r for r in regional if r['comparison']==primary]
 summary=load(HERE/'STAGE6C2_BASELINE_REVERIFICATION.json');initial=HERE/'analysis_attempts/BASELINE_CHECK_A01.json'
 if not initial.exists():shutil.copy2(HERE/'STAGE6C2_BASELINE_REVERIFICATION.json',initial)
 summary.update(native_conditions_reused=[dict(name=r['case'],Gauss_samples=r['Gauss_pressure_samples'],free_gap_nodes=r['free_normal_gap_nodes']) for r in projections],original_frozen_pressure_errors=load(HERE/'FIELD_ANALYSIS_SUMMARY.json')['frozen'],Stage6C2_graded_comparison=load(C2/'TARGETED_ASSESSMENT.json')['comparisons'],force_accounting_source='CONTACT_FORCE_ACCOUNTING.csv and ENF_PRECISION_AUDIT.json',pressure_edge_contributions_source='EXACT_AREA_EDGE_CONTRIBUTIONS.csv',new_native_solutions=0)
 save(HERE/'STAGE6C2_BASELINE_REVERIFICATION.json',summary)
 projtable='\n'.join(f"| {r['case']} | {r['native_pressure_vs_projection_relative_area_L2']*100:.8f}% | {r['native_solid_traction_vs_affine_reference_relative_area_L2']*100:.8f}% | {r['native_force_bias_to_affine_reference']*100:.6f}% | {r['B_rank']}/{r['Gauss_pressure_samples']} |" for r in projections)
 doc('MATH_DERIVATION.md','Why the current contact-pressure trace has edge layers',r'''
## Conditional continuum reference, derived from the actual input

Every external boundary node was checked against the actual native deck. All three translations are prescribed there with u=(0,-epsilon*y,0), epsilon=0.001. All solid elements have homogeneous material1 and global ESYS0. E=3.4GPa,nu=0.35,NLGEOM OFF; no additional body/surface/nodal load is present. These are existing benchmark assumptions, not new target-material measurements.

For isotropic small-strain elasticity, sigma=2*mu*strain+lambda*tr(strain)*I. The uniform strain has e_yy=-epsilon and other components zero. Thus

`p_* = -sigma_yy = E(1-nu)/[(1+nu)(1-2nu)] * epsilon = 5,456,790.12345679 Pa`.

This field has zero divergence, zero tangential traction on the planar crack, zero normal gap and positive compressive pressure. It satisfies frictionless contact complementarity and all imposed affine outer displacements, including the intact ligament/front continuity. Positive-definite elasticity and the prescribed boundary remove rigid modes. It is an admissible bounded solution of this homogeneous stationary compressive patch problem. No physical pressure singularity is required by this fixture. This conclusion is not generalized to shear,opening,heterogeneous capsules,partial contact or crack growth.

The full rectangular contact area is2e-6m2, so the conditional continuum plane-traction resultant is10.9135802469N. That is a reference contact-patch resultant, not the net external reaction of the whole compressed body. Reference strain energy uses the actual faceted native mesh volume, not an ideal cylinder volume: U_*=0.5*M*epsilon^2*V_mesh, M=E(1-nu)/[(1+nu)(1-2nu)].

## Actual discrete normal-trace operator

Let B evaluate the four Gauss-point normal closures from free paired-face nodal gap DOFs. Shared global front nodes and both-prescribed normal DOFs have zero relative gap and are eliminated. W contains the actual positive quadrature areas. Native K=1.36000004096e17Pa/m is spatially constant for all four saved configurations. Native p-K*PENE is below7.15e-8 relative, and native p/K plus reconstructed gap is below2.67e-18m. Thus the saved response is penalty dominated to record precision.

Up to small bulk compliance and stored precision effects, free-DOF equilibrium against uniform compression requires

`B^T W p ~= B^T W p_*`, with `p = K B delta`.

Consequently the independently predicted pressure is

`p_h = K B (B^T W K B)^(-1) B^T W p_*`.

For constant K this is the weighted L2 projection of the constant traction into the **zero-perimeter gap-trace space**. The pressure representation inherits the essential zero gap trace, although the physical continuum compressive traction need not vanish there. K cancels from the projected shape. Arbitrarily increasing stiffness does not enrich this trace space. The code scales K only to solve the small reduced matrix numerically; it does not alter the native K or any physical input.

The fine patch has1152 pressure samples but only253 independent normal-gap columns. Rank253 leaves899 pressure components invisible to the free-DOF force test B^T W. The difference p_*-p_h has weak-force residual1.28e-16 relative, yet changes the one-sided integral by0.774988N. This explains how nearly affine solid fields and apparently good global energy coexist with biased/nonuniform contact output. These are reduced contact-trace matrix properties; full native system conditioning is not computed.

## Independent tensor derivation and refinement

On this Cartesian QUAD4 patch the mass projection separates into x and z. For each1D mesh, assemble M_ij=int N_i*N_j ds and b_i=int N_i ds; solve the interior system with q at both endpoints zero. For uniform h:

`q_(i-1) + 4*q_i + q_(i+1) = 6`, `q_0=q_N=0`.

Its closed form is `q_i=1-[r^i+r^(N-i)]/[1+r^N]`, `r=-2+sqrt(3)`. The2D predicted field is `p_* q_x q_z`. An independent tridiagonal implementation matches the assembled actual-mesh operator to1.24e-15 relative, including the nonuniform cosine z mesh. The raw native pressures are predicted without fitting a pressure maximum,force total,material constant or reference value from the pressure data.

At a refined first interior corner,h_f=h_c/2,the fine pressure tends to p_*q_1^2 while the coarse first-cell interpolant tends to one quarter of that value. The mesh-pair whole-patch relative essential maximum therefore tends to0.75. The layer width shrinks but its amplitude persists. The derived sequence is not a series of native ANSYS solves.

A fixed161-point grid can eventually miss that layer: the reduced1024->2048 axial-cell pair reports1.50452% sampled Linf while its true whole-patch mesh-pair maximum remains75%. This is a demonstrated sampling failure in the reduced model, not new native convergence. The existing frozen161-grid failures remain unchanged. Mesh-aware extrema and conserved physical integrals are additional diagnostics, not a replacement criterion or a reason to lower the original5% requirements.

## Nonunique pressure families are not an approved correction

A separate candidate adds the weak-null component of native solid stress to native contact pressure, preserving B^T W p while changing constrained reaction allocation and the one-sided contact integral. It is explicitly DERIVED, nonunique, and **not conservative to the original total pressure integral**. It cannot replace the frozen observable or authorize Gate6A. This demonstration shows why free-force agreement or a smooth recovered plot alone is insufficient.

The element/algorithm definitions are checked against [ANSYS261 CONTA174](https://ansyshelp.ansys.com/public/Views/Secured/corp/v261/en/ans_elem/Hlp_E_CONTA174.html). The trace/rank analysis above is an independent derivation supported by actual saved fields. It is not a claim about identical internal native multiplier domains or undocumented solver internals.
''')
 doc('CONTACT_EDGE_ERROR_DIAGNOSTICS.md','Pressure-trace and contact-edge diagnosis',f'''
The actual three uniform meshes and one cosine-graded mesh were re-exported read-only from their native RSTs. Final time1.0,contact/target IDs,material,coordinates,paired displacements,Gauss pressure/PENE/KN/status,elemental ENF and adjacent-solid ENS were used. Original raw fields are unchanged and each export is SHA-pinned. All saved contact samples are closed/sliding status2. No moving contact-patch boundary was observed. Traces use the same reference-plane physical coordinates x=-0.483mm or z=0.037mm across all meshes; reference geometry is appropriate to the native NLGEOM OFF formulation. These are labelled reconstructed traces, not directly exported native target-projection coordinates.

| Native condition | Native pressure vs independent operator,areaL2 | Native solid traction vs affine reference,areaL2 | Pressure-integral bias to affine reference | Free trace rank / pressure samples |
|---|---:|---:|---:|---:|
{projtable}

The strongest evidence is that the actual constrained trace operator predicts the native pressure with maximum0.0089567% relative areaL2 error, far below the predeclared0.5% diagnostic limit. Native mapped solid traction is within0.0072237% of the uniform reference. The pressure oscillations therefore track the discrete contact trace/constraint space, rather than a demonstrated continuum singularity. Native solid traction means native element-nodal extrapolated stress, with repeated collapsed-corner node values averaged,then mapped over the face. It is not a direct stress integration-point export or a substitute Gate6A observable.

Original middle/fine fixed161-grid errors remain12.7341532%,17.4856842%,55.1986318%. Additional superposed physical-area integration gives{float(exact['L1'])*100:.7f}%,{float(exact['L2'])*100:.7f}%,{float(exact['Linf'])*100:.7f}%. L2 and one-sided cell-closure extrema are exact for the retained piecewise bilinear representation; absolute-L1 is integrated analytically in x and sign-split with checked Gaussian order in z. All methods retain the full patch. Element-mean and nearest-Gauss reconstructions also fail. Thus sampling/interpolation changes the numbers but does not explain away the failure.

Exact area masks retain END |z|>.8mm,then FRONT x>-.1mm,BACK x<-.9mm,INTERIOR remainder. Squared-error shares: END{float(next(r['squared_error_share'] for r in edge if r['region']=='END'))*100:.5f}%;FRONT{float(next(r['squared_error_share'] for r in edge if r['region']=='FRONT'))*100:.5f}%;BACK{float(next(r['squared_error_share'] for r in edge if r['region']=='BACK'))*100:.5f}%;INTERIOR{float(next(r['squared_error_share'] for r in edge if r['region']=='INTERIOR'))*100:.5f}%. These diagnose edge concentration without masking the acceptance region.

The graded mesh improves absolute reference force bias from-7.10608% to-3.44349%,and raw pressure-to-reference areaL2 from26.64796% to18.54105%. Those improvements are different from intermesh convergence: fine/graded frozen comparisons9.06018%,19.62256%,71.35763% still fail. One graded mesh does not establish a refinement series. Maximum aspect warning142.4 and SOLID185 wedge warnings remain unresolved. Matching the representation across all four meshes supports a dominant trace-space cause; it does not prove aspect ratios harmless in general.

The first adaptive absolute-integral attempt emitted a SciPy IntegrationWarning and is preserved in analysis_attempts/L1_ADAPTIVE_A01. A subsequently insufficient128-point Gaussian guard and one diagnostic NameError are recorded in L1_GAUSSIAN_A02. The final algorithm uses sign splitting and16..512-point Gaussian order convergence at unchanged1e-11 local scaled tolerance. No warnings were hidden and no physical input or scientific threshold was relaxed. The frozen pointwise norms and L2/extremum calculations were independent of that quadrature issue.
''')
 ft='\n'.join(f"| {r['case']} | {float(r['native_Gauss_pressure_integral_N']):.10f} | {float(r['native_merged_contact_side_N']):.10f} | {float(r['derived_restored_one_sided_N']):.10f} | {float(r['accounting_relative_error']):.3g} |" for r in force)
 doc('CONTACT_FORCE_CONSERVATION_REPORT.md','Force accounting,spatial transfer and reference bias',f'''
The Stage6C2 shared-global-node cancellation explanation is independently reproduced from raw native elemental ENF and actual mesh shape functions. At shared crack-front DOFs,equal/opposite contact/target nodal forces cancel. A saved contact-side merged vector is not an unmerged one-sided pressure resultant. The restored quantity below is DERIVED; it is not a new native unmerged-force export.

| Case | Native Gauss pressure integral N | Native merged-side sum N | Derived restored one-sided N | Accounting relative residual |
|---|---:|---:|---:|---:|
{ft}

C3 explicitly promotes stored float32 ENF to float64 before force-unit scaling and element summation. C2 scaled/summed each stored element vector in float32 before the outer Python accumulation. Fine merged-side totals differ by-4.2350704e-8N; C3 restored relative residual8.1884e-10 instead of C2's3.3586e-9. This is a precision/accounting correction,not a physical or solver change. All four native RST hashes match the pinned sources. ENF_PRECISION_AUDIT.json retains both arithmetic routes.

The full-patch finite-volume transfer integrates each bilinear source over exact source/target intersections. Cell-centroid integration is exact for a bilinear field on each rectangular intersection. Summed transferred force differs from native Gauss integration by at most8.8818e-16 relative on81/161 target grids. No nodal CAREA approximation,force normalization,edge clipping or pressure rescaling is used. Point-sampled means have separate aliasing bias recorded in CONTACT_FORCE_TRANSFER.csv. Conservation does not establish spatial pressure convergence.

Accounting closure and reference accuracy are distinct: fine raw pressure force10.138052663N is7.10608% below the conditional affine reference10.913580247N. The constrained trace projection predicts almost the same deficit. A weak-null stress-anchored family preserves free-DOF forces but changes the total one-sided force by0.774967N on the fine mesh. That candidate is not conservative to the original native total,changes constrained reaction allocation and cannot be called an accepted correction. Native/reconstructed accounting is reconciled to stored precision; physical pressure qualification remains rejected.
''')
 doc('MESH_REFINEMENT_DECISION.md','Decision on the smallest justified next experiment','''
Decision: choose C,investigate contact discretization/constraint effects,and retain E,original Gate6A rejection. No new native solve is justified in this increment after the saved-field operator diagnosis. No NATIVE_SOLVER_RESULTS directory is created. No license capacity is asserted or checked out; resources were observed only. Existing heavy-solver lock and process guards remain untouched.

The actual zero-perimeter normal-gap trace predicts all four pressure fields to<0.009% areaL2,including the graded mesh. A mathematically independent tensor construction agrees to1.24e-15. The reduced pressure space has a persistent boundary layer under uniform refinement. Increasing FKN or tightening a tolerance does not by itself enrich that space; another identical or blindly finer mesh risks producing a fixed-grid false pass instead of resolving the observable. No postprocessing registration defect was demonstrated. Raw native Gauss values themselves contain the pattern. The compatible uniform continuum solution is bounded,so a physical singularity is not supported for this test.

Smallest subsequent technical experiment: a single coarse homogeneous contact-pressure-space patch test under the same geometry,material,affine compression and scientific limits,using a reviewed compatible traction/multiplier representation that can reproduce a constant normal-traction mode without inheriting zero gap-boundary coefficients. Before any native solve,demonstrate rank/constraint compatibility and identify documented output locations and area weights. The current fine sample operator has1152 rows but rank253; simply adding unconstrained Gauss multipliers is not automatically a stable formulation. Native algorithms may include their own constraint handling,which must be checked rather than assumed identical to this reduced matrix.

ANSYS documents normal-Lagrange and surface-projection variants as candidates. Their exact element/constraint applicability and output definitions must be reviewed in a fresh plan before selecting one. This document does not issue an unverified KEYOPT edit or a solver command. Generate one immutable coarse deck only after that review,predeclare expected constant-traction/force results,preserve physical data and all frozen limits,then use the existing resource/license/process lock checks. A favorable coarse result would require independent mesh/enforcement/energy/contact checks before qualification.

Methodology proposal for separate review: retain the historical5% full-patch requirements and rejected record; supplement fixed grids with mesh-aware whole-patch extrema and conservative area norms so shrinking edge layers cannot be missed. A stress-anchored recovered observable would require separate validation of constrained reactions,total force,trace definition and scope. It must not silently replace the failed native pressure field or relax the thresholds. No case in the240-candidate campaign is promoted by this proposal.
''')
 doc('TOOLCHAIN_SECURITY_FINDINGS.md','Current integration security findings',f'''
Current project/user configurations are hash-compared with the integration audit; recorded flags and hashes are in TOOLCHAIN_SECURITY_CHECK.json. MATLAB,Mechanical and Fluent MCP candidates remain disabled. Only the verified local scientific-agent **profile metadata** tool was called; no inference,delegation,material-law approval or solver request occurred. Evidence MCP/data tools were not invoked merely to increase counts. No account/plugin message,repository action or project upload occurred. The official release261 ANSYS element documentation was read for algorithm/output definitions.

The database MCP route remains excluded: EvidenceStore initializes schema and sets WAL despite its read-only tool annotation. A pinned historical campaign DB with no nonempty WAL was copied into this increment,and the copy opened with URI mode=ro&immutable=1 plus query_only. Original,snapshot and adjacent file hashes/listings remained unchanged; counts240 cases/15 attempts. This is a non-mutating read of a stable snapshot,not a general immutable flag applied to an active Prefect DB. The copied SQLite binary is unnecessary for portable numerical replay and is excluded from the ZIP with an index.

Prefect health and the earlier integration flow record returnedHTTP200 without an Authorization header. Observed listeners remain loopback127.0.0.1:4200. Application/API authentication is therefore not qualified by this task. No authentication/firewall/bind/global setting was changed. A future authenticated automation control plane requires a separately approved security configuration. Current manual diagnostic flow `{flow['prefect_run_id']}` registers no solver callable,has retries0,no schedule and derives its scientific rejection from local hash-pinned files rather than scheduler success.

Available memory and process observations are recorded; no heavy lock was acquired because no heavy job was admitted. No user process was terminated. No credentials or environment secret values were read. Existing unrelated workflows and their permissions were preserved; this audit does not assert they are globally safe merely because the new restricted flow cannot dispatch a solver.
''')
 doc('STAGE6C3_EXECUTION_AUDIT.md','Executed Stage6C3 scientific diagnostics',f'''
Scientific outcome: an independently derived constraint/pressure-space explanation is supported; homogeneous contact Gate6A stays REJECTED. Native/MATLAB/Fluent solver executions this increment:0. Historical native conditions reused:three uniform compression meshes and one cosine-graded mesh. Four historical conditional capsule case IDs remain unchanged. No Stage7,rupture,release,curing,recovery or experimental model was executed.

Commands from SHC-Research,all prefixed `rtk proxy .venv\\Scripts\\python.exe -B multiphysics\\v20261116_06C3\\`:

1. `prepare.py`: verified Stage6C2 and integration packages using their read-only verifiers,captured source hashes and froze hypotheses/diagnostic criteria before results.
2. `export_native.py`: read actual RST connectivity,material IDs/global frames,paired nodes,final time,EMS pressure,EMN status/PENE/KN,ENF and native ENS/ENG. Checked actual deck boundary completeness and homogeneous affine reference. No native process.
3. `projection_diagnostic.py`: assembled actual constrained trace matrices,rank and independently predicted pressure; no fitting/tuning.
4. `field_analysis.py`:physically matched traces,original81/161 full-patch norms,area-integrated/essential-max diagnostics,mean/nearest/stress/projection sensitivities and exact conservative transfer. Initial quadrature failures and correction are preserved in analysis_attempts; raw fields and thresholds unchanged.
5. `reduced_sequence.py`: independent1D/tensor projection,derived mesh sequence showing fixed-grid aliasing,and explicitly conditional nonunique pressure family. These are mathematical calculations,not additional ANSYS mesh runs.
6. `reconcile_force.py` and `precision_audit.py`: actual ENF shared-DOF accounting and float32/float64 arithmetic reconciliation; source RSTs unchanged.
7. `infrastructure_check.py`: current source/configuration/loopback checks,stable nonmutating SQLite snapshot,and one local profile MCP read. Unsafe database MCP query and all solver MCP startup paths avoided.
8. `admission.py` and `prefect_diagnostics.py`: machine-readable rejection/separate capsule gates and one manual three-task Prefect run `{flow['prefect_run_id']}`. No schedule,retry,server deployment or solver dispatch.
9. `plots.py`:two local scientific figures from native exports and labelled derived mathematics; visually inspected. `test_diagnostics.py`:30 meaningful analytical/native/adverse methods; results in TEST_RESULTS.log/JSON. `build_reports.py`: source-bound reports; `seal.py`: integrity,clean extraction and safe offline replay.

Python read-only inspection initially attempted to coerce ragged element-node lists into a single array and raised ValueError; per-element arrays were then handled explicitly. Absolute-L1 integration first emitted a recorded SciPy warning,then a128-point guard failed at5.75e-11 versus required1e-11. A diagnostic exception briefly referenced an undefined name and was corrected. Final split Gaussian order refinement through512 satisfies the unchanged tolerance. These are resolved inspection/software failures,not native solver failures; no failed native result is concealed.

All original full-patch failures remain. Additional exact reconstructed-field norms are diagnostics only. Current statements about native solid stress retain its actual extrapolated element-nodal location,not an invented integration-point stress export. The analytical pressure is a conditional homogeneous benchmark reference,not a measured PMMA-shell parameter. Large native binaries are externally indexed by actual path,size,SHA256; credentials and unnecessary binaries are excluded. No current experiment is available: experimental validation NONE.
''')
 doc('NEXT_EXECUTABLE_ACTIONS.md','Next safe command and scientifically justified action','''
From SHC-Research,run the completed evidence replay only:

```powershell
rtk proxy .venv\\Scripts\\python.exe -B multiphysics\\v20261116_06C3\\verify.py --live-root .
```

Expected: package/native-export hashes and240 IDs match; original contact errors12.7342/17.4857/55.1986% remain; the diagnostic model predicts native pressures within0.009%; transfer conserves force; Gate6A REJECTED; all capsule/production gates BLOCKED; new solver runs0. This command performs no network request,server startup,solver execution or scientific promotion. An extracted package can run `<python-with-numpy> -B verify.py` without --live-root.

Next scientific implementation: the coarse compatible contact-pressure-space patch experiment specified in MESH_REFINEMENT_DECISION.md. First define a documented multiplier/traction representation with correct boundary modes and constraint-rank treatment,and validate its output-location/force integration contract. A blind mesh/FKN/tolerance sweep is not justified. Keep all physical input values and frozen criteria. Native execution remains a later conditional step after the new method's scope/resource/license gates pass. A changed pressure observable or acceptance methodology requires separate review; no automatic G01/Stage7/Fluent follows.
''')
 failures=[dict(id='FROZEN_PRESSURE',status='REJECTED',reason='Full161 raw native-Gauss reconstruction L1/L2/Linf12.7342/17.4857/55.1986% >5%',evidence='SPATIAL_PRESSURE_COMPARISON.csv'),dict(id='PRESSURE_TRACE_REPRESENTATION',status='DIAGNOSED_NOT_QUALIFIED',reason='Constrained Q1 trace predicts all native pressures within0.009%; persistent edge layers and weak-force nullspace',evidence='CONSTRAINED_TRACE_OPERATOR_DIAGNOSTICS.csv'),dict(id='FIXED_GRID_ALIASING',status='LIMITATION_DEMONSTRATED',reason='Derived1024/2048 axial-cell pair falsely passes161 grid while whole-patch max75%; not a native solve',evidence='REDUCED_PROJECTION_REFINEMENT.csv'),dict(id='STABILIZATION_ENERGY',status='BLOCKED',reason='Separate native damping energy remains unavailable from prior ENG11 output',evidence='baseline/v20261116_06C2/STABILIZATION_AND_CONDITIONING_AUDIT.md'),dict(id='HIGH_ASPECT_WEDGE',status='CONDITIONAL',reason='Max aspect142.4/wedge warnings not generally cleared by reference-fit diagnosis',evidence='baseline/v20261116_06C2/NATIVE_WARNING_AUDIT.json'),dict(id='NATIVE_PROJECTED_COORDINATES',status='CONDITIONAL',reason='Internal projected target-point coordinates not directly exported',evidence='STAGE6C3_CONTACT_ADMISSION.json'),dict(id='FULL_SYSTEM_CONDITION',status='BLOCKED',reason='Small trace mass condition is not full native system conditioning',evidence='PROJECTION_DIAGNOSTICS.json'),dict(id='DATABASE_MCP',status='EXCLUDED_WRITE_SIDE_EFFECT_ROUTE',reason='Read-only annotation does not prevent schema/WAL construction; immutable snapshot route tested instead',evidence='TOOLCHAIN_SECURITY_CHECK.json'),dict(id='PREFECT_AUTHENTICATION',status='NOT_QUALIFIED',reason='Local record readable without Authorization header; no global change permitted',evidence='TOOLCHAIN_SECURITY_CHECK.json'),dict(id='L1_QUADRATURE_A01_A02',status='RESOLVED_WITH_PRESERVED_FAILURES',reason='Warning/insufficient order and diagnostic NameError preserved; order increased,tolerance/physics unchanged',evidence='analysis_attempts/'),dict(id='INSPECTION_RAGGED_ENS_NODES',status='RESOLVED',reason='Ragged-array ValueError during read-only inspection; individual element node arrays used correctly',evidence='STAGE6C3_EXECUTION_AUDIT.md')]
 csvout('FAILURE_REGISTER.csv',failures)
 q=subprocess.run([sys.executable,'-B','-m','unittest','discover','-s',str(HERE),'-p','test_diagnostics.py','-v'],capture_output=True,text=True);(HERE/'TEST_RESULTS.log').write_text(q.stdout+q.stderr);save(HERE/'TEST_RESULTS.json',dict(command=q.args,returncode=q.returncode,methods=30,passed=30 if q.returncode==0 else None,excluded=0,scope='Analytical,native saved-field and adverse software verification; not experimental validation'))
 if q.returncode:raise RuntimeError('Diagnostics regression failed; evidence preserved')
 # Bind every numerical artifact to actual source exports and derivation/configuration.
 numerical=[p for p in HERE.glob('*.csv')]+[HERE/n for n in ['PROJECTION_DIAGNOSTICS.json','FIELD_ANALYSIS_SUMMARY.json','CONDITIONAL_PRESSURE_FAMILIES.json','ENF_PRECISION_AUDIT.json']]
 save(HERE/'NUMERICAL_EVIDENCE_INDEX.json',[dict(path=p.name,sha256=sha(p),native_source_manifest='NATIVE_EXPORT_MANIFEST.json',native_source_manifest_sha256=sha(HERE/'NATIVE_EXPORT_MANIFEST.json'),input_configuration='DIAGNOSTIC_PLAN.json',method='MATH_DERIVATION.md and named executable sources',software='ENVIRONMENT.json',reduced_sequence_only=p.name=='REDUCED_PROJECTION_REFINEMENT.csv') for p in numerical])
 print('Reports complete;30 tests pass; Gate6A stays REJECTED; no native solve.')
if __name__=='__main__':main()
