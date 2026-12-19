Ultimate Autonomous AI Engineering Research System (2026): Technical Architecture and Implementation Blueprint  
 The most scientifically reliable, resource-efficient, and practically achievable open-source research automation system for your hardware and software stack is Architecture F: a Split-Plane "Orchestrator–Coordinator–Deterministic Worker" Architecture combining Prefect 3.9.1 as the authoritative execution scheduler, LangGraph 1.2.20 as the stateful scientific reasoning coordinator, Hermes Agent and OpenClaw 2.0 (v2026.10.10) as the consolidated mobile messaging and skill gateway, and deterministic Python/PyAnsys/MATLAB worker services isolated from Large Language Model (LLM) context loops. Rather than running a dozen concurrent LLM processes that exhaust your ChatGPT Plus Codex allowance and saturate your desktop's 32 GB DDR5 RAM during finite element solves, this architecture restricts LLMs to epistemic tasks—literature synthesis, equation extraction, hypothesis formulation, code generation, and anomaly diagnosis—while delegating all computational mechanics, meshing, solver execution, convergence verification, and multi-objective optimization to deterministic Prefect tasks backed by a central SQLite Write-Ahead Logging (WAL) provenance database. \[1\]\[2\]\[3\]\[4\]\[5\]\[6\]\[7\]\[8\]\[9\]\[10\]\[11\]\[12\]  
 Your college desktop (Intel Core i7-14700 with 20 cores and 28 threads, 32 GB DDR5 RAM, and an NVIDIA RTX A400 with 4 GB VRAM) imposes a strict hardware boundary that invalidates naive local-LLM-plus-FEA designs. ANSYS Mechanical and ANSYS Fluent require substantial system memory and bandwidth during 3D Representative Volume Element (RVE) cohesive-zone fracture and Volume-of-Fluid (VOF) capillary simulations. Simultaneously, your 4 GB VRAM GPU can hold only a 2B to 4B parameter vision or text model (⁠qwen3-vl:2b⁠ at 1.9 GB or ⁠qwen3:4b⁠ at 2.5 GB Q4\_K\_M) in VRAM without spilling transformer layers into system RAM. By enforcing a Mutual-Exclusion Hardware Semaphore in Prefect, the system unloads local Ollama models or restricts CPU fallback threads (4–6 threads maximum) whenever ANSYS or MATLAB solvers execute, preventing out-of-memory solver crashes and maintaining uninterrupted 24/7 operation even when your Codex subscription quota is exhausted. \[1\]\[2\]\[3\]\[4\]\[5\]\[6\]\[7\]\[8\]\[9\]\[10\]\[11\]\[12\]  
 For your research on Microcapsule-Based Self-Healing Polymer Composites, this architecture enforces a falsification-first scientific workflow grounded in K-Dense Science Superpowers (⁠K-Dense-AI/science-superpowers⁠) and PaperQA2 (⁠Future-House/paper-qa⁠). Every extracted material parameter, constitutive equation, and experimental boundary condition is linked to a cryptographic document hash, DOI, and exact PDF page coordinate via Docling-MCP (⁠docling-project/docling-mcp⁠ v3.5.0), GROBID (⁠grobidOrg/grobid⁠ v0.8.0), and Zotero MCP (⁠54yyyu/zotero-mcp⁠). Analytical predictions in MATLAB (such as Eshelby–Mori–Tanaka core-shell homogenization and Lucas–Washburn planar-slit capillary kinetics) are cross-verified against 3D ANSYS Mechanical and ANSYS Fluent models with mandatory Richardson extrapolation and Grid Convergence Index (GCI) checks, maintaining a strict epistemic boundary between numerical cross-verification and physical experimental validation. \[1\]\[2\]\[3\]\[4\]\[5\]\[6\]\[7\]\[8\]\[9\]\[10\]\[11\]\[12\]  
 1\. Executive Verdict  
 Building a 24/7 autonomous engineering research platform requires separating conversational agency from deterministic scientific execution. Most open-source multi-agent frameworks—such as conversational coding swarms or terminal-wrapping office simulators—struggle in computational mechanics because they allow LLM agents to invoke heavy engineering solvers directly inside unthrottled tool loops, risking duplicate license checkouts, corrupted solver working directories, silent unit-conversion errors, and rapid token quota exhaustion. \[1\]\[2\]\[3\]\[4\]\[5\]\[6\]\[7\]\[8\]\[9\]\[10\]\[11\]\[12\]  
 The selected architecture (Architecture F, scoring 94.1 / 100 on our weighted engineering evaluation matrix) resolves these failure modes through five core architectural decisions:  
 2\. Existing System and Hardware Audit  
 2.1 Hardware and Operating System Constraints Analysis  
 Your two-computer setup presents specific physical and operating system boundaries that dictate how workloads must be partitioned:  
 Hardware / OS Dimension  
 College Desktop Specification  
 Technical Implication for 24/7 Autonomous Research  
 Architectural Mitigation  
 CPU  
 Intel Core i7-14700 (20 cores: 8 P-cores, 12 E-cores; 28 threads)  
 High multi-threaded capability, but simultaneous ANSYS solver MPI threads and CPU-offloaded LLM inference will cause severe thermal throttling and cache contention.  
 Allocate ANSYS Mechanical/Fluent to 8 cores (-np 8\) and restrict CPU-fallback Ollama inference to 4–6 threads (num\_threads=6) with mutual exclusion via Prefect semaphores.  
 System RAM  
 32 GB DDR5  
 Windows \+ background daemons (Prefect, Docker/WSL2, Zotero, Grafana) consume \~7–8 GB. A 3D RVE cohesive-zone FEA or VOF CFD mesh requires 14–18 GB RAM.  
 Never load 14B–30B LLMs into system RAM during active FEA/CFD runs. Unload Ollama models (keep\_alive=0) before launching ANSYS solvers to preserve \~24 GB free RAM.  
 GPU VRAM  
 NVIDIA RTX A400 (4 GB GDDR6 VRAM)  
 Strictly caps 100% GPU-accelerated local LLMs to 1B–4B parameter models at Q4\_K\_M quantization (\~3–4 GB VRAM total; qwen3:4b weight file is 2.5 GB and qwen3-vl:2b is 1.9 GB).  
 Run ANSYS strictly on CPU. Use qwen3:4b (with 4,096 context and Flash Attention enabled) and qwen3-vl:2b as the primary 100%-GPU local models.  
 Storage  
 \~477 GB NVMe SSD (C:) \+ \~932 GB HDD (D:)  
 ANSYS .rst, .cas.h5, and .dat.h5 transient result files can rapidly fill the 477 GB NVMe SSD across parametric sweeps.  
 Use the NVMe SSD (C:\\Research\_Scratch\\) strictly as an active solver scratch directory and for SQLite/ChromaDB indexes. Automatically archive completed .rst/.h5 files and Restic backups to the 932 GB HDD (D:\\Research\_Archive\\) after PyDPF post-processing.  
 Windows Sessions  
 Windows Desktop OS  
 GUI-dependent automation fails when the Windows interactive session is locked or disconnected.  
 Run all solvers in headless batch/gRPC mode (PyMechanical remote session mode, PyFluent headless gRPC mode, MATLAB \--matlab-display-mode=nodesktop).  
 ANSYS Licensing  
 University Campus License Server (ANSYSLMD\_LICENSE\_FILE)  
 Academic pools have finite seat counts and tier increments (mech\_1, mech\_2, ansys, cfd\_preppost, cfd\_solve\_level1). Parallel agent retries can exhaust seats or hang waiting for license checkouts.  
 Set a hard Prefect concurrency limit of 1 on the ansys-execution work queue, specify lower-tier increments (license\_type='mech\_1') where supported, and use PyDPF Entry Context (dpf.AvailableServerContexts.entry) for un-licensed post-processing operators.  
 Campus Network  
 University Ethernet (NAT / Firewall)  
 Campus IT blocks inbound ports and unapproved public tunnels.  
 Use Tailscale (with outbound HTTPS port 443 relay fallback) for private mobile/laptop access, and use outbound-only Prefect polling workers on the laptop so zero inbound ports are opened on the college desktop.

2.2 Personal Laptop Hardware Detection and Failover Role  
 Before assigning local numerical workloads to your personal Windows laptop, run the automated PowerShell hardware-discovery probe provided in Section 14.1 (⁠Get-CimInstance Win32\_Processor⁠, ⁠Win32\_ComputerSystem⁠, ⁠Win32\_VideoController⁠). Rather than running heavy LLMs or 3D FEA on the laptop, it is configured as an ephemeral, outbound-only Prefect Worker polling the ⁠laptop-matlab-pool⁠ work queue. When the laptop is online, the desktop offloads MATLAB analytical parametric sweeps, Monte Carlo uncertainty quantification, and literature PDF parsing to the laptop. When the laptop disconnects or sleeps, Prefect's worker heartbeat check detects that the laptop worker is offline and transparently routes queued ⁠matlab-analytical⁠ tasks to the desktop's local fallback MATLAB worker without losing state. \[1\]\[2\]\[3\]\[4\]\[5\]\[6\]\[7\]\[8\]\[9\]\[10\]  
 2.3 Audit of Existing Installed Applications and Repository Archives  
 A frequent source of failure in research workstations is confusing a downloaded GitHub ⁠.zip⁠ source archive in ⁠Downloads\\⁠ with an installed, PATH-registered daemon or Python package. In Section 14.1, we provide a non-destructive PowerShell audit script that classifies each tool into Verified Installed Daemon, Installed CLI/Library, or Uninstalled Source Archive. Below is the disposition plan (Keep, Consolidate/Repurpose, Replace, or Avoid) for your existing stack:  
 Application / Component  
 Current Status Classification  
 Verdict  
 Engineering Rationale & Role in Final Architecture  
 ANSYS Workbench / Mechanical / Fluent  
 Verified Installed Commercial Suite  
 KEEP (Core)  
 Primary structural FEA and CFD solvers. Drive headlessly via PyMechanical, PyMAPDL, and PyFluent over gRPC rather than GUI Workbench clicking.  
 MATLAB  
 Verified Installed (Desktop \+ Laptop)  
 KEEP (Core)  
 Primary analytical modelling, symbolic dimensional checking, ODE/PDE baseline, and sensitivity analysis engine.  
 Prefect  
 Installed Python Package / Server (prefect)  
 KEEP (Upgrade to 3.9.1)  
 Authoritative Execution Scheduler. Manages all DAGs, retries, solver concurrency locks, and desktop-laptop job distribution.  
 Codex CLI  
 Installed Binary/NPM (@openai/codex v0.163+)  
 KEEP (Core)  
 Primary high-intelligence coding and architecture agent authenticated via your ChatGPT Plus account (Sign in with ChatGPT).  
 MATLAB MCP Server  
 Binary or Repo (matlab/matlab-mcp-server)  
 KEEP (Official)  
 Official MathWorks Go binary (v11.0+, renamed from matlab-mcp-core-server) providing evaluate\_matlab\_code, run\_matlab\_file, check\_matlab\_code, and run\_matlab\_test\_file.  
 ANSYS Mechanical / Fluent MCP  
 Python Packages or Source ZIPs (ansys-mechanical-mcp, ansys-fluent-mcp)  
 KEEP (Official)  
 Official PyAnsys MCP servers (v0.3.0 and Sep 2026 release). If currently present only as .zip archives, install cleanly into a dedicated Python 3.12 uv virtual environment.  
 Ollama  
 Verified Installed Windows Service (:11434)  
 KEEP (Core)  
 Local inference engine for quota fallback (qwen3:4b), vision/OCR (qwen3-vl:2b), and local embeddings (qwen3-embedding / nomic-embed-text).  
 OmniRoute  
 Installed App / Node Service (v3.8.53, :20128)  
 KEEP (Core)  
 Local OpenAI-compatible AI gateway with per-model circuit breakers, 12-engine context compression, and automatic fallback from cloud APIs to local Ollama.  
 Zotero  
 Verified Installed Desktop App (Zotero 7/10+)  
 KEEP (Core)  
 Reference manager and local SQLite/PDF repository; bridged to agents via 54yyyu/zotero-mcp with ZOTERO\_LOCAL=true.  
 Git  
 Verified Installed System CLI  
 KEEP (Core)  
 Version control for all generated MATLAB/PyAnsys code, AGENTS.md profiles, and pre-registered experimental plans.  
 Hermes Agent  
 Installed Python Daemon or Repo (NousResearch/hermes-agent)  
 KEEP (Edge & Skills)  
 Self-improving skill engine, Telegram bot gateway, and host for Star-Office-UI-Hermes lifecycle hooks.  
 OpenClaw  
 Installed Node Daemon (openclaw v2026.10.10, :18789)  
 CONSOLIDATE  
 Keep as secondary mobile messaging channel (WhatsApp/Telegram) or import into Hermes via hermes import-agent openclaw (agent-importers plugin) so you do not run two competing background agent loops.  
 n8n  
 Installed Node/Docker Service (:5678)  
 CONSOLIDATE (Peripheral Only)  
 Do not use n8n to orchestrate FEA/CFD loops. Keep strictly as an external webhook/notification router (Gmail alerts, Telegram notifications).  
 Streamlit  
 Installed Python Package  
 KEEP (Core UI)  
 Hosts the unified mobile-responsive AI Research Dashboard (Views 2 & 3, plus embedded View 1 iframe).  
 Grafana  
 Installed Windows Service (:3000)  
 KEEP (Optional)  
 Keep existing installation for low-level Windows hardware telemetry and OpenTelemetry trace visualization; embed panels or query its data source in Streamlit.  
 RustDesk  
 Installed Remote Desktop App  
 KEEP (Emergency Admin)  
 Keep for emergency GUI desktop inspection (e.g., visually inspecting an ANSYS mesh in Mechanical GUI), not for routine agent control.

3\. Top 20 GitHub Projects Audit for Scientific and Engineering Automation  
 To ground our architectural selection in verified November 2026 open-source software, we audited the 14 candidate frameworks requested in Part 4 alongside 6 essential scientific infrastructure repositories.  
 \#  
 Project & Official GitHub URL  
 Release & Maintenance Status (Nov 2026\)  
 License  
 Windows, Local LLM & MCP Support  
 Delegation, State & Checkpoints  
 Human Approval Gates  
 Genuine Code & MATLAB/ANSYS Execution  
 Maturity & Resource Demand  
 Security Risks & Stack Duplication  
 1  
 Prefect ([https\://github.com/PrefectHQ/prefect](https://github.com/PrefectHQ/prefect), Docs: [https\://docs.prefect.io/](https://docs.prefect.io/))  
 v3.9.1 (Oct 30, 2026); active daily commits  
 Apache-2.0  
 Native Windows; LLM-agnostic; official prefect-mcp-server  
 Full task queues, work pools, SQLite/Postgres state, retries & caching  
 Yes (pause\_flow\_run / suspend\_flo\[span\_244\](start\_span)\[span\_244\](end\_span)\[span\_248\](start\_span)\[span\_248\](end\_span)w\_run with UI/API resume)  
 Executes native Python, subprocesses, PyAnsys, and MATLAB batch jobs  
 Production-ready; \~250 MB RAM for server  
 Low risk; already in your stack—Retain as Authoritative Scheduler.  
 2  
 LangGraph ([https\://github.com/langchain-ai/langgraph](https://github.com/langchain-ai/langgraph), Docs: [https\://docs.langchain.com/oss/python/langgraph/overview](https://docs.langchain.com/oss/python/langgraph/overview))  
 v1.2.20 (Nov 4, 2026); checkpoint-sqlite v3.1.3 (Oct 30, 2026\)  
 MIT (Library); Elastic 2.0 (Hosted Agent Server)  
 Native Windows; supports Ollama/OmniRoute; consumes MCP tools via adapters  
 Typed StateGraph, reducer merging, durable SQLite/Postgres checkpointers  
 First-class interrupt() with strict resume mode (\#9574)  
 Executes Python nodes that invoke MATLAB MCP and PyAnsys MCP  
 Production-ready; lightweight library (\~133 MB peak in benchmark)  
 Low risk when self-hosted as MIT library—Adopt as Primary Coordinator.  
 3  
 PaperQA2 ([https\://github.com/Future-House/paper-qa](https://github.com/Future-House/paper-qa), Docs: [https\://futurehouse.gitbook.io/futurehouse-cookbook](https://futurehouse.gitbook.io/futurehouse-cookbook))  
 CalVer (v2026.03.18 / Aug 12, 2026 release); active (\~9.5k stars)  
 Apache-2.0  
 Native Windows; supports all LiteLLM/Ollama models; CLI/SDK (pqa)  
 Maintains Docs state, chunk embeddings, and scored evidence summaries  
 Programmable via Python caller  
 Parses PDFs, equations, tables, and figures via Docling/Nemotron readers  
 Production-ready scientific RAG; low RAM  
 Low risk; gold standard for citation-grounded literature QA—Essential.  
 4  
 Docling & Docling-MCP ([https\://github.com/docling-project/docling-mcp](https://github.com/docling-project/docling-mcp), Docs: [https\://docling-project.github.io/docling/usage/mcp/](https://docling-project.github.io/docling/usage/mcp/))  
 v3.5.0 (Nov 2026); docling has 70.2k stars; backed by IBM/LF AI  
 MIT  
 Native Windows; local or remote mode; native MCP server (mcp\>=2.0.0)  
 Coupled thread-safe in-memory LRU DoclingDocument cache  
 Handled by MCP host  
 Extracts PDF layout, equations, TableFormer tables, and VLM figure descriptions  
 Production-ready; \~1.5–3 GB RAM in local mode  
 Note cold-start timeout issue (\#98)—preload models at startup. Essential.  
 5  
 K-Dense Scientific Agent Skills & Science Superpowers (h\[span\_53\](start\_span)\[span\_53\](end\_span)\[span\_56\](start\_span)\[span\_56\](end\_span)ttps://github.com/K-Dense-AI/scientific-agent-skills, [https\://github.com/K-Dense-AI/science-superpowers](https://github.com/K-Dense-AI/science-superpowers))  
 Actively updated Nov 2026 (56.3k stars); 177 validated skills  
 MIT  
 Cross-platform (SKILL.md standard); works with Codex, Hermes, OpenClaw  
 science-superpowers enforces pre-registration and subagent 2-stage review  
 Enforces human escalation on BLOCKED or plan deviation  
 Instructs agents to run pint, uncertainties, scipy, and literature tools  
 Production-ready instruction/skill packs; near-zero RAM  
 Community skills require scanning with cisco-ai-skill-scanner. Essential.  
 6  
 K-Dense BYOK ([https\://github.com/K-Dense-AI/k-dense-byok](https://github.com/K-Dense-AI/k-dense-byok), Site: [https\://www\.k-dense.ai/](https://www.k-dense.ai/))  
 v0.15.0 (Oct/Nov 2026, \~1.4k stars); built on @earendil-works/pi-agent-core 1.3.0  
 MIT  
 Windows/macOS/Linux; supports 40+ models, OpenRouter, ChatGPT sub, Ollama  
 Local folder workspace, pi-subagents (0.78.0), automatic lab notebook logging  
 Built-in interactive in-chat question forms & destructive command gates  
 Executes local Python analysis code and plots; no native ANSYS/Prefect scheduler  
 Beta/Production desktop app (Fastify \+ TypeScript \+ Python)  
 Duplicates Prefect/Hermes if used as main orchestrator; adopt its verifier patterns.  
 7  
 Hermes Agent ([https\://github.com/NousResearch/hermes-agent](https://github.com/NousResearch/hermes-agent), Docs: [https\://hermes-agent.nousresearch.com/](https://hermes-agent.nousresearch.com/))  
 Active daily commits (Nov 2026, 261k stars); built by Nous Research  
 MIT  
 Windows/Linux/macOS; multi-provider \+ Ollama; full MCP client & mcp-serve  
 Persistent session ledger, profiles, cron jobs, advanced-delegation plugin  
 Tool execution approvals & @user group chat escalation  
 Executes shell, Python, and MCP tools (matlab, pymechanical, arxiv)  
 Production-ready; lightweight Python/Desktop daemon  
 Already in your stack—Keep as Interactive Research Gateway & Skill Host.  
 8  
 OpenClaw ([https\://github.com/openclaw/openclaw](https://github.com/openclaw/openclaw), Docs: [https\://docs.openclaw.ai/](https://docs.openclaw.ai/))  
 v2.0 (2026.10.10 Oct/Nov 2026, 394k stars); OpenClaw Foundation  
 MIT  
 Native Windows (with Execution Containers); supports ChatGPT login, Codex, Ollama, MCP  
 Workspace SOUL.md, AGENTS.md, WORKING.md, SQLite memory  
 Exec approvals and protected credential routing  
 Runs local CLI/shell tools and MCP bridges; not a scientific DAG engine  
 Production-ready Node.js 22+ service (\~300 MB RAM)  
 Never expose port 18789 publicly. Consolidate with Hermes via agent-importers.  
 9  
 OmniRoute ([https\://github.com/ChrisCompton/omniroute](https://github.com/ChrisCompton/omniroute), Site: [https\://omniroute.online/](https://omniroute.online/))  
 v3.8.53 (Nov 2026); 84.5k stars  
 Open Source (Permissive)  
 Native Windows .exe, npm, or Docker on port 20128; exposes 110 MCP tools & A2A  
 SQLite persistence, FTS5 \+ Qdrant memory, per-model circuit breakers  
 Policy guardrails, PII redaction, spend caps  
 LLM router/proxy only; does not execute scientific solvers directly  
 Production-ready (\~200 MB–1 GB RAM)  
 Already in your stack—Keep as Unified LLM Fallback Router.  
 10  
 PyAnsys & Official Ansys MCP Servers ([https\://github.com/ansys/pyansys](https://github.com/ansys/pyansys), pymechanical-mcp, pyfluent-mcp, pymapdl-mcp)  
 pyansys (Oct 28, 2026), ansys-fluent-core 0.40.3+, ansys-mapdl-core 0.74.1, ansys-mechanical-mcp 0.3.0  
 MIT (Core libraries); Apache-2.0 (MCP servers)  
 Native Windows & Linux; Python 3.12–3.14; official FastMCP servers (STDIO/HTTP)  
 Stateless MCP leaves (pyfluent-mcp) or persistent Python sessions (pymechanical-mcp)  
 Relies on MCP host / Prefect orchestrator  
 Direct gRPC control of ANSYS Geometry, PrimeMesh, Mechanical, MAPDL, Fluent, DPF  
 Production-ready; solver-dependent RAM/CPU  
 Requires valid local ANSYS license (ANSYSLMD\_LICENSE\_FILE). Essential.  
 11  
 MathWorks MATLAB MCP Server & Agentic Toolkit ([https\://github.com/matlab/matlab-mcp-server](https://github.com/matlab/matlab-mcp-server), [https\://github.com/matlab/matlab-agentic-toolkit](https://github.com/matlab/matlab-agentic-toolkit))  
 Active Oct/Nov 2026 (v11.0+ renamed from Core Server; weekly binary releases)  
 MathWorks SLA (Single-user rule)  
 Native Windows .exe (matlab-mcp-server-windows-x64.exe); STDIO MCP  
 Connects to existing shared session or launches new headless session  
 Relies on MCP host (Codex / Hermes)  
 Direct execution (evaluate\_matlab\_code, run\_matlab\_file, check\_matlab\_code)  
 Production-ready (\~19 MB Go binary \+ MATLAB runtime)  
 Note Codex Windows WINDIR env var requirement (\#32) and single-user license restriction. Essential.  
 12  
 Zotero MCP ([https\://github.com/54yyyu/zotero-mcp](https://github.com/54yyyu/zotero-mcp), Docs: [https\://stevenyuyy.com/zotero-mcp/](https://stevenyuyy.com/zotero-mcp/))  
 Active late 2026 (5.8k stars); supports Zotero 7–10+  
 MIT (Server/CLI); AGPL-3.0 (Zotero plugin)  
 Native Windows (uv tool install zotero-mcp-server); STDIO & HTTP MCP \+ zotero-cli skill  
 Reads local zotero.sqlite snapshots; ChromaDB semantic vector index  
 Local write authorization prompt in Zotero 10+  
 Searches, reads PDFs, extracts equation/figure bounding boxes, writes annotations  
 Production-ready; zotero-cli skill uses only 98 context tokens  
 Zero duplication—connects your existing Zotero app to agents. Essential.  
 13  
 Paper2Agent ([https\://github.com/jmiao24/Paper2Agent](https://github.com/jmiao24/Paper2Agent), Site: [https\://paper2agent.ai/](https://paper2agent.ai/))  
 Active Sep/Oct 2026 (\~3.9k stars; published in Nature 2026\)  
 MIT (Code); CC BY 4.0 (Paper)  
 Cross-platform Python; installs as a \$paper2agent Codex skill and outputs FastMCP servers  
 6-stage pipeline: repo clone → env setup → tutorial scan → audit → tool extraction → MCP build  
 Interactive test-verifier gate against published paper figures  
 Executes and refactors GitHub research codebases into parameterized MCP tools  
 Research-to-Production bridge; moderate RAM/CPU  
 Requires the target paper to have an accompanying code repository; adopt as an on-demand Codex skill.  
 14  
 SimAgents ([https\://github.com/xwzhang98/SimAgents](https://github.com/xwzhang98/SimAgents) & [https\://github.com/sim-agent/des\_ag\[span\_128\]](https://github.com/sim-agent/des_ag%5Bspan_128%5D)(start\_span)\[span\_128\](end\_span)ent)  
 IJCNLP-AACL 2025 / 2026 research repos  
 Open Source (Academic/MIT)  
 Python; xwzhang98/SimAgents uses legacy AutoGen; \[span\_129\](start\_span)\[span\_129\](end\_span)sim-agent/des\_agent uses LangGraph \+ FastMCP  
 Multi-agent parameter extraction (Physics Agent) or bounded 4-retry self-reflection  
 Minimal  
 xwzhang98 targets cosmological simulations; des\_agent targets healthcare DES  
 Research prototypes  
 Do not install directly; adopt their parameter-validation retry pattern inside LangGraph.  
 15  
 Agent Laboratory ([https\://github.com/SamuelSchmidgall/AgentLaboratory](https://github.com/SamuelSchmidgall/AgentLaboratory), Site: [https\://samuelschmidgall.github.io/](https://samuelschmidgall.github.io/))  
 2025/2026 release (\~5.9k stars); includes AgentRxiv  
 MIT  
 Python venv (Linux-centric sudo apt install pdflatex; requires \--compile-latex "false" on Windows without TeX)  
 Linear phase checkpoints (Literature → Plan → Experiment → LaTeX Report)  
 Co-Pilot mode YAML flag (copilot-mode: "true")  
 Writes ML/MATH Python scripts; cannot orchestrate ANSYS or MATLAB  
 Experimental research assistant  
 High token consumption; lacks engineering solver safety gates—Do not install.  
 16  
 ALL-FEM (https\://fenics-ll\[span\_74\](start\_span)\[span\_74\](end\_span)m.github.io / https\://github.com/fenics-llm/FEM\_Dataset)  
 Published Aug 2026 (CMAME 457:118985)  
 CC BY 4.0 / Open Weights  
 Fine-tuned models (Llama 3.2 3B, Qwen 3 32B, Llama 3.3 70B); FEniCS requires Linux/WSL2  
 Multi-agent PDE formulation, FEniCS code synthesis, and runtime error debugging  
 None built-in  
 Generates FEniCS Python code across 39 solid/fluid benchmarks; no ANSYS support  
 Academic benchmark & model suite  
 Valuable reference for PDE-to-code self-correction prompts, but targets FEniCS rather than ANSYS.  
 17  
 CrewAI (https\://github.com/crewAIInc/crewAI, Docs: https\://docs.crewai.com/en/installation)  
 v1.15.28 (Oct 14, 2026, \~59.2k stars)  
 MIT  
 Cross-platform Python (uv tool install crewai); supports Ollama & MCP  
 Role-based Crews and event-driven Flows with checkpoints  
 Yes (human-in-the-loop support)  
 Can call Python/MCP tools, but lacks LangGraph's granular cyclic state-graph control  
 Production-ready Python framework  
 Redundant with LangGraph \+ Prefect; adds unnecessary abstraction layer—Skip.  
 18  
 Microsoft Agent Framework (MAF) / AutoGen (https\://github.com/microsoft/agent-framework, https\://github.com/microsoft/autogen)  
 AutoGen archived/maintenance mode (Oct 2025); MAF 1.0 GA (Apr 2026, Oct 30, 2026 release)  
 MIT  
 Native Windows (Python & .NET); supports Ollama, OpenAI, Copilot SDK, MCP, A2A  
 Graph workflows, AgentHarness, checkpointing, OpenTelemetry  
 ToolApprovalAgent  
 General agent SDK; no built-in scientific or ANSYS/MATLAB domain logic  
 Production-ready (MAF); Archived (AutoGen)  
 Never use legacy microsoft/autogen. MAF is strong for Azure/.NET, whereas LangGraph is lighter for pure Python scientific state graphs.  
 19  
 Ruflo AI (formerly Claude Flow) (https\://github.com/ruvnet/ruflo, Site: https\://ruflo.pro/)  
 v3.31.0+ / v3.66.0 (2026)  
 Open Source (TypeScript/Rust)  
 Cross-platform (npx ruflo@latest); Claude Code/Codex/Hermes MCP  
 Hierarchical Queen/Worker swarms, HNSW AgentDB memory, mTLS federation  
 Hook-based policy mods  
 Coding swarm harness (60+ agent roles, 314+ MCP tools); no scientific solver awareness  
 Heavy swarm harness  
 AVOID: Failed SkillsLLM's automated security scan with high-severity issues, and 100-agent swarms will rapidly exhaust your Codex quota and 32 GB RAM.  
 20  
 Munder Difflin & Ohmo / OpenHarness (https\://github.com/Har\[span\_626\](start\_span)\[span\_626\](end\_span)\[span\_629\](start\_span)\[span\_629\](end\_span)nessMD/munder-difflin, https\://github.com/HKUDS/OpenHarness)  
 Munder Difflin v0.5.6 (Oct 2026, 9.3k stars); HKUDS OpenHarness (active 2026, 2.6k forks)  
 MIT (Munder Difflin free core; Pro plan \$100–\$150/yr after Oct 24, 2026); MIT (HKUDS)  
 Windows/macOS/Linux; Munder Difflin wraps terminal CLIs (node-pty) in Electron \+ Pixi.js  
 Munder Difflin uses git-backed markdown outbox/inbox ("Hive") and "Michael" router  
 Human escalation gates & circuit-breaker ladder  
 Wraps interactive CLI coding sessions; not designed for deterministic FEA/CFD DAGs  
 Desktop apps (Electron overhead)  
 Multiple live CLI terminals consume subscription quotas; HKUDS/OpenHarness duplicates Hermes/OpenClaw. Keep separate / Do not install.

Closest Existing Implementation & Additional Evaluated UI Project:  
 No single existing repository covers your entire 18-point workflow end-to-end: K-Dense BYOK \+ K-Dense Scientific Agent Skills \+ PaperQA2 come closest on the scientific literature and methodology side, while PyAnsys Workflows \+ Official Ansys/MATLAB MCP Servers \+ Prefect cover the deterministic engineering simulation side. Additionally, for the virtual office visualization (View 1), Star-Office-UI (⁠https\://github.com/ringhyacinth/Star-Office-UI⁠, 7.6k stars, MIT code license, non-commercial art assets) and its Hermes-native fork Star-Office-UI-Hermes (⁠https\://github.com/joyparkray/Star-Office-UI-Hermes⁠, ⁠v2.4.1⁠) provide a lightweight Python Flask \+ Phaser 2D pixel-art dashboard on port ⁠19000⁠. Unlike Munder Difflin, ⁠Star-Office-UI-Hermes⁠ consumes zero LLM tokens and minimal RAM, using 10 native Hermes lifecycle hooks (⁠star\_office\_hook.py⁠) and HTTP REST endpoints (⁠POST /set\_state⁠, ⁠POST /agent-push⁠, ⁠GET /status⁠) to move pixel characters between the Desk (⁠writing⁠/⁠researching⁠/⁠executing⁠), Syncing station (rotating sprite when invoking ⁠codex exec⁠), Sofa (⁠idle⁠), and Bug zone (⁠error⁠) based on real backend job states. \[1\]\[2\]\[3\]\[4\]\[5\]\[6\]\[7\]\[8\]\[9\]\[10\]\[11\]\[12\]\[13\]  
 4\. Multi-Agent Orchestration Architecture and Weighted Scoring  
 4.1 Candidate Architecture Evaluation (Part 5 & Part 15 Rubric)  
 We evaluated the six candidate architectures (Architectures A through F) against your exact weighted scoring rubric: Scientific Reliability & Traceability (25%), MATLAB/ANSYS Integration (20%), Automation Reliability & Recovery (15%), Hardware/Resource Efficiency (10%), Security & Privacy (10%), Maintenance & Compatibility (10%), Cost Efficiency (5%), and Dashboard & Mobile UX (5%).  
 Evaluation Criterion (Weight)  
 Arch A: OpenClaw \+ Hermes \+ Prefect  
 Arch B: OpenClaw \+ LangGraph \+ Prefect  
 Arch C: Hermes \+ Ruflo \+ Prefect  
 Arch D: n8n \+ LangGraph \+ Prefect  
 Arch E: K-Dense BYOK \+ PyAnsys \+ Prefect  
 Arch F (Recommended): Prefect 3.9 \+ LangGraph 1.2 \+ Hermes/OpenClaw \+ Deterministic PyAnsys/MATLAB  
 1\. Scientific Reliability & Traceability (25%)  
 7.5  
 8.8  
 6.8  
 7.8  
 8.5  
 9.6  
 2\. MATLAB / ANSYS Integration (20%)  
 7.5  
 8.2  
 7.0  
 7.2  
 7.8  
 9.5  
 3\. Automation Reliability & Recovery (15%)  
 8.0  
 8.8  
 7.2  
 8.0  
 7.5  
 9.5  
 4\. Hardware / Resource Efficiency (10%)  
 6.5  
 7.5  
 6.0  
 7.0  
 7.2  
 9.2  
 5\. Security & Privacy (10%)  
 7.0  
 8.0  
 5.5  
 7.5  
 8.5  
 9.2  
 6\. Maintenance & Compatibility (10%)  
 7.0  
 8.0  
 6.5  
 7.2  
 7.8  
 9.0  
 7\. Cost Efficiency (5%)  
 8.5  
 8.5  
 8.0  
 8.0  
 8.0  
 9.5  
 8\. Dashboard & Mobile Experience (5%)  
 8.5  
 8.5  
 7.5  
 7.8  
 7.2  
 9.4  
 Weighted Total Score (out of 100\)  
 74.75  
 83.60  
 67.55  
 75.50  
 79.20  
 94.10

Critical Evaluation of Competing Architectures:  
 Architecture A (OpenClaw \+ Hermes specialist subagents \+ Prefect, scoring 74.75/100) relies on CLI/chat delegation (⁠hermes \-p chat⁠ or OpenClaw bot-to-bot handoffs) for scientific steps, which lacks a strictly typed state schema. When a structural FEA subagent hands off a ruptured capsule geometry to a CFD subagent over chat text, numerical precision, units, and boundary condition identifiers risk degrading into conversational prose. Architecture B (OpenClaw \+ LangGraph \+ Prefect, scoring 83.60/100) is a strong runner-up because LangGraph provides typed state graphs and Prefect provides task scheduling, but it still routes tool execution through LLM agent nodes and leaves OpenClaw and Hermes running as uncoordinated parallel daemons. \[1\]\[2\]\[3\]\[4\]\[5\]  
 Architecture C (Hermes \+ Ruflo \+ Prefect, scoring 67.55/100) ranks lowest because Ruflo (⁠ruvnet/ruflo⁠) is designed for multi-coder software swarms (60+ agent types, 314+ MCP tools). It failed SkillsLLM's automated security scan with high-severity warnings, introduces heavy hook overhead, and risks spawning parallel subagents that will exhaust your Codex allowance and 32 GB RAM. Architecture D (n8n \+ LangGraph \+ Prefect, scoring 75.50/100) creates triple orchestration redundancy. Moreover, n8n's ⁠MCP Server Trigger⁠ node (⁠@n8n/n8\[span\_642\](start\_span)\[span\_642\](end\_span)n-nodes-langchain.mcpTrigger⁠) can only connect to LangChain tool nodes, experienced session expiration ⁠404⁠ bugs (⁠\#40850⁠), and removed Pyodide in n8n 2.0 in favor of a restricted ⁠pythonNative⁠ task-runner sidecar that blocks standard scientific imports (⁠numpy⁠, ⁠scipy⁠, ⁠pyansys⁠) unless manually allowlisted via ⁠/etc/n8n-task-runners.json⁠. \[1\]\[2\]\[3\]\[4\]\[5\]  
 Architecture E (K-Dense BYOK \+ PyAnsys \+ Prefect, scoring 79.20/100) leverages K-Dense BYOK (⁠kady-server⁠ v0.15.0), which is a well-designed desktop co-scientist for biology and data analysis with built-in lab notebooks. However, its internal Fastify and ⁠@earendil-works/pi-agent-core⁠ (⁠pi-subagents⁠) runtime is coupled to its own desktop UI and Modal cloud compute rather than acting as a headless, Prefect-scheduled multi-node ANSYS/MATLAB engineering engine. Architecture F (94.10/100) adopts K-Dense's methodological assets (⁠scientific-agent-skills⁠ and ⁠science-superpowers⁠ pre-registration protocols), uses Prefect 3.9.1 as the single authoritative infrastructure scheduler, uses LangGraph 1.2.20 as the single stateful scientific coordinator, and executes all CAD, meshing, FEA, CFD, and MATLAB sweeps as deterministic Python Prefect tasks that never hallucinate or fail when an LLM rate limit occurs. \[1\]\[2\]\[3\]\[4\]\[5\]  
 4.2 Specialist Role Partitioning: LLM Agents vs. Deterministic Python Services vs. Prefect Tasks  
 Assigning one persistent LLM process per specialist role on a 32 GB RAM desktop with a single ChatGPT Plus subscription causes context drift and rate-limit lockouts. Instead, we partition the 12 specialist roles across 5 Epistemic LLM Nodes (invoked sequentially within a single LangGraph ⁠StateGraph⁠ process), 4 Deterministic Python Services, and 3 Orchestrated Prefect Infrastructure Tasks:  
 Specialist Role  
 Execution Classification  
 Runtime Mechanism & Backing Tools  
 Why This Classification Is Optimal  
 1\. Research Planner & Pre-Registration Agent  
 LLM Agent Node (LangGraph Node 1\)  
 Codex / qwen3:8b \+ science-superpowers:framing-research-questions & preregistering-analysis  
 Requires high-level scientific reasoning to turn a user query into a falsifiable hypothesis, variable matrix, and frozen pre-registration JSON contract.  
 2\. Literature Discovery Service  
 Deterministic Python / Prefect Task  
 Prefect task calling OpenAlex (reetp14/openalex-mcp), Crossref, Semantic Scholar, Europe PMC, and blazickjp/arxiv-mcp-server APIs  
 API query pagination, DOI deduplication, retraction checking (via Scite/OpenAlex), and PDF downloading are deterministic I/O operations that waste tokens if driven turn-by-turn by an LLM.  
 3\. Paper Reading & Data Extraction Agent  
 Hybrid: Deterministic Parser \+ LLM Extraction Node  
 Stage 1 (Deterministic): docling-mcp v3.5.0 \+ grobid Docker (:8070) \+ zotero-cli layout. Stage 2 (LLM Node 2): PaperQA2 \+ Pydantic structured extraction.  
 Deterministic layout/TEI-XML parsers extract exact text, tables, and equation bounding boxes first; the LLM only reads verified passages to populate Pydantic schemas with exact page/DOI provenance.  
 4\. Scientific Knowledge & Physics Agent  
 LLM Agent Node (LangGraph Node 3\)  
 Codex / qwen3:4b \+ K-Dense-AI/scientific-agents (AGENTS.md profile) \+ pint unit checker  
 Selects physically justified constitutive laws (e.g., Eshelby/Mori–Tanaka vs. bilinear Cohesive Zone Model vs. Lucas–Washburn) and verifies dimensional homogeneity via pint.  
 5\. Analytical Modelling Agent  
 LLM Code Author \+ Deterministic MATLAB Worker  
 Authoring: Codex CLI / LangGraph Node \+ matlab-agentic-toolkit skills. Execution: Prefect task on Laptop/Desktop calling matlab-mcp-server (run\_matlab\_file).  
 The LLM writes and unit-tests .m scripts using check\_matlab\_code; actual parametric sweeps run deterministically in headless MATLAB without LLM involvement.  
 6\. Geometry & Meshing Service  
 Deterministic Python Service (Prefect Task)  
 Parametric Python templates using ansys-geometry-core (v0.18.2), gmsh (v4.15.2), and ansys-meshing-prime (PyPrimeMesh v0.10.5)  
 LLMs should never output raw 3D mesh coordinates. Instead, the LLM outputs a validated JSON parameter dictionary ({"D\_cap\_um": 180, "t\_shell\_um": 1.8, "Vf": 0.10}), which a deterministic Python script compiles into CAD and 3-level meshes.  
 7\. Structural FEA Execution Service  
 Deterministic Prefect Task \+ On-Demand LLM Debugger  
 Prefect task holding ansys\_solver\_lock → PyMechanical / PyMAPDL batch execution → PyDPF-Core result extraction. LLM invoked only on non-convergence via pymechanical-mcp.  
 Keeps nonlinear CZM fracture solves completely independent of LLM availability or timeouts.  
 8\. CFD Execution Service  
 Deterministic Prefect Task \+ On-Demand LLM Debugger  
 Prefect task holding ansys\_solver\_lock → PyFluent (ansys-fluent-core v0.40.3+) VOF transient solver → conservation & meniscus tracker. LLM invoked only via pyfluent-mcp on solver divergence.  
 Prevents duplicate Fluent solver launches and ensures strict mass-conservation and Courant number monitoring in pure Python.  
 9\. Independent Verification & Validation (IV\&V) Gatekeeper  
 Deterministic Python Gate \+ Adversarial LLM Reviewer  
 Math Gate: Python script computing GCI, mass conservation error, L\_2 norm vs. MATLAB, and unit checks (pint/uncertainties). Red-Team Gate: LangGraph Node 4 running science-superpowers:requesting-red-team-review.  
 Enforces quantitative acceptance thresholds deterministically before any result enters the verified database, followed by an isolated-context adversarial critique.  
 10\. Optimization & Sensitivity Service  
 Deterministic Python Service (Prefect Task)  
 scipy.optimize / pymoo (NSGA-II) / SALib (Sobol indices) or PyOptiSLang (ansys-optislan\[span\_38\](start\_span)\[span\_38\](end\_span)\[span\_46\](start\_span)\[span\_46\](end\_span)g-core v1.7.0) driving surrogate models or batch evaluations  
 Multi-objective Pareto optimization requires hundreds of function evaluations; running these inside an LLM loop is slow and mathematically unsound.  
 11\. Report Generation Agent  
 LLM Agent Node (LangGraph Node 5\)  
 K-Dense-AI/claude-scientific-writer & scientific-writing skill \+ docling-mcp / LaTeX compiler \+ refcheck citation verifier  
 Synthesizes verified database records, exact DOIs, and PyVista/Matplotlib figures into a reproducible manuscript where every claim links to a database primary key.  
 12\. Monitoring & Recovery Daemon  
 Deterministic Windows Service / Prefect Automation  
 Prefect Server (:4200), Windows Task Scheduler watchdog, Star-Office-UI-Hermes hook adapter (:19000), and Telegram alert webhook  
 Operates with zero LLM dependency so it can alert your phone even if Ollama, OmniRoute, and Codex are offline.

4.3 Inter-Agent Communication and Failure Prevention Invariants  
 To prevent circular delegation, duplicate solver jobs, inconsistent shared memory, and uncontrolled retries, the system enforces a Supervisor-Worker Directed Acyclic/Cyclic State Graph pattern rather than free-form conversational swarms. While OmniRoute and Microsoft Agent Framework support the Agent-to-Agent (A2A) JSON-RPC protocol (⁠/.well-kn\[span\_131\](start\_span)\[span\_131\](end\_span)own/agent.json⁠), A2A peer-to-peer messaging between autonomous agents easily triggers conversational loops. In Architecture F, agents never delegate directly to peer agents via open-ended chat. All inter-role transitions occur via LangGraph's directed conditional edges controlled by a deterministic Python router function, and all tool interactions occur via Model Context Protocol (MCP) over local ⁠stdio⁠ or loopback ⁠streamable-http⁠ (⁠127.0.0.1⁠). \[1\]\[2\]\[3\]\[4\]\[5\]\[6\]\[7\]\[8\]  
 Circular delegation is prevented by attaching an integer ⁠step\_budget⁠ (default ⁠max\_steps \= 15⁠) and per-stage retry counters (⁠extraction\_retries \<= 3⁠, ⁠mesh\_retries \<= 2⁠, ⁠solver\_debug\_retries \<= 3⁠) to the LangGraph state. If a node exceeds its retry ceiling, the conditional edge routes deterministically to a ⁠HUMAN\_ESCALATION\_INTERRUPT⁠ node rather than looping back to the planner. Duplicate solver jobs are prevented through cryptographic idempotency keys (⁠job\_hash \= sha256(solver\_type \+ geometry\_params\_json \+ mesh\_size \+ material\_ids \+ bc\_json)⁠) checked against the ⁠simulation\_runs⁠ table in SQLite before solver launch, reinforced by a Prefect global concurrency limit of ⁠1⁠ on the ⁠ansys-solver⁠ tag (⁠prefect concurre\[span\_156\](start\_span)\[span\_156\](end\_span)ncy-limit create ansys-solver 1⁠). Finally, shared memory corruption is prevented by adopting the single-committer pattern from Munder Difflin and Docling-MCP: LLM agents have read-only access to raw uploads (⁠user\_data/⁠), and all database writes pass through a single Python Data Access Object (DAO) writing to ⁠C:\\Research\_System\\db\\research\_registry.sqlite⁠ configured in ⁠WAL⁠ mode. \[1\]\[2\]\[3\]\[4\]\[5\]\[6\]\[7\]\[8\]  
 5\. Recommended System Architecture Diagram  
 The schematic below illustrates the complete end-to-end topology of Architecture F across your college desktop, personal laptop, and mobile phone.  
 Architectural Data-Plane and Control-Plane Walkthrough  
 To complement the schematic above, the table below defines the communication protocols, ports, and data contracts linking every subsystem across your two computers and phone:  
 Architectural Plane  
 Subsystem Component  
 Host Machine & Port  
 Upstream Caller  
 Downstream Target  
 Protocol & Data Contract  
 1\. Mobile Edge & Ingress  
 Telegram Bot \+ Local Bot API Server (telegram-bot-api \--local)  
 Desktop (127.0.0.1:8081)  
 Your Phone (Telegram App)  
 Hermes / FastAPI Intake Service  
 HTTPS long-polling (outbound to Telegram); delivers commands, PDFs, and images up to 2,000 MB locally.  
 1\. Mobile Edge & Ingress  
 Unified Research Dashboard (Streamlit \+ Star-Office-UI-Hermes)  
 Desktop (100.x.y.z:8501 & :19000 on Tailscale)  
 Your Phone Browser (via Tailscale VPN)  
 SQLite WAL Registry & Prefect API (:4200)  
 Read-only SQLite queries for live telemetry/provenance; REST POST to Prefect/LangGraph for human approval gates.  
 2\. Epistemic Coordinator  
 LangGraph 1.2.20 State Machine (langgraph)  
 Desktop (In-process inside Prefect Flow)  
 Prefect Flow Runner  
 OmniRoute (:20128), Codex CLI, MCP Servers  
 Typed ResearchState schema persisted after every node to langgraph\_checkpoints.sqlite.  
 2\. Epistemic Coordinator  
 OmniRoute Gateway \+ Ollama \+ Codex CLI  
 Desktop (127.0.0.1:20128 & :11434)  
 LangGraph Nodes & Hermes Agent  
 OpenAI Codex / Free Cloud APIs / Local Ollama  
 OpenAI-compatible /v1/chat/completions with per-model circuit breakers and HTTP 429 fallback.  
 3\. Deterministic Scheduler  
 Prefect 3.9.1 Server & Work Pools (prefect server start)  
 Desktop (127.0.0.1:4200, bound to Tailscale IP)  
 LangGraph / Mobile Dashboard / Cron  
 desktop-ansys-pool & laptop-matlab-pool  
 REST API (PREFECT\_API\_URL) with Basic Auth (PREFECT\_API\_AUTH\_STRING); manages semaphores and retries.  
 4\. Engineering Execution  
 PyAnsys Deterministic Worker & MCP Servers  
 Desktop (gRPC ports 50052+, MCP stdio)  
 Prefect Desktop Worker / LangGraph Debugger  
 ANSYS Mechanical, MAPDL, Fluent, PrimeMesh, DPF  
 Deterministic Python scripts for batch solves; ansys-mechanical-mcp and ansys-fluent-mcp for diagnostics.  
 4\. Engineering Execution  
 MATLAB Worker & Official MATLAB MCP  
 Laptop (Primary) & Desktop (Fallback)  
 Prefect Laptop Worker / Codex CLI  
 Local MATLAB Installation (R2021a+ / R2026a)  
 Headless batch execution for Prefect sweeps; matlab-mcp-server-windows-x64.exe over stdio for interactive authoring.  
 5\. Provenance & Storage  
 Central SQLite WAL Registry \+ Zotero \+ Restic  
 Desktop NVMe (C:\\Research\_System\\db\\) & HDD (D:\\)  
 All Prefect Tasks & LangGraph Checkpointers  
 Dashboard Views 1–3 & Nightly VSS Backup  
 Relational provenance tables (papers, extracted\_evidence, equations, simulation\_runs, vv\_metrics).

6\. Comprehensive MCP Server Comparison and Selection Matrix  
 6.1 Critical Distinction: True MCP Servers vs. Native Python Client Libraries  
 As required in Part 6, we establish a strict architectural boundary: PyAnsys Geometry (⁠ansys-geometry-core⁠), PyPrimeMesh (⁠ansys-meshing-prime⁠), PyWorkbench (⁠ansys-workbench-core⁠), PyDPF-Core (⁠ansys-dpf-core⁠), PyDPF-Post (⁠ansys-dpf-post⁠), PyDPF-Composites (⁠ansys-dpf-composites⁠), PyOptiSLang (⁠ansys-optislang-core⁠), Gmsh (⁠gmsh⁠), and PyVista (⁠pyvista⁠) are native Python client libraries, NOT Model Context Protocol (MCP) servers. Within the official ⁠https\://github.com/ansys⁠ organization, only the repositories ending in ⁠-mcp⁠ (⁠pymechanical-mcp⁠, ⁠pyfluent-mcp⁠, ⁠pymapdl-mcp⁠, ⁠pyaedt-mcp⁠, ⁠pycfx-mcp⁠, ⁠pylumerical-mcp⁠, built atop ⁠pyansys-common-mcp⁠) are actual MCP servers. Native Python libraries should be called directly inside deterministic Prefect tasks rather than misrepresented as MCP servers. \[1\]\[2\]\[3\]\[4\]\[5\]\[6\]\[7\]\[8\]  
 Furthermore, our audit uncovered two critical 2026 deprecations that must be avoided. First, ⁠pydantic/mcp-run-python⁠ (⁠https\://github.com/pydantic/mcp-run-python⁠) was officially archived on January 30, 2026 and is now read-only. Its documentation explicitly warns that Pyodide in Deno is not an operating-system memory sandbox (untrusted scripts can exhaust all system RAM) and had unresolved Windows sandbox issues (⁠\#16⁠). Second, Anthropic's reference SQLite, PostgreSQL, GitHub, Brave Search, and Puppeteer MCP servers in ⁠modelcontextprotocol/servers⁠ were moved to ⁠https\://github.com/modelcontextprotocol/servers-archived⁠ and no longer receive security fixes. Only ⁠everything⁠, ⁠fetch⁠, ⁠filesystem⁠, ⁠git⁠, ⁠memory⁠, ⁠sequentialthinking⁠, and ⁠time⁠ remain active in ⁠https\://github.com/modelcontextprotocol/servers⁠ (and must be updated to late-October 2026 versions to include fixes for path-traversal advisories ⁠GHSA-w766-5x43-whvw⁠, ⁠GHSA-4gxg-m5jx-9j57⁠, and ⁠GHSA-53mr-w429-c597⁠). \[1\]\[2\]\[3\]\[4\]\[5\]\[6\]\[7\]\[8\]  
 6.2 Audited MCP Server Comparison Table  
 Category  
 MCP Server & Official Repository / Docs URL  
 Publisher & Status  
 Installation Method & Runtime Deps  
 Transport & Auth Model  
 Available Tools & Example Operations  
 Client Compatibility (Codex / OpenClaw / Hermes)  
 Risk Classification & Verdict  
 Scholarly Discovery (OpenAlex)  
 https\://github.com/ourresearch/openalex-mcp-server (Docs: https\://help.openalex.org/api/mcp/) or Local: https\://github.com/reetp14/openalex-mcp  
 Official (OurResearch) & Community (reetp14, MIT)  
 Official Hosted: htt\[span\_6\](start\_span)\[span\_6\](end\_span)\[span\_11\](start\_span)\[span\_11\](end\_span)ps://mcp.openalex.org/mcp. Local: npx \-y openalex-mcp (Node 20+)  
 Hosted: streamable-http (OAuth/API Key). Local: stdio (OPENALEX\_DEFAULT\_EMAIL)  
 search\_works, get\_work, resolve\_references (checks up to 25 citations to catch fabricated references), list\_citations, group\_works, calculate\_works  
 Full support in Codex, Hermes, and OpenClaw  
 Low risk (Read-only public API, 100k calls/day free). ESSENTIAL  
 Scholarly Preprints (arXiv)  
 https\://github.com/blazickjp/arxiv-mcp-server  
 Community (Joseph Blazick; Apache-2.0 / MIT, v0.8.2 Oct 2026\)  
 uv tool install "arxiv-mcp-server\[pdf\]" (Python 3.11–3.13; do not use npm)  
 stdio or http (127.0.0.1:8080/mcp); DNS-rebinding protection; no auth needed  
 search\_papers, download\_paper (reads original LaTeX sections \+ PDF fallback), list\_papers, read\_paper  
 Native CLI setup for Codex (codex mcp add arxiv) & Hermes (hermes mcp add arxiv)  
 Low risk (Treat paper text as untrusted data against prompt injection). ESSENTIAL  
 Multi-Source & Citation Check  
 https\://github.com/benchoi93/refcheck & https\://github.com/cyanheads/pubmed-mcp-server  
 Community (benchoi93 & cyanheads)  
 git clone https\://github.com/cyanheads/pubmed-mcp-server && bun install or npx; refcheck via uvx  
 stdio or streamable-http; optional NCBI\_API\_KEY, UNPAYWALL\_EMAIL  
 refcheck verifies references against Crossref, Semantic Scholar, and arXiv; pubmed-mcp-server provides 12 tools (pubmed\_europepmc\_search, pubmed\_europepmc\_fetch, Unpaywall OA fetch)  
 Full support in Codex, Hermes, and OpenClaw  
 Low risk (Read-only bibliographic verification). RECOMMENDED  
 Reference Management (Zotero)  
 https\://github.com/54yyyu/zotero-mcp (Docs: https\://stevenyuyy.com/zotero-mcp/)  
 Community (Steven Yu; MIT, 5.8k stars, active Nov 2026\)  
 uv tool install "zotero-mcp-server\[all\]" \+ zotero-mcp install-skill (Python 3.10+, Zotero 7/10+)  
 stdio or streamable-http; local zotero.sqlite read \+ zotero-mcp authorize-local for writes  
 41 default tools (53 total) \+ zotero-cli: semantic search (Ollama/ChromaDB), layout (equation/figure bbox), PDF page images, Scite tallies, annotations  
 Full support; zotero-cli skill costs only 98 tokens in Codex/Hermes  
 Low risk when ZOTERO\_LOCAL=true (local SQLite snapshot). ESSENTIAL  
 Scientific PDF Analysis  
 https\://github.com/docling-project/docling-mcp (Docs: https\://docling-project.github.io/docling/usage/mcp/)  
 Official (IBM / LF AI Docling Project; MIT, v3.5.0 Nov 2026\)  
 pip install "docling-mcp\[local\]" (Python 3.10–3.13; requires mcp\>=2.0.0)  
 stdio, sse, or streamable-http; local execution (DOCLING\_MCP\_CONVERSION\_MODE=local)  
 convert\_document\_into\_docling\_document, export\_docling\_document\_to\_markdown, OCR, TableFormer table structure, VLM figure description  
 Compatible with all MCP v2 clients (Codex, Hermes, PydanticAI)  
 Low risk locally; set DOCLING\_MCP\_CACHE\_MAX\_DOCUMENTS=10 to bound RAM. ESSENTIAL  
 MATLAB Execution & Analysis  
 https\://github.com/matlab/matlab-mcp-server  
 Official (MathWorks; v11.0+ Oct/Nov 2026\)  
 Download matlab-mcp-server-windows-x64.exe or install via https\://github.com/matlab/agentic-toolkit-installer (Requires MATLAB R2021a+ & MathWorks license)  
 stdio; single-user local execution (--matlab-display-mode=nodesktop \--disable-telemetry=true)  
 5 tools: detect\_matlab\_toolboxes, check\_matlab\_code (static analysis), evaluate\_matlab\_code, run\_matlab\_file, run\_matlab\_test\_file, plus coding guidelines resources  
 Tested with Codex (env\_vars \= \["WINDIR"\] required on Windows\!), Claude Code, VS Code, Hermes  
 Medium risk (arbitrary .m execution); restrict to project folder via \--initial-working-folder. ESSENTIAL  
 ANSYS Structural (Mechanical)  
 https\://github.com/ansys/pymechanical-mcp (Docs: https\://mechanical-mcp.docs.pyansys.com)  
 Official (Ansys, Inc.; Apache-2.0, v0.3.0 Oct 26, 2026\)  
 pip install ansys-mechanical-mcp (Python 3.12–3.14; requires licensed ANSYS Mechanical 2024 R2+)  
 stdio (default) or http (127.0.0.1:8080); gRPC modes: wnua (Windows), mtls, auto  
 28 tools: check\_mechanical\_status, launch\_mechanical, connect\_to\_mechanical, run\_python\_script, check\_script, solve\_analysis, get\_results\_summary, export\_results, get\_guidelines\_for  
 Compatible with Codex, Hermes, Cursor, VS Code  
 Medium-High risk (runs persistent Python & checks out ANSYS license); gate with Prefect lock. ESSENTIAL  
 ANSYS Structural (MAPDL)  
 https\://github.com/ansys/pymapdl-mcp (Docs: https\://mapdl-mcp.docs.pyansys.com/)  
 Official (Ansys, Inc.; Apache-2.0, v0.3.2 Oct 7, 2026\)  
 pip install ansys-mapdl-mcp (Python 3.12–3.14; requires licensed ANSYS MAPDL)  
 stdio or http; includes flag to disable arbitrary Python execution (\#209)  
 Launch/connect MAPDL, run single/batch APDL commands, custom PyVista/Matplotlib plots, workflow guidance  
 Compatible with Codex, Hermes, Claude Code  
 Medium risk; ideal for low-level APDL cohesive zone debugging. RECOMMENDED  
 ANSYS CFD (Fluent)  
 https\://github.com/ansys/pyfluent-mcp (Docs: https\://fluent-mcp.docs.pyansys.com/)  
 Official (Ansys, Inc.; Apache-2.0, released Sep 25, 2026\)  
 pip install "ansys-fluent-mcp\[file-probe\]" (Python 3.12–3.14; ansys-fluent-core\>=0.27, Fluent 2024 R2 SP05 to 2026 R1+)  
 stdio or streamable http (127.0.0.1:8000); stateless MCP leaf over gRPC  
 20 tools: connect, solver\_status, find\_api, get\_state, validate\_code, run\_code, summarize\_setup, simulation\_report, mesh\_quality, list\_fields, compare\_files, screenshot  
 Compatible with Codex, Hermes, VS Code; offline tools (find\_api, validate\_code) work without license checkout\!  
 Low-Medium risk (validated Python execution path). ESSENTIAL  
 Scoped Filesystem & Local Git  
 https:/\[span\_338\](start\_span)\[span\_338\](end\_span)\[span\_340\](start\_span)\[span\_340\](end\_span)/github.com/modelcontextprotocol/servers (src/filesystem & src/git)  
 Official (MCP Steering Group; Apache-2.0, Oct 2026 patches)  
 npx \-y @modelcontextprotocol/server-filesystem C:\\Research\_System\\workspace & \[span\_509\](start\_span)\[span\_509\](end\_span)\[span\_513\](start\_span)\[span\_513\](end\_span)uvx mcp-server-git  
 stdio; strict command-line directory allow-list (2026-07-28 protocol deprecates dynamic Roots)  
 read\_file, edit\_file, search\_files, directory\_tree, git\_status, git\_diff, git\_commit  
 Built-in to Codex/Hermes, or attach via MCP for sandboxed subagents  
 Upgrade to Nov 2026 version to include symlink/TOCTOU patches (GHSA-4gxg-m5jx-9j57). ESSENTIAL  
 GitHub Repositories  
 https\://github.com/github/github-mcp-server  
 Official (GitHub; MIT, 33.4k stars)  
 Hosted: https\://api.githubcopilot.com/mcp/readonly or Local binary / Docker ghcr.io/github/github-mcp-server  
 http (OAuth / PAT) or stdio; restrict via \--toolsets repos,issues,pull\_requests  
 get\_file\_contents, searc\[span\_81\](start\_span)\[span\_81\](end\_span)h\_code, list\_commits, create\_branch, create\_pull\_reque\[span\_82\](start\_span)\[span\_82\](end\_span)st  
 Native Codex support (codex mcp add github \--url ...) & Hermes  
 Low risk when scoped with \--toolsets and fine-grained PAT. RECOMMENDED  
 Workflow & Job Monitoring (Prefect)  
 https\://github.com/PrefectHQ/prefect-mcp-server  
 Official (PrefectHQ; Python, updated Oct 30, 2026\)  
 uvx \--from prefect-mcp prefect-mcp-server  
 stdio or http; authenticates to local Prefect via PREFECT\_API\_URL and PREFECT\_API\_AUTH\_STRING  
 Read-only by design: get\_identity, query flow runs, task runs, work pools, execution logs, and failure root-cause diagnostics  
 Native Codex plugin (codex plugin add prefect@prefect) & MCP client support  
 Very low risk (strictly read-only inspection of your Prefect server). ESSENTIAL  
 Database Inspection  
 https\://github.com/crystaldba/postgres-mcp or https\://github.com/jparkerweb/mcp-sqlite  
 Community (CrystalDBA for Postgres; eQuill Labs for SQLite)  
 uvx post\[span\_133\](start\_span)\[span\_133\](end\_span)gres-mcp or npx \-y mcp-sqlite  
 stdio; configure read-only access for LLM inspection  
 Schema inspection, EXPLAIN query plans, read-only SQL queries over experimental registry  
 Compatible with Codex and Hermes  
 Remember: Anthropic's old server-sqlite is archived. Use read-only SQLite access for agents. OPTIONAL  
 Browser Verification  
 https\://github.com/microsoft/\[span\_135\](start\_span)\[span\_135\](end\_span)playwright-mcp (@playwright/m\[span\_932\](start\_span)\[span\_932\](end\_span)cp)  
 Official (Microsoft; 2026\)  
 npx @playwright/mcp@latest  
 stdio; drives local headless browser via accessibility tree (low token footprint)  
 Navigate publisher landing pages, inspect rendered Streamlit dashboard UI, download OA supplementary tables  
 Native Codex (codex mcp add play\[span\_934\](start\_span)\[span\_934\](end\_span)wright) and Hermes support  
 Medium risk (network access); disable file-upload/credentials in browser profile. OPTIONAL  
 n8n Automation  
 https\://github.com/czlonkowski/n8n-mcp  
 Community (Romuald Czlonkowski; 23.2k stars, v2.76+ Aug 2026\)  
 npx \-y n8n-mcp (Node)  
 stdio or h\[span\_959\](start\_span)\[span\_959\](end\_span)ttp with N8N\_API\_URL and N8N\_API\_KEY  
 Searches 3,434 n8n node schemas, validates workflows (validate\_workflow)  
 Works with Codex & Claude Code  
 Only needed when authoring n8n notification workflows; keep unloaded during science runs to save context tokens. OPTIONAL

7\. Curated Scientific Skills and Custom Skill Engineering  
 7.1 Curated Skills to Install from Verified Repositories  
 Under the 2026 open Agent Skills standard (⁠\[span\_150\](start\_span)\[span\_150\](end\_span)\[span\_153\](start\_span)\[span\_153\](end\_span)agentskills.io⁠), a skill is a directory containing a ⁠SKILL.md⁠ file with YAML frontmatter (⁠name⁠ and ⁠description⁠) plus optional helper scripts and reference templates. Crucially, OpenAI Codex CLI loads skills lazily: at startup it reads only ⁠name⁠, ⁠description⁠, and path (capped at 2% of the context window), reading the full ⁠SKILL.md⁠ only when invoked or matched. Installing all 177 K-Dense skills at once will overflow the 2% startup description cap, causing Codex to shorten descriptions or drop skills. \[1\]\[2\]\[3\]\[4\]\[5\]\[6\]  
 Therefore, you should install only the following curated collection of verified skills across five official repositories:  
 Source Repository & Official URL  
 Curated Skills / Profiles to Install  
 Specific Engineering & Scientific Capability Provided  
 K-Dense Science Superpowers (https\://github.com/K-Dense-AI/science-superpowers)  
 framing-research-questions, surveying-prior-work, designing-the-analysis, preregistering-analysis, subagent-driven-analysis, investiga\[span\_162\](start\_span)\[span\_162\](end\_span)ting-anomalous-results, requesting-red-team-review\[span\_163\](start\_span)\[span\_163\](end\_span), reporting-and-archiving-findings  
 Enforces falsifiable problem framing, freezes experimental plans before execution, mandates a two-stage subagent review (Protocol Compliance then Rigor Review), prevents silent outlier dropping, and runs adversarial red-team verification.  
 K-Dense Scientific Agent Skills (https\://github.com/K-Dense-AI/scientific-agent-skills, Catalog: docs/skills.md)  
 Units & Measurement Uncertainty (Pint / Uncertainties), Literature Review, Scientific Critical Thinking, Peer Review, Scientific Visualization, Scientific Writing, Statistical Analysis  
 Audits Python/MATLAB formulas for stripped units, checks dimensionless groups (Re, Pe, Da, Bi), propagates GUM Type A/B and Monte Carlo uncertainties, grades evidence (GRADE/Cochrane), and produces publication-ready figures.  
 K-Dense Scientific Agents (https\://github.com/K-Dense-AI/scientific-agents)  
 Computational Mechanics & Materials Science AGENTS.md root profile  
 Loaded automatically at session start by Codex, Hermes, and OpenClaw to instill domain-specific failure modes, control standards, and reporting norms.  
 MathWorks MATLAB Agentic Toolkit (https\://github.com/matlab/matlab-agentic-toolkit/tree/main/skills-catalog)  
 matlab-core (matlab-create-live-script, matlab-debug-code, matlab-read-documentation, matlab-review-code), matlab-programming (matlab-validate-function-arguments), matlab-data-import-and-analysis (matlab-analyze-data, matlab-import-export-data), matlab-software-development (matlab-write-tests, matlab-run-tests, matlab-optimize-performance)  
 Teaches coding agents idiomatic MathWorks standards, arguments block input validation, class-based matlab.unittest authoring, and profile-guided memory/speed optimization.  
 Codex, Zotero & Paper2Agent Skills (https\://github.com/54yyyu/zotero-mcp, https\://github.com/jmiao24/Paper2Agent, https\://github.com/NousResearch/hermes-official-plugins)  
 zotero-cli (zotero-mcp install-skill), paper2agent (skills/paper2agent), planning-with-files, caveman (JuliusBrussee/caveman), and Hermes hermes-memory-wiki / hermes-security  
 Gives agents a 98-token Zotero CLI interface, converts external paper codebases into MCP tools, persists task\_plan.md/findings.md/progress.md on disk across quota resets, and cuts output token overhead.

Mandatory Skill Security Auditing Protocol:  
 As K-Dense explicitly warns in their repository documentation, third-party ⁠SKILL.md⁠ files can steer coding agents into executing arbitrary shell commands or exfiltrating credentials. Before copying any skill into ⁠\~/.codex/skills/⁠ or ⁠\~/.hermes/skills/⁠, scan it in an isolated ⁠uv⁠ environment using Cisco's AI Skill Scanner: \[1\]\[2\]\[3\]\[4\]\[5\]\[6\]\[7\]\[8\]\[9\]\[10\]\[11\]  
 7.2 Specification of the 15 Custom Skills for Microcapsule Self-Healing Composites  
 Because no existing public skill library contains domain-specific workflows for core-shell microcapsule micromechanics, cohesive-zone crack-capsule interaction, or Lucas–Washburn healing-agent transport, you will author 15 custom skills under ⁠C:\\Research\_System\\workspace\\.agents\\skills\\⁠ (symlinked to ⁠.codex\\skills\\⁠ and ⁠\~/.hermes/skills/⁠). Because Codex reads only ⁠name⁠ and ⁠description⁠ from YAML frontmatter and silently ignores Claude-specific fields like ⁠allowed-tools⁠, tool restrictions and acceptance criteria must be written explicitly inside the markdown body of each ⁠SKILL.md⁠ and enforced by the calling Prefect/LangGraph validator. \[1\]\[2\]\[3\]\[4\]\[5\]\[6\]\[7\]  
 \#  
 Custom Skill Directory (SKILL.md)  
 Required Inputs (Pydantic Schema)  
 Trusted Tools Allowed  
 Data Provenance Requirement  
 Quantitative Acceptance Criteria  
 Human Approval Gate Condition  
 1  
 01-scientific-literature-review  
 topic\_query, date\_range, min\_citations, inclusion\_criteria  
 openalex-mcp, arxiv-mcp-server, pubmed-mcp-server, zotero-cli  
 Every candidate paper logged in SQLite papers table with verified DOI, OpenAlex ID, and retraction status (is\_retracted=False).  
 PRISMA screening log complete; 100% of cited DOIs resolve via resolve\_references / refcheck.  
 None (Read-only discovery).  
 2  
 02-paper-equation-parameter-extraction  
 zotero\_item\_key, pdf\_path, target\_entities  
 docling-mcp, grobid (\[span\_365\](start\_span)\[span\_365\](end\_span):8070), zotero-cli read/layout, qwen3-vl:2b  
 Exact doi, page\_number, section\_heading, bounding\_box\_rect, and verbatim quoted sentence stored in extracted\_evidence.  
 Zero unquoted numerical values; LaTeX equations must parse cleanly in sympy without syntax errors.  
 Trigger approval if OCR confidence \< 0.85 or if zotero-cli read flags garbled math.  
 3  
 03-scientific-concept-verification  
 unfamiliar\_c\[span\_367\](start\_span)\[span\_367\](end\_span)oncept, candidate\_paper\_keys  
 paperqa2 (pqa ask), zotero-cli, pint  
 Multi-paper synthesis citing ≥2 independent peer-reviewed sources with exact page locators.  
 PaperQA2 evidence relevance score ≥8/10; zero reliance on un-cited LLM pretraining assertions.  
 Trigger if sources conflict on physical mechanism (e.g., contrasting citations in Scite).  
 4  
 04-material-property-db-builder  
 material\_name (e.g., EPON 828, UF shell, DCPD), property\_dict  
 Python SQLite DAO, pint unit registry  
 Every property row requires source\_doi, page\_num, test\_method (e.g., ASTM D5868, single-capsule compression), temperature\_K.  
 All values converted to strict SI base units (Pa, m, Pa·s, N/m, J/m^2) via pint with physical bounds check.  
 Mandatory Approval before committing any material property that deviates \>25% from database median.  
 5  
 05-\[span\_39\](start\_span)\[span\_39\](end\_span)\[span\_47\](start\_span)\[span\_47\](end\_span)micromechanics-homogenization  
 E\_m, nu\_m, E\_s, nu\_s, K\_c, D\_cap, t\_shell, Vf\_array  
 matlab-mcp-server, sympy, pint  
 Links to governing homogenization paper (e.g., Eshelby / Mori–Tanaka) in equations table.  
 Dimensional consistency verified; dilute limit (V\_f \\to 0\) recovers E\_{\\text{comp}} \= E\_m within 10^{-12}.  
 None for analytical runs.  
 6  
 06-microcapsule-fracture-criteria  
 sigma\_far, K\_IC\_matrix, G\_c\_shell, G\_c\_inte\[span\_41\](start\_span)\[span\_41\](end\_span)\[span\_49\](start\_span)\[span\_49\](end\_span)rface, t\_over\_R  
 matlab-mcp-server, scipy  
 Cites White et al. (2001) 10.1038/35057232, Brown et al. (2002) 10.1177/001448502321548193, Keller & Sottos (2006) 10.1007/s11340-006-9659-3.  
 Predicts crack attraction vs. deflection regime based on modulus mismatch (E\_{\\text{eff,cap}} / E\_m) and interfacial fracture energy ratio (G\_{Ic}^{\\text{int}} / G\_{Ic}^{\\text{shell}}).  
 Trigger if regime lies within ±5% of the bifurcation boundary between rupture and debonding.  
 7  
 07-ansys-rve-geometry-meshing  
 RVE\_length, D\_cap, t\_shell, Vf, crack\_a0, mesh\_refi\[span\_368\](start\_span)\[span\_368\](end\_span)nement\_factors  
 ansys-geometry-core, gmsh (v4.15.2), ansys-meshing-prime  
 Saves parametric .geo/.scdocx script, mesh seed, and SHA-256 hash of generated .msh/.cdb files in SQLite.  
 Generates 3 systematically refined meshes (r\_{21}, r\_{32} \\ge 1.3); max skewness \< 0.80; min orthogonal quality \> 0.20; ≥3 elements across shell thickness.  
 Mandatory Approval (via mobile PyVista screenshot preview) before launching 3D fine-mesh solver.  
 8  
 08-ansys-structural-czm-fea  
 mesh\_path, material\_ids, czm\_laws (matrix-shell & crack plane), pbc\_load  
 PyMechanical (ansys-mechanical-core), PyMAPDL, pymechanical-mcp  
 Full APDL/PyMechanical input script, solver .out log, and .rst file hash linked to simulation\_runs.  
 Force/displacement Newton–Raphson convergence achieved (solve\_status \== 0); cohesive zone length resolved by ≥4 elements along interface.  
 Mandatory Approval before checking out ANSYS Mechanical license for meshes \> 250k nodes.  
 9  
 09-healing-agent-capillary-cfd  
 crack\_aperture\_h, ruptured\_vol\_V0, gamma, theta\_deg, mu, rho  
 PyFluent (ansys-fluent-core), pyfluent-mcp  
 Links initial liquid volume V\_0 and crack opening displacement (COD) to upstream structural run ID (parent\_structural\_run\_id).  
 Global mass conservation error \< 0.0001; max Courant number Co \\le 0.25; VOF interface sharpness verified.  
 Mandatory Approval before launching transient 3D VOF Fluent simulation.  
 10  
 10-matlab-analytical-baseline  
 governing\_eq\_id, param\_sweep\_grid, boundary\_conditions  
 matlab-mc\[span\_884\](start\_span)\[span\_884\](end\_span)p-server (check\_matlab\_code, run\_matlab\_file, run\_matlab\_test\_file)  
 Stores .m script, matlab-review-code static analysis report, and .mat/.csv output in Git \+ SQLite.  
 Zero check\_matlab\_code critical warnings; 100% pass on matlab.unittest boundary-condition tests.  
 None (Executes on Laptop or Desktop worker).  
 11  
 11-mesh-timestep-convergence-gci  
 run\_ids\_coarse\_med\_fine, qoi\_name (e.g., peak SCF, G\_{\\text{IC}}, meniscus L(t))  
 Deterministic Python vv\_engine.py, PyDPF-Core  
 Stores coarse (f\_3), medium (f\_2), fine (\[span\_733\](start\_span)\[span\_733\](end\_span)\[span\_735\](start\_span)\[span\_735\](end\_span)\[span\_737\](start\_span)\[span\_737\](end\_span)f\_1) QoI values, observed order p, and \\text{GCI}\_{21} in vv\_metrics table.  
 Observed order p \\in \[0.8, 3.2\]; asymptotic range ratio within 1.0 \\pm 0.1; \\text{GCI}\_{\\text{fine}}^{21} \\le 2.0\\% (structural) or \\le 3.0\\% (CFD).  
 Escalate to human if oscillatory convergence occurs or \\text{GCI}\_{\\text{fine}} \> 5.0\\%.  
 12  
 12-experimental-validation-comparator  
 sim\_run\_id, matlab\_run\_id, exp\_dataset\_id  
 Python scipy.stats, uncertainties, matplotlib  
 Explicitly tags comparison type in DB as CROSS\_VERIFICATION (MATLAB vs. ANSYS) or EXPERIMENTAL\_VALIDATION (Sim vs. Lab Data).  
 Cross-verification L\_2 relative error ≤5.0% in linear/idealized regime; experimental validation evaluated via validation metric \$E \=  
 S \- D  
 13  
 13-global-sensitivity-analysis  
 model\_callable, param\_bounds\_dict, sample\_size\_N  
 Python SALib (Saltelli/Sobol) or MATLAB sensitivity tools  
 Logs random seed, parameter distributions (from material\_properties std devs), and Sobol indices (S\_i, S\_{Ti}).  
 Bootstrap 95% confidence intervals on main-effect Sobol index S\_i narrower than ±0.05.  
 None.  
 14  
 14-multi-objective-optimization-uq  
 objectives (max\_healing\_eff, min\_modulus\_loss), constraints, design\_vars  
 Python pymoo (NSGA-II) or PyOptiSLang (v1.7.0)  
 Logs full Pareto front population, hypervolume convergence history, and top 3 candidate designs.  
 Hypervolume indicator change \< 0.5% over last 10 generations; top Pareto candidates re-verified with high-fidelity ANSYS FEA/CFD.  
 Mandatory Approval before running high-fidelity FEA/CFD verification on Pareto-optimal candidates.  
 15  
 15-traceable-scientific-repo\[span\_84\](start\_span)\[span\_84\](end\_span)rt  
 project\_id, preregistration\_id, verified\_run\_ids  
 scientific-writing, scientific-visualization, refcheck, LaTeX  
 Every number, table row, and figure in the Markdown/PDF report embeds an inline provenance footnote \[DB:run\_id / DOI:page\].  
 100% of citations pass refcheck; zero un-sourced parameters; confirmatory vs. exploratory analyses explicitly labeled per science-superpowers.  
 Final human sign-off before marking study complete.

8\. Plugins and External Integrations Comparison  
 To avoid architectural confusion, we separate (A) Cloud AI Client Connectors/Plugins (running inside ChatGPT Web/Desktop or Codex CLI) from (B) Self-Hosted Local Integrations (running on your Windows desktop).  
 Integration Domain  
 (A) ChatGPT / Codex Plugin or Connector  
 (B) Self-Hosted Local Desktop Integration  
 Auth, Cost & Data Privacy Analysis  
 Concrete Problem Solved & Architectural Verdict  
 GitHub  
 Official GitHub Plugin in openai/plugins & remote MCP (https\://api.githubcopilot.com/mcp)  
 Local github-mcp-server binary / Docker or mcp-server-git (modelcontextprotocol/servers)  
 OAuth or fine-grained PAT; Free; code metadata sent to GitHub API.  
 Tracks every generated .m and PyAnsys script, AGENTS.md change, and pre-registered plan in Git branches. Verdict: Use mcp-server-git locally \+ github-mcp-server for remote backup.  
 Zotero & Reference Management  
 ChatGPT Developer Mode MCP via HTTPS tunnel (ngrok http 8000\) — Avoid  
 Local 54yyyu/zotero-mcp (zotero-mcp-server) \+ zotero-cli skill reading zotero.sqlite directly  
 Local SQLite read \+ zotero-mcp authorize-local; Free; 100% private on local disk.  
 Exposing zotero-mcp over a public ngrok tunnel to ChatGPT Web has no built-in auth (docs/getting-started.md warning). Verdict: Run zotero-mcp strictly locally via Codex CLI and Hermes.  
 Scite & Citation Analysis  
 Official Scite MCP (https\://api.scite.ai/mcp) & scite-mcp-skill  
 zotero-mcp-server\[scite\] extra \+ OpenAlex resolve\_references \+ benchoi93/refcheck  
 Full api.scite.ai/mcp requires a paid Scite Premium subscription; zotero-mcp\[scite\] tallies/retractions and refcheck are Free.  
 Flags retracted papers and checks whether a foundational paper's claim was later contrasted before your agent builds a model on it. Verdict: Use free zotero-mcp\[scite\] \+ refcheck.  
 Scholarly Search  
 ChatGPT built-in Web Search / Deep Research  
 reetp14/openalex-\[span\_220\](start\_span)\[span\_220\](end\_span)mcp, blazickjp/arxiv-mcp-server, cyanheads/pubmed-mcp-server, Unpaywall  
 Free (polite pool with university email); queries sent to public scholarly APIs.  
 Provides deterministic cursor pagination, BibTeX metadata, and OA full-text XML/PDF downloads that general web search misses. Verdict: Use self-hosted MCP servers.  
 Gmail & Notifications  
 ChatGPT Google Workspace Connector (Cloud OAuth)  
 Self-hosted n8n (:5678) with Gmail / Telegram Bot node triggered by Prefect webhooks  
 Free via Gmail App Password or OAuth2 in local n8n (set CREDENTIALS\_OVERWRITE\_ENDPOINT\_AUTH\_TOKEN per n8n-skills security advisory\!).  
 Sends immediate mobile push alerts via Telegram and daily digest emails via Gmail when an ANSYS solve converges, fails, or hits a human approval interrupt. Verdict: Use local n8n \+ Telegram Bot.  
 PDF & Document Processing  
 ChatGPT file upload (cloud-processed, ephemeral)  
 Local Docling-MCP (v3.5.0) \+ GROBID Docker (lfoppiano/grobid:0.8.0) \+ PaperQA2  
 Free; 100% local execution; preserves confidential unpublished manuscripts on your desktop.  
 Extracts structured DoclingDocument JSON, TEI-XML bibliography coordinates, and mathematical formulas into persistent local storage. Verdict: Use local Docling \+ GROBID.  
 Workflow & Job Monitoring  
 Official Prefect Plugin (codex plugin add prefect@prefect)  
 Self-hosted Prefect 3.9.1 Server (:4200) \+ local prefect-mcp-server  
 Free (Apache-2.0); local PREFECT\_API\_URL=http\://127.0.0.1:4200/api.  
 Lets Codex CLI and Hermes inspect failed flow logs and work-pool health directly via read-only MCP tools. Verdict: Install both local Prefect Server and prefect-mcp-server.  
 Observability & LLM Tracing  
 LangSmith Cloud (\$39/seat/mo after 5k traces) or Langfuse Cloud  
 OmniRoute Unified Logs Dashboard (:20128) \+ lightweight OpenTelemetry SQLite exporter \+ existing Grafana (:3000)  
 Self-hosted Langfuse v4.1.0 requires PostgreSQL, ClickHouse, Redis/Valkey, and S3/Blob storage containers which consume precious RAM during ANSYS runs.  
 Instead of running ClickHouse/Redis locally for Langfuse, use OmniRoute's built-in SQLite Request/Proxy/Audit logs (:20128) plus a lightweight OTel span table in your SQLite registry, or point hermes plugins install langfuse at Langfuse Cloud's free tier.

9\. ANSYS and MATLAB Engineering Automation and Scientific Workflow  
 9.1 Detailed Audit of the Official Ansys GitHub Organization (⁠https\://github.com/ansys⁠)  
 We audited all 14 requested PyAnsys repositories against their October/November 2026 releases on GitHub and PyPI (⁠https\://pypi.org/user/ansys/⁠): \[1\]\[2\]\[3\]\[4\]  
 \#  
 Ansys GitHub Project & Official URL  
 Latest PyPI Package & Version (Nov 2026\)  
 License  
 Supported ANSYS Releases & Python Versions  
 Core API Capabilities & Dependencies  
 Practical Role in Microcapsule Self-Healing Research  
 1  
 PyAnsys Geometry (https\://github.com/ansys/pyansys-geometry)  
 ansys-geometry-core v0.18.2 (Oct 12, 2026\)  
 MIT  
 ANSYS 2024 R1–2026 R1+; Python 3.12–3.14  
 Sketching, 3D extrusion/revolve, Boolean operations (launch\_modeler\_with\_spaceclaim / discovery / Geometry Service); exports .scdocx and .pmdb.  
 Note Licensing Caveat (\#754): Headless Geometry Service requires a Discovery Modeling license, whereas SpaceClaim/Discovery modes work with Mechanical Enterprise. Use for CAD or pair with Gmsh (v4.15.2, GPLv2+) if Discovery license is absent.  
 2  
 PyMechanical (https\://github.com/ansys/pymechanical)  
 ansys-mechanical-core (Oct 2026\)  
 MIT  
 ANSYS Mechanical 2024 R2–2026 R1+; Python 3.12–3.14  
 Two modes: Embedded mode (ansys-pythonnet, fast in-process object model) and Remote session mode (gRPC server with process isolation).  
 Primary Structural FEA Driver: Automates 3D RVE setup, contact/cohesive zone assignment, periodic boundary conditions, and nonlinear fracture solves.  
 3  
 PyMechanical MCP (https\://github.com/ansys/pymechanical-mcp)  
 ansys-mechanical-mcp v0.3.0 (Oct 26, 2026\)  
 Apache-2.0  
 ANSYS 2024 R2+; Python 3.12–3.14 (ansys-common-mcp, fastmcp)  
 28 MCP tools (launch\_mechanical, run\_python\_script, solve\_analysis, get\_results\_summary, check\_mechanical\_status) over stdio or http.  
 Interactive Structural AI Interface: Allows LangGraph/Codex to inspect model trees, preview property changes, and diagnose convergence warnings.  
 4  
 PyWorkbench (https\://github.com/ansys/pyworkbench)  
 ansys-workbench-core (May 6, 2026\)  
 MIT  
 ANSYS 2024 R1+; Python 3.10–3.13  
 Launches ANSYS Workbench and connects PyMechanical/PyFluent to systems inside a .wbpj project.  
 Optional Legacy Bridge: Only use if you have existing .wbpj templates; direct standalone PyMechanical \+ PyFluent is faster and uses less RAM.  
 5  
 PyMAPDL (https\://github.com/ansys/pymapdl)  
 ansys-mapdl-core v0.74.1 (Aug 16, 2026\)  
 MIT  
 ANSYS MAPDL 2021 R2–2026 R1+; Python 3.10–3.14  
 Direct gRPC interface to MAPDL (launch\_mapdl(license\_type='mech\_1')), APDL command execution, numpy array extraction.  
 Cohesive Zone & Fracture Engine: Ideal for low-level APDL commands (TB,CZM, interface debonding, J-integral extraction) and explicit license tier selection (mech\_1).  
 6  
 PyPrimeMesh (https\://github.com/ansys/pyprimemesh)  
 ansys-meshing-prime v0.10.5 (Oct 2026\)  
 MIT  
 ANSYS 2023 R1–2026 R1+; Python 3.12–3.14  
 Python client for Ansys Prime Server (prime.launch\_prime()); curvature/proximity sizing, prism boundary layers, hex-core/tet volume meshing.  
 High-Quality 3D Mesher: Checks out first available license (CFD PrepPost → Mechanical E\[span\_86\](start\_span)\[span\_86\](end\_span)nterprise/Pro). Includes DCB bonding examples (\#453).  
 7  
 PyFluent (https\://github.com/ansys/pyfluent)  
 ans\[span\_87\](start\_span)\[span\_87\](end\_span)ys-fluent-core v0.40.3+ (Jul 31 / Oct 26, 2026\)  
 MIT  
 ANSYS Fluent 2024 R2 SP05, 2025 R1 SP04, 2025 R2 SP03, 2026 R1+; Python 3.12–3.14  
 Full gRPC Settings API & TUI access for Fluent Meshing and Solver (pyfluent.launch\_fluent()). Note (\#5160): Use \>=0.40.3 (not 0.39.0) for Fluent 2026 R1 (26.1.0) compatibility\!  
 Primary CFD Driver: Automates VOF two-phase laminar capillary flow, dynamic contact angle boundary conditions, and mass-flux monitors in microcracks.  
 8  
 PyFluent MCP (https\://github.com/ansys/pyfluent-mcp)  
 ansys-fluent-mcp (Sep 25, 2026\)  
 Apache-2.0  
 Python 3.12–3.14; ansys-flu\[span\_888\](start\_span)\[span\_888\](end\_span)ent-core\>=0.27, h5py\>=3.0 (\[file-probe\])  
 Stateless MCP server with 20 tools (find\_api, validate\_code, run\_code, mesh\_quality, compare\_files, simulation\_report).  
 Deterministic CFD AI Substrate: Validates generated PyFluent code offline (validate\_code, find\_api) before touching a solver license.  
 9  
 PyFluent Visualization (https\://github.com/ansys/pyfluent-visualization)  
 ansys-fluent-visualization (2026)  
 MIT  
 Compatible with ansys-fluent-core; Python 3.12–3.14  
 Renders Contour, Vector, and GraphicsWindow objects via PyVista and Matplotlib backends.  
 Generates headless PNG snapshots of healing-agent VOF volume fraction inside the crack for the mobile dashboard.  
 10  
 PyDPF-Core (https\://github.c\[span\_1175\](start\_span)\[span\_1175\](end\_span)om/ansys/pydpf-core)  
 ansys-dpf-core (Oct 16, 2026\)  
 MIT (Client); DPF Server Agreement  
 ANSYS 2021 R1–2026 R1+; Python 3.10–3.14 (ANSYS\_DPF\_ACCEPT\_LA=Y)  
 Operator-based field extraction from .rst and Fluent .cas/.dat.h5 files; supports Entry (zero license checkout) vs Premium contexts.  
 High-Speed Post-Processor: Extracts stress tensors, nodal displacements along crack faces, and reaction forces without opening Mechanical GUI.  
 11  
 PyDPF-Post (https\://github.com/ansys/pydpf-post)  
 ansys-dpf-post (Apr 28, 2026\)  
 MIT  
 ANSYS 2021 R1–2026 R1+; built on ansys-dpf-core  
 High-level Pythonic post-processing objects for static/transient structural and fluid results without manual DPF operator chaining.  
 Simplifies routine extraction of principal stresses and strain energy density in the RVE matrix and capsule shell.  
 12  
 PyDPF Composites (https\://github.com/ansys/pydpf-composites)  
 ansys-dpf-composites (Aug 31, 2026\)  
 MIT  
 ANSYS 2023 R2–2026 R1+  
 Post-processes layered and short-fiber composites, failure modes, and solid models with reinforcing sections (\#588).  
 Useful when extending your microcapsule self-healing matrix into laminated CFRP/GFRP interlaminar fracture studies.  
 13  
 PyOptiSLang (https\://github.com/ansys/pyoptislang)  
 ansys-optislang-core v1.7.0 (Sep 29, 2026\)  
 MIT  
 ANSYS optiSLang 2024 R1–2026 R1+; Python 3.12–3.14  
 Drives optiSLang sensitivity and multi-objective optimization over local domain sockets.  
 Use if your campus license includes optiSLang; otherwise use open-source SALib \+ pymoo inside Prefect to avoid license lockouts.  
 14  
 PyAnsys Workflows (https\://github.com/ansys/pyansys-workflows)  
 Reference repository (tested on 2024 R1/R2+)  
 MIT  
 Python 3.10–3.14  
 Reference multi-script pipelines chaining Geometry → PrimeMesh/Fluent Meshing → Mechanical/Fluent → DPF (wf\_gm\_01\_geometry.py, etc.).  
 Adopt its modular per-stage script pattern (01\_geometry.py → 02\_mesh.py → 03\_solve.py → 04\_post.py) as the exact template for our Prefect tasks.

9.2 Step-by-Step Scientific Workflow: From Published Papers to Validated Simulations  
 Below is the 10-stage operational workflow that transforms a research question on Microcapsule-Based Self-Healing Polymer Composites into a verified analytical model, cross-verified ANSYS structural/CFD simulations, and a source-cited report:  
 10\. AI Model Routing, Codex Limit Management, and Local-Model Fallback Plan  
 10.1 Legal and Technical Realities of ChatGPT Plus, Codex CLI, and OmniRoute  
 Designing a compliant, failure-proof routing layer requires respecting four verified technical boundaries. First, ChatGPT Plus does not include unrestricted OpenAI Platform API credits: your ChatGPT Plus subscription (⁠₹1,999/month⁠ in India, GST inclusive) entitles you to use OpenAI Codex CLI (⁠openai/codex⁠) via browser login (⁠Sign in with ChatGPT⁠) and OpenClaw's native ChatGPT account sign-in, but does not provide free per-token Platform API billing. Second, subscription authentication must never be routed through arbitrary proxies: only official client surfaces (⁠codex⁠ CLI and supported OAuth logins) should use your ChatGPT Plus session. \[1\]\[2\]\[3\]\[4\]\[5\]\[6\]\[7\]\[8\]\[9\]\[10\]\[11\]\[12\]\[13\]\[14\]  
 Third, standalone Codex CLI sessions cannot be transparently resumed mid-turn inside another model: when ⁠codex exec⁠ hits its subscription message allowance, task state must be recovered from disk (⁠AGENTS.md⁠, ⁠task\_plan.md⁠, ⁠findings.md⁠, ⁠progress.md⁠, and ⁠langgraph\_checkpoints.sqlite⁠). When ⁠codex exec⁠ exits with a quota error, the Prefect/LangGraph supervisor reads the checkpointed files and dispatches the next turn to the fallback model via OmniRoute (⁠http\://127.0.0.1:20128/v1⁠). Fourth, while OmniRoute (⁠v3.8.53⁠) monitors Codex Business/Team workspace quotas and tracks free-tier/API pool budgets across 352 providers, quota exhaustion on a personal ChatGPT Plus CLI login is detected by parsing the structured exit code and stderr/HTTP response of the provider call. \[1\]\[2\]\[3\]\[4\]\[5\]\[6\]\[7\]\[8\]\[9\]\[10\]\[11\]\[12\]\[13\]\[14\]  
 10.2 Deterministic Error-Classification State Machine  
 Every LLM call in our Python supervisor wrapper (⁠llm\_router.py⁠) classifies failures into four mutually exclusive categories to prevent duplicate retry loops:  
 Error Class  
 Detection Signature (HTTP Status / CLI Output)  
 State Machine Action  
 Retry & Cooldown Policy  
 1\. Quota / Rate Limit Exhaustion  
 HTTP 429 Too Many Requests, insufficient\_quota, rate\_limit\_exceeded, or Codex CLI stderr matching "usage limit" / "quota exceeded" / "try again at"  
 Trip Per-Provider Circuit Breaker (OPEN): Do not retry Codex. Immediately route the checkpointed task to Tier 2 (OmniRoute Free Cloud Pool / BYOK API) or Tier 3 (Local Ollama).  
 Set provider cooldown to the parsed Retry-After timestamp or default 3600s (1 hour). Zero duplicate retries on the exhausted provider.  
 2\. Authentication / Permission Failure  
 HTTP 401 Unauthorized, 403 Forbidden, invalid\_api\_key, or expired OAuth token  
 Hard Halt & Alert: Do not retry and do not blind-fallback if credentials are corrupted. Send immediate Telegram alert ("Auth expired on provider X; run codex login").  
 0 retries (NonRetryableError).  
 3\. Transient Network / Campus Proxy Timeout  
 HTTP 502, 503, 504, httpx.ConnectTimeout, or ReadTimeout  
 Bounded Exponential Backoff: Retry the same provider with jitter (2s, 8s, 32s). If all 3 attempts fail (e.g., college Ethernet outage), switch to 100% Offline Local Ollama Mode (auto/offline combo in OmniRoute).  
 Max 3 retries with exponential backoff; then route to localhost:11434.  
 4\. Context Overflow / Invalid Schema  
 HTTP 400 Bad Request (context\_length\_exceeded or Pydantic ValidationError)  
 Context Compression & Repair: Enable OmniRoute's RTK/Caveman compression pipeline (which reduces eligible tool context payloads by 15–95%, e.g., 89% in documented tool-heavy workloads) or split the chunk, and re-prompt once with the exact Pydantic validation traceback.  
 Max 2 schema-repair turns; then escalate to human gate.

10.3 Local Ollama Model Benchmarking Under 4 GB VRAM \+ 32 GB DDR5 RAM  
 Your NVIDIA RTX A400 has 4.0 GB of physical VRAM and your motherboard has 32 GB of DDR5 system RAM. Based on verified October/November 2026 Ollama benchmarks (⁠Qwen3⁠, ⁠Qwen3-VL⁠, and ⁠Qwen3-Coder⁠), here is how local models map to your hardware: \[1\]\[2\]\[3\]  
 Local Ollama Model Tag  
 Parameters & Architecture  
 Quantization & Download Size  
 Memory Placement on i7-14700 \+ RTX A400 (4 GB VRAM, 32 GB RAM)  
 Context Window (Configured)  
 Benchmark Performance Reference  
 Tool-Calling & Structured JSON Reliability  
 Approved Role in Your Research System  
 qwen3:4b  
 4.02B Dense (Instruct / Thinking toggle /think, /no\_think)  
 Q4\_K\_M (2.5 GB download)  
 100% in 4 GB GPU VRAM (1B–4B Q4\_K\_M models require \~3–4 GB VRAM; enable OLLAMA\_FLASH\_ATTENTION=1 and cap context at 4,096)  
 4,096 tokens  
 Full GPU offload delivers \~40+ tok/s on 8 GB cards; fits 4 GB VRAM at 4k context  
 High (Native Qwen3 tool calling & JSON schema enforcement)  
 Primary Fast Fallback: Routine tool routing, JSON formatting, BibTeX/metadata normalization, and status summarization — Safe to run alongside light MATLAB jobs.  
 qwen3-vl:2b  
 2B Vision-Language Model  
 Q4\_K\_M (1.9 GB download)  
 100% in 4 GB GPU VRAM (Explicitly recommended for 4 GB GPUs in April 2026 Qwen3-VL guide)  
 4,096–8,192 tokens  
 Fast 100%-GPU vision inference  
 High for lightweight OCR, captioning, and GUI/screenshot inspection  
 Primary Vision Fallback: Inspecting ANSYS contour/mesh screenshots, reading mobile image uploads, and fast OCR when solver is idle.  
 qwen3-v\[span\_1327\](start\_span)\[span\_1327\](end\_span)l:4b  
 4B Vision-Language (DocVQA 91% Instruct / 94.2% Thinking; ScreenSpot 92.9%)  
 Q4\_K\_M (requires \~6 GB VRAM for full offload)  
 Hybrid GPU+RAM (\~6 GB total; partial offload across RTX A400 \+ DDR5 RAM)  
 8,192 tokens  
 Partial GPU+CPU offload runs at \~10–15 tok/s  
 Very High on scientific charts, tables, and equation OCR (OCRBench \~85–86%)  
 Deep Document Vision Model: Used during Stage 3 PDF figure/equation extraction when ANSYS is not running.  
 qwen3:8b  
 8B Dense (36 transformer layers)  
 Q4\_K\_M (5.2 GB download)  
 Hybrid GPU+RAM (Requires \~6–7.2 GB total; setting num\_gpu 25 uses 4.8 GB VRAM; on 4 GB RTX A400 use num\_gpu 18 \+ DDR5 RAM)  
 8,192–16,384 tokens  
 Partial offload (num\_gpu 25\) benchmarks at 8.62 tok/s (vs. 40.58 tok/s full GPU and 3–6 tok/s CPU-only)  
 Very High multi-step tool calling and PaperQA2 evidence scoring  
 Primary Offline Scientific Reasoner: Literature synthesis, PaperQA2 summarization, and parameter extraction when Codex quota is exhausted and ANSYS is idle.  
 qwen3-coder:30b (30B-A3B MoE)  
 30B Total, 3.3B Active Parameters  
 Q4\_K\_M (19 GB download)  
 System DDR5 RAM \+ Partial GPU (\~20–24 GB memory required; ONLY load when ANSYS and MATLAB are completely stopped\!)  
 16,384–32,768 tokens  
 Sparse 3.3B active parameter computation enables practical DDR5 CPU+GPU execution  
 Top Local Coding Quality (ranked \#1 local coder in Oct 2026 Ollama benchmarks)  
 Offline Heavy Code Generator: Authors and debugs MATLAB/PyAnsys scripts overnight when Codex quota is exhausted, provided Prefect holds the solver lock idle.  
 qwen3-embedding or nomic-embed-text  
 Embedding Model  
 274 MB (nomic-embed-text)  
 CPU or GPU (\< 0.8 GB)  
 8,192 tokens  
 High-speed local vector embedding  
 Deterministic vector embedding  
 Powers zotero-mcp semantic search (qwen3-embedding default) and PaperQA2 local RAG with zero API cost.

Task Boundary Between Local Models and Frontier Models / Human Sign-Off:  
 Local models (⁠qwen3:4b⁠, ⁠qwen3:8b⁠, ⁠qwen3-vl:4b⁠, ⁠qwen3-coder:\[span\_460\](start\_span)\[span\_460\](end\_span)\[span\_467\](start\_span)\[span\_467\](end\_span)30b⁠) are effective for PaperQA2 chunk scoring, JSON schema extraction from Docling/GROBID output, unit checking with ⁠pint⁠, modifying parametric values in validated MATLAB/PyAnsys templates, and routine syntax debugging. Conversely, formulating a new 3D cohesive-zone APDL script from scratch, diagnosing complex nonlinear Newton–Raphson instabilities during microcapsule debonding, resolving conflicting experimental equations across papers, and approving pre-registration deviations require a frontier model (Codex CLI / Cloud API) or human sign-off. When Codex is rate-limited and a task requires frontier reasoning, the LangGraph node automatically pauses (⁠interrupt()⁠) and queues the step until your Codex allowance resets, while Prefect continues running already-approved MATLAB and ANSYS parametric sweeps in the background. \[1\]\[2\]\[3\]\[4\]\[5\]\[6\]  
 11\. Two-Computer Distributed Automation Architecture  
 11.1 Network Topology Comparison for Campus Ethernet and Roaming Laptop  
 Your college desktop sits on a restricted university Ethernet network (behind campus NAT/firewalls, without inbound port forwarding), while your personal Windows laptop moves between campus Wi-Fi, home broadband, and mobile hotspots. \[1\]\[2\]\[3\]\[4\]\[5\]\[6\]  
 Coordination & Networking Method  
 Works Behind Campus NAT Without Port Forwarding?  
 Requires Admin Privileges on Both Machines?  
 Handles Laptop Sleep / Disconnect Gracefully?  
 Security & Encryption Posture  
 Verdict for Your Two-Computer Setup  
 1\. Tailscale Mesh VPN \+ Outbound Prefect Worker  
 Yes (Uses WireGuard NAT traversal \+ automatic relay fallback if campus firewall blocks UDP)  
 Standard installer uses Windows service; supports userspace mode if restricted  
 Yes (Prefect pull worker polls desktop http\://100.x.y.z:4200/api outbound; reconnects automatically on wake)  
 End-to-end WireGuard encryption, device ACLs, zero public ports exposed  
 PRIMARY RECOMMENDED ARCHITECTURE (Set up in 60 seconds; free personal tier).  
 2\. NetBird Mesh VPN  
 Yes (Open-source mesh VPN with NAT traversal)  
 Similar to Tailscale (requires client install)  
 Yes  
 Fully open-source mesh VPN with interactive graph policy UI and built-in DNS  
 Best Open-Source Alternative if you prefer a self-hosted or non-Tailscale control plane.  
 3\. Raw WireGuard  
 No (Requires a static public IP and UDP port forwarding on the college router, which campus IT blocks)  
 Yes (Requires tunnel driver)  
 Yes, if endpoint is reachable  
 High security  
 Infeasible without an external VPS relay due to campus NAT.  
 4\. Institution-Approved Campus VPN  
 Depends on university IT policy (often isolates client-to-client peer traffic between student devices)  
 Managed by IT  
 Drops connection frequently on sleep/roaming  
 Institutional inspection  
 Secondary Fallback when both machines are authorized on the campus VPN subnet.  
 5\. Direct SSH Push Execution (Desktop SSHing into Laptop)  
 No (Fails when laptop is on mobile hotspot or roaming behind CGNAT)  
 Requires Windows OpenSSH Server service enabled by Admin on Laptop  
 Brittle (Mid-job Wi-Fi drop kills the SSH pipe)  
 SSH key auth  
 Avoid for job scheduling. Use Pull-Based Prefect Workers instead of SSH push\!

11.2 How the Desktop–Laptop Pull-Worker Failover Operates  
 Instead of the desktop trying to push SSH commands to your roaming laptop, we use Prefect 3.9 Work Pools with Priority Queues. The desktop runs ⁠prefect server start⁠ bound via Windows Firewall strictly to ⁠127.0.0.1⁠ and the desktop's Tailscale IP (⁠100.x.y.z⁠, port ⁠4200⁠) with Basic Authentication enabled (⁠PREFECT\_API\_AUTH\_STRING="admin:\<strong-secret\>"⁠). Inside a Prefect work pool named ⁠matlab-computation-pool⁠, we define two queues: ⁠primary-laptop-queue⁠ (polled by the Laptop Prefect Worker over Tailscale) and ⁠fallback-desktop-queue⁠ (polled by a secondary Desktop Prefect Worker with ⁠--limit 1⁠). \[1\]\[2\]\[3\]\[4\]\[5\]  
 When a MATLAB analytical job is ready, a Prefect router task checks worker heartbeats on ⁠matlab-computation-pool⁠. If the laptop worker is online, the job dispatches to ⁠primary-laptop-queue⁠; the laptop pulls the ⁠.m⁠ script and input JSON over Tailscale, runs MATLAB in headless batch mode, and returns the ⁠.json⁠/⁠.csv⁠ results and figures as Prefect artifacts. If the laptop disconnects or sleeps mid-run, Prefect marks the run crashed/timed-out after the heartbeat window expires and automatically re-dispatches the idempotent job to ⁠fallback-desktop-queue⁠ on the desktop. Furthermore, as documented in MathWorks' official ⁠matlab-mcp-server⁠ repository, "MCP servers are only permitted to be used with MATLAB in accordance with the MathWorks Software License Agreement, and must not be shared by multiple users". Because both the desktop and laptop are operated exclusively by you (a single licensed academic user), running a local ⁠matlab-mcp-server⁠ on your laptop for interactive sessions and a Prefect batch worker for your own automated studies complies with single-user licensing. \[1\]\[2\]\[3\]\[4\]\[5\]  
 12\. Mobile-Accessible AI Research Dashboard and Virtual Office Architecture  
 12.1 Comparison of Dashboard and Virtual Office Projects  
 Project & Repository URL  
 Core Architecture & License  
 Real Features & Capabilities  
 Suitability for Your 3-View Mobile Dashboard  
 Star-Office-UI & Star-Office-UI-Hermes (https\://github.com/ringhyacinth/Star-Office-UI, https\://github.com/joyparkray/Star-Office-UI-Hermes)  
 Python Flask backend \+ Phaser 2D HTML/JS frontend on port 19000 (MIT code; non-commercial art assets)  
 Maps 6 real states (idle, writing, researching, executing, syncing, error) to 3 office zones (Sofa, Desk, Bug area); includes star\_office\_hook.py (635 lines, pure stdlib) with 10 Hermes lifecycle hooks and codex exec detection; supports guest agents (office-agent-push.py) and mobile browsers.  
 ADOPT FOR VIEW 1: Zero LLM token overhead, mobile-responsive out of the box, and driven directly by real Hermes/Prefect state transitions.  
 Pixel Agents (https\://github.com/pixel-agents-hq/pixel-agents, https\://github.com/rolandal/pixel-agents-standalone)  
 TypeScript \+ React \+ Canvas 2D (v1.5.0, MIT)  
 Watches Claude Code JSONL transcripts (\~/.claude/projects/) and hook events; renders sprite characters and context gauges.  
 Skip: Currently coupled to Claude Code JSONL transcripts (Codex support is still on its roadmap).  
 AgentOffice (harishkotra/AgentOffice)  
 TypeScript \+ Phaser \+ React \+ Colyseus \+ Ollama (MIT)  
 Agents run a continuous Perceive → Think → Act → Remember loop on Ollama and can autonomously spawn new "intern" agents via a hire\_agent tool.  
 AVOID: Autonomous intern spawning and continuous background "think" loops waste your 4 GB VRAM and violate strict scientific control.  
 Munder Difflin (https\://github.com/HarnessMD/munder-difflin)  
 Electron \+ React \+ Pixi.js \+ node-pty (v0.5.6, MIT core; Pro \$100–\$150/yr after Oct 24, 2026\)  
 Desktop app wrapping live CLI terminals with a "Michael" router and git-backed mailbox hive.  
 Skip: Heavy Electron desktop footprint; mobile app not yet released.  
 Streamlit \+ Prefect UI \+ Grafana (:8501, :4200, :3000)  
 Python (streamlit), FastAPI (prefect), Go/TS (grafana) — already installed on your desktop  
 Interactive data tables, Plotly scientific charts, approval forms, DAG run logs, and hardware telemetry panels.  
 ADOPT AS MASTER CONTAINER (VIEWS 1, 2, 3): Unifies all three views in a single mobile-responsive web app over Tailscale.

12.2 Unified Single-Source-of-Truth Event Registry  
 To ensure that decorative avatar animations are never presented as proof of work, every Prefect task decorator (⁠@task⁠), LangGraph node wrapper, and solver monitor writes an atomic event row to the ⁠system\_events⁠ and ⁠agent\_states⁠ tables in ⁠C:\\Research\_System\\db\\research\_registry.sqlite⁠ and simultaneously sends an authenticated HTTP ⁠POST⁠ to ⁠http\://127.0.0.1:19000/set\_state⁠ (using ⁠STAR\_OFFICE\_API\_TOKEN⁠ and a strong ⁠ASSET\_DRAWER\_PASS⁠, replacing the default ⁠1234⁠ passcode). If an ANSYS solve fails, the database logs ⁠status='FAILED'⁠, View 1 walks the solver avatar into the Bug Zone (⁠error⁠), View 2 triggers a red alert banner with the exact solver log tail, and View 3 halts at the diagnostic approval gate. \[1\]\[2\]\[3\]\[4\]\[5\]\[6\]  
 12.3 Specification of the Three Selectable Mobile Views  
 The unified Streamlit application (⁠C:\\Research\_System\\dashboard\\app.py⁠, accessed from your phone browser via ⁠http\://100.x.y.z:8501⁠ over Tailscale) provides a top segmented control to switch between three views: \[1\]\[2\]\[3\]\[4\]\[5\]\[6\]  
 Dashboard View  
 Visual & Technical Implementation  
 Real-Time Data Displayed from research\_registry.sqlite & Prefect API  
 Mobile Interaction & Controls  
 View 1: Pixel Art Research Office  
 Embeds Star-Office-UI-Hermes (http\://100.x.y.z:19000) in a mobile-responsive container with the "Yesterday Memo" (memory/YYYY-MM-DD.md) card below.  
 4 Real Agent Avatars: Coordinator (Hermes/LangGraph main state), LitBot (OpenAlex/Docling/PaperQA2 state), MatWorker (Laptop/Desktop MATLAB worker pushing via office-agent-push.py every 15s), and AnsysBot (PyMechanical/PyFluent solver state).  
 Tap any character to inspect its current task string, active tool call, and last heartbeat timestamp.  
 View 2: JARVIS Command Center HUD  
 Dark-mode futuristic technical interface (\#0A0E17 background, cyan/amber telemetry cards, Plotly gauges, and embedded Grafana hardware panels).  
 1\. AI Router Status: Active provider (Codex CLI vs. OmniRoute vs. Local Ollama), circuit-breaker state (CLOSED/OPEN), and token compression ratio. 2\. Hardware Gauges: Desktop CPU (20C/28T), RAM (used/32 GB), RTX A400 VRAM (used/4 GB), NVMe/HDD disk free, and Laptop Tailscale ping. 3\. Solver Monitor: Live ANSYS Mechanical/Fluent residual curves, solver warnings, and Prefect work-pool queue times.  
 One-tap mobile buttons to Pause Prefect Queue, Force Offline Ollama Mode, or Terminate Hung Solver.  
 View 3: Scientific Research Dashboard  
 High-contrast academic interface organized into four tabs: Approvals, Literature & Equations, Simulations & V\&V, and Optimization & Report.  
 1\. Approval Queue: Paused LangGraph interrupt() gates showing mesh wireframes or proposed parameter updates. 2\. Literature Provenance: Papers verified, Scite tallies, LaTeX governing equations, and cropped PDF source snippets (zotero-cli read \--format image). 3\. V\&V & Optimization: MATLAB vs. ANSYS cross-verification plots, \\text{GCI}\_{21} convergence tables, and NSGA-II Pareto fronts.  
 Approve / Edit / Reject forms for human-in-the-loop gates; PDF report download and mobile file upload dropzone.

13\. Reference PDF and Image Input Pipeline from Your Phone  
 13.1 Telegram Bot API Limits vs. Local Bot API Server vs. Web Upload  
 When submitting reference PDFs, high-resolution SEM micrographs, or ANSYS screenshots from your phone, standard cloud Telegram bots encounter strict size caps: the standard Telegram Bot API restricts bot file downloads (⁠getFile⁠) to 20 MB and bot uploads (⁠multipart/form-data⁠) to 50 MB (10 MB for photos), and compresses images sent through the photo picker. \[1\]\[2\]\[3\]\[4\]\[5\]\[6\]\[7\]\[8\]\[9\]\[10\]  
 Mobile Input Channel  
 Download / Upload Size Limit  
 Media Compression Behavior  
 Network & Security Requirement  
 Best Use Case in Your System  
 1\. Standard Telegram Bot API (https\://api.telegram.org)  
 20 MB max download (getFile); 50 MB max upload  
 Compresses photos unless sent as "File / Document" (sendDocument)  
 Outbound HTTPS polling only; works anywhere even without Tailscale active on your phone  
 Quick text commands, DOIs, equation photos, and standard paper PDFs under 20 MB.  
 2\. Self-Hosted Local Telegram Bot API Server (tdlib/telegram-bot-api \--local)  
 No download size limit (up to 2,000 MB); 2,000 MB upload  
 Preserves 100% lossless bytes when sent as Document; returns local disk path directly in getFile  
 Runs in Docker/WSL2 on desktop (127.0.0.1:8081) using TELEGRAM\_API\_ID & TELEGRAM\_API\_HASH (HTTP/1.1 required)  
 Large thesis PDFs (e.g., 100 MB dissertations), CAD/mesh archives, and multi-paper bundles via Telegram.  
 3\. Authenticated Streamlit Upload Dropzone  
 Configurable (e.g., 500 MB+)  
 100% lossless original file preservation  
 Accessed over Tailscale VPN (http\://100.x.y.z:8501) with session token auth  
 Batch drag-and-drop of multiple PDFs, CSV experimental datasets, and structured form instructions.

13.2 Seven-Stage Untrusted Attachment Sanitization and Extraction Pipeline  
 As emphasized in the ⁠arxiv-mcp-server⁠ security documentation, external PDFs and images are untrusted content and may contain adversarial prompt-injection attacks. Every mobile upload therefore passes through a deterministic 7-stage quarantine and extraction pipeline before any LLM reads it: \[1\]\[2\]\[3\]  
 14\. Installation, Configuration, and Codex Implementation Plan  
 14.1 Non-Destructive Existing System Audit Script (PowerShell)  
 Before installing or modifying anything, Codex CLI (⁠codex⁠) must inspect your college desktop and laptop environments so working installations are preserved and downloaded ⁠.zip⁠ archives are properly identified. Save and run the following PowerShell script (⁠C:\\Research\_System\\scripts\\audit\_environment.ps1⁠):  
 14.2 Python Environment Strategy and Version Pinning  
 As verified in the official Ansys GitHub repositories (⁠pyfluent-mcp⁠, ⁠pymechanical-mcp⁠, ⁠pyprimemesh⁠, ⁠pyfluent⁠), Ansys dropped support for Python 3.10 and 3.11 in 2026 and now requires Python 3.12, 3.13, or 3.14. Meanwhile, Docling-MCP (⁠v3.5.0⁠), arxiv-mcp-server (⁠v0.8.2⁠), and PaperQA2 have full prebuilt wheel coverage on Python 3.12.  
 Therefore, Python 3.12 managed by ⁠uv⁠ is the standard interpreter across your system, isolated into two clean virtual environments under ⁠C:\\Research\_System\\envs\\⁠ so document-OCR dependencies (⁠torch⁠, ⁠docling⁠) never conflict with PyAnsys gRPC protobuf versions: \[1\]\[2\]\[3\]\[4\]\[5\]\[6\]\[7\]\[8\]\[9\]\[10\]\[11\]\[12\]\[13\]\[14\]\[15\]  
 14.3 Installing and Configuring Official MATLAB MCP and Codex ⁠config.toml⁠  
 MathWorks renamed ⁠matlab-mcp-core-server⁠ to ⁠matlab-mcp-server⁠ in ⁠v11.0⁠. If your desktop or laptop currently has only a ⁠.zip⁠ archive or an older pre-v11 binary, download the latest official Windows executable (⁠matlab-mcp-server-windows-x64.exe⁠) from ⁠https\://github.com/matlab/matlab-mcp-server/releases⁠:  
 Critical Windows Fix for Codex CLI (⁠WINDIR⁠ Environment Variable): As documented in MathWorks' official README (⁠issue \#32⁠), OpenAI Codex CLI on Windows does not forward the ⁠WINDIR⁠ environment variable by default, which is required to run MATLAB and Simulink. You must include ⁠env\_vars \= \["WINDIR"\]⁠ inside ⁠C:\\Users\\\<username\>\\.codex\\config.toml⁠:  
 14.4 Master Port Allocation and Service Binding Table  
 To guarantee zero port collisions and strict campus network security, every local service is bound to ⁠127.0.0.1⁠ (loopback) or the encrypted Tailscale interface (⁠100.x.y.z⁠), never to ⁠0.0.0.0⁠ on the public college Ethernet interface: \[1\]\[2\]\[3\]\[4\]\[5\]\[6\]\[7\]  
 Service Name  
 Default Port  
 Bind Address  
 Transport & Auth Mechanism  
 Notes & Conflict Resolution  
 Grafana Dashboard  
 3000  
 127.0.0.1  
 HTTP (Grafana Login)  
 Existing installation; queried by Streamlit HUD.  
 Prefect 3.9.1 Server  
 4200  
 127.0.0.1 & Tailscale 100.x.y.z  
 HTTP (PREFECT\_API\_AUTH\_STRING)  
 Authoritative scheduler; polled by Laptop worker over Tailscale.  
 n8n Notification Service  
 5678  
 127.0.0.1  
 HTTP (JWT / Basic Auth)  
 Set CREDENTIALS\_OVERWRITE\_ENDPOINT\_AUTH\_TOKEN per security advisory.  
 GROBID Academic PDF Server  
 8070  
 127.0.0.1  
 HTTP REST (/api/processFulltextDocument)  
 Run via Docker: docker run \-d \--name grobid \-p 127.0.0.1:8070:8070 lfoppiano/grobid:0.8.0.  
 Local Telegram Bot API  
 8081  
 127.0.0.1  
 HTTP 1.1 (--local flag)  
 Lifts Telegram download/upload limit to 2,000 MB.  
 Streamlit Unified Dashboard  
 8501  
 127.\[span\_1395\](start\_span)\[span\_1395\](end\_span)\[span\_1397\](start\_span)\[span\_1397\](end\_span)0.0.1 & Tailscale 100.x.y.z  
 HTTP over Tailscale WireGuard  
 Primary mobile entry point for Views 1, 2, and 3\.  
 Ollama Local Inference  
 11434  
 127.0.0.1  
 HTTP REST (/v1/chat/completions)  
 Set OLLAMA\_FLASH\_ATTENTION=1.  
 OpenClaw Gateway & Control UI  
 18789  
 127.0.0.1 (loopback)  
 HTTP (gateway.auth.password)  
 Run openclaw config set gateway.bind "loopback".  
 Star-Office-UI-Hermes Backend  
 19000  
 127.0.0.1 & Tailscale 100.x.y.z  
 HTTP (STAR\_OFFICE\_API\_TOKEN & strong ASSET\_DRAWER\_PASS)  
 Moved from 18791 to 19000 in March 2026 to avoid OpenClaw Browser Control clash.  
 OmniRoute AI Gateway  
 20128  
 127.0.0.1  
 HTTP (API\_KEY\_SECRET, JWT\_SECRET)  
 Unified LLM fallback proxy and token compressor.  
 Zotero Local API  
 23119  
 127.0.0.1  
 HTTP \+ Direct SQLite Read  
 Enabled in Zotero Settings → Advanced.  
 ANSYS DPF / Mechanical / Fluent gRPC  
 50052+  
 127.0.0.1  
 gRPC (wnua on Windows or mtls with ANSYS\_GRPC\_CERTIFICATES)  
 Ephemeral local ports managed per solver session.

14.5 Codex Implementation Strategy: How Codex Modifies Your Existing Environment Safely  
 To build the integration glue code without reinstalling working software or breaking your environment, use Codex CLI in ⁠workspace-write⁠ sandbox mode following this 4-step procedure:  
 15\. Security, Reliability, Licensing, and Monthly Cost Analysis (INR)  
 15.1 Unattended 24/7 Windows Reliability, Auto-Start, and Restic Backups  
 To survive unattended campus power blips or Windows Update reboots, register the four core background services—Prefect Server, Prefect Desktop Worker, OmniRoute, and Streamlit \+ Star-Office-UI-Hermes—using Windows Task Scheduler (⁠/SC ONSTART /RL HIGHEST⁠). Ensure that the launching user account has environment variables ⁠AWP\_ROOT252⁠ (or your installed ANSYS release variable), ⁠ANSYSLMD\_LICENSE\_FILE⁠, ⁠ANSYS\_DPF\_ACCEPT\_LA=Y⁠, and ⁠WINDIR⁠ defined at the Machine level so headless sessions locate solvers and licenses cleanly. A lightweight PowerShell scheduled task (⁠watchdog.ps1⁠, running every 5 minutes) checks ⁠/health⁠ and ⁠/ready⁠ endpoints on Prefect (⁠:4200⁠), Star-Office-UI (⁠:19000⁠), and OmniRoute (⁠:20128⁠), sending a direct Telegram API alert if any daemon fails to recover. \[1\]\[2\]  
 For disaster recovery, install Restic 0.19.1 (July 2026 release) via ⁠winget install \--exact \--id restic.restic \--scope Machine⁠ and add ⁠C:\\restic\\restic.exe⁠ to Windows Defender process exclusions so antivirus scanning does not bottleneck backup I/O. Schedule a nightly 02:30 AM Task Scheduler job with ⁠--use-fs-snapshot⁠ (which invokes the Windows Volume Shadow Copy Service \[VSS\] to safely snapshot open ⁠research\_registry.sqlite⁠ and ⁠zotero.sqlite⁠ databases without file-lock corruption): \[1\]\[2\]  
 15.2 Software Supply-Chain, Credential, and Licensing Compliance  
 Never place API keys or passwords inside ⁠SOUL.md⁠, ⁠AGENTS.md⁠, or Git-tracked files; store secrets in Windows Credential Manager or a restricted ⁠.env⁠ file excluded by ⁠.gitignore⁠. For ⁠Star-Office-UI⁠, note that while its code is MIT-licensed, its bundled pixel-art assets are restricted to non-commercial learning/demo use, which is compliant for academic university research. Similarly, ⁠gmsh⁠ (⁠v4.15.2⁠) is licensed under GPLv2+; invoking ⁠gmsh⁠ as a standalone mesh generator in your research pipeline is fully compliant, while all PyAnsys core libraries are MIT-licensed and PyAnsys MCP servers are Apache-2.0-licensed. \[1\]\[2\]  
 15.3 Hardware Resource Partitioning and Monthly Cost Estimates in Indian Rupees (INR ₹)  
 Detailed Monthly Operating Cost Breakdown in Indian Rupees (INR ₹, November 2026 Verified Pricing): \[1\]\[2\]  
 Assumptions: As of October/November 2026, OpenAI bills ChatGPT Plus in India at ₹1,999/month (GST inclusive) via UPI/cards. ANSYS Workbench/Mechanical/Fluent, MATLAB, campus Ethernet, and desktop electricity are provided at ₹0 marginal cost by your college/university (subject to institutional authorization). All open-source orchestration software (Prefect, LangGraph, Hermes, OpenClaw, OmniRoute, Ollama, Docling, GROBID, Zotero, Tailscale Personal, Restic) is ₹0 (Free & Open Source). \[1\]\[2\]  
 Cost Category  
 Tier 1: Local-First, Mostly Free Configuration (Recommended Start)  
 Tier 2: Hybrid Local / Cloud Configuration (Optimal 24/7 Productivity)  
 Tier 3: Higher-Capability Research Configuration (Heavy Literature & Cloud Burst)  
 1\. AI Subscriptions  
 ₹1,999 / mo (Your existing ChatGPT Plus subscription with Codex CLI access, GST incl.)  
 ₹1,999 / mo (Existing ChatGPT Plus subscription)  
 ₹3,998 / mo (ChatGPT Plus ₹1,999 \+ Claude Pro ₹1,999/mo \[or ₹1,658/mo billed annually at ₹19,900/yr\] or Google AI Pro at ₹1,950/mo)  
 2\. Metered API Credits & Cloud GPU Burst  
 ₹0 / mo (Uses OmniRoute's 150+ free-tier provider pools \[documented \~1.47B tokens/mo across 34 pool keys\] \+ 100% local Ollama qwen3:4b/8b/30b)  
 \~₹851 / mo (\~\$10 USD prepaid on OpenRouter / DeepSeek / Gemini Flash via OmniRoute for high-throughput PaperQA2 literature sweeps when Codex is rate-limited)  
 \~₹551 / mo (Prepaid API pool for PaperQA2 synthesis \+ optional Spheron/Modal on-demand GPU burst starting at \$0.48/hr for 32B/70B models)  
 3\. Infrastructure & Offsite Backup Storage  
 ₹0 / mo (Restic encrypted backups stored locally on your 932 GB HDD D:\\ \+ Personal Laptop drive over Tailscale)  
 ₹399 / mo (Offsite SFTP/S3 storage box sdrive-lite \[verified Oct 30, 2026 at ₹399/mo all fees incl.\] for 3-2-1 offsite Restic backups)  
 ₹1,599 / mo (sdrive-plus offsite storage box with 25 file versions and 30 storage snapshots, verified Oct 30, 2026 at ₹1,599/mo)  
 4\. Engineering Software Licenses (ANSYS & MATLAB)  
 ₹0 / mo (Existing University Campus License for ANSYS & MATLAB)  
 ₹0 / mo (Existing University Campus License)  
 ₹0 / mo (Existing University Campus License)  
 Total Monthly Cost (INR)  
 ₹1,999 / month (₹0 incremental above your current ChatGPT Plus plan)  
 ₹3,249 / month (\~₹1,250/mo incremental)  
 ₹6,148 / month (or ₹5,807/mo with annual Claude Pro)

16\. Scientific Verification, Validation, and Benchmark Evaluation  
 16.1 Epistemic Distinction: Cross-Verification vs. Experimental Validation  
 Your system enforces computational mechanics verification and validation standards inside ⁠vv\_engine.py⁠. First, Code & Calculation Verification (Mathematical Correctness) quantifies whether the numerical discretization solves the chosen governing differential equations accurately via Richardson Extrapolation and Grid Convergence Index () across three systematically refined meshes ( with refinement ratio ):  
  \[1\]\[2\]\[3\]

Second, Numerical Cross-Verification (Analytical vs. Numerical Agreement) compares the MATLAB analytical model (e.g., Mori–Tanaka effective modulus  or Lucas–Washburn meniscus position ) against the 3D ANSYS FEA or Fluent VOF prediction in the idealized regime. Agreement within ≤5.0% verifies that the boundary conditions, units, and constitutive inputs in ANSYS match the analytical theory—it does not prove physical validity. Third, Physical Experimental Validation (Model vs. Nature) compares the converged simulation prediction  against independent physical laboratory measurements  (such as Keller & Sottos 2006 single-capsule compression curves or Brown, Sottos & White 2002 TDCB fracture toughness recovery data), accounting for combined numerical, input-parameter, and experimental uncertainty .  
 16.2 Executed Analytical Baseline & Proposed End-to-End Benchmark (Tasks A–H)  
 In accordance with Part 15, we executed the analytical mathematical baseline and unit verification calculations for your microcapsule self-healing polymer composite (Tasks B, C, and the analytical baselines for Tasks D, E, and F) and specify the exact benchmark protocol and acceptance criteria for the local ANSYS/Prefect tasks (Tasks A, D, E, F, G, H) that will execute on your desktop. \[1\]\[2\]\[3\]\[4\]\[5\]\[6\]\[7\]\[8\]\[9\]\[10\]\[11\]\[12\]\[13\]\[14\]\[15\]\[16\]  
 Summary of Executed Calculations & Proposed Benchmark Protocol Across Tasks A–H  
 Benchmark Task  
 Status (Executed vs. Proposed Protocol)  
 Grounded Equations, Input Parameters & Executed Numerical Results  
 Quantitative V\&V Acceptance Criteria for Your Desktop Run  
 Task A: Retrieve & Critically Analyze 3 Microcapsule Papers  
 Executed Retrieval & Synthesis  
 Retrieved & analyzed: (1) White et al. (2001), Nature 409:794–797 (10.1038/35057232) — Eshelby–Mura crack-inclusion attraction vs. deflection, UF/DCPD \+ Grubbs' catalyst, up to 75% toughness recovery; (2) Brown, Sottos & White (2002), Exp. Mech. 42(4):372–379 (10.1177/001448502321548193) — EPON 828/DETA TDCB fracture testing, 180 µm diameter capsules, up to 90% healed toughness recovery, virgin toughness peaks near 15 wt% capsules; (3) Keller & Sottos (2006), Exp. Mech. 46:725–733 (10.1007/s11340-006-9659-3) & Rule, Sottos & White (2007), Polymer 48(12):3520–3529 (10.1016/j.polymer.2007.04.008) — UF shell modulus \~3.7 GPa, failure at 40–60% compression, and linear scaling of delivered liquid per unit crack area with V\_f \\cdot D\_{\\text{cap}}.  
 100% DOI resolution via openalex-mcp / refcheck; zero fabricated citations; exact page/figure provenance stored in extracted\_evidence.  
 Task B: Extract Traceable Mathematical Relationship & Verify Units  
 Executed  
 Extracted (1) Composite Sphere Assemblage / Mori–Tanaka effective capsule bulk & shear moduli (K\_{\\text{cap}}, G\_{\\text{cap}}) and (2) Rule et al. (2007) maximum fillable crack aperture h\_{\\max} \= V\_f \\p\[span\_1234\](start\_span)\[span\_1234\](end\_span)\[span\_1236\](start\_span)\[span\_1236\](end\_span)hi\_c D\_{\\text{cap}} where \\phi\_c \= \\left(\\frac{R \- t}{R}\\right)^3. Dimensional check: \[V\_f\]\[\\phi\_c\[span\_1228\](start\_span)\[span\_1228\](end\_span)\[span\_1231\](start\_span)\[span\_1231\](end\_span)\]\[D\_{\\text{cap}}\] \= \[1\]\[1\]\[\\text{m}\] \= \\text{m} (Verified). For 10% volume fraction, 180 µm diameter, and 0.18 µm shell thickness (\\phi\_c \= 0.9940), maximum fillable crack opening is 17.89 µm.  
 pint dimensional homogeneity check passes with zero DimensionalityError exceptions.  
 Task C: Implement Analytical Baseline  
 Executed  
 Using epoxy matrix Young's modulus 3.2 GPa (\\nu\_m \= 0.35 \\implies bulk modulus 3.556 GPa, shear modulus 1.185 GPa), UF shell Young's modulus 3.7 GPa (\\nu\_s \= 0.33 \\implies bulk modulus 3.627 GPa, shear modulus 1.391 GPa), and liquid DCPD core bulk modulus 1.45 GPa (G\_c \= 0\) at 10% volume fraction, 180 µm capsule diameter: • 0.18 µm shell (t/R \= 0.002): K\_{\\text{cap}} \= 1.458 GPa, G\_{\\text{cap}} \= 0.0044 GPa \\implies Composite Young's modulus \= 2.679 GPa (-16.3% vs. neat epoxy). • 1.80 µm shell (t/R \= 0.020): K\_{\\text{cap}} \= 1.529 GPa, G\_{\\text{cap}} \= 0.0448 GPa \\implies Composite Young's modulus \= 2.708 GPa. • 4.50 µm shell (t/R \= 0.050): K\_{\\text{cap}} \= 1.648 GPa, G\_{\\text{cap}} \= 0.1132 GPa \\implies Composite Young's modulus \= 2.756 GPa.  
 Dilute limit V\_f \= 0 returns 3.200 GPa; check\_matlab\_code reports 0 errors; run\_matlab\_test\_file passes all assertions.  
 Task D: Generate & Solve Structurally Equivalent ANSYS RVE  
 Proposed Local Execution Benchmark  
 3D cubic RVE of side length L\_{\\text{RVE}} \= D\_{\\text{cap}} \\left(\\frac{4\\pi}{3 V\_f}\\right)^{1/3} \= 624.4 µm with a centered core-shell microcapsule (outer radius 90 µm, shell thickness 1.80 µm), hydrostatic/compressible core elements (bulk modulus 1.45 GPa, G\_c \\to 0), UF shell elements, and bilinear CZM contact (TB,CZM) at the matrix–shell interface.  
 Converged static tension solve (solve\_status \== 0); periodic boundary conditions verified by opposite-face nodal displacement parity (\<10 nm).  
 Task E: Compare Analytical & FEA Predictions with Convergence  
 Proposed Local Execution Benchmark  
 Solve Task D on three meshes: Coarse (14 µm, \~35k nodes), Medium (10 µm, \~95k nodes), and Fine (7 µm, \~260k nodes; r \= 1.4). Extract homogenized E\_{\\text{FEA}} \= \\frac{\\bar{\\sigma}\_{xx}}{\\bar{\\varepsilon}\_{xx}} via PyDPF-Core and compare against our executed Mori–Tanaka baseline (2.708 GPa).  
 Verification: \\text{GCI}\_{\\text{fine}}^{21} ≤2.0%. Cross-Verification: Relative difference between E\_{\\text{FEA}} and 2.708 GPa ≤3.5%.  
 Task F: Execute Separate CFD Capillary-Flow Benchmark  
 Executed Analytical Baseline \+ Proposed Fluent Benchmark  
 Executed Lucas–Washburn Baseline: Planar microcrack of aperture 10 µm (\<17.89 µm max fillable aperture), length 5.0 mm, DCPD surface tension 0.033 N/m, wetting angle 20°, viscosity 0.75 mPa·s. Rate constant: k\_{\\text{LW}} \= \\sqrt{\\frac{h \\gamma \\cos 20^\\circ}{3 \\mu}} \= 11.740\\text{ mm/s}^{1/2} Time to fill a 5.0 mm crack: t\_{\\text{fill}} \= (5.0 / 11.740)^2 \= 0.1814 s. Proposed PyFluent VOF Benchmark: 2D planar channel (10 µm × 5 mm, 40 cells across height), transient laminar VOF with CSF surface tension, adaptive time-stepping (Co \\le 0.25).  
 Mass Conservation: Error \<0.0001. Cross-Verification: Meniscus position L\_{\\text{Fluent}}(t) agrees with 11.740\\sqrt{t} mm within ≤5.0% after the initial entry regime (t \> 0.01 s).  
 Task G: Recover from Simulated Agent or Worker Failure  
 Proposed Fault-Injection Benchmark  
 Fault 1: Force HTTP 429 in llm\_router.py mid-workflow → verify OmniRoute/LangGraph switches to local Ollama (qwen3:8b) within \<2 s with zero duplicate retries. Fault 2: Disconnect Laptop Wi-Fi during a MATLAB sweep → verify Prefect reroutes task to Desktop fallback worker within \<90 s.  
 Zero lost state; SQLite checkpoint resumes cleanly (\#9574); ongoing ANSYS solve unaffected.  
 Task H: Source-Cited Report & Mobile Dashboard Update  
 Proposed End-to-End Integration Check  
 Generate Markdown/PDF report summarizing Tasks A–F; verify View 1 (Star-Office-UI-Hermes), View 2 (JARVIS HUD), and View 3 (Provenance UI) on mobile phone over Tailscale.  
 100% of citations pass refcheck; every table/plot in View 3 links to its SQLite run\_id and PDF page.

17\. Phased Deployment Roadmap and Final Recommendations  
 17.1 Eight-Phase Implementation Roadmap  
 17.2 Final Summary Recommendations and Tools to Explicitly Avoid  
 Decision Dimension  
 Final Technical Recommendation  
 1\. Best Overall Architecture  
 Architecture F (94.1/100): Split-plane design pairing Prefect 3.9.1 (deterministic solver scheduling & hardware semaphores) with LangGraph 1.2.20 (stateful epistemic coordination), Hermes Agent / OpenClaw (mobile & skill gateway), and deterministic PyAnsys/MATLAB workers backed by a single SQLite WAL registry.  
 2\. Best Agent Orchestrator & Coordinator  
 Prefect 3.9.1 (https\://github.com/PrefectHQ/prefect) as the single authoritative execution scheduler, and LangGraph 1.2.20 (https\://github.com/langchain-ai/langgraph) as the single primary scientific agent coordinator.  
 3\. Best Research-Paper Intelligence System  
 PaperQA2 (https\://github.com/Future-House/paper-qa) \+ Docling-MCP (https\://github.com/docling-project/docling-mcp v3.5.0) \+ GROBID (https\://github.com/grobidOrg/grobid Docker on :8070) \+ Zotero MCP (https\://github.com/54yyyu/zotero-mcp with zotero-cli).  
 4\. Best MCP Servers  
 matlab/matlab-mcp-server (Official MathWorks), ansys/pymechanical-mcp (v0.3.0), ansys/pymapdl-m\[span\_1069\](start\_span)\[span\_1069\](end\_span)\[span\_1072\](start\_span)\[span\_1072\](end\_span)cp (v0.3.2), ansys/pyfluent-mcp (Official Ansys), 54yyyu/zotero-mcp, docling-project/docling-mcp (v3.5.0), ourresearch/openalex-mcp-server / reetp14/openalex-mcp, blazickjp/arxiv-mcp-server (v0.8.2), PrefectHQ/prefect-mcp-server, and github/github-mcp-server.  
 5\. Best Scientific Skills  
 K-Dense Science Superpowers (K-Dense-AI/science-superpowers), K-Dense Scientific Agents (K-Dense-AI/scientific-agents AGENTS.md), 7 curated K-Dense Scientific Agent Skills (Units & Measurement Uncertainty, Literature Review, Scientific Critical Thinking, Peer Review, Scientific Visualization, Scientific Writing, Statistical Analysis), MathWorks MATLAB Agentic Toolkit Skills (matlab/matlab-agentic-toolkit), zotero-cli skill, and the 15 custom microcapsule composite skills defined in Section 7.2.  
 6\. Best Additional Applications  
 Tailscale (encrypted NAT-traversing mesh VPN), Restic 0.19.1 (VSS-aware encrypted backups), GROBID Docker (TEI-XML citation/coordinate parser), and Local Telegram Bot API Server (tdlib/telegram-bot-api \--local for 2,000 MB file transfers).  
 7\. Best Dashboard Architecture  
 A single Streamlit mobile-responsive web app (:8501 over Tailscale) backed by research\_registry.sqlite, embedding Star-Office-UI-Hermes (joyparkray/Star-Office-UI-Hermes :19000) for View 1 (Pixel Lab), a Plotly/Grafana JARVIS HUD for View 2, and a Provenance & Approval Gate UI for View 3\.  
 8\. Best Local LLM Strategy (4 GB VRAM \+ 32 GB DDR5 RAM)  
 Route through OmniRoute (v3.8.53 on :20128). Use Codex CLI (ChatGPT Plus) as primary; upon HTTP 429 quota exhaustion, fall back to qwen3:4b and qwen3-vl:2b (fitting in 4 GB RTX A400 VRAM) when solvers are active, and qwen3:8b or qwen3-coder:30b (30B-A3B MoE) in DDR5 system RAM when ANSYS/MATLAB are idle (unloading models before solver launch).  
 9\. Best Desktop/Laptop Coordination Method  
 Tailscale Mesh VPN \+ Outbound-Only Prefect 3.9 Pull Worker on the laptop polling primary-laptop-queue, with automatic heartbeat failover to fallback-desktop-queue on the desktop when the laptop disconnects.  
 10\. Tools That Should Explicitly NOT Be Installed  
 1\. ruvnet/ruflo (Ruflo / Claude Flow): Failed SkillsLLM automated security scans with high-severity issues and spawns heavy coding swarms that exhaust quota and RAM. 2\. microsoft/autogen (Legacy AutoGen): Officially archived by Microsoft with no bug or security fixes. 3\. pydantic/mcp-run-python: Officially archived Jan 30, 2026; lacks memory caps and had open Windows sandbox bugs. 4\. modelcontextprotocol/servers-archived: Unmaintained reference servers (including legacy server-sqlite and server-postgres) that receive zero security patches. 5\. HarnessMD/munder-difflin & AgentOffice: Munder Difflin spawns multiple live CLI clones and shifts to a paid Pro plan (\$100–\$150/yr after Oct 24, 2026), while AgentOffice autonomously spawns "intern" agents in Ollama that waste your 4 GB VRAM. 6\. Local Self-Hosted Langfuse Docker Stack (langfuse/langfuse v4.1.0): Requires ClickHouse \+ PostgreSQL \+ Redis \+ S3/Blob storage containers that consume RAM needed by ANSYS Mechanical and Fluent. Use OmniRoute's built-in SQLite logs and your SQLite WAL registry instead.

1\. https\://pypi.org/project/prefect/ (prefect \- PyPI)  
 2\. https\://pypi.org/project/langgraph/ (langgraph · PyPI)  
 3\. https\://github.com/langchain-ai/langgraph/releases (Releases · langchain-ai/langgraph \- GitHub)  
 4\. https\://en.wikipedia.org/wiki/OpenClaw (OpenClaw \- Wikipedia)  
 5\. https\://github.com/openclaw/openclaw (GitHub \- openclaw/openclaw: The AI that really does things. Any OS)  
 6\. https\://github.com/nousresearch/hermes-agent (NousResearch/hermes-agent: The agent that grows with you \- GitHub)  
 7\. https\://github.com/ansys/pyfluent-mcp (PyFluent MCP server \- ansys \- GitHub)  
 8\. https\://github.com/ansys/pymechanical-mcp (pymechanical-mcp \- ansys \- GitHub)  
 9\. https\://github.com/matlab/matlab-mcp-server (GitHub \- matlab/matlab-mcp-server: Run MATLAB® using AI)  
 10\. https\://geekflare.com/open-source/langgraph/ (LangGraph Review: Self-Hosting, Licence and Alternatives \- Geekflare)  
 11\. https\://github.com/PrefectHQ/prefect?utm\_source=alphasignal\&utm\_campaign=2026-07-14\&lid=1AMMivjde3lv0nOFA (Prefect is a workflow orchestration framework for building resilient)  
 12\. https\://codexskills.dev/skills/ (All 872 Codex Skills, Searchable by Category)  
 13\. https\://www\.researchgate.net/publication/12094899\_Autonomic\_healing\_of\_polymer\_composites ((PDF) Autonomic healing of polymer composites \- ResearchGate)  
 14\. https\://ai-tldr.dev/tools/star-office-ui/ (Star Office UI: Pixel-Art Status Dashboard for AI Agents \- AI/TLDR)  
 15\. https\://github.com/modelcontextprotocol/servers?ref=examples.tely.ai (GitHub \- modelcontextprotocol/servers at examples.tely.ai)  
 16\. https\://www\.k-dense.ai/ (K-Dense \| AI Agents for Real Research)

