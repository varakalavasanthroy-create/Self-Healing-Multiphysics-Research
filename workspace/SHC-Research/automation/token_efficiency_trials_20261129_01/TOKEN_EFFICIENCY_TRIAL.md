# Project-local token efficiency trial

RTK 0.44.2 already implements the shell layer. Continue using targeted reads and RTK summaries for ordinary shell output, and use `rtk proxy` for native solver diagnostics, exact values, hashes and machine-readable output. Historical `rtk gain` counts all sessions and is separate from the fixture measurements. [HelloWorld668 Codex skill at dd2129d](https://github.com/HelloWorld668/codex-token-optimizer/blob/dd2129d00fe4580041cd699ab87ac976ec277a4d/codex-token-optimizer/SKILL.md)

| Tool | Actual trial | Result |
|---|---|---|
| Alex Greenshpun Token Optimizer | Called the detached pytest summarizer against 180 generated pass records, then ran its token estimator | 2,979 → 650 estimated tokens, 78.2% lower for this fixture. The original text and result remain available locally. |
| AxiomCodeGraph 0.2.3 | Indexed a disposable two-file Python fixture and queried the known call path with refresh disabled | Verified the single expected edge, `compute → double`. No whole-session token or account-quota measurement. |
| RTK and Headroom MCP | Applied the existing RTK workflow and compressed a generated 80-row JSON fixture through the already-connected Headroom MCP tool | 6,541 → 4,369 tool-measured tokens, 33.2%. Retrieval returned the original exactly. The separate loopback proxy at port 8787 did not answer. |

The Python optimizer is pinned to commit `9a8c35e209fdd9c62804e04bccfa5831acfd429c`. Only the detached summarizer and token estimator ran. The full optimizer would require lifecycle hooks and session-log access for its dashboard and continuity functions. Axiom s CLI was installed into the trial directory with npm lifecycle scripts disabled. The CLI provides code navigation and cannot raise Codex account limits. The trial data are synthetic. No Codex marketplace, hooks, telemetry services or global settings were changed. [Alexs Codex integration](https://github.com/alexgreensh/token-optimizer/blob/9a8c35e209fdd9c62804e04bccfa5831acfd429c/docs/codex.md) · [AxiomCodeGraph release](https://github.com/AxiomCodeAI/axiomcodegraph/tree/v0.2.3)

Raw trial receipts are in `alexgreensh/DETACHED_SMOKE.json`, `axiom/` and `RTK_HEADROOM_SMOKE.json`. Each column measures a different tool boundary and cannot be added across tools.
