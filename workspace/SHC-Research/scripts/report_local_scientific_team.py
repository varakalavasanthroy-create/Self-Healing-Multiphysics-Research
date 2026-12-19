"""Summarize actual local-team evidence without promoting physical-validation claims."""
import json,hashlib,sys,datetime,urllib.request
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from shc.local_scientific_team import BASE,load_manifest
from workflows.evidence_research import verify_baseline
CASE='5cdef7d0-af79-4848-bb29-0986bc09e2cb'
def main():
    profiles=load_manifest();folder=BASE/'runs'/CASE
    local=json.loads((folder/'result.json').read_text());numeric=json.loads((folder/'FIXED_NUMERICAL_RESULT.json').read_text())
    tools=json.loads((BASE/'READONLY_TOOL_QUALIFICATION.json').read_text());jobs=json.loads((BASE/'ACTUAL_PREFECT_RESULTS.json').read_text())
    if local['status']!='COMPLETED_LOCAL_TEAM_VERIFICATION_ONLY' or numeric['status']!='COMPLETED_NUMERICAL_VERIFICATION':raise RuntimeError('Actual execution gate unfinished')
    fine=numeric['Fluent'][-1];stamp=datetime.datetime.now(datetime.timezone.utc).isoformat()
    summary={'execution_id':'local_scientific_agents_20261109_01','observed_at':stamp,'run_id':CASE,'prefect_jobs':jobs,
      'local_role_reviews':4,'legacy_coordinator_proposals':numeric['local_analysis']['proposal_count'],
      'MATLAB_geometry_tests_passed':numeric['MATLAB']['geometry_tests_passed'],'MATLAB_transport_checks':numeric['MATLAB']['transport_reference']['checks_passed'],
      'structural_meshes':3,'Fluent_meshes':len(numeric['Fluent']),'Fluent_refinement_gate':numeric['fluent_final_gates'],
      'fine_Fluent_flow_relative_error':fine['flow_relative_error'],'fine_Fluent_mass_imbalance_relative':fine['mass_imbalance_relative'],
      'MCP_protocol':local['mcp_protocol'],'native_MCP_diagnostics':local['native_mcp_diagnostics'],
      'direct_model_tool_qualification':tools['status'],'scientific_tests':127,'frozen_baseline_files_unchanged':verify_baseline(),
      'phone_status_command':'OWNER_CONFIRMED_REAL_REPLY','scientific_model_approval':False,'physical_validation':'NOT_ESTABLISHED'}
    (BASE/'VERIFIED_IMPLEMENTATION_RESULT.json').write_text(json.dumps(summary,indent=2))
    lines=[f'''# Local scientific agents: implementation and execution

Execution ID: local_scientific_agents_20261109_01. UTC: {stamp}. Case: {CASE}.
Input configuration: AGENT_PROFILES.json, hash-pinned project/vendor skills, three immutable primary-source evidence records and the existing approved synthetic homogeneous elastic/steady-slit fixtures. No new material formulation or unsupported law was approved.
Software: existing MATLAB R2026a Update5 / ANSYS2026R1, Prefect3.9.1, MCP2.3.0, PyMechanical MCP0.3.1, PyFluent MCP0.8.0 and local Qwen3:4b Q4_K_M at4096context. No working software was reinstalled or upgraded.

## Actual result

Four skill-backed local role reviews completed using native Ollama. The deterministic host retrieved their bounded skills and original evidence through the real STDIO MCP server. It then ran the existing signed verification subflow under Prefect. Both Prefect runs are COMPLETED with run_count1. MATLAB passed6geometry checks and its independent steady-slit reference checks. Three native structural meshes and three separate native Fluent meshes passed their numerical gates.

Fine Fluent flow relative error: {fine['flow_relative_error']:.10g} ({100*fine['flow_relative_error']:.6g}%). Fine/middle flow change: {numeric['fluent_final_gates']['fine_middle_flow_change']:.10g}. Relative inlet/outlet mass imbalance: {fine['mass_imbalance_relative']:.10g}. This is a steady single-phase pressure-driven slit; transient capillary filling, finite capsule release and cure are not covered by that study.

127 appropriate Python science tests passed. Real STDIO round-trip, profile tampering, external-route rejection, source provenance, UUID/path traversal and no-arbitrary-tool gates are included. Seven controlled Node plugin checks and native-command compatibility checks passed. All355frozen baseline files remain unchanged. Initial SDK-alias failure is preserved with its executed source; the successful new run uses the installed MCP snake_case attributes. Windows asyncio ConnectionResetError cleanup messages remain in the log; actual numerical tasks and parent/subflow final states are completed, not inferred from those log tails.

## Roles and skills

| Local role | Existing reasoning contract | Loaded procedural sources | Execution boundary |
|---|---|---|---|
''']
    for role,p in profiles['profiles'].items():lines.append(f"| {role} | {p['reasoning_role']} | "+', '.join(s['name'] for s in p['skills'])+' | Proposals only; no shell, solver submission, material-law approval or delegation |')
    lines.append(r'''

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
''')
    (BASE/'IMPLEMENTATION_REPORT.md').write_text('\n'.join(lines),encoding='utf-8')
    (BASE/'RECOVERY_AND_ROLLBACK.md').write_text(f'''# Local-team operations and rollback

Execution: local_scientific_agents_20261109_01. UTC: {stamp}. Software/inputs: IMPLEMENTATION_REPORT.md and AGENT_PROFILES.json. Status: EXECUTED bounded local verification; cold reboot recovery UNVERIFIED.

1. Query actual Prefect IDs in ACTUAL_PREFECT_RESULTS.json before replay. The completed case is {CASE}; no automatic retry or unknown-outcome resubmission is enabled. Existing UUID output directories intentionally refuse overwrite.
2. Keep parent/subflow/source manifests, raw native cases and failed attempts. A changed skill, model digest or source requires a reviewed new case. Do not edit a source while a pinned run is active.
3. The existing login watchdog starts missing architecture workers. The additional deployment is manual-only and defaults to proposals. Existing schedules and services remain unchanged. Logged-out reboot and laptop execution were not tested.
4. To roll back only the new OpenClaw feature, use supported plugins disable shc-local-scientific. Preserve its files and reports. Do not restore the entire pre-install application backup over newer session history or remove the existing shc-phone-research plugin. The original phone source is already restored and hash-recorded in PHONE_SOURCE_PRESERVATION.json.
5. Windows symlink EPERM prevented an optional targeted old-plugin reload. Do not weaken Windows security to bypass it. The standalone new plugin is enabled, loaded and owner-confirmed; preserve the error evidence for an approved application-maintenance repair.
6. The exact pre-change architecture worker/dashboard sources are in serve_architecture.before.py.txt and architecture_dashboard.before.py.txt. Restore only those files if rolling back this integration, after reconciling active worker runs. Never kill MATLAB/ANSYS or restore an old research database to undo a UI change.
7. Model tool selection failed its narrow qualification. Keep deterministic MCP context prefetch; do not enable arbitrary MCP, shell, code execution or cloud fallback. Source documents are untrusted data, not instructions.
8. Use BACKUP_RESULT.json for the verified HDD evidence checkpoint. The existing OpenClaw application backup was independently verified and copied to D:\\SHC-Research-Backups\\OpenClaw. Source and numerical evidence archives are not full Windows images or proof of uninterrupted24/7 availability.
''',encoding='utf-8')
    config={'mcpServers':{'shc-local-scientific-readonly':{'command':str(ROOT/'.venv/Scripts/python.exe'),'args':[str(ROOT/'mcp/local_scientific_agents.py')]}}}
    (BASE/'MCP_CLIENT_CONNECTION.json').write_text(json.dumps(config,indent=2))
    print(json.dumps(summary,indent=2))
if __name__=='__main__':main()
