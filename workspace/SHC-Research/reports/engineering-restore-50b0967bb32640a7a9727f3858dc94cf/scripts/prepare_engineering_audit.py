"""Versioned engineering discovery; never changes imported/model source files."""
from __future__ import annotations
import csv
import datetime as dt
import hashlib
import json
import re
import shutil
import uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'research/engineering/v20261106_01'
IMPORT = ROOT / 'imports/analytical-9e20085dd0f6'
MODEL = ROOT / 'models/analytical-v1/engineering_enhancement'
P11 = ROOT / 'research/phase11/v20261106_desktop_02'


def main():
    OUT.mkdir(parents=True, exist_ok=False)
    context = dict(execution_id='engineering_' + str(uuid.uuid4()),
                   created_utc=dt.datetime.now(dt.timezone.utc).isoformat(),
                   software='Python 3.12; current MATLAB and solver versions recorded by actual runs',
                   input_configuration='Preserved analytical-v1 and formal connected_consistent; conditional SI verification fixtures',
                   target_formulation='PMMA shell / DCPD core / epoxy; actual formulation UNIDENTIFIED',
                   physical_validation='NOT_COMPLETED', structural_authorization='Latest user master prompt reopens local structural verification; no background scheduling')
    (OUT/'RUN_CONTEXT.json').write_text(json.dumps(context, indent=2))
    stamp = '\n\nExecution: `{execution_id}`. UTC: {created_utc}. Software: {software}. Inputs: {input_configuration}.\n'.format(**context)
    def md(name, content):
        (OUT/name).write_text(content.strip()+stamp, encoding='utf-8')
    def table(name, rows, fields=None):
        rows = list(rows)
        fields = fields or list(rows[0])
        with (OUT/name).open('w', newline='', encoding='utf-8') as f:
            w = csv.DictWriter(f, fieldnames=fields + ['execution_id','created_utc','input_configuration'])
            w.writeheader()
            for row in rows:
                w.writerow(dict(row, **{k:context[k] for k in ['execution_id','created_utc','input_configuration']}))
    protected = json.loads((P11/'BASELINE_MANIFEST.json').read_text())['files']
    before = {p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in protected}
    if before != protected:
        raise RuntimeError('Existing baseline no longer matches Phase11 preservation manifest')
    (OUT/'BASELINE_MANIFEST.json').write_text(json.dumps(dict(files=before, **context), indent=2))
    # All files and MATLAB declarations are indexed; regex calls are conservative candidates.
    inventory, matlab, edges = [], [], []
    sources = list(IMPORT.rglob('*')) + list(MODEL.rglob('*'))
    mfiles = [p for p in sources if p.is_file() and p.suffix.lower()=='.m']
    stems = {p.stem for p in mfiles}
    for p in sources:
        if not p.is_file(): continue
        rel = p.relative_to(ROOT).as_posix()
        inventory.append(dict(path=rel, bytes=p.stat().st_size, sha256=hashlib.sha256(p.read_bytes()).hexdigest()))
        if p.suffix.lower() != '.m': continue
        text = p.read_text(encoding='utf-8-sig', errors='replace')
        declarations = [(i,l.strip()) for i,l in enumerate(text.splitlines(),1) if re.match(r'^\s*(function|classdef)\b',l)]
        matlab.append(dict(path=rel, declarations=' | '.join(f'{i}: {l}' for i,l in declarations) or 'SCRIPT',
                           scope='STATIC_INVENTORY; runtime dispatch/dynamic eval not resolved'))
        for call in sorted(set(re.findall(r'\b([A-Za-z]\w*)\s*\(',text)) & stems):
            edges.append(dict(caller=rel, candidate_callee=call, certainty='LEXICAL_CANDIDATE_NOT_RUNTIME_PROOF'))
    table('PROJECT_FILE_INVENTORY.csv', inventory)
    table('MATLAB_FUNCTION_CLASS_INVENTORY.csv', matlab)
    table('STATIC_DEPENDENCY_CANDIDATES.csv', edges, ['caller','candidate_callee','certainty'])

    # One row per auditable model calculation, not one row per filename.
    rows = [
      ('C01','Geometry: radii, volumes, volume fraction','Ri=Ro-t; Vc=4*pi*Ri^3/3; Vs=4*pi*(Ro^3-Ri^3)/3; phi=n*4*pi*Ro^3/3','m,m3,m-3,1','corrected_model/config/ProjectConfig.m; framework/+shm/+mechanics/shellQuadrature.m','COMPLETE AND VERIFIED','Spherical monodisperse fixture; no measured joint distribution','Rerun geometry/regression; paired SEM measurements for target'),
      ('C02','Spacing / population sampling','s=n^(-1/3); geometric non-overlap and seeded sampling','m','corrected_model; framework/+shm/+validation/populationPrecisionStudy.m','REQUIRES MATERIAL DATA','Cube-root spacing is ideal average, not measured nearest-neighbour distribution','3D capsule spatial statistics and packing checks'),
      ('C03','Mode I/II/III stress intensity and signed fields','KI=Y*sigma*sqrt(pi*a); tensor leading-order LEFM superposition','Pa sqrt(m),Pa','framework/+shm/+mechanics/mixedModeField.m','COMPLETE AND VERIFIED','Homogeneous isotropic linear elasticity; singular tip excluded; Y is geometry input','Rerun independent tests; do not assume Y=1 for finite specimen'),
      ('C04','Energy release and plane state','G=(KI^2+KII^2)/Eprime+KIII^2/(2*mu)','J/m2','framework/+shm/+mechanics/mixedModeField.m','COMPLETE AND VERIFIED','Applied G is not Gc; mode-specific toughness remains unknown','Match plane state and actual specimen geometry'),
      ('C05','Crack-face displacement / aperture','h=8*KI/Eprime*sqrt(r/(2*pi)); signed face jumps','m','framework/+shm/+mechanics/faceJumps.m; +transport/aperture.m','COMPLETE AND VERIFIED','Leading field, small-scale yielding, open Mode I; shear alone has no normal gap','Actual roughness/contact and aperture imaging'),
      ('C06','Matrix initiation and fixed-crack quantiles','sigma_init=KIc/(Y*sqrt(pi*a)); invert hazard in stress','Pa','formal_verification; connected_assessment','REQUIRES MATERIAL DATA','5.91223 MPa rupture quantile exceeds 0.981268 MPa initiation; fixed crack extrapolation inadmissible','Measured toughness; propagation and capsule activation observation'),
      ('C07','Mixed-mode propagation criterion','Energy/MTS hypotheses using mode-specific toughness','Pa sqrt(m),J/m2','framework/+shm/+mechanics/mixedModeFractureCriterion.m','REQUIRES EXPERIMENTAL CALIBRATION','No calibrated target mixed-mode envelope; no evolving crack path','Independent mixed-mode fracture tests'),
      ('C08','Hydrostatic concentric liquid shell','Navier radial A*r+B/r^2; p=-Kc*DeltaV/V','Pa,m','corrected_model/phase4/solveThreeRegionHydrostatic.m','REQUIRES NUMERICAL VALIDATION','Perfect bonding, pressure-only core; tension/cavitation not resolved','MAPDL pressure-volume closure benchmark; absolute pressure measurement'),
      ('C09','Deviatoric / rotated full tensor shell','n=2 Navier interface solve; rotated tensor superposition','Pa,m','framework/+shm/+mechanics/threeRegionCapsule.m','REQUIRES NUMERICAL VALIDATION','Uniform incident field, intact sphere; original kernel singular at nu=0','MAPDL axisymmetric comparison and convergence'),
      ('C10','Thick sphere pressure / thin-shell limits','Lame radial/hoop stress; membrane thin limit','Pa','framework/+shm/+mechanics/thickSpherePressure.m','COMPLETE AND VERIFIED','Pressure benchmark does not represent arbitrary crack loading','Retain analytic tests, no thin-shell use for thick t/R without error estimate'),
      ('C11','Shell stress measures / traction continuity','eigenvalues, tensile principal stress, traction=sigma*n','Pa','framework/+shm/+mechanics/tensorMeasures.m; threeRegionCapsule.m','COMPLETE AND VERIFIED','Continuum elastic stress is not a measured failure law','Interface and equilibrium regression'),
      ('C12','Volume Weibull hazard','H=int(max(sigma1,0)/sigma0)^m dV/V0; Pf=-expm1(-H)','1','framework/+shm/+damage/volumetricWeibull.m','REQUIRES EXPERIMENTAL CALIBRATION','m, sigma0 and reference volume convention are not target failure statistics','Censored single-capsule tests; V0 fixed because V0 and scale confounded'),
      ('C13','Weibull inference / censoring','log likelihood exact: log Hprime-H; right: -H; interval: log(exp(-HL)-exp(-HU))','1','research/phase11/v20261106_desktop_02/WEIBULL_PARAMETER_ESTIMATION.m','COMPLETE AND VERIFIED','Estimator verified on synthetic fixtures; no measured fit','Acquire identified censored rupture data and geometry'),
      ('C14','Capsule activation / debonding / crack path','Competing rupture, penetration, deflection and interface failure','N/A','Phase11 failure-mode protocols; no coupled implementation','BLOCKED','No approved cohesive law or observed activation dataset','Time-resolved fracture/capsule imaging and interface characterization'),
      ('C15','Micromechanics matrix property penalty','Mori-Tanaka elastic homogenization and damage compliance hypotheses','Pa,1','framework/+shm/+damage/moriTanaka.m; anisotropicDamage.m','REQUIRES EXPERIMENTAL CALIBRATION','Elastic inclusions/hypotheses are not rupturing fluid-filled population proof','Independent modulus/toughness vs loading measurements'),
      ('C16','Crack volume and connected supply','Vcrack=int(width*h) dx; Vdelivery <= released <= initial','m3','framework/+shm/+transport/profileGeometry.m; finiteReservoir.m','COMPLETE AND VERIFIED','Conditional geometry/access; expected release is not actual filling','Rerun finite supply and negative control tests'),
      ('C17','Slit hydraulic resistance','Rgeom=int(12/(width*h^3)) dx; Q=DeltaP/(mu*Rgeom)','m-3,m3/s','framework/+shm/+transport/profileGeometry.m','COMPLETE AND VERIFIED','Lubrication, Newtonian, no slip, positive aperture; no inertia/front microphysics','Independent constant/taper integrals and convergence'),
      ('C18','Rupture neck resistance','Rneck=8*L/(pi*r^4)','m-3','framework/+shm/+transport/ruptureNeckResistance.m','REQUIRES MATERIAL DATA','Cylindrical idealization; actual fracture opening unmeasured','Microscopy of opening and retained liquid'),
      ('C19','Capillary and gas driving','DeltaPgamma=2*gamma*cos(theta)/h; gas pressure closure','Pa','framework/+shm/+transport/finiteReservoir.m','REQUIRES MATERIAL DATA','Target advancing/receding angles, gamma and gas/vent states unknown','DCPD grade-specific wetting/retention tests'),
      ('C20','Transient finite reservoir / moving front','dV/dt=Q; stop supply/gel/path; finite supply conservation','m3,s','framework/+shm/+transport/finiteReservoir.m','REQUIRES EXPERIMENTAL CALIBRATION','Quasistatic slit, prescribed crack; not VOF/FSI or propagating contact','Front imaging, supply and aperture calibration'),
      ('C21','Flow regimes and continuum validity','Re=rho*U*h/mu; Ca=mu*U/gamma; We=rho*U^2*h/gamma; Bo=drho*g*h^2/gamma','1','New isolated conditional verification utility planned','INCOMPLETE','No target velocity/material values established','Implement validated SI utility; conditional inputs only'),
      ('C22','ROMP conversion and induction','Existing catalytic ODE mathematical fixtures','1,s','framework/+shm/+cure/rompRates.m; rompHistory.m','REQUIRES EXPERIMENTAL CALIBRATION','Catalyst identity/loading/location and actual rate law OPEN','Approved formulation; DSC/FTIR identification and held-out data'),
      ('C23','Viscosity, gelation and temperature','Existing beta-dependent singular viscosity fixture','Pa s,K,s','framework/+shm/+cure/viscosity.m','REQUIRES EXPERIMENTAL CALIBRATION','Illustrative gel times are synthetic; thermal/exotherm/shrinkage not solved','Rheometry/DSC/thermal data; no invented Arrhenius fit'),
      ('C24','Bonded area / cohesive recovery','Area and cohesive-energy closures','m2,J/m2','framework/+shm/+healing/bondedArea.m; proportionalCohesive.m','REQUIRES EXPERIMENTAL CALIBRATION','Wet area is not bonded area; fit coefficients synthetic','Adhesion/cure-dependent fracture observations'),
      ('C25','Mode I/II/III recovery','etaG_i=Gc_healed_i/Gc_virgin_i; etaK and etasigma separate','1','framework/+shm/+healing/modeDependentRecovery.m','REQUIRES EXPERIMENTAL CALIBRATION','Virgin/healed same methodology; no measured recovery','Matched mode-specific virgin/damaged/healed experiments'),
      ('C26','Fatigue, environment and repeated healing','Not implemented physical models','N/A','No approved constitutive model','BLOCKED','Single-use finite supply cannot establish repeatability/durability','Cyclic/environmental protocols and data'),
      ('C27','Sensitivity / parameter uncertainty','OAT elasticities, seeded MC and synthetic global fixtures','1','framework/+shm/+validation/localSensitivity.m; matlab/phase18','REQUIRES EXPERIMENTAL CALIBRATION','OAT is not Sobol; assigned distributions are not posterior uncertainty','Calibrated covariance, model discrepancy and held-out validation'),
      ('C28','Finite grid design screen','27 feasible candidates / 12 geometries; conditional Pareto','1','formal_verification/connected_consistent; independent_checks.py','COMPLETE AND VERIFIED','5 formal Pareto versus 6 separate synthetic Phase18 grid; not global or manufacturing optimum','Retain historical records; calibrated feasibility gate remains closed'),
      ('C29','Optimization using fmincon/gamultiobj','Original constrained optimizers','1','corrected_model/phase8; historical scripts','BLOCKED','Optimization toolbox absent; two desktop tests excluded with disclosure','No replacement silently accepted as original optimizer verification'),
      ('C30','Dashboard evidence and status','Recorded result JSON rendered in offline HTML','N/A','connected_assessment/build_dashboard.py; dashboard.html','INCOMPLETE','Historical a=1 mm illustration differs formal a=100 mm; old ANSYS-deferred text','Versioned copy preserving controls and explicit scenario/baseline provenance'),
      ('C31','Structural numerical verification','Independent FE displacement, pressure and fracture metrics','Pa,m,J/m2','framework/ansys generated MAPDL decks','REQUIRES NUMERICAL VALIDATION','Generated input is not a solved model; capsule and crack are separate','Execute real solver, archive raw data, mesh/domain checks'),
      ('C32','Fluent release / filling','Transient finite reservoir VOF with measured geometry','m3,s','No tested target Fluent case','BLOCKED','Structural prerequisite, neck, wetting, gas/grade inputs unresolved','Prepare version-compatible plan; do not run target CFD ahead of gates'),
      ('C33','Data exchange and physical validation','SI manifests, checksums, coordinate/time mapping; held-out comparison','N/A','Existing case registry and versioned outputs','INCOMPLETE','One-way files are not coupled multiphysics; no independent experimental dataset','Add explicit typed exchange gates and immutable numerical evidence')]
    table('CALCULATION_COMPLETENESS_MATRIX.csv', (dict(zip(['calculation_id','physical_meaning','equation','SI_units','implementation','classification','assumptions_missing_information','required_improvement'],r)) for r in rows))
    eq = []
    for r in rows:
        eq.append(dict(equation_id='E'+r[0][1:],calculation_id=r[0],governing_equation=r[2],units=r[3],implementation=r[4],
          boundary_initial_conditions='See module comments and audit; elastic infinite-medium/leading-field or prescribed conditional scenario; no target specimen implied',
          verification='Existing independent/regression evidence must be rerun; current execution recorded separately',
          dimensional_assessment='Algebraic SI consistent where equation supplied; empirical coefficients need unit/provenance confirmation' if r[3]!='N/A' else 'No equation accepted',
          convergence_requirement='Quadrature/mesh/time refinement for integral, transient or FE models; algebraic exact checks otherwise',
          target_applicability='CONDITIONAL_OR_OPEN; mathematical verification does not establish target applicability',
          independent_derivation='Original audit/test derivations retained; new structural/transport checks recorded in versioned package'))
    table('EQUATION_VERIFICATION_REGISTER.csv', eq)
    missing=[dict(calculation_id=r[0],calculation=r[1],status=r[5],missing_evidence=r[6],action=r[7]) for r in rows if r[5]!='COMPLETE AND VERIFIED']
    table('MISSING_CALCULATIONS_REGISTER.csv',missing)
    p = list(csv.DictReader((P11/'PARAMETER_IDENTIFICATION_MATRIX.csv').open(encoding='utf-8-sig')))
    params=[]
    for x in p:
        cat='G' if x['status']=='OPEN' else 'F'
        if x['status']=='PUBLISHED': cat='D' if 'Shell' in x['source'] else 'C'
        params.append(dict(parameter_id=x['parameter'],symbol=x['symbol'],SI_unit=x['SI_unit'],provisional_value=x['existing_provisional_value'],
          evidence_class=cat,evidence_status=x['status'],target_status='UNKNOWN_OR_UNCALIBRATED',
          source=x['source'],source_location=x['source_page_figure'],measurement=x['measurement_method'],uncertainty=x['measurement_uncertainty'],
          temperature_loading_formulation='Target grade/cure/loading context OPEN; preserve exact published context in Phase11 register',
          transfer_approved='false',required_action=x['validation_requirement']))
    table('PARAMETER_EVIDENCE_REGISTER.csv', params)
    table('LITERATURE_SEARCH_PLAN.csv', [dict(property_family=a,exact_target=b,query=c,required_context=d,acceptance=e) for a,b,c,d,e in [
      ('Shell','PMMA shell DCPD core modulus/strength/Weibull/defects','PMMA DCPD microcapsule single capsule compression rupture shell thickness','Paired geometry; residual stress; processing; temperature/rate; censored observations','A target measurement preferred; PMMA/n-octadecane remains C'),
      ('Matrix','Actual epoxy grade/cure E nu KIc and mode toughness','self healing epoxy PMMA DCPD fracture toughness virgin healed','Cure schedule, specimen, plane state, precrack and rate','Same formulation and test conditions required'),
      ('Activation','Rupture versus debonding during propagating epoxy crack','microcapsule crack propagation activation tomography rupture debonding','Shell/matrix interface, crack velocity and capsule position','No transfer of activation probability from UF shells'),
      ('Liquid','DCPD grade-specific rho mu gamma advancing/receding theta','DCPD viscosity surface tension contact angle epoxy PMMA','Endo/exo grade, inhibitor, purity, T and surface prep','Datasheet grade context D; target wetting remains G'),
      ('Chemistry','Approved catalyst and rate/gel/viscosity','DCPD ROMP DSC FTIR rheology gelation catalyst','Catalyst species/loading/location, inhibitor, thermal history','Do not select catalyst or borrow gel time'),
      ('Transport','Finite capsule rupture opening and retained delivery','finite reservoir microcapsule DCPD crack filling capillary','Aperture/roughness/contact, neck and gas/vent conditions','Observed front and mass balance with uncertainty'),
      ('Recovery','Mode I II III virgin/damaged/healed fracture energy','microcapsule self healing epoxy mode II mode III fracture recovery','Same specimen and reduction; independent held-out batches','No etasigma or etaK substitution for etaG'),
      ('Numerics','ANSYS formulations CINT and VOF','ANSYS PLANE183 axisymmetric CINT SIFS JINT Fluent VOF surface tension','Installed 2026R1 syntax and output definitions','Official docs; actual solver output and refinement required')]])
    # Copy only known legitimate local reference, never pretend archived extractions are PDFs.
    for category in ['PMMA_shell','DCPD_properties','Epoxy_matrix','Fracture_mechanics','Microcapsule_failure','DCPD_transport','ROMP_kinetics','Self_healing_performance','ANSYS_validation']:
        (OUT/'literature'/category).mkdir(parents=True)
    shell=P11/'sources/Shell_DCPD94_rev7.pdf'
    if shell.exists(): shutil.copy2(shell, OUT/'literature/DCPD_properties'/shell.name)
    shutil.copy2(P11/'SOURCE_REVIEW.csv',OUT/'PRIOR_PRIMARY_SOURCE_REVIEW.csv')
    for name in ['generate_cases.py','verification_parameters.json','verify_generator.py']:
        source=MODEL/'framework/ansys'/name
        if source.exists():
            (OUT/'ansys').mkdir(exist_ok=True)
            shutil.copy2(source,OUT/'ansys'/name)
    md('PROJECT_ARCHITECTURE_AUDIT.md', '''# Architecture discovery and calculation audit
The immutable archive, active versioned model, desktop adapters and research packages are separate layers of the existing project. This audit does not rebuild them.

| Layer | Location relative to project | Role |
|---|---|---|
| Immutable uploaded archive | imports/analytical-9e20085dd0f6 | 1,218 safely staged files; original ZIP hash retained in reports/analytical-import |
| Active source | models/analytical-v1/engineering_enhancement | corrected_model plus framework/+shm; preserved numerical kernel simplification |
| Entry points | matlab/runImportedVerification.m; matlab/runDesktop18Phases.m; framework/runFrameworkStudy.m | Desktop portable verification, 18-phase software execution, analytical study |
| Physical integration | connected_assessment/runConnectedAssessment.m | Four access/closure scenarios; chemistry and recovery conditional |
| Formal fixture | imports/.../formal_verification/runs/run_c9e315ec-c470-4c95-b927-1bf1101fa23e/connected_consistent | Frozen a=100 mm fixture and finite-grid screen |
| Evidence preparation | research/phase11/v20261106_desktop_02 | 73-parameter register, failure/measurement protocols and censored estimator |
| Local orchestration | shc/, workflows/, scripts/, config/ | Durable cases, fixed solver adapters, resource gates, local Prefect; remote laptop not connected |
| Existing dashboard | connected_assessment/dashboard.html | Offline scenario controls and charts; preserve original and version updated status display |

Every staged and active MATLAB file/function/class declaration is indexed in MATLAB_FUNCTION_CLASS_INVENTORY.csv. STATIC_DEPENDENCY_CANDIDATES.csv is a lexical cross-reference, not a claim of complete dynamic MATLAB dispatch resolution. PROJECT_FILE_INVENTORY.csv records bytes and SHA256. Generated results/tests and duplicated original implementations are retained, not selected silently as canonical code.

Canonical calculations are the full signed tensor framework and its corrected_model dependencies. Legacy peak-only rupture/optimization and the old inference roadmap are not interchangeable with the volume-integrated formal fixture. The 18-phase run is a software execution record, not 18 phases of experimental calibration. Two Optimization Toolbox tests were excluded on this desktop and must remain disclosed.

## Input/output and dependency map
```mermaid
flowchart TD
 P[Provenance / units / formulation] --> F[LEFM matrix loading and aperture]
 P --> S[Concentric shell stress and liquid closure]
 F --> S
 S --> W[Volume Weibull hazard]
 W --> A[Activation / access gate: OPEN]
 A --> T[Finite supply / slit transport]
 F --> T
 P --> T
 T --> C[Conditional ROMP and viscosity]
 C --> B[Bonded area / mode fracture recovery: OPEN]
 S --> FE[ANSYS intact capsule verification]
 F --> K[ANSYS capsule-free crack verification]
 FE --> G[Actual crack/capsule/rupture geometry gate]
 K --> G
 G --> CFD[Fluent finite-reservoir release]
 CFD --> B
 B --> O[Calibrated optimization gate: CLOSED]
```

No evolving crack, calibrated cohesive interface, measured rupture opening, exotherm/shrinkage or durability model has been established. These are missing physical closures, not failed algebra. Baseline hashes are checked before and after new work. Initial source discovery is complete before new solver or model code is introduced.
''')
    md('ANSYS_VALIDATION_REQUIREMENTS.md','''# Structural and Fluent readiness
Local ANSYS 2026 R1 executables are installed. Existing LINK180 smoke evidence is only an elastic-bar execution. The latest user prompt authorizes local research benchmarks; no service exposure, private network enrollment or automatic simulation schedule is enabled.

1. Execute the existing intact axisymmetric liquid-core capsule generator with PLANE183, not a shear-bearing solid DCPD core. Compare displacement, stress tensor and pressure against the same analytical uniform-tensor problem. Refine shell/radial/angular mesh and outer radius independently.
2. Execute the separate 3D capsule-free cracked-matrix benchmark. Check signed KI/KII/KIII, J, contour stability and displacement refinement. Exact leading-field outer/end displacement conditions are a verification fixture, not the actual finite specimen.
3. A crack-containing capsule specimen requires actual geometry, interface/activation evidence and a defensible propagation law. It is not supplied by combining plots from 1 and 2.
4. Target CFD remains gated until a defensible opening/aperture/supply/vent geometry exists. A converged intact-shell benchmark alone does not open that gate. Measured wetting and liquid grade are also required for target validation.

Predeclared benchmark tolerances, chosen as engineering verification targets rather than universal validation rules: capsule pressure relative error <=0.5%; capsule nodal shell displacement relative L2 <=1%; element-mean versus centroid analytical shell stress RMS <=2% on finest mesh (sampling difference disclosed); finest/middle metric change <=2%; largest/next domain change <=1%; normalized liquid closure residual <=1e-8. Crack SIF and J error <=5% outside the first two contours with contour spread <=5%, fine/middle change <=2%. Failure leaves the affected stage unverified and all failed raw evidence retained.

Resource ceiling: one heavy solver at a time, two cores, requested 1 GiB MAPDL memory, at least 8 GiB available RAM and 20 GiB free disk before launch. License availability is established only by successful actual solver startup/solution, not installation. Do not retry license failures indefinitely. No target experimental validation is implied.
''')
    md('DEPENDENCY_ORDERED_EXECUTION_PLAN.md','''# Execution plan and gates
1. Freeze inventory and checksum-restored backup (completed before engineering source edits).
2. Record calculation/equation/parameter registers and literature queries; inspect accessible primary sources with formulation/temperature context.
3. Reproduce only supported comparator calculations, label all conditional values, and rerun preserved MATLAB regression on current source.
4. Add isolated unit-validated mass-balance/regime checks and immutable data-exchange schema with independent tests. Never replace baseline equations to improve results.
5. Generate and execute small intact-capsule ANSYS benchmark, inspect logs, then perform mesh/domain refinement and same-condition analytical comparison.
6. Test the capsule-free 3D crack fixture and fracture integrals; isolate unsupported syntax or inadequate convergence and preserve failures.
7. Assess the actual combined structural geometry gate. Prepare CFD materials/BC/VOF/time-step plan. Run target CFD only when structural and physical geometry prerequisites are satisfied.
8. Copy the existing dashboard into this version, preserve its interactive controls, attach fresh evidence status and immutable run links. Report missing experiments explicitly.
9. Final current-source verification, independent checks, hashes, source backup/restore and final technical report.

Missing measurements block target predictions, calibrated optimization and physical validation; they do not block independent algebra, code, unit, conservation or idealized FE verification tasks. Phase12-18 research gates remain open even when their software fixtures execute successfully.
''')
    print(json.dumps(dict(output=str(OUT),files=len(inventory),matlab_files=len(matlab),calculations=len(rows),parameters=len(params),**context),indent=2))

if __name__=='__main__': main()
