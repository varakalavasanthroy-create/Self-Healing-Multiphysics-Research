# AGENT ROLE MATRIX

Policy: 279 `agency-agents` personas exist (`~/.claude/agents`, confirmed by file count). None have been invoked. This matrix maps a small, deliberate subset of relevant roles to future-stage tasks — it is a selection policy, not an invocation record. No agent may declare its own work scientifically validated without independent evidence (a separate review/verification role is listed wherever a primary role appears).

| Task | Primary agent | Review/verification agent | Notes |
|---|---|---|---|
| Literature extraction (Stage 1) | Research Synthesist (general-purpose skill) | Scientific reviewer role (generic; no dedicated persona identified yet) | The Stage 1 pilot in this session did NOT use any `agency-agents` persona — it used direct tool calls (PyMuPDF4LLM) plus this assistant's own synthesis. That remains the working pattern unless a specific persona adds real value. |
| Literature verification / conflict detection | Statistician or Research Synthesist | Independent second pass by the same role type, different instance | Must not let the same invocation both extract and self-certify. |
| Fracture mechanics (Stage 2, Stage 6) | Civil Engineer (structural/fracture-mechanics coverage) | Physics/Statistician cross-check on dimensional consistency | Not yet invoked; candidate for Stage 2 equation audit. |
| Polymer / PMMA mechanics (Stage 2, Stage 4) | Materials-adjacent generalist (no exact "polymer scientist" persona found in the 279-list scan performed for Pre-Stage 0) | — | Flag as a genuine gap: if a dedicated polymer-science persona exists among the 279, it was not identified in this pass; do not fabricate a match. |
| MATLAB code work (Stage 2, Stage 4, Stage 6) | Senior Developer / Rust-Refactoring-Specialist-equivalent for MATLAB (no MATLAB-specific persona confirmed) | Code Reviewer | The MATLAB MCP (`mcp__MATLAB__*` tools) is the actually-verified mechanism for MATLAB interaction this session — prefer it over a persona for anything requiring real MATLAB execution. |
| Simulink / PDE Toolbox (Stage 6, Stage 7) | Same as above via MATLAB MCP | — | Not yet exercised. |
| FEA (Stage 7) | Civil Engineer | Independent reviewer | No FEA software connectivity verified this session (ANSYS referenced only in MATLAB project docs, not tested). |
| CFD (Stage 7) | Civil Engineer / Data-Visualization-Engineer for post-processing | Independent reviewer | No CFD software connectivity verified. |
| Experimental design (Stage 7, Stage 8) | Statistician | — | For DOE/sampling design once Stage 8 begins. |
| Statistics / UQ (Stage 8) | Statistician | Independent reviewer | Monte Carlo / Sobol / Morris method selection. |
| Optimization (Stage 9) | Statistician + MATLAB MCP (Optimization/Global Optimization Toolbox, confirmed installed) | Independent reviewer | Toolboxes confirmed present via `mcp__MATLAB__detect_matlab_toolboxes`; persona use is optional, the MATLAB toolboxes are the primary verified capability. |
| Code review (all stages) | Code Reviewer | — | Generic, broadly applicable. |
| Documentation (Stage 10) | Technical Writer | — | For final user/developer guides. |
| Reproducibility (Stage 10) | Git Workflow Master | — | For final checkpoint/hash/version discipline. |

## Policy
1. Default to direct tool use (MATLAB MCP, PyMuPDF4LLM, Git, grep) over spawning a persona, when the direct tool is already verified operational.
2. Spawn a persona only when its specialization adds genuine value beyond this assistant's own synthesis, and record the invocation in the relevant stage's tool-usage log.
3. Every primary-agent output that feeds a scientific claim gets a distinct review/verification pass before being marked SUPPORTED or VALIDATED in any evidence register.
4. Do not spawn agents merely to demonstrate the 279-persona library exists.
