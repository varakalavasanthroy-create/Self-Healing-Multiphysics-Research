# Local execution after Codex becomes unavailable

Execution family: agent_execution_20261108_01. Date:2026-11-08.
Software: existing Prefect3.9.1, Ollama0.40.15/qwen3:4b, MATLABR2026a,
ANSYS2026R1; exact case source, software and inputs are archived per request.

The current job is served by Prefect independently of this Codex chat. Its
scientific review calls the qualified local Ollama model, not Codex. Models load
on demand and unload after calls. Numerical adapters contain fixed approved
inputs; the local model has no shell or solver rights. Seven role proposals do
not constitute independent experimental validation.

Existing Windows login/minute watchdog starts the serving runner if it is
missing. No new Windows service, elevated task, external connection, scientific
recurring schedule or automatic logon was added. No actual logged-out reboot
test or arbitrary mid-solver restart is claimed.

Authorized Telegram `/research analyze` continues local seven-role review of
the existing evidence bundle. Existing `/research baseline` runs its original
conditional capsule baseline. These commands don't need a Codex model request.
The new combined chain is initially owner-operated; it was not silently added
to the bot's approved simulation-command list.

For another explicitly approved **verification** run from this project folder:

```
.venv\Scripts\python.exe scripts\submit_all_agents.py --approve-verification-only
```

Keep the printed request UUID. If submission response is lost, reuse exactly
that UUID with `--request-id UUID`; Prefect idempotency plus the durable case
registry prevents another solver execution for that request. Running/crashed
or ambiguous outcomes are never automatically replayed. An explicit new UUID
is an intentional new repeat, not recovery of an uncertain previous solver.

The chain is: local review → hash-bound approval of verification only → MATLAB
geometry/elastic/slit references → three structural meshes → comparison →
separate three-mesh Fluent steady-slit test → conservation/refinement gates →
report/Telegram outbox. Jobs stop on a failed gate. No target fracture/chemistry
law is adopted by this command. The previous optimizer toolbox failures remain
separate, not silently reclassified as passed.

This is deterministic local continuation of approved jobs. Existing shc-research
OpenClaw routing was not changed from its local primary. It is not a configured
Codex-primary quota/recovery transition, and a standalone Codex chat's hidden
state or partially executed actions are not automatically migrated to Ollama.
