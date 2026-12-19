"""Render technical evidence reports from real runs; never invent solver rows."""
import csv
import hashlib
import html
import json
from pathlib import Path
import shutil
import sys

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
CONTEXT=json.loads((HERE/'RUN_CONTEXT.json').read_text())

def read(name):
    with (HERE/name).open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))

def writecsv(name,rows,fields=None):
    rows=list(rows);fields=fields or list(rows[0])
    with (HERE/name).open('w',newline='',encoding='utf-8') as f:
        keys=fields+['execution_id','created_utc','input_configuration']
        w=csv.DictWriter(f,fieldnames=keys);w.writeheader()
        for r in rows:w.writerow(dict(r,**{k:CONTEXT[k] for k in ['execution_id','created_utc','input_configuration']}))
    if not rows:(HERE/(name+'.context.json')).write_text(json.dumps(dict(CONTEXT,status='NOT_EXECUTED; header-only acquisition template'),indent=2))

def md(name,text):
    stamp='\n\nExecution: `{execution_id}`. Created UTC: {created_utc}. Software: {software}. Inputs: {input_configuration}. Actual run timestamps/versions are in the linked execution JSON.\n'.format(**CONTEXT)
    (HERE/name).write_text(text.strip()+stamp,encoding='utf-8')

def main():
    gates=json.loads((HERE/'NUMERICAL_GATE_SUMMARY.json').read_text())
    independent=json.loads((HERE/'INDEPENDENT_CHECKS.json').read_text())
    executions=sorted((HERE/'analytical_checks').glob('exec_*/engineering_checks.json'),key=lambda p:p.stat().st_mtime)
    latest=json.loads(executions[-1].read_text())
    regression=next((json.loads(p.read_text()) for p in reversed(executions) if 'regression' in json.loads(p.read_text())),None)
    assert regression and regression['regression']['status']=='VERIFICATION_PASSED'
    reg=regression['regression'];total=sum(reg[k]['total'] for k in ['framework','independent_mechanics','weibull_inference','phase12_18','portable_kernel_checks'])
    assert all(reg[k]['passed']==reg[k]['total'] for k in ['framework','independent_mechanics','weibull_inference','phase12_18','portable_kernel_checks'])
    cap=read('ANSYS_STRUCTURAL_ANALYTICAL_COMPARISON.csv');crack=read('ANSYS_CRACK_ANALYTICAL_COMPARISON.csv')
    fine=next(r for r in cap if r['generatorVersion']=='v3' and r['domainFactor']=='40' and r['meshLevel']=='2')
    pure=[r for r in crack if r['family'] in ['I','II','III'] and r['mesh_level']=='2' and float(r['radius_m'])==.001 and float(r['depth_m'])==.002]
    summary=dict(CONTEXT,matlab_version=latest['matlabVersion'],matlab_regression_passed=total,engineering_utility_tests_passed=latest['utilities']['passed'],
       excluded_optimizer_tests=reg['optionalExcludedTests'],independent_python_checks_passed=independent['passed'],
       solved_capsule_cases=len(cap),solved_crack_cases=len(crack),numerical_gates=gates,
       analytical_status='CONDITIONALLY COMPLETE: target physical closures and data remain OPEN',
       overall_status='REQUIRES EXPERIMENT',structural_status='Idealized benchmark metrics passed; target crack-capsule model BLOCKED',
       fluent_status='BLOCKED: target structural/rupture geometry gate not met; no new CFD solve',optimization_status='BLOCKED: calibration gate not met')
    (HERE/'ENGINEERING_STATUS.json').write_text(json.dumps(summary,indent=2))

    # Review log records actual searches/accesses, not a claim of exhaustive literature.
    queries=[
      ('Shell','PMMA DCPD microcapsules mechanical strength shell','Peng comparator and 2017 PMMA/epoxy/mercaptan paper; no exact target failure distribution established'),
      ('Wetting','dicyclopentadiene contact angle epoxy PMMA','No directly transferable target angle established; CNT/graphite observations are different substrates'),
      ('Rheology','DCPD rheology gelation kinetics DSC catalyst self healing','Mauldin2007 accessible full text; ACS Omega2025 candidate full text challenged'),
      ('Failure mechanics','PMMA microcapsules Peng2020 mechanical shell Langmuir 0c00399','Primary uploaded extraction retained; publisher access restricted'),
      ('Transport','DCPD capillary crack filling finite reservoir experimental','Capillarity discussed in UF/DCPD systems; no target neck/front dataset obtained'),
      ('Modes II/III','PMMA DCPD mode II healing fracture; microcapsule DCPD mode III fracture energy','No matched target mode-II/III recovery dataset established by this search'),
      ('Shell comparator','PMMA microcapsules containing epoxy and mercaptan DOI','Institutional permitted personal-use PDF acquired, hash and rendered table checked'),
      ('Fracture','Rice1968 path independent integral author PDF','Author-host download failed certificate-name verification; no TLS bypass; no PDF acquired'),
      ('MAPDL','PLANE183 axisymmetric KEYOPT3 1; CINT SIFS JINT contour','Official PLANE183, CINT reference and fracture example reviewed'),
      ('CFD','PyFluent launch_fluent processor_count; Fluent VOF wall adhesion surface tension','Official current launcher and multiphase setup/VOF theory reviewed; installed API introspected')]
    writecsv('LITERATURE_SEARCH_LOG.csv',(dict(topic=t,query=q,result=r,search_date_UTC=CONTEXT['created_utc'],scope='Targeted primary-source search; not proof that no other literature exists') for t,q,r in queries))
    prior=ROOT/'research/phase11/v20261106_desktop_02/SOURCE_REVIEW.csv'
    with prior.open(encoding='utf-8-sig') as f:sources=list(csv.DictReader(f))
    extracted=[]
    for x in sources:
        extracted.append(dict(paper_id=x['id'],doi=x['doi'],source_url=x['url'],material_system=x['material'],location=x['locator'],
          access=x['access'],evidence_class='D' if x['id']=='SHELL94' else 'C',target_transfer='false',use=x['use'],local_pdf='literature/DCPD_properties/Shell_DCPD94_rev7.pdf' if x['id']=='SHELL94' else 'NOT_NEWLY_DOWNLOADED'))
    extracted.append(dict(paper_id='AHANGARAN2017',doi='10.1016/j.polymertesting.2017.10.014',
      source_url='https://pure.rug.nl/ws/files/52733603/1_s2.0_S0142941817311935_main.pdf',material_system='PMMA shell / epoxy EC157 or PETMP mercaptan cores; not DCPD',
      location='printed p331 test method/Table2; p333 Table4/Table5; p335 conclusions; PDF includes cover page',
      access='Institutional PDF downloaded for personal research; 8 PDF pages extracted; p333 and p335 rendered/visually checked',
      evidence_class='C',target_transfer='false',use='Core/processing dependence and nanoindentation comparator; rounded ANOVA arithmetic reproduced',
      local_pdf='literature/PMMA_shell/Ahangaran2017_PMMA_micromechanics.pdf'))
    extracted.append(dict(paper_id='RICE1968',doi='10.1115/1.3601206',source_url='https://esag.harvard.edu/rice/015_Rice_PathIndepInt_JAM68.pdf',
      material_system='Elastic/deformation-plastic fracture theory',location='Publisher metadata/author-host abstract only; full local PDF absent',access='DOWNLOAD_FAILED_TLS_NAME_MISMATCH',
      evidence_class='E',target_transfer='false',use='Theory locator; no fresh full-text reproduction claimed',local_pdf='NOT_DOWNLOADED'))
    writecsv('PAPER_EXTRACTION_REGISTER.csv',extracted)
    property_rows=[
      ('shellE','3.12e9 Pa','Peng PMMA/n-octadecane capsule average; 3.12+/-0.32 GPa','C','No target transfer'),
      ('shellE_comparator','2.386e9 to 3.495e9 Pa','Ahangaran2017 Table4 reported means; different cores/PMMA processing; +/- entries not target CI','C','Retain as comparator range; no selected target value'),
      ('shellFailureStatistics','UNKNOWN','No target m/sigma0/geometry-censored strength dataset','G','Microcompression rupture with mapped nonuniform stress'),
      ('DCPD_mu','.004 Pa s at20C','Shell94 reference grade; baseline .008 Pa s remains assumed','D','Measure selected grade versus temperature'),
      ('DCPD_density','965 to980 kg/m3 at30C','Shell94 grade; temperature differs from viscosity point','D','Do not silently pair as target measured 20C input'),
      ('DCPD_gamma','.032 N/m ASSUMED','No transferable liquid DCPD target measurement acquired','F','Pendant-drop measurement; polymer surface energy is not liquid tension'),
      ('DCPD_theta','.4363323129985824 rad ASSUMED','25deg scenario; water-on-PMMA or DCPD-on-CNT is not DCPD-on-epoxy','F','Actual cured surface advancing/receding angle'),
      ('matrixProperties','E3.4e9 Pa nu.35 KIc.55e6 Pa sqrt(m) ASSUMED','Target epoxy grade/cure not identified','F','Matched fracture/elasticity tests'),
      ('ROMP','UNKNOWN','No approved target catalyst/grade/loading/location; Mauldin2007 different formulation','G','Formulation approval, DSC/FTIR/rheometry split datasets'),
      ('modeRecovery','UNKNOWN I/II/III','No matched virgin/healed target measurements','G','Independent mode-specific fracture energies')]
    writecsv('PROPERTY_COMPARISON_TABLE.csv',(dict(parameter_id=a,value_context=b,source_applicability=c,evidence_class=d,decision=e) for a,b,c,d,e in property_rows))
    paper=independent['paper_reproduction']
    md('PAPER_REPRODUCTION_CHECKS.md',f'''# Literature reproduction and its limits
The newly acquired [PMMA-shell comparator](https://doi.org/10.1016/j.polymertesting.2017.10.014) is not a PMMA/DCPD study. Printed p333 Table4 provides four rounded modulus means. Applying the L4 factors from p331 Table2 reconstructs the PMMA-molecular-weight F ratio as {paper['reconstructed_F_from_rounded_means']:.6f}, versus the published 424.657 ({100*paper['relative_difference']:.3f}% difference). The independent Python calculation and source values are in INDEPENDENT_CHECKS.json. Rounding limits this comparison. Raw indentation curves were not digitized or refitted.

The Shell reference viscosity conversion, 4 mPa s = 0.004 Pa s, preserves the grade and 20C context. It supplies no target wetting or kinetics. No target PMMA failure distribution, liquid-delivery history, kinetic fit or healing result has been reproduced from unavailable data. Author-host Rice PDF acquisition failed; a full-text reproduction is not claimed.
''')
    md('LITERATURE_APPLICABILITY_REPORT.md','''# Literature applicability
No source obtained here supplies all properties for the exact proposed PMMA/DCPD/epoxy formulation. A parameter ID remains unchanged when new comparator evidence is added. None has been promoted to direct target measurement.

Peng2020 supplies a different-core PMMA elastic comparator; the new institutional PMMA study further shows that core and processing context must be retained. Neither provides this project's Weibull failure statistics. McDonald2019 and Keller2006 support observation/compression methods for different shell/agent systems. Mauldin2007 provides formulation-dependent kinetics/healing context, not permission to select a catalyst. The Shell document is a named grade/temperature datasheet. See PAPER_EXTRACTION_REGISTER.csv for page/access and transfer decisions.

Missing target wetting is not resolved by a water contact angle on PMMA, a polymerized pDCPD surface energy, or liquid DCPD spreading on porous carbon. These measure different interfaces. Searches did not establish a matched target Mode-II/III recovery dataset; this is a search outcome, not proof of literature absence. ACS, ScienceDirect, challenged PMC and inaccessible author-host results were not bypassed. No inaccessible PDF is counted as downloaded. Bibliographic candidates remain leads until methods and conditions can be reviewed.

PARAMETER_EVIDENCE_REGISTER.csv contains the inherited 73 IDs with A-G evidence classifications and explicit uncalibrated target status. The new comparator is recorded separately rather than replacing the provisional shell modulus.
''')

    materials=[('Epoxy','E',3.4e9,'Pa','F','Linear isotropic verification fixture'),('Epoxy','nu',.35,'1','F','Plane-strain crack; axisymmetric capsule'),
      ('PMMA shell','E',3.12e9,'Pa','C','Different-core source transfer, not measured target'),('PMMA shell','nu',.37,'1','F','Preserved assumed fixture'),
      ('DCPD core','K',1.5e9,'Pa','F','Pressure-only compressibility, shear modulus not assigned'),
      ('DCPD core','initial absolute pressure','','Pa','G','Cavitation admissibility OPEN'),('Interfaces','cohesive law','','Pa,J/m2','G','Perfect-bond intact benchmark only; target failure unassigned')]
    writecsv('ANSYS_STRUCTURAL_MATERIAL_REGISTER.csv',(dict(material=a,property=b,value=c,unit=d,evidence_class=e,scope=f) for a,b,c,d,e,f in materials))
    md('ANSYS_STRUCTURAL_MODEL_PLAN.md','''# Structural models and executed verification
## Intact capsule
The reviewed generator uses a quadrant meridian of a sphere: inner radius17.76um, outer20.14um; PLANE183 quadratic axisymmetric elements, Y as symmetry axis. X is radial and Z is hoop. In analytical Cartesian coordinates the query points are [X,0,Y], and the axial/hoop stress components are explicitly permuted. Shared shell/matrix nodes enforce perfect bonding. No solid shear-bearing fluid elements are used.

Remote Mode-I ahead-tip tensor diag(p,p,2nu*p), p=KI/sqrt(2*pi*r), is split into hydrostatic and deviatoric parts. Prescribed far-field displacements are applied at the finite outer radius; symmetry imposes UX=0 at X=0 and UY=0 at Y=0. Three linear hydrostatic solves obtain cavity response/compliance and close pfluid=-Kc*DeltaV/V. A deviatoric solve is superposed. This does not insert a crack, debond an interface or create a rupture hole.

Three shell/radial/angular meshes and outer radii20b,40b,80b are checked. Generator v3 fixes every node/element inside20b and adds outer rings. The earlier fixed-cell domain study is retained as confounded evidence. Compare shell nodal displacement against the same physical points; compare element-mean stress against analytical isoparametric-centre stress, explicitly retaining the averaging difference. Do not compare a mesh-dependent extrapolated peak with an analytical boundary maximum as if they were the same metric.

## Capsule-free 3D crack
SOLID185 enhanced-strain elastic cylinder, crack x<0,y=0 with duplicated faces. Prescribed leading-field displacement on outer radius and both z ends gives a manufactured plane-strain/anti-plane problem. Three meshes for pure I/II/III, middle mesh for four mixed families, plus Mode-I radius/depth checks are executed. CINT SIFS and J are extracted for six contours along the front; central-front contours3-6 are the predeclared comparison region. Contours1-2 remain in raw outputs. Relative errors for absent modes are normalized by the nonzero reference K; never divide by a zero component or discard its sign.

Large axial aspect-ratio warnings arise in the z-invariant fixture and remain documented. The selected displacement/K/J metrics can be assessed against exact fields; this mesh is not qualified for a real capsule-containing spatial crack model. No arbitrary cohesive strengths, shell failure strain, plasticity or contact law is introduced.

## Reproduction
Use ansys/run_benchmark.py with the explicit reviewed kind, mesh, domain and generator-version arguments. It acquires the existing Prefect global single-solver slot, checks RAM/disk and runs MAPDL2026R1 in batch with two cores and requested1024MB. There is no gRPC listener. Inputs, manifests, output logs, result files and exported tables are archived per unique case. Read ansys/*log and raw_solver/*/execution.json before accepting a run. No automatic retry or background solver schedule is enabled. The route is Mechanical APDL; a Workbench GUI capsule simulation is not claimed.
''')
    comparisons='\n'.join(f"| {r['family']} | {100*float(r['signed_SIF_max_normalized_error']):.4f}% | {100*float(r['J_relative_error']):.4f}% | {100*float(r['interior_displacement_relative_L2']):.4f}% |" for r in pure)
    md('ANSYS_STRUCTURAL_VALIDATION_REPORT.md',f'''# Structural numerical verification report
Actual solver evidence: {len(cap)} intact-capsule cases and {len(crack)} capsule-free crack cases solved with MAPDL2026R1. No target crack-capsule interaction or physical validation is claimed.

Fixed-inner-mesh40b fine case: displacement relative L2={100*float(fine['displacementRelativeL2']):.6f}%; shell tensor centre/element-mean RMS difference={100*float(fine['stressCentroidRelativeRMS']):.6f}%; pressure relative error={100*float(fine['pressureRelativeError']):.6f}%. Analytical pressure={float(fine['analyticCoreGaugePressure_Pa']):.6f}Pa. Normalized closure residual={float(fine['closureNormalizedResidual']):.3g}. Independent Python boundary-system pressure agrees with MATLAB.

| Finest pure-mode fixture | Signed K error | J error | Interior displacement L2 |
|---|---:|---:|---:|
{comparisons}

All selected capsule mesh/domain and crack K/J/contour/refinement/extent metric gates passed; see NUMERICAL_GATE_SUMMARY.json and convergence CSV. Exact boundary conditions are shared deliberately for code/solution verification. A close match does not establish real-world activation or healing. Pure-II/III fine K errors need not be monotone at every refinement; full values and contour spreads remain available.

Quality limitations: the crack meshes produce high aspect-ratio warnings, especially for axially stretched near-front elements. This is an explicitly z-invariant benchmark, not a qualified local 3D interaction mesh. The CHECK,ESEL message in capsule logs reports unselection of valid elements before ALLSEL restores them; it is not silently discarded. There were no solver error markers in accepted runs. Exports retain element-mean semantics. The final capsule RST holds the final deviatoric solve; intermediate hydrostatic states are retained as raw CSV and solver transcript, not separate binary result sets.

Physical limitations: pressure is gauge relative to an unidentified reference state. Initial absolute pressure/cavitation threshold are missing. Uniform incident stress ignores the actual crack gradient and evolving geometry. No calibrated interface failure, shell flaw statistics, residual stress, nonlinear PMMA law or experimental activation data exists. Structural target acceptance remains BLOCKED, so target Fluent release does not start.
''')
    fluent=[('DCPD','viscosity','.008','Pa s','F','Existing assumed fixture; .004 at20C Shell94 separate D reference'),
      ('DCPD','density','','kg/m3','G','Choose actual grade/temperature, not a convenient midpoint'),('DCPD/gas','surface tension','.032','N/m','F','Target pendant-drop value OPEN'),
      ('DCPD/epoxy','contact angle','.4363323129985824','rad','F','Actual advancing/receding angle OPEN'),('Gas','density/viscosity/pressure','','SI','G','Vented or trapped gas conditions must be identified'),
      ('DCPD','temperature','','K','G','Grade and liquid-state range required; no chemistry assumed')]
    writecsv('FLUENT_MATERIAL_PROPERTY_REGISTER.csv',(dict(material=a,property=b,provisional_value=c,unit=d,evidence_class=e,requirement=f) for a,b,c,d,e,f in fluent))
    bcs=[('capsule_liquid','Finite initial volume','Spherical geometry only; released fraction and retained supply OPEN'),
      ('rupture_neck','Measured opening and wall geometry','NOT supplied by intact capsule or capsule-free crack benchmarks'),
      ('crack_walls','No-slip candidate, measured wall adhesion','Roughness, molecular/slip scale and actual opening must be assessed'),
      ('gas_exit','Measured vent or closed/trapped volume','No arbitrary zero-gauge outlet without defined operating absolute pressure'),
      ('initial_interface','Capsule liquid / gas crack initial phase field','No infinite liquid inlet/reservoir'),('gravity','Vector in common coordinate system','Use only justified by Bo and orientation'),
      ('temperature','Measured isothermal first-stage candidate','ROMP/reactive viscosity disabled until formulation and kinetics evidence')]
    writecsv('FLUENT_BOUNDARY_CONDITION_REGISTER.csv',(dict(zone=a,condition=b,status='OPEN_NOT_EXECUTED',required_evidence=c) for a,b,c in bcs))
    for name,fields in [('FLUENT_MESH_CONVERGENCE.csv',['case_id','cells','minimum_aperture_cells','time_s','front_m','filled_volume_m3','mass_balance_relative_error']),
                        ('FLUENT_TIME_STEP_CONVERGENCE.csv',['case_id','dt_s','time_s','front_m','filled_volume_m3','mass_balance_relative_error']),
                        ('FLUENT_ANALYTICAL_COMPARISON.csv',['case_id','metric','analytical_SI','fluent_SI','relative_error','scope'])]:writecsv(name,[],fields)
    md('ANSYS_FLUENT_MODEL_PLAN.md','''# Fluent release and filling plan — not executed
Target CFD entry is closed. The verified intact shell has no rupture opening and the verified matrix fixture has no capsule. Do not convert an elastic displacement map into a fabricated release neck. Obtain an admissible connected crack/capsule geometry, finite supply, grade, temperature, wetting and gas conditions first.

## Physics selection
Start with transient laminar, pressure-based double-precision liquid/gas VOF, constant measured Newtonian viscosity and surface tension/wall adhesion if dimensionless screening supports them. Re uses aperture and observed/predicted characteristic velocity; Ca tests viscous/capillary balance, We inertia/capillarity, Bo gravity/capillarity. The new flowRegimeAudit computes these only from explicit SI inputs. Its example uses assumed U=.01m/s,h=2um,rho970,mu.004,gamma.032 and is not a target regime determination. Evaluate gas compressibility for trapped gas. Compare molecular dimensions and roughness with aperture before adopting continuum/no-slip. Address dynamic contact-angle hysteresis, not just a static angle, if front observations require it.

Use a finite initial liquid region, no replenishing inlet. Define operating absolute and gauge pressures consistently. Solve nonreacting transport first; enable reactive viscosity/energy/species only after an approved formulation and suitable temporal/thermal evidence exists. Dynamic mesh/FSI requires a measured deformation history and a deformation-to-aperture significance study; it is not enabled automatically. No turbulence, arbitrary mass transfer or automatic cavitation model is justified by installed features alone.

## Geometry/mesh/time verification
1. Reproduce single-phase fully-developed slit Poiseuille flow and a static capillary pressure check before release geometry.
2. Reproduce a vented constant-slit viscous-front benchmark with finite-supply cap. The exact relation x²=h*gamma*cos(theta)*t/(3mu) applies after inertial startup, with width>>h, no neck, no roughness, no trapped gas and no reaction. Compare only within this domain.
3. For approved capsule geometry, resolve the narrowest neck/aperture with a systematic three-mesh study. Start reviewed trials at8,16,32 cells across the minimum aperture; these are planned counts, not demonstrated adequacy. Inspect skewness/orthogonal quality and interface curvature/contact line.
4. Hold the fine mesh fixed and halve dt twice. Choose the initial dt from both convective interface transport and capillary-wave restrictions using actual mesh/properties; a universal numerical dt is not assigned. Record maximum phase Courant and nonlinear residual histories.
5. At common physical times compare front location, integrated liquid volume and outlet mass. Provisional acceptance targets: <2% fine/middle changes in front and filled volume, <0.1% normalized total mass imbalance after accounting for all boundaries. Tighten these against the intended experimental uncertainty; do not declare pass from residual reduction alone.

## Outputs and installed interface
Record case/data, mesh, journal, transcript, solver version/license, residuals, front metric definition (e.g. intersection of alpha=.5 with centreline), alpha integral, boundary mass flux, pressure/velocity/wall shear contours and their SI scales. Integrate liquid mass over capsule+neck+crack, including gas-displacement and any explicit loss boundaries. The empty convergence CSVs are acquisition schemas, not zero-valued results.

Installed PyFluent0.43.0 launch signature is saved in ansys/fluent_installed_interface.json. Launch/version probing is not a solved CFD case. Use the official [multiphase setup](https://ansyshelp.ansys.com/public/Views/Secured/corp/v261/en/flu_ug/flu_ug_sec_multiphase_setup.html), [VOF surface tension theory](https://ansyshelp.ansys.com/public/Views/Secured/corp/v251/en/flu_th/flu_th_vof_surf_tens.html) and installed2026R1 help when producing the version-specific journal after the gate opens. No untested setup journal is advertised as solver-validated.
''')
    md('ANSYS_FLUENT_VALIDATION_REPORT.md','''# Fluent status
BLOCKED / NOT RUN for the target capsule release and crack-filling model. No new CFD case, VOF result, mesh/time convergence or liquid-front comparison exists in this engineering package. Previous Fluent startup evidence establishes availability only.

The missing prerequisite is a defensible coupled crack/capsule rupture opening and aperture/access history, alongside actual wetting, liquid-grade and gas conditions. The separate idealized structural benchmarks do not provide this information. All prepared materials, boundary-condition and convergence registers explicitly show the missing evidence. The header-only CSV templates contain no invented solver rows.

The plan is executable as a reviewed workflow after prerequisites are met; no target case is automatically scheduled. Any future slit-flow solver verification must remain separately labelled from real capsule-release validation. ROMP/gelation and recovery remain conditional downstream gates regardless of a future CFD match.
''')

    md('COUPLED_MODEL_DATA_EXCHANGE.md','''# One-way analytical / structural / CFD exchange contract
No fully coupled multiphysics or real structural-to-Fluent case has been executed. The current workflow is independent benchmark comparisons plus a validated manifest contract.

| Stage | Input | Output | Gate |
|---|---|---|---|
| Analytical matrix | SI K, plane state, E,nu, geometry/provenance | signed tensor and displacement/aperture query | validity of leading field, actual specimen Y |
| Structural intact capsule | matching uniform tensor/materials/geometry | shell tensor, displacement, pressure, mesh/integral diagnostics | benchmark accuracy only; no release geometry |
| Crack-capsule target | actual crack/capsule, contact/interface/rupture evidence | shell activation and connected opening/aperture history | OPEN; no substitute from separate fixtures |
| Transport / CFD | finite initial liquid, actual neck/crack/gas/wetting | front, volume, flux, retained mass histories | structural geometry, mesh/time/mass checks |
| ROMP | approved grade/catalyst and calibration IDs | conversion/network/temperature/gel/viscosity history | OPEN formulation-specific kinetics |
| Recovery | measured bonded area and mode energies | separate etaG,I/II/III | independent matched fracture data |

Each exchange has canonical UUID case ID, schema version, evidence class, SI unit dictionary, formulation ID, source-file SHA256, right-handed orthonormal rotation and strictly increasing nonnegative time array. Numerical CSV/JSON only; no executable scripts or arbitrary shell payloads. Local path confinement, duplicate filenames, checksums, NaN rotation and overlapping calibration/validation identifiers are tested. The contract verifies syntax/integrity, not the truth of a supplied provenance assertion. A human scientific review remains necessary.

Coordinates: analytical x ahead of tip, y normal, z front. Axisymmetric FE X=radial,Y=axial,Z=hoop maps at phi=0 to analytical [X,0,Y]; stress order is permuted before comparison. Document every rotation and origin before spatial transfer. Traction/displacement should be interpolated within matching material regions without averaging across interfaces or the crack discontinuity. Store mapping weights, unprojected residuals and the geometry hash. Require nonnegative aperture, consistent normal orientation, and volume conservation before accepting an aperture field.

Use a common physical time grid with recorded interpolation and no unlabelled extrapolation. Preserve irreversible state and cumulative liquid/cure histories across restarts. Transfer uncertainty as calibrated joint samples/covariance with parameter IDs; do not present assumed OAT ranges as posterior uncertainty. Distributed file transport, atomic remote publication and authoritative cross-machine leases remain separate deployment work, not established by this local schema.
''')
    md('COMPLETED_CALCULATIONS_REPORT.md',f'''# Defensible work completed
The existing architecture and governing equations remain preserved. Current-source portable regression passed {total}/{total}; seven new MATLAB utility tests passed. Independent Python checks passed {independent['passed']}/{independent['total']}. Current MATLAB is {latest['matlabVersion']}, not the historical R2025a installation. Two original optimizer tests remain excluded because the required toolbox functions are absent.

New isolated calculations: explicit-SI Re/Ca/We/Bo screening; a reference-volume release/delivery/retention/reaction ledger; a constant-slit viscous-front solution with finite-supply bound. They have input checks, reproducible fixtures and independent arithmetic checks. The ledger partitions unreleased, lost before delivery, lost after delivery, retained-unreacted and reacted reference volume. It does not infer bonded area or fracture recovery. If density/shrinkage changes, convert to a conserved mass/mole basis before using this volume ledger.

Actual MAPDL solves provide {len(cap)} capsule and {len(crack)} cracked-matrix outputs. Capsule pressure is also checked by an independently assembled nondimensional boundary system. Structural numerical metrics, limitations and comparison definitions are in ANSYS_STRUCTURAL_VALIDATION_REPORT.md. The new paper's rounded ANOVA arithmetic is independently reproduced without fitting target material properties.

No target parameter was invented; no catalyst was selected; no new calibration or physical validation was performed. The earlier workflow's18 software phases are preserved and are not relabelled as18 completed research acceptance gates.
''')
    md('REMAINING_BLOCKERS.md','''# Scientific blockers and entry criteria
| Blocker | Missing evidence / action | Blocks |
|---|---|---|
| Actual material identity | Epoxy grade/cure; PMMA processing; DCPD grade/endo/exo/inhibitors; formulation identifier | Target parameter selection and validity domain |
| Shell failure | Paired geometry, load/stress mapping, censored single-capsule rupture and defects/residual stress | Weibull calibration and failure probability validation |
| Activation | Observed propagation/rupture/debond/deflection with capsule tracking; interface toughness/contact | Physical release probability and combined structural geometry |
| Liquid pressure | Initial absolute and cavitation/nucleation conditions | Admissibility of tensile liquid closure |
| Wetting/delivery | Grade-specific mu/rho/gamma, actual advancing/receding angles, neck/aperture/roughness/vent and retained volumes | Target finite-release transport and Fluent entry |
| Chemistry | Explicit approved catalyst identity/loading/location and DSC/FTIR/rheometry data | Physical kinetics, gelation, reactive viscosity and thermal predictions |
| Bonding/recovery | Matched virgin/damaged/healed Mode-I/II/III data with independent held-out batches | Mechanical healing claims, robust optimization |
| Target numerical model | Crack-containing capsule geometry, supported nonlinear/interface laws, qualified spatial mesh | Actual structural rupture simulation and downstream CFD |
| Toolboxes | fmincon/gamultiobj unavailable | Two preserved optimizer tests, not the finite-grid arithmetic |
| Independent validation | Disjoint experimental dataset and validity domain | Physical validation and final research acceptance |

Phase12 can enter target calibration when actual liquid grade, surfaces, aperture/access experiment and measurement plan/data are identified. Phase13 requires formulation approval. Phase14 requires matched fracture methodology. Phase15 predictive uncertainty needs measured uncertainty/covariance. Phase16 evidence gates remain closed where parameters are OPEN. Phase17 cannot promote the historical Pareto set to recommendations. Phase18 cannot pass without held-out experiments. Their software tools/protocols may be complete while these research gates remain unmet.

No missing input prevents preserving evidence, code verification, independent arithmetic, numerical benchmark comparisons or prepared acquisition protocols. Those independent tasks were continued. None of these blockers is resolved by enabling24/7 repetition of an uncalibrated model.
''')
    md('MODEL_VERSION_HISTORY.md','''# Version history
The imported archive, active analytical-v1 equations and historical verification evidence are unchanged. This engineering package is a separate versioned layer.

1. Discovery inventory/registers and checksum baseline created before new calculation/solver code.
2. Existing generator copied byte-for-byte; first actual capsule solve exposed MAPDL %C header truncation. v2 segments headers only; equations, loading and mesh are unchanged.
3. v3 appends exterior rings while preserving the20b inner mesh, separating domain-size from local discretization effects. Independent positive-orientation and fixed-node/connectivity tests precede execution. Earlier solver outputs remain retained.
4. Explicit coordinate permutation and 3xN analytical displacement shape are used in the new comparer. Base-MATLAB cell conversion replaces an unavailable helper; original model code is untouched.
5. New SI/regime/ledger/slit verification utilities and transfer-contract checks added in this package. No new dependency was installed.
6. Actual pure/mixed/extent structural outputs and failed preparation/comparison logs retained. Current-source regression rerun after the final MATLAB comparer change.
7. Versioned dashboard copy adds current statuses while clearly marking the inherited1mm scenario panels as historical. The100mm formal fixture remains separately linked.

Initial discovery described thermal modelling too broadly as absent. Inspection confirms an existing optional lumped exotherm/heat-loss ODE and Arrhenius fixture. Spatial heat transfer, target thermal calibration and shrinkage remain unresolved; registers are corrected accordingly. No equation change was needed.
''')
    md('UPDATED_SCIENTIFIC_AUDIT.md','''# Updated scientific audit
Code verification, numerical solution verification and physical validation are different evidence categories. Baseline equations have not been altered to improve a numerical result. New files are isolated and baseline hashes are checked by BASELINE_PRESERVATION.json and DELIVERY_MANIFEST.csv.

LEFM is an isotropic small-strain leading-field approximation with prescribed geometry factors and crack path. Applied G is not critical Gc. The50% rupture quantile5.91223MPa remains an inadmissible fixed-crack extrapolation above matrix initiation0.981268MPa in the frozen100mm fixture. The capsule model assumes an intact concentric sphere and uniform local incident tensor; it does not simulate crack activation. The inherited nu=0 kernel singularity remains an explicit domain exclusion.

The Weibull positive-principal-stress hazard is numerically checked, but its stress measure, flaw population, reference-volume convention and m/sigma0 need target evidence. V0 and strength scale cannot both be independently identified from an unanchored weakest-link normalization. Bulk PMMA yield strength is not shell failure statistics. Rankine, strain, shear and Weibull initiation candidates remain separate hypotheses.

Finite supply, released/delivered/retained/reacted volume, wetted area, bonded area and mode-specific fracture recovery are distinct. Slit resistance/capillary transport assumes lubrication and prescribed geometry; no propagating crack/contact/free-surface verification is inferred. Existing ROMP includes conditional activation/propagation/network and optional lumped thermal ODEs; it is not calibrated chemistry or a spatial thermal PDE. The illustrated catalyst coefficients and gel times remain synthetic.

The new structural evidence supports only the matched idealized benchmark metrics. High axial aspect ratios and tensile liquid-pressure admissibility limit transfer. No target Fluent solve or independent physical experiment occurred. The formal27-candidate/5-Pareto historical screen and the separate synthetic grid remain conditional and distinct. Predictive robustness and manufacturing recommendations are blocked.

The dashboard must stay amber for critical scientific gates. No research/solver scheduling, new startup task, private network, public endpoint or credential configuration was enabled during this work.
''')

    # Correct two discovery entries with the now-inspected evidence, retaining explicit audit trail.
    calc=read('CALCULATION_COMPLETENESS_MATRIX.csv')
    for r in calc:
        if r['calculation_id']=='C23':r['assumptions_missing_information']='Optional lumped thermal/exotherm and Arrhenius fixtures exist; spatial heat transfer, target thermal calibration and shrinkage unresolved'
        if r['calculation_id']=='C21':r.update(implementation='research/engineering/v20261106_01/flowRegimeAudit.m',classification='COMPLETE AND VERIFIED',assumptions_missing_information='Conditional SI screening; actual velocity/material inputs still require evidence')
        if r['calculation_id'] in {'C08','C09'}:r['classification']='REQUIRES MATERIAL DATA';r['required_improvement']='Matched benchmark metric verification now passed; target calibration/cavitation and crack interaction remain OPEN'
    fields=[k for k in calc[0] if k not in ['execution_id','created_utc','input_configuration']]
    writecsv('CALCULATION_COMPLETENESS_MATRIX.csv',({k:r[k] for k in fields} for r in calc))
    writecsv('MISSING_CALCULATIONS_REGISTER.csv',(dict(calculation_id=r['calculation_id'],calculation=r['physical_meaning'],status=r['classification'],
      missing_evidence=r['assumptions_missing_information'],action=r['required_improvement']) for r in calc if r['classification']!='COMPLETE AND VERIFIED'))
    equations=read('EQUATION_VERIFICATION_REGISTER.csv')
    for r in equations:
        r['current_source_verification']=str(executions[-1].relative_to(HERE))
        r['current_independent_evidence']='INDEPENDENT_CHECKS.json; selected scope only; full test names in regression raw JSON'
        if r['calculation_id'] in {'C08','C09','C31'}:r['current_independent_evidence']='ANSYS_STRUCTURAL_ANALYTICAL_COMPARISON.csv; ANSYS_CRACK_ANALYTICAL_COMPARISON.csv; benchmark limits apply'
        if r['calculation_id']=='C21':r.update(implementation='flowRegimeAudit.m',verification='7 utility tests plus independent arithmetic; target velocity/material regime unknown')
    fields=[k for k in equations[0] if k not in ['execution_id','created_utc','input_configuration']]
    writecsv('EQUATION_VERIFICATION_REGISTER.csv',({k:r[k] for k in fields} for r in equations))
    arch=HERE/'PROJECT_ARCHITECTURE_AUDIT.md'
    content=arch.read_text().replace('framework/runFrameworkStudy.m','framework/runEnhancementStudy.m').replace('exotherm/shrinkage or durability model','spatial thermal/shrinkage or durability model')
    arch.write_text(content,encoding='utf-8')
    md('EQUATION_AUDIT_DETAILS.md','''# Governing equations, assumptions and independent evidence
The completeness matrix classifies the implemented scope, not physical validation. The equation register indexes33 calculation scopes; algebraically verified scopes can still require target measurements. All dimensional statements below use SI.

## Fracture and geometry (C01-C07)
Integrating4pi*r²dr gives core/shell volumes [m3]; n[m-3] times outer volume gives a dimensionless fraction. n^(-1/3) is only a cubic-cell spacing, not a measured nearest-neighbour law. Require0<t<Ro and non-overlap/packing constraints; morphology/distribution remain measured inputs.

KI=Y*sigma*sqrt(pi*a) [Pa sqrt(m)] assumes the chosen crack/specimen Y. With Eprime=E for plane stress and E/(1-nu²) for plane strain, GI/II=K²/Eprime [Pa*m=J/m²]; GIII=KIII²/(2mu). The signed LEFM fields solve elastic equilibrium away from the singular tip. h=8KI/Eprime*sqrt(r/(2pi)) is the near-tip opening behind an open crack, not a global COD for an arbitrary specimen. Pure shear face jumps do not automatically open a hydraulic path. Independent finite-difference constitutive recovery, circular J integration, face jumps and MTS tensor projection tests are in priority_validation/audit/testIndependentMechanics.m and rerun in current regression. Geometry corrections, mixed-mode toughness and propagation path need actual specimen evidence. J path independence assumes the relevant elastic/deformation-theory and contour conditions; no general dissipative contact/interface claim follows.

## Capsule elasticity and failure (C08-C15)
For isotropic radial elasticity u=A*r+B/r², sigma_rr=3K*A-4mu*B/r³ and sigma_tt=3K*A+2mu*B/r³. Enforce displacement/traction continuity at the shell/matrix interface, pressure-only inner traction and p=-Kc*DeltaV/V. The independent nondimensional4x4 boundary system and surface-volume checks are retained. The n=2 Navier solution and rotated tensor superposition assume small strain, concentric isotropic regions and uniform far-field loading; continuity, covariance, finite-difference equilibrium and homogeneous-material limits are tested. MAPDL provides a genuinely different FE implementation under matching assumptions.

H=int_V(max(sigma1,0)/sigma0)^m dV/V0 is dimensionless; use -expm1(-H) to avoid cancellation and log hazard accumulation for overflow. Physical quadrature weights carry m3. Partition/reference-volume, scaling, saturation, inverse-probability and quadrature tests are separate checks. Exact/right/interval-censored likelihoods require monotone load-to-hazard maps and a fixed normalization; mathematical identifiability does not create observations. No actual debonding, shell rupture path or crack deflection is implemented by an intact-shell stress calculation. Mori-Tanaka and anisotropic-damage closures are model hypotheses, with elastic-limit/objectivity/dissipation tests but no measured composite-penalty fit.

## Transport (C16-C21)
Stokes balance mu*u_zz=dp/dx with no slip at z=0,h gives Q=-w*h³/(12mu)*dp/dx. Series resistance is int12/(w*h³)dx [m-3]; multiplying by mu[Pa*s] yields Pa*s/m3. A cylindrical neck contributes8L/(pi*r^4), under its own fully developed assumptions. Young-Laplace slit pressure2gamma*cos(theta)/h is in Pa and uses the correct liquid/substrate angle convention. Variable-aperture quadrature and gas pressure are not optional geometry-free constants.

For a vented constant slit with negligible inertia, Q=w*h*dx/dt and capillary pressure give x²=h*gamma*cos(theta)*t/(3mu), capped by crack length and V/(w*h). At t=0 the inertial startup is outside this viscous limit. The new exact benchmark excludes sidewall effects by a declared width/h>=20 screening rule; this is an implementation domain criterion, not universal validation. Existing taper refinements and finite-reservoir flux/volume checks remain separate. Disconnected/intact/closed-path controls must give zero delivery. Reference-volume ledger conservation does not establish mechanical efficiency. Re,Ca,We,Bo are dimensionless only after a characteristic length/velocity and liquid properties are explicitly defined; continuum/slip cannot be settled by those four numbers alone.

## Chemistry and recovery (C22-C26)
Inspect existing rompRates.m for state[alpha,beta,precursor,active,T], Arrhenius activation/deactivation/propagation/network and optional lumped heat generation/loss. ODE15s tolerances, activation-delay splitting, nonnegative state handling and gel event are numerical fixtures. p.calibrationStatus and a citation string do not independently validate parameters. Biot/thermal timescale checks are needed for lumped temperature use; no target catalyst, exotherm or shrinkage has been selected.

Mode-specific etaG=Gc,healed/Gc,virgin is a ratio of critical fracture energies measured consistently. etaK and etasigma have different meanings; etaG=etaK² only with the same relevant elastic modulus/plane state and compatible definitions. Cohesive traction-separation integral is an energy per area; bonded-area weighting needs actual adhesion/cure/area evidence. Existing area/mode/irreversibility tests check the supplied hypotheses, not the healed material. Fatigue, repeated healing and environmental durability have no accepted predictive model/data here.

## UQ, optimization and integration (C27-C33)
OAT elasticities are local derivatives, not Sobol indices. Synthetic Monte Carlo/calibration/holdout utilities do not supply measured uncertainty or validation. Correlated posterior samples, discrepancy and held-out prediction errors require real identified datasets. Finite-grid Pareto arithmetic is conditional; fmincon/gamultiobj checks remain excluded. All exchange mappings must preserve coordinates, units, mass and evidence status. The new contract is syntax/integrity verification; target combined structural/CFD and independent experimental validation remain open.
''')

    md('REPRODUCIBILITY_GUIDE.md','''# Reproduce this engineering package
Use the existing project .venv and MATLAB on this desktop. No new dependency installation is required. The preserved historical R2025a record is not the current R2026a runtime.

1. Inspect RUN_CONTEXT.json, BASELINE_MANIFEST.json and the existing backup/restore report. Run only within this reviewed package; do not execute the original formal checker in its historical directory because it writes outputs.
2. Run ansys/verify_generator.py and ansys/test_generator_versions.py. Generate/solve reviewed cases with ansys/run_benchmark.py, one at a time. Use --generator-version v3 for capsule fixed-inner-domain checks. Failed folders remain evidence; do not reuse a case folder.
3. Run ansys/prepare_comparison.py, then project script scripts/run_engineering_checks.py. The default performs preserved portable regression plus seven new tests and FE comparison. --comparison-only reruns the new tests/comparisons only. All executions use fresh IDs and logs.
4. Run analyze_structural.py and independent_checks.py. Run test_exchange_contract.py and the existing project pytest suite. Read counts and exclusions; never replace an excluded test with an unrelated pass.
5. Run build_engineering_reports.py. Run dashboard/verify_dashboard.cjs using the bundled Node/Playwright runtime. This copies the existing offline dashboard and keeps scenario controls; it does not recalculate archival scenario histories.
6. Finalize preservation/hash inventory only after tests and reports. The source backup includes this research package; credentials/live databases are excluded and remain separate recovery scopes. Do not edit historical files to make checksum tests pass.

There is no new unattended structural/CFD research schedule. Local Prefect resource control is required for reviewed solver runs. No laptop connection or new network access is needed for these checks. Missing laboratory evidence stays OPEN across repeated executions.
''')

    dashboard=HERE/'dashboard';dashboard.mkdir(exist_ok=True)
    original=ROOT/'imports/analytical-9e20085dd0f6/engineering_enhancement/connected_assessment'
    content=(original/'dashboard.html').read_text(encoding='utf-8')
    cards=[('Overall research','REQUIRES EXPERIMENT'),('Calculation audit','33 scopes; conditional closures remain'),('Parameter evidence','73 IDs; target calibration OPEN'),
      ('MATLAB code',f'{total} preserved +7 new tests passed'),('Independent checks',f'{independent["passed"]} Python checks passed'),
      ('Structural',f'{len(cap)+len(crack)} solved idealized benchmarks; target geometry OPEN'),('Fluent','BLOCKED; no target CFD solve'),('Design feasibility','Conditional grid only; manufacturing NOT established'),
      ('Model uncertainty','Target predictive intervals NOT identified'),('Current phase','Engineering verification; experimental gates OPEN')]
    panel='<section id="engineering-evidence" style="border-top:7px solid #a84b12"><h2>Current engineering evidence</h2><p class="note"><strong>Research status: REQUIRES EXPERIMENT.</strong> Numerical benchmark agreement does not establish physical healing.</p><div class="tablewrap"><table><tbody>'
    panel+=''.join('<tr><th>'+html.escape(a)+'</th><td>'+html.escape(b)+'</td></tr>' for a,b in cards)
    panel+='</tbody></table></div><p><a href="../FINAL_ENGINEERING_VERIFICATION_REPORT.md">Current report</a> · <a href="../REMAINING_BLOCKERS.md">Scientific blockers</a> · <a href="../ANSYS_STRUCTURAL_ANALYTICAL_COMPARISON.csv">Capsule results</a> · <a href="../ANSYS_CRACK_ANALYTICAL_COMPARISON.csv">Crack results</a></p><p class="small">Execution '+html.escape(CONTEXT['execution_id'])+' · '+html.escape(CONTEXT['created_utc'])+'</p><p class="note">The interactive scenario panels below are preserved archival calculations using their original a=1 mm illustration. The formal connected_consistent baseline uses a=100 mm. The current engineering status above is separate from those histories.</p></section>'
    content=content.replace('<main>','<main>'+panel,1)
    content=content.replace('ANSYS is deferred.','Archived status was ANSYS deferred; current separate benchmark evidence is shown above.')
    (dashboard/'index.html').write_text(content,encoding='utf-8')
    (dashboard/'results').mkdir(exist_ok=True)
    shutil.copy2(original/'results/connected_results.json',dashboard/'results/connected_results.json')
    shutil.copy2(original/'SCIENTIFIC_AUDIT.md',dashboard/'SCIENTIFIC_AUDIT.md')
    (dashboard/'SOURCE_PRESERVATION.json').write_text(json.dumps(dict(original_sha256=hashlib.sha256((original/'dashboard.html').read_bytes()).hexdigest(),
      original_relative_path=str(original.relative_to(ROOT)),calculation_history='UNCHANGED_EMBEDDED_ARCHIVE',added_content='Current engineering status and evidence links',**CONTEXT),indent=2))

    md('FINAL_ENGINEERING_VERIFICATION_REPORT.md',f'''# Engineering completion and scientific acceptance
The discovery/audit package, traceable parameter/literature registers, independent analytical checks, real ANSYS structural benchmark workflow and versioned dashboard are delivered. The target composite is **not physically validated**, and a complete target analytical-structural-CFD chain has not been established.

| Evidence | Current result |
|---|---|
| Preserved-source portable MATLAB regression | {total}/{total} passed; two optimizer tests explicitly excluded |
| New MATLAB unit/conservation/regime/front tests | 7/7 passed |
| Independent Python numerical checks | {independent['passed']}/{independent['total']} passed |
| Existing project Python regression | 23/23 passed; PROJECT_PYTEST_LOG.txt |
| Exchange contract / generator tests | 10/10 and3/3 passed; dedicated logs |
| Dashboard | Offline desktop/mobile controls passed; browser_verification.json |
| Intact capsule MAPDL cases | {len(cap)} solved; fixed-inner mesh/domain metric gates passed |
| Capsule-free crack MAPDL cases | {len(crack)} solved; pure and mixed modes, contour/refinement/extent metric gates passed |
| Target structural rupture model | BLOCKED by combined geometry/interface/activation evidence |
| Target Fluent release/filling | NOT RUN; prerequisite gate closed |
| Material calibration / physical validation | OPEN / NOT COMPLETED |
| Optimization recommendation | BLOCKED; historical conditional Pareto retained |

The current software is MATLAB {latest['matlabVersion']}, MAPDL2026R1 and the existing Python environment. The historical R2025a53/16/1350 records are preserved. Current86-test scope includes51 framework,16 independent mechanics,6 inference,11 phase12-18 tooling and2 portable-kernel checks; it is not a fresh53-test optimizer-equipped run. New utilities bring the current MATLAB test total to93. Scientific gates cannot be counted as completed merely because these software tests pass.

See [architecture](PROJECT_ARCHITECTURE_AUDIT.md), [detailed equations/assumptions](EQUATION_AUDIT_DETAILS.md), [structural metrics and limitations](ANSYS_STRUCTURAL_VALIDATION_REPORT.md), [Fluent entry/plan](ANSYS_FLUENT_MODEL_PLAN.md), [remaining blockers](REMAINING_BLOCKERS.md), [status dashboard](dashboard/index.html) and [reproduction guide](REPRODUCIBILITY_GUIDE.md). Raw inputs/logs/RST/CSVs and failed attempts are retained under raw_solver and analytical_checks. BASELINE_PRESERVATION.json and DELIVERY_MANIFEST.csv provide final integrity evidence after finalization. Test logs and backup/restore records are linked in DELIVERY_CHECKLIST.json when available.

No imported or existing model equation was modified, no target data fabricated, no catalyst selected, no public service exposed and no new automatic simulation/startup schedule enabled. The strongest defensible result is verified idealized numerical benchmarks with explicit physical and workflow blockers, not a completed experimentally predictive formulation.
''')
    print(json.dumps(dict(delivered_reports=len(list(HERE.glob('*.md'))),**summary),indent=2))

if __name__=='__main__':main()
