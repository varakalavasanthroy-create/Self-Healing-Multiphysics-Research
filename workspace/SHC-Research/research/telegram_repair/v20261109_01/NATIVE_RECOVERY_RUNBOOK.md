# Native Telegram dispatch recovery

Date: 2026-11-09. Execution: master14_20261109 / scoped OpenClaw recovery. Software: packaged OpenClaw2026.10.9. Input: authorized existing private Telegram channel; no new bot or polling consumer. Status: EXECUTED health-command recovery; full unattended reliability UNVERIFIED.

Failure: incoming Telegram messages were recorded, but the shc-research session database admission refused dispatch with SQLite session reclamation commit checkpoint expired. An open port or successful gateway process check did not prove usable agent dispatch.

1. Preserve native channel errors, message metadata and actual Prefect receipts. Do not request the token again or create a second Telegram getUpdates consumer.
2. Use the supported host `openclaw doctor --session-sqlite inspect --session-sqlite-agent shc-research --json`. The packaged host wrapper succeeded with integrity ok and five session entries. Direct node invocation of the package inside clawctl pwsh failed native Koffi module access; do not change Windows permissions to bypass that failure.
3. A validate command that selects zero targets does not validate the agent. No doctor --fix, database deletion or manual schema repair was performed here.
4. Restart only the owned gateway through `clawctl gateway-service restart --json` when the diagnosis justifies it. Observe its actual startup phases. This run took about258seconds to load plugin services; STARTING and unavailable dispatch must remain visible during that interval. Prefect, MATLAB, ANSYS and n8n were not restarted.
5. Confirm real owner metadata reaches the supported handler, then reconcile the original message ID in the phone ledger and query its Prefect job. Never resubmit a scientific job merely because an acknowledgement is missing.
6. The recovered message83 produced job42bf86c8-b34c-4be8-a092-5ef78b905951, completed once. All five queued/start/stage/terminal outbox events became SENT_VERIFIED. The separate outbound test returned message94. Preserve NATIVE_RECOVERY_FINAL.json and POST_RESTART_HEALTH_JOB.json. SENT_VERIFIED is a platform delivery record, not proof that the owner read the message.
7. Memory providers were already scoped to none for shc-research and shc-failover-test. Native status reported FTS available, vector disabled, no embedding cache. Supported memory index completed for10files in each agent. No OpenAI API key or new semantic model was configured. Search completion and positive source retrieval must be checked separately from indexing.

Do not automate repeated gateway restarts from every timeout. A future database admission refusal requires ownership/integrity and in-flight work checks. If integrity or repair ownership is uncertain, keep evidence and use supported offline maintenance with a verified application-state backup; do not reset the agent or suppress the refusal.
