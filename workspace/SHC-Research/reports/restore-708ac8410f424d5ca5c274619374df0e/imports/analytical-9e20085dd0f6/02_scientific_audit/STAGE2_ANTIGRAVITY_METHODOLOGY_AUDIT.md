# STAGE 2 — ANTIGRAVITY METHODOLOGY/ORCHESTRATION AUDIT

Real-file audit of `python/agents/` (agents.py, manager.py, base.py, schemas.py, state.py were inspected; graph.py, provenance.py, llm_provider.py were catalogued in Pre-Stage 0 but not re-read line-by-line this pass) and `docs/phase4/PHASE4C_REAL_LLM_REPORT.md`. This is a methodology audit, not a code-execution test — no Antigravity script was run.

## What the architecture actually does

An 8-worker-agent pipeline (`RETRIEVAL → VISUAL_RETRIEVAL → SCREENING → EXTRACTION → EQUATION → PARAMETER → CONTRADICTION → TRACEABILITY → SYNTHESIS → QA → HUMAN_REVIEW/HALT`) for literature extraction, coordinated by a rule-based, non-authoring `AgentManager`. Two agents (Traceability, QA) are deliberately non-LLM (`DeterministicAgent`) specifically because "an LLM there could hallucinate a pass" (direct quote from `agents.py`'s module docstring). Extraction claims and parameters require a verbatim source-text quote (`ClaimDraft.source_text`, `ExtractedParameterDraft.source_text`) captured *before* promotion to a validated record — i.e., the anti-fabrication check is structural, not just a written rule.

## Evidence this is operational, not just designed

`docs/phase4/PHASE4C_REAL_LLM_REPORT.md` documents a real 12-gate acceptance test run against actual local Ollama models (`qwen2.5:0.5b`, `llama3.2`, `llama3.2:latest`). The first attempts genuinely **failed** a specific gate (off-domain content misclassified as relevant), were diagnosed, the prompt was revised, and a documented re-run (`screen-2f5b207a8e`) passed all 12 gates. The report uses a disciplined **FACT vs. INFERENCE** labeling convention for its own conclusions. This is real, verified engineering — not aspirational documentation.

## Assessment against this project's own governance rules

| Criterion | Antigravity's actual practice | Assessment |
|---|---|---|
| No fabrication | Structural (quote-before-promotion), not just policy | Exceeds this project's manual Stage 1 practice |
| Separation of coordination from scientific authority | `AgentManager.contract.prohibited_actions` explicitly forbids "author scientific content," "override a safety gate," "mark evidence as validated" | Directly matches this project's own Rule ("agents must not approve their own unsupported scientific claims") |
| Independent verification gate | Deterministic (non-LLM) Traceability and QA agents | Matches this project's rule requiring independent review before governing-equation/parameter changes |
| Real operational testing | 12-gate real-LLM acceptance test, documented pass/fail history | Genuinely verified, Level 4-5 by this project's own tool-verification hierarchy |

## Recommendation: RETAIN, with conditions

The Antigravity multi-agent literature-extraction pipeline is methodologically more rigorous than the manual approach used for this project's own Stage 1 (which relied on this assistant's own reading and judgment, with no independent verification agent and no structural quote-before-promotion check). **It should be the primary mechanism for upgrading the 29 Tier-2 (keyword-scanned) papers to full equation/parameter depth**, rather than continued manual reading, once two conditions are confirmed:

1. **Connectivity re-verification.** Pre-Stage 0 found the Qdrant/Ollama setup referenced by this pipeline was not independently connectivity-tested at that time (only file/config presence was checked). Before relying on it for real extraction, its actual current connectivity (Qdrant reachable, an Ollama model actually loaded and responding) needs a fresh, genuine smoke test — not assumed from the PHASE4C report's historical pass.
2. **Uncommitted work.** The Antigravity repository has 21 uncommitted/untracked paths (per Pre-Stage 0 and re-confirmed this session). None of that work should be touched, reset, or built upon until you decide how to handle it — it may represent further progress beyond what PHASE4C_REAL_LLM_REPORT.md documents.

## What should NOT be retained as-is

- The Antigravity project has its **own** phase-numbering and its own literature-extraction outputs (`literature/`, `results/phase4/`) that are structurally separate from this project's `claude_code project/01_literature/` tree. If Antigravity's pipeline is adopted for future extraction, its outputs need to write into (or be reconciled with) this project's `01_literature/full_corpus/` Doc_ID scheme (D01-D39) rather than creating a third, parallel paper-numbering system alongside the pilot's P-IDs and the F-batch's F-IDs.
- No evidence was found that Antigravity's pipeline has ever been run against this specific project's 39-paper corpus — its PHASE4C validation run appears to be a 1-paper pilot campaign (per `python/agents/run_pilot.py`'s docstring, "Phase 4 Block 4: 1-paper pilot campaign"), not the same corpus. This should be treated as a validated *tool*, not as existing coverage of this project's papers.
