"""Source-backed remaining-stage assessment and numerical diagnostics; no invented states."""
from pathlib import Path
import json,csv,hashlib,datetime,shutil,math
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
R=Path(__file__).resolve().parent;F=R/'MICROCAPSULE_REAL_ANSYS_SIMULATION';O=F/'remaining_stages_validation/v20261116_02';FIG=O/'09_figures_and_reports'
def read(p):return json.loads(p.read_text())
def save(p,d):p.write_text(json.dumps(d,indent=2,default=str),encoding='utf-8')
def write(p,t):p.write_text(t,encoding='utf-8')
def csvout(p,rows):
 with p.open('w',newline='',encoding='utf-8-sig') as f:w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
plt.rcParams.update({'font.size':11,'axes.spines.top':False,'axes.spines.right':False})
def figsave(name):
 for ext in ['png','svg','tiff']:plt.savefig(FIG/(name+'.'+ext),dpi=300,bbox_inches='tight')
 plt.close()
hist=read(F/'08_fluent_cases/CFD01_L0_A07/history.json');last=hist[-1];init=hist[0]['total_liquid_m3'];depth=117.6e-6;rho=970.;Ro=90e-6;h=10e-6
original=read(F/'14_numerical_verification/CFD01_L0_A07_acceptance.json');save(O/'01_baseline_audit/ORIGINAL_ACCEPTANCE_READBACK.json',original)
# Read-only reuse of independently clipped triangle inventory, not a replacement of the acceptance metric.
src=R/'reports/paper_draft/v20261116_01/FLUENT_ROOT_CAUSE_RESULTS/REGIONAL_INVENTORY_AND_PRESSURE.csv'
with src.open(encoding='utf-8-sig') as f:reg=list(csv.DictReader(f))
rows=[]
for k,(a,b) in enumerate(zip(hist,reg)):
 raw=F/a['npz'];assert sha(raw)==a['npz_sha256'];z=np.load(raw);total=float(z['alpha']@z['areas']*depth);assert abs(total-a['total_liquid_m3'])<1e-24
 row={'step':a['step'],'time_s':a['physical_time_s'],'initial_liquid_m3':init,'core_liquid_m3':a['capsule_liquid_m3'],'crack_liquid_original_m3':a['crack_liquid_m3'],'crack_liquid_clipped_m3':float(b['crack_clipped_m3']),'other_opening_liquid_m3':a['other_opening_liquid_m3'],'equivalent_length_original_m':a['equivalent_crack_liquid_length_m'],'alpha05_cell_front_m':a['x_front_alpha05_m'],'inventory_change_relative':(total-init)/init,'core_liquid_pressure_Pa':float(b['core_liquid_Pa']),'crack_gas_pressure_Pa':float(b['crack_gas_Pa']),'near_core_liquid_pressure_Pa':float(b['near_core_liquid_Pa']),'near_crack_gas_pressure_Pa':float(b['near_crack_gas_Pa']),'maximum_cell_speed_m_s':a['max_speed_m_s'],'raw_npz_sha256':a['npz_sha256']}
 rows.append(row)
csvout(O/'02_filling_gate/ALL31_STATE_DIAGNOSTICS.csv',rows)
fluxpath=O/'02_filling_gate/native_flux_readback/PHASE_SPECIFIC_FACE_FLUX.csv';fluxmetrics={'status':'PENDING_NATIVE_READBACK'}
if fluxpath.exists():
 with fluxpath.open()as f:fluxrows=list(csv.DictReader(f))
 fr=[{k:float(v)if k!='source_dat_sha256' else v for k,v in r.items()}for r in fluxrows]
 if len(fr)==31:
  t=np.array([r['time_s'] for r in fr]);q=np.array([r['represented_into_crack_m3_s'] for r in fr]);v=np.array([r['crack_inventory_m3'] for r in fr]);out=np.array([r['crack_exit_unit_depth_kg_s']*depth/rho for r in fr])
  net=q-out;cum=np.r_[0,np.cumsum((net[1:]+net[:-1])/2*np.diff(t))]
  fluxmetrics={'status':'EXTRACTED_NATIVE_FACE_DATA','states':31,'final_native_inflow_m3_s':q[-1],'final_inventory_derivative_last_saved_interval_m3_s':(v[-1]-v[-2])/(t[-1]-t[-2]),'trapezoid_net_inflow_m3':float(cum[-1]),'inventory_increase_m3':float(v[-1]-v[0]),'sparse_sample_closure_difference_m3':float(cum[-1]-(v[-1]-v[0])),'sparse_sample_closure_difference_relative_to_inventory_change':float((cum[-1]-(v[-1]-v[0]))/(v[-1]-v[0])),'cadence_s':1e-6,'interpretation':'Instantaneous native face flux, sampled every40steps; trapezoid over these sparse samples is NOT the exact per-step phase-advection balance. Signs/cut metadata must be reviewed. No new steps solved.'}
  reconciliation=[{'time_s':float(tt),'native_inflow_m3_s':float(qq),'native_outflow_m3_s':float(oo),'trapezoid_cumulative_m3':float(cc),'crack_inventory_change_m3':float(vv-v[0]),'closure_difference_m3':float(cc-vv+v[0])}for tt,qq,oo,cc,vv in zip(t,q,out,cum,v)]
  csvout(O/'02_filling_gate/FLUX_INVENTORY_RECONCILIATION.csv',reconciliation)
  fig,ax=plt.subplots(1,2,figsize=(10,3.5),constrained_layout=True)
  ax[0].plot(t*1e6,q*1e12,'o-');ax[0].axhline(0,color='black',lw=.8);ax[0].set(xlabel='Physical time (µs)',ylabel='Native liquid entry (pL/µs)')
  # 1m3/s =1e9 pL/us, not1e12; retain correct conversion.
  ax[0].lines[0].set_ydata(q*1e9);ax[0].relim();ax[0].autoscale_view()
  ax[1].plot(t*1e6,v*1e15,label='Crack inventory');ax[1].plot(t*1e6,cum*1e15,'--',label='Sparse-flux trapezoid');ax[1].set(xlabel='Physical time (µs)',ylabel='Liquid volume change (pL)');ax[1].legend(fontsize=8)
  figsave('V01_NATIVE_PHASE_FLUX_AND_INVENTORY')
save(O/'02_filling_gate/FLUX_RECONCILIATION_RESULT.json',fluxmetrics)
t=np.array([r['time_s'] for r in rows]);le=np.array([r['equivalent_length_original_m'] for r in rows]);peak=int(np.argmax(le))
fig,ax=plt.subplots(2,2,figsize=(10,7),constrained_layout=True)
ax[0,0].plot(t*1e6,le*1e6,label='Original volume-equivalent');ax[0,0].plot(t*1e6,[r['alpha05_cell_front_m']*1e6 for r in rows],label='α≥0.5 cell front');ax[0,0].axhline(4,color='black',ls=':',label='Unchanged screen');ax[0,0].set(xlabel='Physical time (µs)',ylabel='Length (µm)');ax[0,0].legend(fontsize=8)
for key,label in [('core_liquid_pressure_Pa','Core liquid'),('crack_gas_pressure_Pa','Crack gas')]:ax[0,1].plot(t*1e6,[r[key] for r in rows],label=label)
ax[0,1].set(xlabel='Physical time (µs)',ylabel='Phase-area-weighted pressure (Pa)');ax[0,1].legend(fontsize=8)
ax[1,0].plot(t*1e6,[(init-r['core_liquid_m3'])*1e15 for r in rows],label='Core depletion');ax[1,0].plot(t*1e6,[r['crack_liquid_original_m3']*1e15 for r in rows],label='Crack');ax[1,0].plot(t*1e6,[r['other_opening_liquid_m3']*1e15 for r in rows],label='Other openings');ax[1,0].set(xlabel='Physical time (µs)',ylabel='Liquid volume (pL)');ax[1,0].legend(fontsize=8)
ax[1,1].plot(t*1e6,[r['inventory_change_relative']for r in rows]);ax[1,1].set(xlabel='Physical time (µs)',ylabel='Global relative inventory change');figsave('V02_ACTUAL_INVENTORY_PRESSURE_FRONT')
metric={'peak_equivalent_length_m':float(le[peak]),'peak_time_s':float(t[peak]),'negative_saved_inventory_intervals':int(np.count_nonzero(np.diff(le)<0)),'target_crack_inventory_m3':float(last['crack_liquid_m3']/last['equivalent_crack_liquid_length_m']*4e-6),'initial_inventory_m3':init,'final_equivalent_length_m':float(le[-1]),'final_crack_filling_fraction':last['crack_filling_fraction'],'initial_supply_to_target_volume_ratio':float(init/(last['crack_liquid_m3']/last['equivalent_crack_liquid_length_m']*4e-6)),'global_inventory_max_relative_change':max(abs(r['inventory_change_relative'])for r in rows),'physical_parameters_changed':False,'phase_flux':fluxmetrics}
save(O/'02_filling_gate/QUANTITATIVE_RESULT.json',metric)
angle=read(O/'02_filling_gate/native_readback_v2/RESULT.json');assert angle['contact_angle_state_with_units'][1]=='radian'and abs(angle['contact_angle_state_with_units'][0]-math.pi/3)<1e-12
hyp=[
('H1','Insufficient capillary driving','Ideal slit pressure scale3200Pa; real core pressure/curvature differ.','Static60degree value verified. Infinite-slit20um at30us is not exact capsule solution.','Static meniscus curvature/pressure-jump benchmark with original fluid.','No pressure or wetting change; all31 regional pressures reduced.','UNRESOLVED','LOW'),
('H2','Neck hydraulic restriction','Short nominal neck may still have entrance/contact-line resistance.','A uniform fully-wetted1.8um/10um neck estimate is not a measured resistance.','Native phase2 flux and local pressure sampling on a matched control volume.','Native face variables extracted; flux reconciliation status in JSON.','UNRESOLVED','LOW'),
('H3','Gas trapping / pressure','Core depletion partitions into other openings; artificial vent changes the physical system.','A prescribed20um gas opening exists; cannot assume a sealed capsule.','Native gas flux/pressure and physically supported vent topology.','Both phase-specific face fields inspected; regional gas pressure recorded.','UNRESOLVED','LOW'),
('H4','Contact line / wetting','Potential pinning and curvature/discretization effects remain.','Native state_with_units confirms pi/3 rad=60deg, not a discovered units defect.','Dynamic angle/hysteresis measurements; one-at-a-time numerical contact-line tests.','Zero-iteration native wall-setting readback completed.','STATIC_ANGLE_UNITS_CONFIRMED; DYNAMIC_WETTING_OPEN','HIGH for units only'),
('H5','Viscous resistance','Viscosity .004Pa s is the preserved assigned fixture.','Changing it to a different published formulation would be unjustified.','Target grade/temperature viscosity and matched resistance benchmark.','No viscosity change made.','UNRESOLVED','LOW'),
('H6','Spatial/interface resolution','L0/L1 crack volume differs greatly at common10us.','That comparison also changes dt/partition; not isolated spatial convergence.','Fixed5ns/2CPU/schemes/common time; focused grid refinement.','Existing data compared; no new solve while MATLAB applications present.','NUMERICAL_ACCURACY_OPEN','HIGH that convergence is not established'),
('H7','Time step / diffusion','Same L1 grid5ns/7.5ns differs0.150410% at9us.','Two levels and one metric cannot establish asymptotic order or later stability.','Third independent dt level and matched-time interface measures.','Existing completed temporal pair re-audited; L1_A04 nonconvergence retained.','TWO_LEVEL_SENSITIVITY_ONLY','MEDIUM'),
('H8','Wrong regional volume','Independent triangle-clipped inventory is3.769% lower at30us.','Both definitions remain well below4um; bias does not explain major grid sensitivity.','Grid-converged region clipping/native region integration.','All31 original inventories recomputed; original acceptance definition preserved.','BIAS_QUANTIFIED; NOT_SUFFICIENT_CAUSE','HIGH'),
('H9','Insufficient time / relaxation','Saved inventory can rise and fall; peak/time and negative intervals measured in JSON.','Longer time is not guaranteed monotonic filling; L1 continuation failed at2340.','Stable bounded continuation only after nonlinear and spatial issues resolved.','Audited stopped continuation and31 snapshots; no forced restart.','UNRESOLVED','MEDIUM'),
('H10','Mass conservation error','Global inventory change about1.23e-12 relative; external phase2 reports preserved.','Good global balance does not prove correct local interface or flux history.','Native oriented phase flux versus regional volume at sufficient output cadence.','Native flux extraction plus sparse-sample reconciliation, not invented per-step flux.','GLOBAL_BALANCE_SUPPORTED; LOCAL_TIME_INTEGRAL_REVIEW','HIGH for global inventory')]
csvout(O/'02_filling_gate/HYPOTHESIS_MATRIX.csv',[dict(zip(['id','hypothesis','supporting_evidence','contradictory_or_limiting_evidence','required_diagnostic','controlled_test_conducted','result','confidence'],v))for v in hyp])
sources=F/'20_evidence_audit/v20261110_01/SOURCE_PROPERTY_CANDIDATES.csv';shutil.copy2(sources,O/'08_validation_and_uncertainty/EXISTING_PUBLISHED_CANDIDATES.csv')
requirements=[
('shell_rupture','shell_failure_population','Pa; m; s','PMMA/DCPD batch, loading mode/rate/T, censored rupture observations','Peng2020 PMMA/n-octadecane microcompression: different core, elastic fit only','10.1021/acs.langmuir.0c00399','Original PDF page verification pending','Single-capsule compression with rupture imaging; fit failure law with uncertainty'),
('shell_rupture','matrix_fracture_law','J/m2; Pa','Exact epoxy grade/cure, ModeI/II/III and loading conditions','Wang2019 different epoxy UF/DCPD table supplies tensile strength, not cohesive fracture energy','10.3390/app9194098','PDF4 Table1','Matched matrix fracture tests and cohesive traction/energy identification'),
('shell_rupture','matrix_shell_interface','Pa; J/m2','Target shell/epoxy adhesion, mode mix, rate/T','Other-system crack/activation observations cannot calibrate PMMA adhesion','10.1038/s41598-019-54242-7','Methods/Figures3-4','Interface strength/energy calibration and held-out crack penetration/debonding tests'),
('curing','approved_formulation','identity; concentration','Grade/isomers, catalyst generation/loading/location and approval','Stajcic PMMA fibres contain solvent-rich DMF:DCPD90:10 core, G1 shell catalyst; not target spherical neatDCPD','10.3390/coatings15060727','PDF3 section2.1','Formulation declaration and chemical approval before fitting'),
('curing','kinetics_and_gel','1/s; J/mol; K; s','DSC/FTIR conversion, rheometry, temperature and independent validation','Madbouly bulk DCPD/G2 operational19.7min crossover at55C/.04wt%/1rad/s is not target kinetics','10.1021/acsomega.5c09864','XML Materials; rheokinetics Figure1 discussion','Fit approved rate law; assess identifiability and hold-out prediction'),
('mechanical_recovery','healed_region_interface','Pa; J/m2','Virgin/damaged/healed matched specimens and cured bond law','No directly applicable calibrated target dataset found','', 'Existing parameter/evidence registers','Matched load-displacement/fracture tests; independently measured healed stiffness/strength/adhesion')]
csvout(O/'08_validation_and_uncertainty/CALIBRATION_REQUIREMENTS.csv',[dict(zip(['stage','requirement','units','needed_conditions','available_comparator_and_limit','doi','source_location','measurement_or_next_action'],v),target_value=None,target_status='BLOCKED_NOT_CALIBRATED')for v in requirements])
write(O/'03_shell_rupture/MODEL_SELECTION_AND_CALIBRATION.md','''# Shell rupture — BLOCKED
Execution remaining_stages_validation_v20261116_02,16Nov2026. Native ANSYS2026R1 is previously executed for elasticity; this workstream adds no fracture solve.

Existing source: research/advanced_multiphysics/v20261109_01/mechanical and matlab_after/checks.json. Nine pure-mode and four mixed-mode fixed-crack solves contain NO CAPSULE. Three intact bonded axisymmetric shell solves predict elasticity only. Their40.28um capsule differs from the180um CFD demonstration; gauge core pressure about-7.317MPa has an open cavitation/absolute-pressure gate.

Candidate method selection must distinguish matrix crack growth, shell cracking and interface debonding. Calibrated cohesive/contact-debonding laws can represent specified interfaces; a failure threshold alone does not create a validated physical shell opening. XFEM/SMART applicability must be confirmed for the installed formulation before adoption. No unsupported law is selected merely to obtain rupture. Mixed-mode CINT success is not crack-propagation capability evidence.

Required: target shell elastic/rate response and rupture statistics or fracture law; matrix fracture resistance/strength; normal/shear interface strengths and energies; geometry distributions and loads. Source comparison records are in08_validation_and_uncertainty. All target values remain unset. No rupture load, damage movie or physical release surface is invented.

After calibration approval: validate a single-interface traction/separation energy benchmark, then mesh/process-zone resolution, then ModeI crack/capsule interaction. Save actual load increments, reactions, damage variables and predicted opening topology. Only then admit a structural-to-fluid transfer.
''')
write(O/'04_fracture_fluid_coupling/HANDOFF_ACCEPTANCE.md','''# Sequential handoff — BLOCKED
The existing CFD opening is PRESCRIBED_PRE_RUPTURED, not an output of crack-triggered shell failure. No fully coupled or one-way executed chain is claimed.

An admissible future transfer must record immutable structural run/results SHA256, material/formulation IDs, verified fracture law and mesh, physical load/time, coordinate frame, length units, deformed surfaces, aperture extraction method, new opening topology, liquid inventory and mapping uncertainty. Acceptance requires connected positive-volume void geometry, no solid/fluid overlap, original liquid inventory preserved and surface/volume mapping error assessed. A2D depth convention cannot be silently imported as3D cavity geometry. Flow cases may remain independent prescribed-opening demonstrations until that gate passes.
''')
write(O/'05_curing/KINETICS_IDENTIFIABILITY_AND_CRITERIA.md','''# Chemical curing — BLOCKED
Actual target catalyst identity/generation/loading/location and grade/isomer composition remain unapproved. Bulk DCPD/G2 and PMMA/G1 solvent-rich fibre papers are incompatible parameter sets. Do not combine them.

Existing ROMP_PARAMETER_ESTIMATION.m supports only a restricted constant-T/activity n=1 synthetic/real-data subcase. It identifies effective rates a=kp*ca and b=kx*ca, not intrinsic rates and catalyst concentration separately. Existing regression fixtures are not target experiments.

No original target cure acceptance criterion was found in the reviewed phase12–18 code/records. This deficiency remains OPEN; no invented conversion or gel threshold is adopted. DSC/FTIR conversion and rheometry should be split by batch into calibration and independent validation. Include reaction heat and thermal transport only if measured/significant. VOF liquid fraction and degree of cure must have distinct variables/units; neither determines the other.

No target conversion history, gel time, heat release or spatial cure map is calculated. The literature19.7min G'/G'' crossover is an operational bulk formulation observation at specified conditions, not a universal gelation input.
''')
write(O/'06_mechanical_recovery/METRICS_AND_COMPARISON_GATE.md','''# Mechanical recovery — BLOCKED
The existing MODE_I_II_III_CALIBRATION.m defines etaG=Gc_healed/Gc_virgin for matched mode-specific specimens and requires reviewed mode partitioning. Preserve this definition; do not relabel it as recovery of lost capacity.

The user's additional lost-performance metric is eta_lost=100(P_healed-P_damaged)/(P_virgin-P_damaged), valid only for the same higher-is-better metric and a positive meaningful denominator. It is a different quantity. Do not assume etaG, etaK, strength recovery and stiffness recovery are interchangeable. If E' is identical, G ratios equal squared K ratios, not K ratios.

No target healed-region stiffness/strength/fracture energy or healed-interface bond law is approved. The virgin, damaged and healed simulation trio cannot be completed by copying virgin epoxy properties into a filled crack. Identical loading, geometry, data reduction and source-backed cured properties are required. No recovery percentage is reported. Target numerical/physical confidence and an original recovery acceptance threshold remain unresolved.
''')
write(O/'01_baseline_audit/DEPENDENCY_AND_EXECUTION_PLAN.md','''# Dependency-ordered plan
1. Preserve pinned source hashes, original4um criterion and355-file historical baseline.
2. Complete zero-iteration native units and phase-face-flux readback; inspect all31 saved states. This can run under the same Prefect lock with idle MATLAB and ample RAM; no simulation step is advanced.
3. Reconcile the original crack-cell inventory against oriented native phase flux and external outlets. Retain sparse-cadence integration uncertainty and alternate clipped volume as diagnostics, not metric substitutions.
4. Controlled spatial study: unchanged geometry/fluid/60deg angle, same5ns time step, same2CPU/schemes/common end time. Existing L0/L1 differences do NOT satisfy this requirement. Actual heavy launch remains blocked while the original MATLAB-process guard is active.
5. Controlled temporal study on one fixed mesh: retain completed5/7.5ns pair; a third level and nonlinear stability review are still required. The failed L1_A04 continuation cannot count as a completed level.
6. Shell rupture needs target matrix/shell/interface calibration, then fracture-law benchmark and verified opening extraction.
7. Structural-to-fluid transfer needs that predicted opening; otherwise preserve prescribed-opening CFD label.
8. Chemistry needs approved formulation, independently identifiable kinetics/gel data and explicit cure criterion. This calibration preparation is independent of the flow gate.
9. Recovery needs compatible cured material/interface properties and matched virgin/damaged/healed conditions, followed by numerical verification and physical validation.

Dependency graph:
filling verification -> validated liquid distribution -> chemistry (also approved formulation/kinetics) -> cured state -> recovery (also calibrated healed interfaces).
matrix/shell/interface calibration -> fracture verification -> predicted opening -> structural-fluid handoff -> flow.
Evidence acquisition and existing-code audits can progress in parallel; missing physics cannot be bypassed by agent delegation or a green dashboard.
''')
manifest=read(O/'PROGRESS_MANIFEST.json');manifest.update(current_task='Native saved-state diagnostics and stage calibration audit completed to available evidence',contact_angle_native={'value':angle['contact_angle_state_with_units'][0],'unit':'radian','degrees':60.,'verified':True,'source':'02_filling_gate/native_readback_v2/RESULT.json'},phase_flux=fluxmetrics,latest_diagnostic=metric,utc=datetime.datetime.now(datetime.timezone.utc).isoformat());save(O/'PROGRESS_MANIFEST.json',manifest)
stage_rows=[]
for name,v in manifest['stages'].items():stage_rows.append({'stage':name,'status':v['status'],'numerical_result':str(v.get('value_equivalent_length_m','NOT_IDENTIFIED')),'native_evidence':'CFD01_L0_A07'if name=='filling'else'Existing elastic/flow benchmarks only; no completed target-stage result','verification':'Native60deg units confirmed;31states; flux readback; controlled spatial/time gates open'if name=='filling'else'Not executed for calibrated target stage','physical_validation':'NOT_ESTABLISHED','missing_evidence':v.get('reason','Controlled spatial/temporal accuracy and justified physical conditions'),'next_action':v.get('next','Obtain compatible calibration and explicit acceptance evidence')})
csvout(O/'09_figures_and_reports/STAGE_EVIDENCE_MATRIX.csv',stage_rows)
print(json.dumps({'quantitative':metric,'native_contact_angle':manifest['contact_angle_native'],'stages':{k:v['status']for k,v in manifest['stages'].items()}},indent=2))
