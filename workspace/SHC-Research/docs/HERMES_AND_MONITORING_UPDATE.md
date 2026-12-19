# Hermes repair and monitoring evidence

Hermes's documented `pm repair` completed successfully. A subsequent `hermes --version` returned Hermes Agent v0.23.0 (2026.9.24), stable, local commit 2bd378ed1b8d, Python 3.14.9 and OpenAI SDK 2.54.0. This proves CLI startup, not model/tool or messaging integration.

Before repair, config.yaml, .env and auth.json were copied within Hermes's existing local backup directory. Post-repair SHA-256 comparisons show all three unchanged. No secret contents were printed. Evidence: reports/hermes-config-preservation.json. The earlier missing-dependency-environment blocker is resolved; Hermes-to-Ollama/MCP integration still needs tests.

scripts/metrics_snapshot.py now collects actual CPU, available RAM, disk, GPU memory and recent Prefect run-state counts. It was executed successfully. The watchdog invokes it every scheduled cycle; no Grafana datasource or dashboard has yet been changed. Counts cover at most the latest 200 runs, not lifetime totals.

Runtime package installation remains active in session 95329; do not restart it based only on a lack of new output. Running services still use the original environment pending candidate validation.
