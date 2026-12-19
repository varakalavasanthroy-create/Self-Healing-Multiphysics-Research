# Local scientific agents: implementation and execution

Execution ID: local_scientific_agents_20261109_01. UTC: 2026-11-09T03:51:19.527482+00:00. Case: 5cdef7d0-af79-4848-bb29-0986bc09e2cb.
Input configuration: AGENT_PROFILES.json, hash-pinned project/vendor skills, three immutable primary-source evidence records and the existing approved synthetic homogeneous elastic/steady-slit fixtures. No new material formulation or unsupported law was approved.
Software: existing MATLAB R2026a Update5 / ANSYS2026R1, Prefect3.9.1, MCP2.3.0, PyMechanical MCP0.3.1, PyFluent MCP0.8.0 and local Qwen3:4b Q4_K_M at4096context. No working software was reinstalled or upgraded.

## Actual result

Four skill-backed local role reviews completed using native Ollama. The deterministic host retrieved their bounded skills and original evidence through the real STDIO MCP server. It then ran the existing signed verification subflow under Prefect. Both Prefect runs are COMPLETED with run_count1. MATLAB passed6geometry checks and its independent steady-slit reference checks. Three native structural meshes and three separate native Fluent meshes passed their numerical gates.

Fine Fluent flow relative error: 0.00195411587 (0.195412%). Fine/middle flow change: 0.005816338309. Relative inlet/outlet mass imbalance: 9.477853713e-15. This is a steady single-phase pressure-driven slit; transient capillary filling, finite capsule release and cure are not covered by that study.

127 appropriate Python science tests passed. Real STDIO round-trip, profile tampering, external-route rejection, source provenance, UUID/path traversal and no-arbitrary-tool gates are included. Seven controlled Node plugin checks and native-command compatibility checks passed. All355frozen baseline files remain unchanged. Initial SDK-alias failure is preserved with its executed source; the successful new run uses the installed MCP snake_case attributes. Windows asyncio ConnectionResetError cleanup messages remain in the log; actual numerical tasks and parent/subflow final states are completed, not inferred from those log tails.

## Roles and skills

| Local role | Existing reasoning contract | Loaded procedural sources | Execution boundary |
|---|---|---|---|

| science | physics | literature-review-agent, material-property-verifier, vendor/scientific-critical-thinking | Proposals only; no shell, solver submission, material-law approval or delegation |
| matlab | matlab | matlab-design-optimizer, vendor/matlab-read-documentation | Proposals only; no shell, solver submission, material-law approval or delegation |
| structural | structural | microcapsule-geometry-generator, microcapsule-mesh-validator, composite-fracture-analysis, ansys-result-extractor | Proposals only; no shell, solver submission, material-law approval or delegation |
| fluent | cfd | healing-agent-flow, microcapsule-mesh-validator | Proposals only; no shell, solver submission, material-law approval or delegation |


Complete skill files are retained with SHA-256 identities. Only bounded relevant excerpts enter the4096context; references and scripts are not loaded indiscriminately. The upstream helper scripts and optional cloud diagram generation were not executed. Full text and figures from all39papers are not re-reviewed by this three-source acceptance test. Existing39drafts/236candidate excerpts remain a separate unapproved research resource.

## MCP and OpenClaw integration

- New private STDIO server: mcp/local_scientific_agents.py. Four read-only operations: scientific_role_context, scientific_agent_profiles, scientific_evidence_search and scientific_run_status. No network listener, arbitrary file reader, shell, solver tool or submission endpoint is exposed.
- Live MATLAB MCP detect_matlab_toolboxes, Mechanical MCP check_mechanical_installed and Fluent MCP find_api were called successfully. Their tool catalogs were discovered using protocol2025-11-25. This does not imply every native MCP tool was tested. Numerical execution uses deterministic MATLAB/PyMAPDL/DPF/PyFluent batch adapters, not unconstrained MCP tool loops.
- Fluent MCP catalog help was unavailable for the installed generated-file layout; it returned path-only API candidates. Treat them as candidates, not proof of installed solver property validity. The actual numerical adapters are pinned to native26.1 and were executed.
- OpenClaw plugin shc-local-scientific is installed/enabled and appeared in the live gateway health loaded list with no plugin errors. /scientific_agents is private-owner-only and read-only. The owner confirmed a real phone reply showing the four role statuses. Its job state comes from actual loopback Prefect API data; role progress is a timestamped recorded snapshot. It submits no job.
- Native plugin lifecycle produced timeout/retirement warnings during activation. A separate targeted reload of the existing phone plugin failed Windows symlink EPERM. The small proposed edit to that preexisting plugin was restored from its exact pre-change copy. No firewall, ACL, Developer Mode, privilege or symlink-policy change was made; no gateway restart was requested by this task. New plugin operation was independently owner-confirmed.
- New deployment skill-backed-local-scientific-team is registered/polling under the existing architecture worker and login watchdog. The original seven deployment IDs are preserved. Default parameters produce reviewed proposals only; numerical verification requires explicit owner selection of the fixed scope. No new time schedule, startup task or network tunnel was created.

## Important model limitation

The additional actual model-selected read-only tool-call qualification FAILED: the response did not satisfy the exactly-one permitted MCP context-call contract. The validator rejected it before dispatch. It does not qualify Qwen as a general autonomous tool agent. The working production design therefore prefetches MCP context deterministically and asks the local model only for strict proposal JSON. Scope restrictions are enforced by code, not a model promise. The earlier broader tool-use failure is preserved too.

This system does not transfer or resume a standalone Codex conversation after a subscription limit. Already dispatched Prefect work is independent of Codex/cloud inference and can finish; new local role requests run through the supported local host. No real quota was intentionally exhausted and no subscription/API entitlement was assumed.

## Scientific scope and remaining gates

The structural model is the homogeneous elastic capsule-partition verification limit with fictitious solid core properties, affine boundary conditions and correct diameter-based RVE geometry. It is not a calibrated heterogeneous PMMA/DCPD RVE, a Workbench GUI fracture proof or capsule-rupture validation. The earlier independent VOF smoke is distinct from the current steady Fluent refinement study.

Crack-triggered activation, target shell statistics/interfaces, wetting/retention, approved catalyst/ROMP kinetics and ModeI/II/III fracture recovery remain open. Numerical agreement is not independent experimental validation. No new optimization or manufacturing recommendation follows from these runs. Laptop connectivity, external heartbeat and unattended reboot recovery remain unverified; no IT restriction was bypassed. Unattended Gmail OAuth remains separate and unconfigured.

## Reuse

Run from the existing project directory:

```powershell
# Four local role proposals; no numerical subflow by default.
.\.venv\Scripts\python.exe .\scripts\run_local_scientific_team.py

# Explicit owner operation: repeat only the fixed numerical verification chain.
.\.venv\Scripts\python.exe .\scripts\run_local_scientific_team.py --approved-fixed-benchmarks
```

Use /scientific_agents on the authorized private Telegram account to inspect the last team's current Prefect job state. A missing reply must be reconciled with the receipt/outbox and actual job; never automatically resubmit a solver because a notification is absent. One-shot UUID directories preserve attempts and prevent overwrites.

## Software sources

MathWorks, MATLAB Agentic Toolkit, matlab-read-documentation: revision2a7f215e965597acf6ed495beb9e7b8aff45a3be, https://github.com/matlab/matlab-agentic-toolkit .

K-Dense scientific-critical-thinking: revisiona25cf9ec00e2745d03f8704acf6f6919694ccd9a, https://github.com/K-Dense-AI/claude-scientific-skills . Procedural guidance citation: Kassis, T., Agarwal, V., He, Y., Patel, D., and Brueckner, A.M. (2026), Scientific Agent Skills: A Library of Procedural Knowledge for Research Agents, https://doi.org/10.48550/arXiv.2609.00065 . The primary arXiv record was checked; the inspected version is2. This software reference is not evidence for a composite material property.

Official native interfaces: https://github.com/matlab/matlab-mcp-server , https://github.com/ansys/pymechanical-mcp , https://github.com/ansys/pyfluent-mcp .


## Served deployment acceptance

The additional real job 05f69d5d-c5e2-41fd-b91c-78d7ffd27b2f was submitted to skill-backed-local-scientific-team with execute_fixed_benchmarks=false and a stable idempotency key. The existing serving worker picked it up, executed read-only native MCP diagnostics and all four local skill-backed roles, and completed with run_count1. Case 87b4d93e-caec-4db3-9628-7743c47ec6fd is separately retained; it launched no ANSYS simulation. This verifies the registered execution path as well as the earlier full numerical chain. The dashboard was visually checked against the completed actual Prefect state and four recorded proposal rows; screenshot DASHBOARD_LOCAL_TEAM_PROOF.jpg. It does not prove cold reboot or experimental validity.


The existing full MATLAB framework regression remains51/53, with two optimizer tests unable to find installed Optimization Toolbox functions. The new6-test MATLAB geometry benchmark and127-test Python suite do not supersede that separate open dependency gate. No toolbox was installed or test contract changed.
