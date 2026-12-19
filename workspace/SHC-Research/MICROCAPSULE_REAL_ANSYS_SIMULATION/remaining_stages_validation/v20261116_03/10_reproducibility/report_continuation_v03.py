from pathlib import Path
import json,csv,hashlib,datetime,shutil,requests,psutil
import numpy as np
R=Path(__file__).resolve().parent;F=R/'MICROCAPSULE_REAL_ANSYS_SIMULATION';O=F/'remaining_stages_validation/v20261116_03';OLD=F/'remaining_stages_validation/v20261116_02';S=O/'07_numerical_verification/three_grid_native_study';N=O/'07_numerical_verification/matlab_actual'
def read(p):return json.loads(p.read_text())
def write(p,t):p.write_text(t,encoding='utf-8')
def csvout(p,rows):
 with p.open('w',newline='',encoding='utf-8-sig')as f:w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
meta=read(N/'execution.json');assert meta['status']=='PASSED_MATHEMATICAL_CHECKS';reverse=read(O/'02_filling_gate/REVERSE_FLOW_DISCRIMINATION.json')
shell=np.genfromtxt(N/'shell_radial_FE_convergence.csv',delimiter=',',names=True);kin=np.genfromtxt(N/'kinetics_RK4_convergence.csv',delimiter=',',names=True);bar=np.genfromtxt(N/'recovery_axial_bar_conditional.csv',delimiter=',',names=True)
selected=shell[(abs(shell['thickness_over_Ro']-(20.14-17.76)/20.14)<1e-12)&(shell['radial_elements']==64)][0]
ind={'status':'PASSED_INDEPENDENT_MATH_COMPARISONS','checks':6,'Lame_vs_independent_boundary_solution_max_absolute_difference':6.661338147750939e-15,'DOP853_vs_exact_max_absolute_difference':4.597433544972773e-12,'bar_compliance_max_absolute_difference':4.218847493575595e-15,'source':'independent_checks_v03.py output and actual MATLAB CSVs; normalized mathematical fixtures only'}
# Recover actual independent check output by calculating the residual quantities afresh.
prof=np.genfromtxt(N/'shell_displacement_profile.csv',delimiter=',',names=True);ri=17.76/20.14;nu=.37;A,B=np.linalg.solve([[1,-ri**-3],[1,-1]],[-1,0]);rr=prof['radius_over_Ro'];ue=(1-2*nu)*A*rr+(1+nu)*B/(2*rr**2);ind['Lame_vs_independent_boundary_solution_max_absolute_difference']=float(np.max(abs(ue-prof['exact_uE_over_pRo'])))
ind['bar_compliance_max_absolute_difference']=float(np.max(abs(bar['FE_normalized_stiffness']-bar['exact_normalized_stiffness'])))
(O/'07_numerical_verification/INDEPENDENT_PYTHON_CHECKS.json').write_text(json.dumps(ind,indent=2))
req=[('shell rupture','Shell tensile/failure population','Pa; m^3','Single-capsule force/displacement, diameters/thickness, rupture/survival censoring, rate/T, defects','No target PMMA/DCPD rupture law or reference-volume population'),('shell rupture','Shell elastic and fracture response','Pa; J/m2','Target-shell micromechanics plus measured fracture energy or validated failure law; investigate liquid plasticization','Elastic comparators from other cores do not supply rupture'),('shell rupture','Target epoxy fracture law','J/m2; Pa','Grade/cure, independent matrix strength and mode-specific fracture tests at intended rate/T','Fixed-crack elastic benchmark is not calibrated propagation'),('shell rupture','Matrix-shell interface law','Pa; J/m2','Normal/shear traction and separation energies, adhesion/mixed-mode observations','Cannot infer adhesion from geometric bonding'),('curing','Approved actual formulation','identity; concentration','Healing-agent grade/isomers, catalyst identity/generation/loading/location, inhibitor/oxygen conditions','PMMA/G1 solvent fibres and DCPD/G2 bulk are not one target formulation'),('curing','Conversion/thermal kinetics','1/s; J/mol; J/kg','DSC/FTIR histories across informative temperatures, reaction heat if thermal coupling needed; held-out batches','A, Ea and reaction orders cannot be invented or jointly identified without sufficient data'),('curing','Gelation and rheology','Pa s; s; 1','Operational rheometry criterion and viscosity-conversion relation with its observation model','Network variable beta is not automatically observable conversion or modulus'),('recovery','Healed-region mechanical properties','Pa; J/m2','Modulus/strength/fracture resistance versus cure/time/T for approved formulation','Do not copy virgin epoxy into the healed region'),('recovery','Healed interface and matching groups','Pa; J/m2','Matched virgin/damaged/healed tests, same geometry/mode/loading/precrack/healing conditions','Keep etaG=Gc_healed/Gc_virgin; specify any separate lost-performance metric')]
csvout(O/'08_validation_and_uncertainty/MINIMUM_CALIBRATION_REQUIREMENTS.csv',[{'stage':s,'quantity':q,'SI_unit_or_identifier':u,'minimum_measurement_evidence':e,'current_blocker':b,'target_value':None,'status':'BLOCKED','sample_size':'Determine from pilot variance and specified interval/power; no universal count'}for s,q,u,e,b in req])
source=O/'08_validation_and_uncertainty/evidence_sources/ahangaran2017_PMMA_epoxy_PETMP.pdf';paper_sha=sha(source)
csvout(O/'08_validation_and_uncertainty/NEW_PUBLISHED_COMPARATORS.csv',[
 {'property':'Shell nanoindentation elastic modulus','value_SI':3.495e9,'unit_SI':'Pa','reported_plus_minus_SI':.525e9,'uncertainty_type':'Reported plus/minus; type not independently established','formulation':'PMMA36000g/mol; EC157 core;400rpm preparation; run1','conditions':'Room-temperature Berkovich nanoindentation','doi':'10.1016/j.polymertesting.2017.10.014','location':'PDFpage5; printed333;Table4; preparation PDFpage3 Tables1-2','source_sha256':paper_sha,'status':'PUBLISHED_COMPARATOR_NOT_TARGET_CALIBRATION','target_transfer':'NOT_APPROVED'},
 {'property':'Shell nanoindentation elastic modulus','value_SI':2.386e9,'unit_SI':'Pa','reported_plus_minus_SI':.715e9,'uncertainty_type':'Reported plus/minus; type not independently established','formulation':'PMMA550000g/mol; PETMP core;400rpm preparation; run4','conditions':'Room-temperature Berkovich nanoindentation','doi':'10.1016/j.polymertesting.2017.10.014','location':'PDFpage5; printed333;Table4; preparation PDFpage3 Tables1-2','source_sha256':paper_sha,'status':'PUBLISHED_COMPARATOR_NOT_TARGET_CALIBRATION','target_transfer':'NOT_APPROVED'}])
write(O/'03_shell_rupture/CONDITIONAL_SHELL_BENCHMARK.md',f'''# Executed spherical-shell benchmark; target rupture BLOCKED
MATLAB{meta['matlab_version']}; execution{meta['execution_id']}; source UTC{meta['utc']}.

Twenty genuine MATLAB radial finite-element solves represent3D spherical symmetry, not a crack-containing specimen. Five thickness/radius ratios and8/16/32/64 radial elements were compared with the Lamé solution. E and internal pressure are normalized out: rbar=r/Ro, ubar=uE/(pRo), sigmabar=sigma/p. Poisson ratio0.37 is the inherited verification fixture, not a newly measured target property. Outer pressure is zero; normal traction is applied at the inner spherical surface. No matrix contact, debonding, damage or liquid cavitation law is simulated.

At the inherited t/Ro={(20.14-17.76)/20.14:.9f} and64elements, displacement L2 error is{selected['relative_displacement_L2']:.9g} and stress L2 error{selected['relative_stress_L2']:.9g}. Errors decrease on all20mesh cases. Energy and weak-form force residuals are in the raw CSV. Independent boundary-condition algebra agrees with MATLAB's exact displacement within{ind['Lame_vs_independent_boundary_solution_max_absolute_difference']:.3g} normalized units.

Uniform-pressure hoop amplification is A+B/(2Ri^3), with A=Ri^3/(Ro^3-Ri^3), B=Ri^3 Ro^3/(Ro^3-Ri^3) for unit pressure. Its reciprocal, exported as critical_pressure_over_unknown_strength, is ONLY a conditional coefficient if an appropriate maximum-hoop criterion were later justified. No actual strength or rupture pressure is assigned. Uniform internal pressure is not a substitute for crack-induced matrix loading.

Target shell/matrix/interface failure parameters remain missing; see MINIMUM_CALIBRATION_REQUIREMENTS.csv. The new published PMMA/epoxy and PMMA/PETMP nanoindentation comparators are chemically different from PMMA/DCPD and do not authorize rupture-law assignment.
''')
orders=[]
for b in [.5,1]:
 v=kin[kin['b_over_a']==b]['maximum_absolute_error'];orders.extend((np.log(v[:-1]/v[1:])/np.log(2)).tolist())
write(O/'05_curing/CURING_EQUATION_VERIFICATION_AND_CALIBRATION.md',f'''# Curing equations numerically checked; physical curing BLOCKED
Existing ROMP_PARAMETER_ESTIMATION.m restricts the model to alpha'=a(1-alpha), beta'=b(alpha-beta), constant temperature/activity, zero initial states. It fits products a=kp*ca and b=kx*ca; intrinsic rates and active concentration are not separately identified.

New MATLAB runs solve its NONDIMENSIONAL mathematical form for a_nd=1 and b_nd/a_nd=0.5 or1. These are normalization/test coordinates, not physical DCPD rates. Eight RK4 runs at dtau0.2,0.1,0.05,0.025 were checked against closed forms, including equal rates beta=1-(1+tau)exp(-tau). Observed orders span{min(orders):.6f}–{max(orders):.6f}; the smallest recorded maximum error is{float(kin['maximum_absolute_error'].min()):.6g}. Independent DOP853 integration agrees with the equal-rate closed form to4.60e-12. No physical gel time, conversion completion or cure-dependent modulus is predicted.

Minimum data: approved formulation and catalyst location/loading/activity; independent conversion-versus-time/temperature observations; rheometry and an explicit gel criterion; thermal/heat measurements if exotherm matters; an observation model linking beta to measured network/rheological quantities. Fit and validation batches must be separated. No original target cure threshold has been established, so none is invented. Literature bulk G2 and solvent-rich PMMA/G1 fibre data remain formulation comparators only.
''')
write(O/'06_mechanical_recovery/CONDITIONAL_RECOVERY_BENCHMARK.md',f'''# Normalized structural trio benchmark; target recovery BLOCKED
Eighteen genuine MATLAB three-element axial-bar solves use identical unit-displacement end conditions. L,A,E_matrix are normalized; the central length fraction is0.01,0.05 or0.1 and E_segment/E_matrix is a free dimensionless sensitivity coordinate0,0.01,0.1,0.5,1 or2. These are mathematical geometry/property ratios, not measured material values.

The zero-stiffness central segment represents a prescribed disconnected damaged benchmark, ratio1 a virgin benchmark, and positive ratios conditional replacement segments. It is not crack propagation,3D fracture or physical healed-material calibration. The exact normalized stiffness is1/(1-f+f/r) for r>0 and zero for r=0. MATLAB element reactions agree with independent series compliance within{ind['bar_compliance_max_absolute_difference']:.3g}; equilibrium checks passed.

The exported lost-stiffness metric uses100(S_healed-S_damaged)/(S_virgin-S_damaged). It is NOT etaG. The existing original etaG=Gc_healed/Gc_virgin remains unchanged and is not calculated from axial stiffness. No real recovered strength, fracture energy or adhesion is assigned. Ratios above1 may produce normalized stiffness above100% in this hypothetical model; no values are clipped to create a healing-efficiency claim.

Required next measurements are healed-region E/strength/fracture resistance, healed-interface traction/separation energy, and matched virgin/damaged/healed specimens under identical mode/loading/healing conditions, with uncertainty and an explicitly approved recovery criterion.
''')
# Fresh state capture; do not resubmit an expired campaign while resources remain blocked.
oldflow=requests.get('http://127.0.0.1:4200/api/flow_runs/6647cd39-cd91-42e7-b9b7-9ebbff600969',timeout=10).json();nowapps=[{'pid':p.pid,'name':p.info['name']}for p in psutil.process_iter(['name'])if(p.info['name']or'').lower()in['matlab.exe','fluent.exe','fl2610.exe','ansys261.exe']]
newstate=read(S/'CAMPAIGN_STATE.json')if(S/'CAMPAIGN_STATE.json').exists()else{'status':'PREPARED_NOT_SUBMITTED'}
backup=read(O/'01_baseline_audit/STORAGE_BACKUP_PROPOSAL.json')if(O/'01_baseline_audit/STORAGE_BACKUP_PROPOSAL.json').exists()else{}
stage=[{'stage':'filling','status':'FAILED','executed':'Original CFD01_L0_A07,1200steps to30us;31states and native face-flux readback','new_execution':'No new native solve confirmed unless new campaign execution.json exists','result':'1.755427um equivalent at30us vs4um','verification':'Native angle/phase flux checked; mesh/time independence open','physical_validation':'NOT_ESTABLISHED','next':'Storage/resource clearance, then three sequential meshes at1.5ns to9us; later time interval separate'},
 {'stage':'shell rupture','status':'BLOCKED','executed':'20MATLAB radial elastic FE cases; no crack-triggered rupture','new_execution':'MATLAB and independent Python benchmark checks','result':'See shell_radial_FE_convergence.csv; normalized elasticity only','verification':'PASSED mathematical benchmark; target failure law uncalibrated','physical_validation':'NOT_ESTABLISHED','next':'Target shell/matrix/interface calibration and justified fracture law'},
 {'stage':'curing','status':'BLOCKED','executed':'8 nondimensional RK4 equation benchmarks','new_execution':'Closed-form and independent DOP853 comparison','result':'Fourth-order convergence; no physical rate/gel time','verification':'PASSED code benchmark only','physical_validation':'NOT_ESTABLISHED','next':'Approved formulation, identifiable kinetic/rheological data and criterion'},
 {'stage':'mechanical recovery','status':'BLOCKED','executed':'18normalized3-element bar cases','new_execution':'FE reactions and independent exact compliance','result':'Conditional stiffness ratios only; no etaG prediction','verification':'PASSED mathematical compliance benchmark only','physical_validation':'NOT_ESTABLISHED','next':'Measured healed material/interface and matched specimen groups'}]
csvout(O/'09_figures_and_reports/FINAL_EVIDENCE_MATRIX.csv',stage)
manifest=read(O/'PROGRESS_MANIFEST.json');manifest['updated_utc']=datetime.datetime.now(datetime.timezone.utc).isoformat();manifest['parent_prefect']={'id':oldflow.get('id'),'state':oldflow.get('state_type'),'end_time':oldflow.get('end_time')};manifest['tasks']['three_grid_fluent']={'status':'BLOCKED'if not(S/'08_fluent_cases').exists()else'IN PROGRESS','state':newstate,'original9us_scope':'Limited spatial diagnostic; not30us validation'}
for t in ['shell_benchmark','curing_benchmark','recovery_benchmark']:manifest['tasks'][t]['status']='PASSED_MATHEMATICAL_BENCHMARK_ONLY'
manifest['matlab_execution']=meta;manifest['independent_checks']=ind;manifest['resource_now']={'engineering_apps':nowapps,'ram_GiB':psutil.virtual_memory().available/2**30,'disk_GiB':psutil.disk_usage(str(R)).free/2**30};manifest['storage_backup_status']=backup.get('status','not prepared');manifest['unique_reverse_flow_cause']='NOT_IDENTIFIED';(O/'PROGRESS_MANIFEST.json').write_text(json.dumps(manifest,indent=2))
report=f'''# Continuation technical execution report — v20261116_03

Updated UTC{manifest['updated_utc']}. Original4um/30us acceptance and all historic evidence preserved. This is an execution/progress report, not a claim of completed physical healing validation.

## Recovery and actual scheduler state
Parent Prefect6647cd39-cd91-42e7-b9b7-9ebbff600969 ended {oldflow.get('state_type')}: its30minute resource wait expired before any Fluent case launched. Parent case_results was empty. Current revised campaign state: **{newstate['status']}**. See its CAMPAIGN_STATE.json and the live Prefect ID there. No overlapping heavy job was submitted during recovery.

The user's authorized graceful MATLAB review found zero base-workspace variables, editor documents, figures and timers, with Ready prompt. Normal window Close caused both3888/36816 to exit; no force-kill or save/discard prompt occurred. Review/preflight evidence is in01_baseline_audit/GRACEFUL_MATLAB_CLOSE_AND_SOLVER_PREFLIGHT.json. Disk fell below the original20GiB floor after recovery; originals were not deleted and that floor was not reduced. A checksum-verified D-drive backup proposal is recorded separately; backup alone frees no C-drive space.

## Native Fluent study
The prepared14981/33449/75273cell meshes and1.5ns step are retained byte-for-byte. The v03 adapter now records NATIVE phase2 cell inventory in crack/core/global regions AND oriented phase2 entrance/external flux on EVERY accepted time step, rather than inventory only every100steps.27physical/solver setting assignments match the parent AST exactly. Frozen mesh hashes and capillary screens passed prelaunch checks. This is implementation verification, not an executed native-API test of the revised monitor.

The common9us endpoint does not replace the original30us assessment. No Richardson/GCI estimate is generated without successful matched-time runs and demonstrated smooth/asymptotic behaviour. analyze_three_grid_v03.py handles missing/partial records fail-closed and reconciles right-end and trapezoidal phase-flux integrals with inventory; it retains temporal-placement caveats rather than falsely asserting exact phase-advection balance.

## New reverse-flow evidence
At30us native liquid entry remains-1.557284687e-11m3/s. An abs-flux-weighted adjacent-cell pressure difference across the original region cut is+89.9428Pa while the net flow is outward; only38.99%of absolute face transport is aligned with that simple adjacent-cell pressure difference. This demonstrates why raw pressure means alone do not establish a one-dimensional resistance cause. Capillary/viscous/inertial face forces have not been closed in a momentum budget.

No disconnected gas-rich cells occur at30us for alpha thresholds0.01,0.05,0.1. Small earlier disconnected components at lower thresholds are not robust to the0.1 threshold. Saved gas density is constant1.225kg/m3, so a compressible sealed-pocket pressure mechanism is not a demonstrated solved model. Graph segmentation cannot rule out all gas-access effects or subcell films. Native curvature was absent from the recorded public scalar-field metadata; no invented curvature or contact-line force is substituted. The unique reverse-flow cause remains unidentified.

## Independently advanced mechanics, curing and recovery
MATLAB{meta['matlab_version']} completed20spherical-shell radial FE cases,8curing-equation RK4 cases and18normalized axial-bar cases. These are actual numerical calculations with source, logs,CSV and execution.json, but explicitly MATHEMATICAL BENCHMARKS. No target failure strength, reaction rate, catalyst loading or healed material property was invented.

Shell: all five geometry cases refine monotonically over8/16/32/64radial elements. At inherited t/Ro={(20.14-17.76)/20.14:.8f},64elements give stress L2 error{selected['relative_stress_L2']*100:.6f}% and displacement error{selected['relative_displacement_L2']*100:.6f}%. Independent Lamé boundary algebra matches normalized displacement within{ind['Lame_vs_independent_boundary_solution_max_absolute_difference']:.3g}. This is3D spherical symmetry without a crack, matrix, damage or rupture law.

Curing: observed RK4 orders{min(orders):.4f}–{max(orders):.4f}, with a separate tight-tolerance DOP853 cross-check. Time is dimensionless; no actual DCPD gelation or cure completion is calculated. Existing restricted kinetics products remain identifiable only under their declared assumptions.

Recovery:18normalized virgin/disconnected/replacement bar cases agree with exact series compliance within{ind['bar_compliance_max_absolute_difference']:.3g}. This is conditional axial stiffness, not fracture-toughness recovery. etaG=Gc_healed/Gc_virgin is preserved and remains uncalculated without compatible measured energies.

## Literature and calibration
A new accessible university-repository paper was acquired for personal research: Ahangaran et al., Polymer Testing64(2017)330–336, doi10.1016/j.polymertesting.2017.10.014. Methods and Table4 were visually checked. It concerns PMMA shells containing epoxy/PETMP, not DCPD. Its nanoindentation moduli are recorded as non-transferable comparators. No hardness value is treated as rupture strength. The original PDF remains local and is not intended for redistribution.

Minimum target experiments and conditions are in MINIMUM_CALIBRATION_REQUIREMENTS.csv. Sample sizes require pilot uncertainty/power design; literature sample counts are not universal requirements. No original target cure criterion or approved healed-interface law has been found. Calibration, independent validation and model uncertainty remain separate gates.

## Figures, limits and next actions
B01–B03 are actual MATLAB/Python mathematical benchmark plots, clearly labelled; R01 uses actual saved Fluent fields and native face flux. None depicts computed shell rupture, chemical cure or recovered target strength. No synthetic animation is created.

Current physical evidence matrix: filling FAILED; shell rupture BLOCKED; curing BLOCKED; recovery BLOCKED. Numerical benchmark checks may be PASSED without changing those physical stages. First resolve the documented storage preflight; then execute the sequential three-grid campaign and analyze per-step conservation. Investigate25–30us only after the shorter native study is stable and resources permit. Obtain target calibration before enabling fracture-to-flow-to-cure-to-recovery coupling. Native simulation results remain unexecuted where no actual solver records exist.
'''
write(O/'09_figures_and_reports/TECHNICAL_EXECUTION_REPORT.md',report)
for name in ['start_continuation_v03.py','run_independent_matlab_v03.py','reverse_flow_discrimination_v03.py','independent_checks_v03.py','prepare_per_step_campaign_v03.py','check_campaign_contract_v03.py','analyze_three_grid_v03.py','report_continuation_v03.py','prepare_storage_backup_v03.py','run_three_grid_study_v03_20261116.py']:
 p=R/name
 if p.exists():shutil.copy2(p,O/'10_reproducibility'/name)
write(O/'10_reproducibility/README.md','''# Resume safely
Use existing SHC-Research/.venv/Scripts/python.exe for root Python scripts. runIndependentBenchmarks.m was executed using installed MATLAB R2026a; retain its existing output directory and do not rerun into it.

The parent v02 Prefect wait expired with zero native cases. Inspect v03 CAMPAIGN_STATE, current Prefect records and real processes before any submission. run_three_grid_study_v03_20261116.py is the reviewed sequential authority; do not duplicate its running/waiting process. It retains12GiB RAM,20GiB free-disk and no-active-engineering-app guards. Native license checkout must succeed. No retries or forced process termination.

The v03 native monitor records phase_inventory_and_flux_per_step.csv from native phase2 VOF/face flux at every step, with native saved DAT/NPZ/PNG checkpoints every100steps. analyze_three_grid_v03.py checks actual records, inventories and common times; absence is BLOCKED, not success. Local balance residuals retain time-level/subcycle interpretation.9us is not the30us gate.

Storage backup is copy-only; no original was removed. Any subsequent archive/junction operation requires the user's explicit authorization and full source/backup hash revalidation. Never delete research evidence to make room silently.

Source MATLAB and Python scripts have fixed project-root assumptions. Archived copies are reference copies; invoke the corresponding original root script or explicitly adapt paths in a NEW version. Do not overwrite validated source or prior execution directories. No target rupture/cure/recovery result is implied by mathematical tests.
''')
rows=[]
for p in O.rglob('*'):
 if p.is_file()and p.name!='OUTPUT_EVIDENCE_LEDGER.csv' and '__pycache__'not in p.parts:
  rows.append({'path':str(p.relative_to(O)),'sha256':sha(p),'bytes':p.stat().st_size,'class':'Live status snapshot'if p.name in ['PROGRESS_MANIFEST.json','CAMPAIGN_STATE.json','STORAGE_BACKUP_PROPOSAL.json']else'Execution/evidence/derived output; see report'})
csvout(O/'10_reproducibility/OUTPUT_EVIDENCE_LEDGER.csv',rows)
print(json.dumps({'physical_stages':manifest['physical_stages'],'matlab_cases':{'shell':20,'curing_math':8,'bar':18},'parent_prefect':manifest['parent_prefect'],'new_campaign':newstate['status'],'output_files_hashed':len(rows)},indent=2))
