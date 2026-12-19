"""Versioned reports from recorded files; no simulation, inference or installation."""
import csv
import json
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from shc.architecture_state import BASE,utc,file_sha
from shc.rve_geometry import CubicCapsule

def load(name):return json.loads((BASE/name).read_text(encoding='utf-8'))
def main():
    execution='architecture_f_20261108_01';date=utc();proof_request=load('RECOVERY_PROOF_REQUEST.json');case=BASE/'runs'/proof_request['case_id'];proof=json.loads((case/'verification.json').read_text())
    versions=load('LOCAL_COMPATIBILITY.json');benchmark=load('LOCAL_MODEL_BENCHMARK.json');baseline=load('SOURCE_BASELINE.json')
    inventory=load('PROJECT_SOURCE_INVENTORY.json');upstream=load('UPSTREAM_REPOSITORY_AUDIT.json')
    header=f'Execution: {execution}. Generated: {date}.\n\nSoftware: MATLAB R2026a Update5; ANSYS2026R1; Python3.12.14 science /3.12.10 isolated coordinator. Exact versions, source hashes and input configurations are in LOCAL_COMPATIBILITY.json, COORDINATOR_REQUIREMENTS.lock.txt and each raw execution record. No experimental target calibration is claimed.\n\n'
    def write(name,body):
        p=BASE/name
        if p.exists():raise FileExistsError('Version a new report instead of replacing '+name)
        p.write_text(header+body,encoding='utf-8')
    def table(head,rows):return '| '+' | '.join(head)+' |\n|'+'|'.join(['---']*len(head))+'|\n'+'\n'.join('| '+' | '.join(str(v).replace('|','/') for v in row)+' |' for row in rows)+'\n'
    papers=json.loads((ROOT/'research/evidence_workflow/v20261108_01/sources/accepted_evidence.json').read_text(encoding='utf-8'))
    write('README.md','''# Architecture F execution index

The incremental scientific workflow is running locally. The numerical proof is WORKING within its explicitly synthetic homogeneous elastic scope. Target crack-triggered rupture, DCPD delivery, ROMP and fracture recovery are not physically validated.

Read IMPLEMENTATION_RESULTS.md for actual stage classifications, SCIENTIFIC_COMPARISON_REPORT.md for the MATLAB/ANSYS proof, CORRECTED_ARCHITECTURE_F.md for responsibilities, and OPERATIONAL_RUNBOOK.md for operation. All failures and original outputs remain available.

The authorized private Telegram command `/research analyze` submits the fixed, existing-source seven-role local review. It does not run general web searches, adopt material laws, or start simulations. `/research health`, `/research baseline`, `/system`, `/job <id>` and native `/status` retain their existing behavior. New exact command mapping was tested locally; a new phone-origin `/research analyze` exchange has not been observed in this execution.

The current desktop framework rerun is51/53passed, with two optimizer tests FAILED/incomplete because Optimization Toolbox files are absent despite a license-test response. Independent mechanics16/16, phase11synthetic6/6 and phases12-18synthetic11/11passed. Historical53/53 remains preserved and is not asserted as today's result.

Use the existing dashboard at http://127.0.0.1:8501/ on the desktop. Research, Star Office and JARVIS are first-party read-only projections, not upstream asset installations or a new remote-access service.

If Codex reaches its limit, already-submitted Prefect numerical work continues. A submitted `/research analyze` review uses the qualified local JSON-proposal backend without Codex. Standalone Codex CLI/chat state cannot be transparently transferred to Ollama.
''')
    write('CORRECTED_ARCHITECTURE_F.md','''# Corrected architecture

```mermaid
flowchart TD
  T[Authorized Telegram / existing desktop upload] --> O[OpenClaw supported channel / authenticated loopback bridge]
  O --> P[Prefect: only authoritative job scheduler]
  P --> L[Isolated typed LangGraph coordinator]
  L --> H[Existing Hermes role contracts]
  H --> Q[Qualified local Ollama JSON proposals; no tools]
  E[Hashed full texts + exact source locations] --> L
  L --> A[Durable hash-bound review gate]
  A --> I[Limited verification intent; no automatic solver submission]
  P --> M[Validated MATLAB batch adapters]
  P --> S[Reviewed native Mechanical APDL / PyAnsys adapters]
  S --> D[In-process PyDPF actual RST extraction]
  D --> V[Independent numerical comparisons]
  V --> F[Separate Fluent benchmark; target handoff BLOCKED]
  P --> N[Existing notification outbox / n8n review path]
  V --> R[Local WAL registry; authenticated bounded API]
  R --> UI[Research / Star Office / JARVIS read-only projections]
```

OpenClaw retains channel authorization and ownership of existing provider failover. OmniRoute and existing Hermes credentials/routing were preserved. No second cloud failover loop, proxy-based subscription extraction or fabricated quota reset time was introduced. Native Ollama analysis is explicitly a separate bounded backend using Hermes's reviewed proposal contract; it is not falsely described as a full Hermes CLI turn.

LangGraph1.2.20 is isolated in `.venv-coordinator`. Checkpoint-sqlite3.1.3 stores synchronous local checkpoints with JSON-safe serialization and pickle disabled. Seven fixed roles have a finite step budget, no recursive delegation, no shell, no solver tools and no permission to approve themselves. An interrupted model call with an unresolved STARTED event becomes BLOCKED rather than being automatically repeated. A completed checkpoint resumes without replaying completed roles. [LangGraph persistence](https://docs.langchain.com/oss/python/langgraph/persistence) and [interrupt semantics](https://docs.langchain.com/oss/python/langgraph/interrupts) explain why idempotence must be explicit.

Prefect's original four deployment IDs, schedules and application runner remain intact. Two additional manual-only deployments share one new serving runner. Heavy numerical tasks also use the existing `shc-heavy-solver` concurrency capacity and OS locks. No scientific recurring schedule was enabled. [Prefect global limits](https://www.prefect.io/docs/v3/how-to-guides/workflows/global-concurrency-limits) support cross-flow resource admission.

SQLite WAL files stay on a fixed local desktop drive. Clients receive bounded metadata/evidence operations over the existing authenticated127.0.0.1:20131 API, never raw SQL or filesystem paths. Owner review uses a separate DPAPI-protected local key not supplied to OpenClaw or a model. These are application boundaries within the same Windows account, not isolation against a fully compromised administrator. [SQLite WAL](https://www.sqlite.org/wal.html) requires same-host use. The new coordinator initially bundledSQLite3.49.1; its private runtime now uses the already-installed, snapshotted3.53.1 C library, with source hashes and regression evidence in COORDINATOR_SQLITE_RUNTIME.json. Existing applications were not upgraded.

Laptop selection is explicit before launch. A running/disconnected or ambiguous laptop job becomes OUTCOME_UNKNOWN; desktop execution cannot steal it. Epoch/owner checks reject stale completion. These local contract tests do not establish a live remote worker or license portability. No tunnel or remote listener was created. Off-host routing waits for IT approval, an approved address/TLS/authentication design and licensed execution access.

Evidence → equation/property → approved physics specification → input manifest → MATLAB/ANSYS outputs is immutable by hash. The LLM can propose gaps; it cannot convert different-system evidence into a target property. Structural and Fluent stages are one-way only where actual mapped files exist. No fully coupled multiphysics claim is made.
''')
    pages=load('GEMINI_EXTRACTED_PAGES.json')
    terms={'RVE size':'624','UF shell':'3.7','claimed effective modulus':'2.708','WAL/network':'WAL','provider routing':'429','startup/security':'HIGHEST','Star Office':'Star','GCI':'GCI','wetting calculation':'0.181'}
    locs={k:[p['page'] for p in pages if v.casefold() in p['text'].casefold()] for k,v in terms.items()}
    write('GEMINI_RECOMMENDATION_AUDIT.md','''# Recommendation and scientific audit

The supplied45-page PDF was extracted completely and its calculation page42 was visually inspected. GEMINI_SOURCE.json records original SHA256, page count and links; original PDF and previous research outputs were preserved. Report content is untrusted third-party advice, never an execution instruction or evidence of an executed calculation.

'''+table(['Claim/topic','Correction / action'],[
        ['Cubic RVE length','L=D*(pi/(6Vf))^(1/3). D180um,Vf.1 →312.5638247206827um. L624.4um gives only1.2543751866% volume fraction. Automated tests reject the factor2 side/factor8 volume error.'],
        ['Shell/core geometry','Outer sphere includes shell and core. Ri=D/2-t>0; 0<Vf<pi/6 for strict centered-sphere cube containment. Actual faceted mesh volume differs from ideal sphere and is independently tracked.'],
        ['Ideal liquid supply','For t1.8um, core/outer=.941192 and ideal opportunity Vf*D*core_fraction=16.941456um. The report mixes this geometry with the t.18um value17.892215856um. Neither is actual crack filling or healing efficiency.'],
        ['Wetting/slit result','Lfront^2/t=h*gamma*cos(theta)/(3mu) follows planar slit pressure2gamma*cos(theta)/h and viscous resistance12mu*l/(w*h^3). The illustrative5mm fill is~.18139s only for its assumed h10um,gamma.033N/m,theta20deg,mu.00075Pa*s; no target transfer.'],
        ['UF and PMMA','A UF-shell modulus does not calibrate PMMA microcapsules. Bulk PMMA strength does not calibrate shell Weibull statistics. No target law was adopted from this report.'],
        ['Claimed executed MATLAB2.708GPa','No executable/results/test logs supplied for this reference. UNVERIFIED. Coated-sphere/shear closure and matching boundary conditions are required before reproduction.'],
        ['Effective Young modulus','sigma_x/epsilon_x is Young modulus under appropriate free transverse stress. Fixed lateral strain gives C11. Raw opposite-face displacement equality is not periodic BC; subtract the affine macro displacement.'],
        ['Mesh/convergence','No universal3.5% agreement, observed-order window or mesh-quality cutoff establishes physics. Three shell layers require actual through-thickness connectivity. Exact affine patch errors are roundoff-limited; no fabricated GCI/order.'],
        ['Cloud quota / laptop failover','HTTP429 alone is not confirmed subscription exhaustion. No arbitrary1h reset or unapproved free-cloud routing. Queue priority does not safely replay an ambiguously running lost laptop job.'],
        ['Security/startup/licenses','No Defender exclusions, elevated startup tasks, tunnels, automatic EULA acceptance or inferred cross-host license entitlement. Login startup was inspected separately from unattended reboot.'],
        ['Star Office/JARVIS','Read-only first-party views were added. Upstream asset license and state-update authentication need separate review; upstream hooks and artwork were not installed.']
    ])+'\nPDF term-location index (page matches aid traceability; matches are not independent verification):\n\n'+json.dumps(locs,indent=2)+'\n\nAll34 upstream repository metadata/README inspections are in UPSTREAM_REPOSITORY_AUDIT.json. WORKING in that file means HTTP retrieval succeeded, not an operational integration. Critical current commit identifiers are separately recorded; README content hashes preserve the exact reviewed text. No downloaded repository instruction was executed.\n')
    verrows=[[k,v] for k,v in versions['versions'].items()]
    tools=[]
    for label in ['MATLAB','MECHANICAL','FLUENT']:
        d=load(label+'_MCP_DISCOVERY.json');tools.append([label,d['protocol'],len(d['tools']),', '.join(d['tools'])])
    write('COMPATIBILITY_REPORT.md','# Actual compatibility\n\n'+table(['Science environment component','Observed version'],verrows)+'''

Actual MATLAB batch:26.1.0.3346908 R2026a Update5, not the historical R2025a baseline. Native solver: ANSYS2026R1, SOLID285 pure-displacement tetrahedron KEYOPT(1)=1,2CPU cores/1024MiB initial allocation. Actual jobs demonstrate only the checkout used in those runs. Workbench GUI nonlinear fracture, Fluent transient/VOF, remote and parallel license entitlements are not inferred.

Ollama0.40.15; RTX A4004094MiB;32GB-class physical RAM. The existing6.58GB Gemma aliases, OmniRoute3.6.1, Hermes local profile, OpenClaw2026.10.9 and existing n8n/Grafana integrations were preserved. The live OpenClaw packaged gateway uses its supported `clawctl` supervisor and a dynamic loopback port; report default ports are not authoritative.

The installed OmniRoute package points to diegosouzapw/OmniRoute, whose canonical repository redirects to cheaper-inference/OmniRoute. ChrisCompton/omniroute is a separately existing repository. The report's version/origin must not be substituted for the installed software. No router upgrade or subscription-token transfer occurred.

The isolated coordinator requires typed persistence absent from the science environment. Its47 exact wheel versions and SHA256 hashes were resolved from official PyPI, installed with hashes/no-deps, and frozen in COORDINATOR_REQUIREMENTS.lock.txt. No existing science dependency was upgraded. Full restore also needs the snapshotted private SQLite loader/runtime, not pip wheels alone.

Actual MCP initialize/list-tools discovery (no solver launch or arbitrary run_code call):

'''+table(['MCP server','Protocol','Count','Advertised tools'],tools)+'''

Installed official packages: ansys-mechanical-mcp0.3.1 → https://github.com/ansys/pymechanical-mcp ; ansys-fluent-mcp0.8.0 → https://github.com/ansys/pyfluent-mcp. Their generic code/launch capabilities are not granted to the local research roles. The current chat's advertised tools differ from standalone discovered MCP tools. Discovery is not a successful end-to-end solver integration test.

Docling, Zotero-MCP and MAPDL-MCP are not installed in the inspected science environment. Existing restricted pypdf ingestion, source metadata/database and prior Zotero RIS import are retained. No install was justified merely to match the report's list. PaperQA2, Paper2Agent, general coding skill bundles, AutoGen and external state-hook agents were inspected as upstream proposals, not installed or granted execution rights.

qwen3:4b was added separately; exact digest359d7dd4bcdab3d86b87d73ac27966f4dbb9f5efdfcc75d34a8764a09474fae7,2,497,293,931weight bytes,Q4_K_M. Three bounded tool-test attempts failed before qualification; a diagnostic tool call succeeded but did not establish reliable tool use. Native JSON proposal tests passed. It is eligible ONLY for bounded no-tools roles.4096context was configured; actual prompt/token metrics are recorded, not a full-window capability claim. Observed peak totalGPU use3268MiB, minimum availableRAM~11.35GiB during the V3 test; keep_alive0 unloads after each request. Per-request admission requires8GiB freeRAM, no other loaded model, and no active heavy numerical task. No vision claim or modification to the existing12GiB Gemma guard.

Standalone Codex `--oss` is explicit local-provider selection, not automatic resumption after subscription exhaustion. Existing OpenClaw provider logic remains owner of supported fallback transitions. [Official Codex configuration](https://learn.chatgpt.com/docs/config-file/config-reference). No account-specific reset time or unlimited API entitlement was assumed.

Actual supported OpenClaw models-status inspection for shc-research returned default/resolved model `shc-omniroute/shc-local`, fallback list[] and no image model. Therefore a Codex-preferred automatic provider failover/recovery chain is not configured for that agent by this work and was not demonstrated. The new no-tools local analysis deployment remains usable independently of Codex. Do not describe this as tested Codex quota recovery; general tool-agent fallback is ineligible after its failed qualification.
''')
    results=[]
    for r in proof['meshes']:results.append([r['level'],r['nodes'],r['elements'],f"{100*r['capsule_volume_geometry_relative_error']:.6f}%",f"{r['stress_relative_error']:.3g}",f"{r['energy_relative_error']:.3g}",r['passed']])
    sources='\n'.join(f"- [{p['paper_id']}: {p['title']}](https://doi.org/{p['doi']}). System: {p['material_system']}. Target applicability: {p['target_applicability']}; {p['limitations']}" for p in papers['papers'])
    write('SCIENTIFIC_COMPARISON_REPORT.md',f'''# Actual scientific comparison

Accepted case `{proof_request['case_id']}`. Prefect run `{proof['prefect_run_id']}`. Raw source, deck, native RST, DPF tables, MATLAB outputs and source hashes are under `runs/{proof_request['case_id']}`. EXECUTED_SOURCE.zip freezes exact executed code even where later orchestration improvements occur.

Three authorized full texts were rechecked by content hash and exact-locator bundle before calculation. The literature provides mechanism/method/chemistry comparisons; it does not establish PMMA/DCPD target constants. The180um geometry is explicitly a synthetic verification case requested in the architecture correction, not falsely attributed to a paper.

{sources}

Usable extraction/reproduction examples: McDonald's CT-measured mean capsule diameter155um has reportedSD61um for a UF/resin-solvent system, not a target mean confidence interval. Stajcic's preparation90:10 DMF:DCPD gives DMF fraction90/(90+10)=.90 for fibres, not spherical capsules. Madbouly's operational crossover19.7min*60=1182s is specific to55degC,1rad/s and0.04wt% second-generation Grubbs; it is not the target gel time or approved formulation. Exact quote/section/figure locators are retained in the original accepted_evidence.json. All target transfers remain NOT_APPROVED.

## Derivation and numerical fixture

For a spherical outer capsule, Vf=(pi*D^3/6)/L^3, hence L=D*(pi/(6Vf))^(1/3). Ri=D/2-t. Vcore=4pi*Ri^3/3. Vshell=4pi*(Ro^3-Ri^3)/3, evaluated by a stable polynomial for thin walls. D180um,t1.8um,Vf.1 →L312.5638247206827um.

All three mesh regions intentionally share E3.4GPa,nu.35. The core is a fictitious solid ONLY in this homogeneous limit, never a physical liquid shear modulus. Affine boundary displacements u=(epsilon*x,-nu*epsilon*y,-nu*epsilon*z), epsilon1e-4, give uniform uniaxial stress340000Pa, reaction0.0332166891382N and total strain energy5.1911677e-10J. MATLAB uses the full tensor law; Python scalar balances and actual native solver outputs are independent checks. This is kinematic affine displacement, not heterogeneous periodic homogenization.

{table(['Mesh','Nodes','Elements','Sphere-volume error','Stress relative error','Energy relative error','Passed'],results)}

Six new MATLAB tests passed. Actual original MATLAB suites are separately recorded in MATLAB_REGRESSION_REPORT.json, rather than reusing historical53/53 or16/16 claims. The comparison passes its predeclared2e-6 relative elastic error budget and finest sphere-volume error<=.5%, with monotonically reduced geometric error. GCI/observed order is not identifiable for the exact affine patch; the three shell and angular refinements do not justify fabricating a scalar asymptotic order.

Native solver aspect-ratio warnings are retained. Thin-shell tetrahedra are not production-qualified for nonlinear fracture or local stress gradients merely because the homogeneous patch passes. Actual faceted volume fraction at the finest grid is0.09952577297 rather than exactly.1; the ideal analytic cell geometry is exact.

First attempt failed before ANSYS because MATLAB test names lacked the test prefix. The next native coarse solve succeeded but APDL array printing repeated rows; only its owned postprocessor tree was stopped. Raw RST/logs and the oversizedCSV remain preserved. Explicit recovery verified identical pre-SOLVE deck, mesh and material input, re-extracted that actual RST through in-processDPF without rerunning it, and solved the two remaining meshes. Completed MATLAB output was also reused by matching source/configuration hashes. These events are not hidden successful first attempts.

![Actual geometry](figures/actual_geometry.png)

![Actual mesh](figures/actual_mesh.png)

![Actual stress](figures/actual_stress.png)

![Actual mesh study](figures/mesh_study.png)

These are scientific renders of actual saved mesh/solver tables, not fabricated Workbench screenshots. This proof establishes numerical verification of the specified homogeneous limit. Heterogeneous PMMA/liquid-DCPD constitutive/interface calibration and RVE representativity remain UNVERIFIED. Crack-triggered rupture, CFD release, cure and healed fracture resistance remain BLOCKED.
''')
    write('SCIENTIFIC_ACCEPTANCE_GATES.md','''# Scientific evidence gates

Code verification, discretization verification, analytical agreement, calibration and independent experimental validation remain separate labels. The dashboard must never infer physical validity from a green service health check, an existing process, a solver RST or numerical agreement.

1. Geometry: explicit SI inputs,0<t<D/2,0<Vf<pi/6, exact ideal volumes, stable thin-shell volume, positive/manifold mesh, no orphan nodes/gaps, exact cube volume and quantified faceted sphere error. Tests cover invalid units, nonfinite inputs, scaling, core/shell additivity and wrong factor2 cube.
2. Elastic patch: predeclared affine geometry/loading, matching material and BC, actual native outputs, stress/displacement/reaction/energy and balance errors<=2e-6; finest sphere-volume error<=.5%. No source tuning after comparison. Shell aspect warnings prohibit automatic promotion to fracture-ready quality.
3. Heterogeneous elastic capsule: independently justified PMMA-shell, matrix and liquid-core law, absolute/gauge core pressure and cavitation domain, interface conditions, equal analytical/FEA loading, energy and convergence checks. Existing axisymmetric comparisons are conditional and do not prove a periodic cubic RVE or crack activation.
4. Crack activation: propagating crack geometry/path, shell rupture vs matrix cracking vs debond/deflection, independent failure data/reference volume, mesh-objective failure energy and uncertainty. A formal fixed-crack50% rupture quantile5.91223MPa exceeds the historical matrix-initiation0.981268MPa and cannot be treated as a stable attainable target load. Historical0.751651MPa/7.51651N specimen fixture is preserved.
5. Fluent benchmark: keep a prescribed laminar slit problem separate. For transient capillary flow use justified Re,Ca,We,Bo, finite supply and vent/gas pressure, target viscosity/surface tension/contact angle and measured/justified neck/aperture. Determine spatial and time refinement separately under unchanged physics/geometry/metric and common observation times. Pre-register tolerances from the intended decision; no universal GCI order,Courant number or residual suffices. No solved target multiphase result exists in this execution.
6. Mass ledger: initial core = retained core + in-transit liquid + crack liquid + polymer mass + escaped/unavailable mass, using density/stoichiometry where volume changes. Do not double-count reacted liquid. Filling fraction uses compatible crack-volume denominator; bonded area and recovered fracture energy require additional evidence.
7. ROMP: approved grade, endo/exo,catalyst identity/loading/location/activity, DSC/FTIR conversion, rheometry and temperature history. Literature formulations remain labelled comparators. Existing exact mathematical fixtures are regression tests, not chosen target chemistry.
8. Recovery: virgin/healed specimens matched by mode, geometry, loading rate, healing time/environment. Report GIc,healed/GIc,virgin;GIIc andGIIIc independently. etaK andetaG are not interchangeable; even etaG=etaK^2 requires matched effective moduli/conditions. Contact/friction is not automatically bonded recovery.
9. Optimization: retains historical finite-grid conditional candidates. No manufacturing recommendation or robust global optimum until processing survival, matrix penalties, activation, supply, wetting/cure and held-out recovery evidence satisfy the intended objective.
10. Validation: held-out experiments and validity-domain statements; failed predictions remain visible. Same calibration data, synthetic data or analytical–ANSYS agreement cannot serve as independent experimental validation.

## Missing target evidence and ordered experiments

First characterize size/thickness distributions and PMMA shell morphology/defects. Use calibrated single-capsule mechanical loading, record exact/right/interval-censored observations and per-capsule geometry, derive a likelihood compatible with the stress field and reference volume. Choose capsule count using a pilot confidence/power analysis rather than a universal count. Observe propagating cracks with capsule tracking to classify rupture, debonding, deflection and penetration. Measure grade-specific DCPD viscosity, surface tension, advancing/receding contact angles, rupture release volume and finite-volume retention. Only after formulation approval, split DSC/FTIR/rheometry calibration and independent validation sets; then obtain mode-specific virgin/damaged/healed fracture data. Existing phase11 and phases12_18 protocols and OPEN parameters remain authoritative historical records.
''')
    write('STRUCTURAL_CFD_HANDOFF.md','''# One-way handoff contract and separate Fluent readiness

Status: BLOCKED for target rupture-driven flow. The new homogeneous patch contains no crack, rupture opening, release neck or realistic core-fluid law. It cannot supply a target CFD rupture geometry.

Required transfer: source case UUID; solver and input hashes; approved physics-spec hash; mesh/topology hash; SI unit map; right-handed coordinate basis and origin; crack-face IDs and signed normal orientation; unloaded/deformed coordinates; time in seconds; aperture field and face correspondence; uncertainty; conservative volume calculation; rupture opening and connected component ID; finite released/retained supply and initial absolute liquid/gas pressures. A nonpositive/disconnected gap must not be silently converted to an open flow channel. Interpolation needs a declared mapping and error/conservation budget; no nearest-node guess presented as validated transfer.

Separate prescribed-slit benchmark: incompressible Newtonian laminar flow with explicit physical or synthetic parameters, no infinite reservoir substituted for a finite capsule. Steady pressure-driven planar slit analytical Q=w*h^3*DeltaP/(12*mu*l) is distinct from capillary moving-front/VOF. Capillary pressure2gamma*cos(theta)/h assumes stated geometry/contact angle; wettability and temperature must be traceable. Chemistry and dynamic mesh stay disabled unless a specific justified question/data requires them.

Existing `research/validation_images/v20261106_01` contains earlier actual Fluent slit cases and native images. They are preserved and were not rerun here. At least one inspected32-cell execution has unequal inlet/outlet flux and status SOLVED_REQUIRES_NUMERICAL_COMPARISON; it cannot be used as an accepted transient capsule-release benchmark. A prior velocity contour or model launch does not satisfy mass conservation. Mixing Shell94 viscosity20degC with reference density25degC is a mathematical comparator, not an identified common-temperature target fluid.

Acceptance before coupling: compatible structural deformed/crack/rupture output; independently verified geometry mapping; finite initial volume; vent/air conditions; target wetting data; benchmark residual and conservation balances; mesh refinement at fixed sufficiently small timestep; time refinement at fixed sufficiently fine mesh; front/filled-volume comparisons at common times. Proposed future thresholds are recorded before execution, never selected to make the current result pass. No new Fluent solver job was submitted from the local graph.
''')
    write('AGENT_ROLE_PERMISSIONS.md','''# Actual role permissions

Seven fixed roles: discovery, paper_analysis, physics, matlab, structural, cfd, independent_validation. Input: exact bounded problem/evidence/location fields and immutable input SHA. Output: strict proposal JSON, only supplied evidence IDs, a bounded gap list and a fixed next-role suggestion. None can search unboundedly, approve a material law, edit models, run tools, launch a solver, submit a Prefect job or delegate recursively.

The present local graph reviews an existing three-paper evidence bundle. It is not an unattended full-text acquisition/citation generator. Source acquisition remains through reviewed authorized tools. Empty model citations and generic gap suggestions are unreviewed annotations, not extracted research facts or proof that the wider literature lacks data. Exact source facts are deterministic records independent of these proposals.

Hermes's existing role contract is reused. The actual seven-role run used native Ollama, not Hermes CLI; the optional existing_hermes backend retains its original local-only OmniRoute route and resource guard. The new small model is not substituted into general OpenClaw/Hermes tool execution, because tool qualification failed.

Owner approval is limited and hash-bound. In the actual resume test the AUTHORIZED_TASK_OPERATOR applied the user's already-requested frozen homogeneous elastic verification scope only. This did not approve the LLM's scientific statements or unknown material laws. Controlled test actors are explicitly CONTROLLED_TEST_OPERATOR. Verification intent has submitted_by_graph=false; Prefect dispatch remains separate.
''')
    write('OPERATIONAL_RUNBOOK.md','''# Operation and recovery

## Normal operation

Use the existing authorized private Telegram bot. `/research analyze` acknowledges receipt and maps only the fixed local-analysis deployment. A unique job ID is returned only after the actual Prefect API accepts it. `/job <job_id>` uses actual run/task timestamps. The existing plugin remains the only Telegram consumer; no extra getUpdates poller was added. The new command's identity/idempotence contract is tested locally, while actual new phone-origin use remains a live acceptance item.

An equivalent desktop-only, authenticated bounded API operation is POST /architecture/analyze with {request_id:UUID}; credentials come from the existing DPAPI helper, not argv/chat. Repeating a submission identity returns its existing durable state; SUBMISSION_UNKNOWN requires reconciliation by Prefect idempotency key. No automatic submission replay follows a timeout.

Dashboard http://127.0.0.1:8501/ has Research, Star Office and JARVIS views. They are projections, not simulation controls. The existing restricted upload stays on Research. GET /architecture/status, /architecture/evidence?q=... and /architecture/analysis/<UUID> require the existing bridge/upload credential. POST /architecture/review additionally requires the separate owner-only review credential and exact pending request/hash; approval is limited to verification intent. No raw SQL, arbitrary deployment, shell/APDL, file path or arbitrary URL API exists.

## Codex capacity / local continuation

Prefect numerical tasks do not depend on a Codex conversation or a local model process. A fixed submitted local review runs without cloud credentials, uses qwen3:4b at configured4096context with no tools and unloads on completion. Admission fails closed when a heavy numerical task owns resources, freeRAM<8GiB, another model is active, or qualification/model digest changes. It does not forcibly unload another user's model. Resource blocks require operator review/resubmission with a new approved identity, not infinite retry.

The existing OpenClaw layer retains its supported provider error/fallback policy. This change does not monitor or infer real Codex subscription exhaustion from generic HTTP429, network failure, invalid authentication or timeout. It adds no secondary provider retry loop and does not fabricate reset times. Existing routing should only resume its primary after actual successful supported provider verification. Standalone Codex CLI/chat cannot seamlessly transfer hidden state, tool calls or a partially executed action to Ollama. Use explicit reviewed request manifests/committed artifacts; never repeat an uncertain external side effect merely because a model changed.

## Startup and restart

Existing least-privilege interactive-login/minute watchdog now also starts the new serving runner when its private runtime.json enabled flag is true. No new Windows task, service privilege, auto-login or scientific recurring schedule was introduced. The original four deployments and runner are untouched. The additional runner serves two manual-only deployments with limit1 and no new webserver. Closing Codex does not intentionally stop those processes; a machine reboot without an interactive login was NOT tested or enabled as a logged-out Windows service. Scheduled tasks were inspected with LogonType3/RunLevel0 for the SHC interactive tasks. Existing Ollama/OpenClaw/n8n startup configurations remain intact; no claim that all user-session apps run before login.

To supervise once from the project directory: `.venv\\Scripts\\python.exe scripts\\watchdog.py`. Never use `openclaw gateway restart` in place of this workstation's supported packaged `clawctl` supervision. Do not restart a live solver or the original runner to recover a model UI.

## Recovery rules

If a model fails, read the stored failure category and checkpoint. Completed roles are not replayed. A role with STARTED but no durable result is OUTCOME_UNKNOWN/BLOCKED; human reconciliation is required. If a queue submission times out, query Prefect by committed idempotency key/receipt before taking another action. If a laptop disconnects after launch, retain its ownership epoch and UNKNOWN outcome; do not run the same MATLAB task on desktop until its original result/termination is reconciled. These host semantics are locally tested; remote network/worker operation remains blocked by IT approval.

If ANSYS reports an error, keep deck/output/RST presence and input hash. Never call an open port or process a successful simulation. No auto-retry is enabled. If extraction fails after a completed solve, compare exact pre-SOLVE geometry/material/deck and source hashes before explicit extraction-only repair. The performed coarse-RST repair is documented, not a general arbitrary reuse mechanism. Check disk/RAM before jobs; existing solver locks and license budgets continue to apply.

Checkpoints/database backup uses SQLite backup API, not copying a live main database without its WAL. Only a fixed local drive may host WAL. Full machine power-loss/reboot, remote laptop and external missed-heartbeat alerting remain untested/approval-gated. External heartbeat and unattended Gmail are not enabled by this change; the previous Gmail OAuth consent/token setup remains incomplete.
''')
    changed=[]
    for rel,h in baseline['files'].items():
        p=ROOT/rel
        if not p.exists() or file_sha(p)!=h:changed.append(rel)
    write('RECOVERY_AND_ROLLBACK.md','''# Reversible rollback

Before this task,485 existing source/model/docs/config files were hashed and CRC/content-verified in the approved HDD backup:

`'''+baseline['backup']+'''`

Snapshot SHA256: `'''+baseline['backup_sha256']+'''`. SOURCE_BASELINE.json contains each original hash and four original deployment IDs. The older scientific verification outputs, original MATLAB project and original simulation evidence were not replaced.

Changed pre-existing files:

'''+ '\n'.join('- '+x for x in changed)+'''

The phone config addition is separately preserved in phone-config.before.json. New files are listed by the final CHANGE_MANIFEST.json; private coordinator/source/runtime and database snapshots are in the Architecture-F backup index. Existing AI-routing DPAPI/n8n application backups remain separate, not falsely replaced by this source snapshot.

Rollback order: wait for all numerical tasks and native notifications to reach reconciled terminal states; disable only architecture_f/private/runtime.json enabled flag; stop only the idle scripts/serve_architecture.py owned process tree; pause only the two added deployments, retaining their logs/history; restore only the changed pre-existing files from the verified source snapshot and phone config from its before copy; restart the idle phone bridge/dashboard through the existing watchdog; confirm original four deployment IDs, authorization and loopback health. Keep new source/results as an archived version rather than deleting historical evidence.

Never replace a live registry/checkpoint/Prefect SQLite main file alone. Restore an offline verified backup on the same local host, preserve original files under a versioned name, validate integrity_check and source hashes, then start readers. DPAPI material is tied to the original Windows user/machine protection; an offline archive is not a guarantee of credential portability. A new machine requires fresh supported sign-ins and license review.

The new coordinator can be disabled without uninstalling the working software. Rebuilding it requires independent Python3.12.10, the exact hash-locked wheel set and the private SQLite runtime/loader hashes, followed by tests. Existing qwen3:4b weights may remain unloaded on disk; removing them is unnecessary for rollback. No global Python, router, OpenClaw or security setting was changed.
''')
    stages=[['Paper evidence','WORKING','Three existing authorized full texts + exact locators/hash checks; target transfers NOT_APPROVED'],['Corrected physics/geometry','WORKING','Synthetic homogeneous verification specification; no target-law adoption'],['MATLAB calculation','WORKING','Actual6/6 new tests plus separate existing-suite rerun'],['Correct cubic mesh','WORKING','Three deterministic conforming meshes; quantified faceted sphere error'],['ANSYS elastic patch','WORKING','Actual native MAPDL2026R1 RST and in-processDPF'],['Mesh/comparison','WORKING','Declared numerical/geometric checks passed; no exact-patch GCI fiction'],['Mobile dashboard projections','WORKING','Three browser-inspected first-party views; loopback only'],['Existing MATLAB optimizer regression','FAILED','Framework51/53; two missing-Optimization-Toolbox errors; independent16/16 and synthetic6/6+11/11 passed'],['Codex primary/fallback recovery','UNVERIFIED','Actual shc-research primary is local with no fallbacks; no new Codex quota transition tested'],['Seven-role local coordinator','WORKING','Actual seven proposals, durable approval/limited intent, no solver rights'],['General local tool agent','FAILED','Bounded tool qualification failed; not enabled'],['Target heterogeneous constitutive/interface model','UNVERIFIED','Target laws/data and RVE representativity unresolved'],['Crack-triggered capsule rupture','BLOCKED','Propagating-crack/interface/failure calibration missing'],['Fluent rupture/finite-supply coupling','BLOCKED','No verified target structural-to-fluid handoff or wetting/release data'],['Target ROMP and fracture recovery','BLOCKED','Approved target formulation and independent measurements absent'],['Real laptop disconnection/failover','BLOCKED','No IT approval/authorized route; local ownership semantics tested'],['Desktop reboot before login','UNVERIFIED','Process/checkpoint recovery tested; actual unattended reboot not performed'],['Unattended Gmail / external heartbeat','BLOCKED','Gmail OAuth token incomplete; external monitor requires IT approval'],['Optimization/manufacturing recommendation','DEFERRED','Preserve conditional historical finite-grid result; calibration/validation gates open']]
    write('IMPLEMENTATION_RESULTS.md','# Implementation results\n\n'+table(['Stage','Classification','Evidence / limit'],stages)+'''

## Test evidence

Actual current MATLAB rerun: framework51/53passed (two optimizer tests failed/incomplete: missing optimoptions), independent mechanics16/16passed, phase11synthetic calibration6/6passed, phases12-18synthetic evidence gates11/11passed. Historical all-pass results were not promoted to this desktop.

- FULL_REGRESSION_LOG.txt:119 science Python tests passed, including existing source integration/adapter tests and new geometry, mesh, registry, API and Telegram command tests.
- COORDINATOR_SQLITE_REGRESSION_LOG.txt:12 tests passed, including hash-bound approval, rejection, model-failure stop, no duplicate/unknown replay, actual child-process exit and checkpoint recovery. Six registry tests overlap with the science suite; do not add counts as unique tests.
- PLUGIN_REGRESSION_LOG.txt:3 native plugin tests passed; the installed gateway/plugin was not modified or restarted.
- Actual MATLAB geometry baseline:6/6 tests passed. Existing framework/independent and calibration/evidence-gate suite rerun: MATLAB_REGRESSION_REPORT.json, raw TestResult objects/CSV retained.
- Native elastic case: three accepted meshes, exact actual scalar errors in verification.json. Failed first attempts, source archives, explicit extraction repair and original outputs remain available.
- AUTHENTICATED_API_TEST.json: no key401, wrong key401, upload key cannot approve403; authorized status/evidence200. New command identity/idempotence tests use clearly local controlled fixtures, not a falsely claimed phone-origin message.
- RUNNER_RESTART_TEST.json: only idle added runner stopped; existing watchdog restarted it; original services remained independent. Actual checkpoint resume uses a fresh Prefect flow after restart and retained exactly7 model starts.
- SOLVER_FAILURE_TEST.json: real controlled empty-model native error, no RST, no automatic solver rerun. Its first report failed on a TaskRunContext attribute; explicit extraction-only reconciliation recorded the actual error. Native exit code was not persisted before that report failure and is explicitly unknown.
- LOCAL_MODEL_BENCHMARK_INITIAL_FAILED.json, V2_FAILED and V3_FAILED preserve unsuccessful tool qualification. LOCAL_MODEL_BENCHMARK.json contains actual successful no-tools proposal qualification, token metrics, model digest, resource measurements and limits. HTTP404 missing-model and schema/resource tests must not be relabelled real Codex quota exhaustion; real allowance was not intentionally exhausted.
- TELEGRAM_NOTIFICATION_TEST.json records the native notification result; actual messageID36 was confirmed through the existing channel. This does not establish unattended Gmail OAuth.

The initial reproducible proof is passed only for the homogeneous elastic numerical limit. It does not satisfy full heterogeneous RVE prediction or physical validation. No blanket24/7 scientific validation claim is supported. Remaining acceptance gates are in REMAINING_BLOCKERS.md; no critical unknown was forced to COMPLETE.
''')
    write('REMAINING_BLOCKERS.md','''# Remaining blockers and next accepted work

1. Target PMMA capsule shell statistics, reference-volume definition, defects/residual stress and shell/matrix/core interfaces: require target measurements or independently justified transferable data, not bulk PMMA or UF substitution.
2. Propagating crack activation vs debond/deflection/penetration and actual rupture opening: requires an approved fracture/interface law, mesh-objective modelling and observational validation. Current fixed-crack rupture extrapolation is inadmissible above matrix initiation.
3. Grade/temperature-specific DCPD properties, advancing/receding wetting, finite release/neck, venting and retained volume: required before target Fluent capillary/VOF work.
4. Approved target catalyst identity/loading/location and cure/rheology measurements: literature comparators exist but do not approve a formulation. No invented kinetic constants or target gel time.
5. Matched virgin/healed mode I/II/III fracture measurements, held-out validation datasets, processing/matrix penalties: required before recovery predictions and manufacturing recommendations.
6. IT-approved laptop connectivity/address, authentication/TLS path and host-specific licenses: no tunnel or exposed4200/MCP/RDP service was created. Local host-selection/duplicate-prevention tests are not a successful remote run.
7. Actual reboot/power interruption acceptance window and logged-out service requirements: no uncontrolled desktop reboot or auto-login. Current least-privilege recovery is after interactive login.
8. Gmail OAuth token/consent and IT approval for independent external heartbeat: existing workflows are preserved; no unsupported delivery/recovery claim.
9. General-purpose local tool use: qwen3:4b tool tests failed under bounded budgets. Structured no-tools reviews work; unrestricted agent execution remains disabled. Context/semantic-quality/vision and long-run soak qualification are incomplete.
10. Missing installed MATLAB Optimization Toolbox functions: two current framework optimizer tests fail/incomplete. A license-test response did not establish installed capability; a supported MathWorks/IT installation step is required, not equation changes or fabricated pass results.
11. Codex-preferred provider routing for shc-research: actual primary is local with fallback list[]. This change did not reconfigure working routing or prove quota/recovery transitions; the local no-tools analysis route is independent and general tool fallback remains ineligible.
12. Full legacy-equation re-audit and heterogeneous RVE representativity: static inventory covers485 prior files/200MATLAB files and independent suites are rerun; this new proof does not independently re-derive every legacy equation or validate every historical18-phase physical assumption.

Independent work completed despite these blockers includes corrected geometry/unit tests, immutable provenance/API contracts, local seven-role execution, exact-scope solver proof, three-mesh study, operational recovery and read-only dashboards. Future material/model adoption requires versioned derivation, units, independent implementation, regression, comparison and updated audit, preserving the frozen original framework.
''')
    # Machine-readable calculation and provenance registers; original IDs/registers are untouched.
    def write_csv(name,fields,rows):
        with (BASE/name).open('x',newline='',encoding='utf-8') as f:
            writer=csv.DictWriter(f,fieldnames=fields);writer.writeheader();writer.writerows(rows)
    eq=[('AF.GEOM.L','L=D*(pi/(6Vf))^(1/3)','m','WORKING','Independent Python/MATLAB plus actual mesh volume'),('AF.GEOM.CORE','Ri=D/2-t;Vcore=4piRi^3/3','m;m3','WORKING','Exact volume/additivity/scaling/unit tests'),('AF.ELASTIC.PATCH','sigma_x=Eepsilon;Rx=sigma_xL^2;U=.5Eepsilon^2L^3','Pa;N;J','WORKING','Actual MATLAB tensor/independent scalar/native ANSYS'),('AF.SLIT.IDEAL','Lfront^2/t=hgamma*cos(theta)/(3mu)','m2/s','WORKING','Mathematical relation/domain tests only; target inputs unknown'),('LEGACY.LEFM','KI=Ysigma*sqrt(pi*a);GI=KI^2/Eprime','Pa*sqrt(m);J/m2','UNVERIFIED','Existing independent regression; not rederived here for every specimen'),('LEGACY.WEIBULL','Pf=-expm1(-integral((sigmaeff/sigma0)^m*dV/V0))','1','BLOCKED','Mathematics retained; target statistics/reference volume not calibrated'),('LEGACY.RECOVERY','eta_G,mode=Gc_healed/Gc_virgin','1','BLOCKED','Needs independent target mode-specific fracture data')]
    write_csv('EQUATION_VERIFICATION_REGISTER.csv',['id','equation','units','status','evidence'],[dict(zip(['id','equation','units','status','evidence'],r)) for r in eq])
    unknown=[('AF.TARGET.PMMA.E','PMMA microcapsule shell modulus','Pa','UNKNOWN','OPEN','Single-capsule micromechanics/appropriate shell characterization'),('AF.TARGET.PMMA.NU','PMMA shell Poisson ratio','1','UNKNOWN','OPEN','Applicable shell test/inverse multi-observable calibration'),('AF.TARGET.WEIBULL','m,sigma0,V0 with per-capsule stress field','1;Pa;m3','UNKNOWN','OPEN','Censored rupture data and geometry plus identifiable likelihood'),('AF.TARGET.INTERFACE','Shell/matrix interface traction-separation','Pa;J/m2','UNKNOWN','OPEN','Matched interface/debond/fracture observations'),('AF.TARGET.ACTIVATION','Crack-triggered capsule activation probability','1','UNKNOWN','OPEN','Propagating crack tracking and failure-mode classification'),('AF.TARGET.DCPD.MU','Target DCPD viscosity versus temperature','Pa*s','UNKNOWN','OPEN','Grade/composition and viscometry; Shell94 .004Pa*s20C remains comparator'),('AF.TARGET.DCPD.WET','Epoxy/PMMA advancing and receding contact angles','rad','UNKNOWN','OPEN','Target conditioned surfaces and measured DCPD'),('AF.TARGET.RELEASE','Released/delivered/retained liquid volume','m3','UNKNOWN','OPEN','Calibrated rupture and finite-supply volume/mass observation'),('AF.TARGET.CATALYST','Catalyst formulation/loading/location/activity','1','UNKNOWN','OPEN','Explicit formulation approval; no automatic literature selection'),('AF.TARGET.ROMP','Temperature/conversion/rheology constants','s^-1;J/mol;Pa*s','UNKNOWN','OPEN','Split DSC/FTIR/rheometry calibration/validation datasets'),('AF.TARGET.GC','Virgin/healed critical energy by modeI/II/III','J/m2','UNKNOWN','OPEN','Matched held-out fracture tests'),('AF.FIXTURE.D','Verification diameter','m','0.00018','SYNTHETIC','User-requested architecture correction; not paper-derived'),('AF.FIXTURE.T','Verification shell thickness','m','0.0000018','SYNTHETIC','Frozen proof fixture; not target manufacturing value'),('AF.FIXTURE.E','Homogeneous verification modulus','Pa','3400000000','SYNTHETIC','Existing elastic verification fixture; all regions equal')]
    fields=['id','parameter','unit','value','evidence_status','measurement_or_source'];write_csv('PARAMETER_EVIDENCE_REGISTER.csv',fields,[dict(zip(fields,r)) for r in unknown])
    write_csv('CALCULATION_COMPLETENESS_MATRIX.csv',['stage','status','acceptance_or_blocker'],[dict(zip(['stage','status','acceptance_or_blocker'],r)) for r in stages])
    # Preserve model-generated gaps as unreviewed proposals, not promoted database facts.
    write('PHYSICS_MODEL_SPECIFICATION.md','The approved verification specification is ELASTIC_PROOF_SPECIFICATION.md, frozen before the native solve. Subsequent model proposals do not amend it. See SCIENTIFIC_ACCEPTANCE_GATES.md for target fracture/transport/cure/recovery gates and STRUCTURAL_CFD_HANDOFF.md for the blocked target coupling. The existing architecture and original parameter IDs remain preserved.\n')
    write('RESEARCH_WORKFLOW.md','Research problem → authorized paper discovery → full-text analysis/exact source records → physics comparison/review → MATLAB baseline → approved structural benchmark → separate Fluent benchmark → independent numerical/experimental classification → gated optimization → cited report. The current local seven-role coordinator reviews the existing source bundle; it does not falsely claim autonomous fresh paper acquisition or completed target fracture/cure stages. Prefect alone dispatches numerical jobs.\n')
    write('ANALYTICAL_MODEL_VALIDATION.md','Code/numerical verification evidence: SCIENTIFIC_COMPARISON_REPORT.md and MATLAB_REGRESSION_REPORT.json. Experimental physical validation: NOT_COMPLETED. Historical equations, assumptions and records were not replaced. The original formal verification is historical evidence and is reported separately from the new execution.\n')
    write('SCIENTIFIC_VALIDATION_RULES.md','Use the scoped definitions and predeclared gates in SCIENTIFIC_ACCEPTANCE_GATES.md. Allowed stage labels: WORKING, FAILED, BLOCKED, DEFERRED, UNVERIFIED. None implies experimental validation without held-out target observations. No conditional optimizer recommendation is promoted to a manufacturing formulation.\n')
    print('Reports and registers created',len(list(BASE.glob('*.md'))))

if __name__=='__main__':main()
