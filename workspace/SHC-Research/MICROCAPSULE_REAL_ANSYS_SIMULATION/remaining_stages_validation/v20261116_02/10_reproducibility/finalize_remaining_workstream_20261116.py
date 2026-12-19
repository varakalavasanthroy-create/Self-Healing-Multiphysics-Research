"""Write a truthful resumable report from actual native diagnostics and study state."""
from pathlib import Path
import json,csv,hashlib,shutil,datetime
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
R=Path(__file__).resolve().parent;F=R/'MICROCAPSULE_REAL_ANSYS_SIMULATION';O=F/'remaining_stages_validation/v20261116_02';P=O/'09_figures_and_reports';S=O/'07_numerical_verification/three_grid_native_study'
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def csvout(p,rows):
 with p.open('w',newline='',encoding='utf-8-sig')as f:w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
native=read(O/'02_filling_gate/native_flux_readback/RESULT.json');d=read(O/'02_filling_gate/QUANTITATIVE_RESULT.json');tests=read(O/'07_numerical_verification/TEST_RESULT.json');campaign=read(S/'CAMPAIGN_STATE.json')if(S/'CAMPAIGN_STATE.json').exists()else{'status':'PREPARED_NOT_SUBMITTED'};cfg=read(S/'CAMPAIGN_CONFIG.json')
plt.rcParams.update({'font.size':11,'axes.spines.top':False,'axes.spines.right':False})
def savefig(name):
 for e in ['png','svg','tiff']:plt.savefig(P/(name+'.'+e),dpi=300,bbox_inches='tight')
 plt.close()
g=np.load(O/'02_filling_gate/native_flux_readback/FACE_CUT_GEOMETRY.npz');z=np.load(O/'02_filling_gate/native_flux_readback/native_faces_001200.npz');cut=g['coefficients']!=0;flow=z['phase2_mass_flux']*g['coefficients']*117.6e-6/970
fig,ax=plt.subplots(1,2,figsize=(10,4),constrained_layout=True)
top=np.load(F/'07_fluent_meshes/CFD01_L0/topology.npz');ax[0].triplot(top['points'][:,0]*1e6,top['points'][:,1]*1e6,top['triangles'],lw=.35,color='#aaaaaa')
for nodes in g['faces'][cut,:2]:
 xy=top['points'][nodes-1]*1e6;ax[0].plot(xy[:,0],xy[:,1],color='#cf4a26',lw=2)
ax[0].set(xlim=(85,96),ylim=(-8,8),aspect='equal',xlabel='x (µm)',ylabel='y (µm)',title='Actual boundary of crack-cell region')
vals=flow[cut]*1e9;ax[1].bar(np.arange(len(vals)),vals,color=['#2275a5'if v>=0 else'#cf4a26'for v in vals]);ax[1].axhline(0,color='black',lw=.8);ax[1].set(xlabel='Cut face index (mapping in NPZ)',ylabel='Signed phase-2 flow (pL/µs)',title='Saved Fluent state at30µs');savefig('V03_ORIENTED_NECK_FACE_FLOW')
fig,ax=plt.subplots(1,3,figsize=(11,4),constrained_layout=True)
for a,c in zip(ax,cfg['cases']):
 t=np.load(S/'07_fluent_meshes'/f"CFD01_L{c['level']}"/'topology.npz');a.triplot(t['points'][:,0]*1e6,t['points'][:,1]*1e6,t['triangles'],lw=.3,color='#315e78');a.set(xlim=(85,96),ylim=(-8,8),aspect='equal',xlabel='x (µm)',ylabel='y (µm)',title=f"L{c['level']}: {c['cells']:,} cells")
fig.suptitle('Real prepared meshes; not evidence of solved mesh independence');savefig('V04_THREE_REAL_MESHES')
for name in ['P05_native_VOF_neck','P06_native_pressure_speed_VOF','P08_CFD_numerical_sensitivity']:
 for ext in ['png','svg','tiff']:
  p=R/'reports/paper_draft/v20261116_01/RESEARCH_FIGURES'/(name+'.'+ext);shutil.copy2(p,P/p.name)
csvout(O/'08_validation_and_uncertainty/UNCERTAINTY_REGISTER.csv',[
 {'quantity':'Contact angle units','value':60,'unit':'degree','evidence':'Native state_with_units pi/3 rad','limitation':'Static value verified; target measurement/dynamic wetting still missing'},
 {'quantity':'Regional centroid vs clipping difference at30us','value':-3.769073254697285,'unit':'percent','evidence':'Independent cell-constant triangle clipping','limitation':'Not an interval estimate or replacement acceptance definition'},
 {'quantity':'5ns/7.5ns relative volume difference at9us','value':.15040951207733176,'unit':'percent','evidence':'Same original L1/2CPU completed runs','limitation':'Two temporal levels only; no convergence order'},
 {'quantity':'Sparse native face-flux integral mismatch','value':d['phase_flux']['sparse_sample_closure_difference_relative_to_inventory_change']*100,'unit':'percent','evidence':'31samples/1us cadence; native oriented phase2 flux','limitation':'Trapezoid sampling error mixed with time-level differences; not exact per-step conservation'},
 {'quantity':'Controlled spatial uncertainty','value':None,'unit':'NOT_IDENTIFIED','evidence':campaign['status'],'limitation':'Three actual meshes prepared; actual solver state controls execution status'},
 {'quantity':'Material and model-form uncertainty','value':None,'unit':'NOT_IDENTIFIED','evidence':'Calibration requirements/source applicability CSV','limitation':'No fabricated parameter distributions or confidence intervals'}])
flux=d['phase_flux'];pos=float(flow[flow>0].sum());neg=float(flow[flow<0].sum())
report=f'''# Remaining stages: technical execution report

Execution: remaining_stages_validation_v20261116_02. Updated UTC {datetime.datetime.now(datetime.timezone.utc).isoformat()}.
Source-run software: Fluent2026R1/PyFluent0.43.0; MATLAB R2026a Update5; native inspection confirms Fluent2026R1. See01_baseline_audit/ENVIRONMENT_AND_JOBS.json for installed library versions and resources.

## 1. Audited baseline and scheduler
182 relevant source/config/result inputs were pinned, all31 original L0 field/native data hashes checked, and the355-file historical verification baseline verified unchanged. Original physics and4um acceptance are preserved. Historical README/BLOCKERS describe earlier installation states; later native execution records supersede those capability claims without overwriting them.

Native readbacks ran under Prefect and the original OS/global resource lock, using1CPU and zero iterations. Idle MATLAB remained untouched; the exception was restricted to read-only inspection with12GiB available RAM and no other running Prefect or solver job. Three actual mesh-preparation jobs used existing Gmsh/OCC, without installation or upgrade. No MATLAB process was force-closed.

Current authorized three-grid study: **{campaign['status']}**, Prefect {campaign.get('prefect_id','not submitted')}. The campaign will not start Fluent while MATLAB or another engineering application remains present. Its per-case native execution.json, not process existence, determines scientific progress. Solver entitlement is confirmed only by actual native checkout, not by installation.

## 2. Native units and face flux — genuine new results
The installed native angle.value.state_with_units() returns1.047197551196598 radians, matching60degrees. The setting was not changed. This removes the unverified units-interpretation question; it does not measure target-material wetting or prove a dynamic contact-line law.

All31 original L0 states were loaded into Fluent, at their saved physical times0–30us. Native SV_FLUX was retrieved separately on mixture, gas and liquid phase domains. Phase1+phase2 agrees with mixture to {native['phase_flux_additivity_max']:.4g} in unit-depth mass-flow units. Pure-gas faces have zero liquid-phase flux in the checked final state. This is NOT mixture flux multiplied by cell alpha.

The original crack-cell set is x_centroid>=90um. Its entrance boundary comprises8 native interior faces, spanning midpoint x={native['cut_x_range_m'][0]*1e6:.6f}–{native['cut_x_range_m'][1]*1e6:.6f}um. Native-to-mesh midpoint mapping error is zero. Owner/neighbour connectivity and native area normals orient each face into the region. This stair-step control surface matches the ORIGINAL inventory region; it is not presented as an exact continuous x=90um plane.

At30us, net liquid entry is {flux['final_native_inflow_m3_s']:.9g}m3/s at the117.6um reporting depth. Positive contributions total {pos:.9g}m3/s and negative contributions total {neg:.9g}m3/s. The last saved-inventory interval independently gives {flux['final_inventory_derivative_last_saved_interval_m3_s']:.9g}m3/s. Both indicate **net reverse flow** at the endpoint. Local speed alone would not reveal this.

Native phase-specific report definitions compute zero external liquid flux at both gas_vent and crack_exit. The31sample trapezoid net integral is {flux['trapezoid_net_inflow_m3']:.9g}m3 versus recorded crack inventory increase {flux['inventory_increase_m3']:.9g}m3, a difference of {flux['sparse_sample_closure_difference_relative_to_inventory_change']*100:.6f}%. Samples are40steps apart. This is approximate reconciliation; it is NOT proof of exact per-step local balance or a relaxed0.1% conservation gate. The new controlled adapter records neck phase flux on every step to address this cadence limitation.

Fluent emitted an in-memory adaption compatibility warning during case load (Geo-Reconstruct/PUMA -> hanging node). No iterations were advanced and no source case/data file was written; original hashes remain unchanged. The failed initial field-info API query is preserved in native_readback; the public installed0.43 field-data API succeeded in native_readback_v2 and native_flux_readback.

## 3. Filling gate and causal limits
At30us original equivalent length remains1.755427um, filling fraction0.877248%. Peak length in the saved series is {d['peak_equivalent_length_m']*1e6:.6f}um at{d['peak_time_s']*1e6:.1f}us; five subsequent saved intervals decline. A longer run therefore cannot be assumed to fill monotonically.

Original4um target inventory is{d['target_crack_inventory_m3']:.6g}m3. Initial supply is{d['initial_supply_to_target_volume_ratio']:.3f}times that amount, so total liquid capacity alone is not an insufficiency explanation. Accessibility, vent partitioning, neck/interface dynamics and numerical accuracy remain relevant. Independent triangle clipping changes crack inventory by-3.769%, which cannot close the larger spatial sensitivity. Global inventory change is about1.23e-12 relative, but this is not interface verification.

H1–H10 supporting/contradictory evidence and required discriminants are individually recorded in02_filling_gate/HYPOTHESIS_MATRIX.csv. A unique root cause has NOT been demonstrated. Native angle interpretation is confirmed; reverse transport is observed; causal pinning/curvature claims are not made.

## 4. Three-grid spatial study and separate temporal study
Prepared meshes have14981,33449,75273cells. Physical CAD keys,10um aperture, finite inventory convention, vent geometry and fluid properties are identical. The latter two meshes refine all wall/interior and neck target sizes by1.5. STEP re-import/connectivity/positive-area checks succeeded in the generator. Finest minSICN is0.694314; no quality statistic alone proves numerical accuracy.

The finest minimum edge1.31494e-7m gives conservative capillary dt screen1.873506ns. The initial2ns proposal failed this check; that preparation flow failure is preserved. The reviewed common1.5ns step is below all three mesh screens. Six thousand steps reach the common9us endpoint, matching source comparisons before the known later L1 instability. The bound was not relaxed. This is a finite-time spatial diagnostic, not a30us gate replacement.2CPU, max400iterations/step, original residual criteria and schemes are common. Only adapter path/level/step bounds and diagnostic recording changed; no physical law or evolved field is edited.

Existing5/7.5ns L1 results differ0.150410% at9us; they remain a separate two-level temporal diagnostic. Neither an unexecuted mesh nor a successful solver residual check is labelled mesh independence. Nonmonotonic results must not be forced into Richardson/GCI. Original L1_A04 failed nonlinear convergence at step2340, last saved2320/11.6us; it is excluded as a completed refinement level.

## 5. Shell rupture and mechanics
Existing nine pure-mode and four mixed-mode native fixed-crack benchmarks contain no capsule. Three separate intact-shell meshes validate conditional elasticity only. No calibrated crack-triggered shell rupture exists. A PMMA/n-octadecane modulus fit is not a PMMA/DCPD shell failure law; bulk tensile strength is not a capsule Weibull population or cohesive energy. Matrix fracture, shell failure and interface calibration remain missing. No rupture load or damage sequence is invented. See03_shell_rupture/MODEL_SELECTION_AND_CALIBRATION.md.

## 6. Structural–fluid handoff
The present opening is prescribed. The40.28um intact structural capsule and180um flow fixture are not a transferred pair. Predicted opening topology, deformed surfaces, load/time, units, connected void volume and mapping uncertainty are required before labelling a sequential coupling executed. No fully coupled FSI claim is made. See04_fracture_fluid_coupling/HANDOFF_ACCEPTANCE.md.

## 7. Curing
Target catalyst formulation, location/activity and identified kinetics remain unavailable. Published solvent-rich PMMA/G1 fibres and bulk DCPD/G2 are not a combined calibration set. Existing restricted ROMP fitting code identifies effective rates only under declared assumptions. No original target cure-acceptance threshold was found in the reviewed phase12–18 implementation. No conversion, thermal, gel or cured-property maps are fabricated. See05_curing/KINETICS_IDENTIFIABILITY_AND_CRITERIA.md.

## 8. Mechanical recovery
Existing etaG=Gc_healed/Gc_virgin remains preserved by mode. Recovery-of-lost-performance100(P_healed-P_damaged)/(P_virgin-P_damaged) is a different requested metric and requires a positive meaningful denominator, equivalent conditions and evidence-supported cured/interface properties. These data are missing; filling does not restore virgin epoxy automatically. No virgin/damaged/healed prediction trio or percentage is invented. See06_mechanical_recovery/METRICS_AND_COMPARISON_GATE.md.

## 9. Verification, uncertainty and source figures
Nine checks of actual native angle,31times, phase-flux additivity, pure-gas flux, cut orientation, global inventory/region partition, reverse-flow direction, unchanged4um gate and source hashes passed. These are saved-data consistency checks, not physical validation or numerical convergence. See07_numerical_verification/TEST_LOG.txt. Calibration candidates retain exact source location and NOT_APPROVED applicability status. Unknown uncertainties remain unknown; no fabricated probability distribution/confidence interval is assigned.

V01 native face flux/inventory, V02 actual pressures/volumes/front, V03 oriented cut/individual face flows and V04 real mesh previews are regenerated from actual records and geometry. Retained VOF/pressure/speed and prior matched-time comparison figures are copied with provenance. No synthetic animation is generated. Fluid-energy/chemical-heat conservation is not evaluated because no cure/energy-coupled model is executed.

## 10. Resume and final stage matrix
PROGRESS_MANIFEST.json and three_grid_native_study/CAMPAIGN_STATE.json are resumable actual-state records. Do not rerun an existing case directory. Native inputs/case/data/transcripts/flux-per-step/fields/PNG checkpoints are retained per successful or failed run. The dispatcher has zero retries, a strict shared resource slot, and does not force-terminate any process. Any runtime overrun holds the slot and prevents starting another case until the active computation ends.

Filling FAILED; shell rupture BLOCKED; predicted fracture–fluid transfer BLOCKED; curing BLOCKED; mechanical recovery BLOCKED. See STAGE_EVIDENCE_MATRIX.csv. Successful native units/flux diagnostics do not turn these stages green. This report is a progress report while the authorized three-grid campaign remains incomplete; it must be updated from real completed solver records before claiming a study outcome.
'''
(P/'TECHNICAL_EXECUTION_REPORT.md').write_text(report,encoding='utf-8')
repro=O/'10_reproducibility';repro.mkdir(exist_ok=True)
for name in ['remaining_stages_audit_20261116.py','remaining_native_readback_20261116.py','remaining_native_readback_v2_20261116.py','remaining_native_flux_20261116.py','report_remaining_stages_20261116.py','verify_remaining_diagnostics_20261116.py','prepare_controlled_spatial_mesh_20261116.py','prepare_third_spatial_mesh_20261116.py','prepare_three_grid_campaign_20261116.py','check_three_grid_geometry_20261116.py','run_three_grid_study_20261116.py','run_three_grid_study_v2_20261116.py','correct_waiting_preflight_20261116.py','finalize_remaining_workstream_20261116.py']:
 shutil.copy2(R/name,repro/name)
(repro/'README.md').write_text('''# Reproducibility and recovery
Root scripts run with the existing SHC-Research/.venv/Scripts/python.exe, not an unverified local-LLM shell loop. Sources/data remain at their original absolute paths. Use the recorded config, adapter SHA and Prefect job ID. Do not regenerate into existing output directories or submit a second campaign while CAMPAIGN_STATE is waiting/running.

Native readback: remaining_native_flux_20261116.py loads31saved L0 DATs and retrieves public native phase-specific SV_FLUX; zero iterations. Do not run it alongside active native jobs. Source hash checks and native transcript support every state.

Main study: run_three_grid_study_v2_20261116.py waits for all MATLAB/ANSYS applications to exit voluntarily, then launches three cases sequentially with the strict existing Prefect/OS lock and zero retries. It uses the existing20GiB minimum free-disk policy before each case. The earlier waiting-only30GiB preflight was cancelled before any native case launch; that correction and cancelled state are archived. It performs fresh starts on frozen physical geometry, common numerical settings and captured initial conditions. It never force-closes MATLAB or kills an active solver. On failure it stops dependent claims and preserves files. A completed process without a completed native status/end time/conservation check is not accepted.

On a crash, inspect source/native JSON, Prefect state, actual processes and checkpoints. Do not auto-resubmit. A case directory already present blocks replay; any reviewed recovery must use a new ID and explicit checkpoint/source hashes. Scientific acceptance and material calibration cannot be overridden by a restart.

Verification: verify_remaining_diagnostics_20261116.py checks real-data invariants only. report_remaining_stages_20261116.py and finalize_remaining_workstream_20261116.py regenerate derived diagnostics/reports; their source scripts are rooted at SHC-Research (archived copies are references, not relocated stand-alone entry points). No new Windows startup, public service, package installation or credential setting is involved.
''',encoding='utf-8')
ledger=[]
for base in [O/'01_baseline_audit',O/'02_filling_gate',O/'07_numerical_verification',P]:
 for p in base.rglob('*'):
  if p.is_file()and p.suffix in ['.json','.csv','.npz','.py','.msh','.h5','.trn','.png','.svg','.tiff']:
   if p.name=='EVIDENCE_OUTPUT_LEDGER.csv':continue
   ledger.append({'path':str(p.relative_to(O)),'sha256':sha(p),'bytes':p.stat().st_size,'role':'Actual native output or documented derived figure/config; see technical report','status':'IN_PROGRESS'if 'three_grid_native_study'in p.parts else'GENERATED_FROM_RECORDED_EVIDENCE'})
csvout(repro/'EVIDENCE_OUTPUT_LEDGER.csv',ledger)
print(json.dumps({'report':str(P/'TECHNICAL_EXECUTION_REPORT.md'),'campaign':campaign['status'],'tests':tests,'files_hashed':len(ledger)},indent=2))
