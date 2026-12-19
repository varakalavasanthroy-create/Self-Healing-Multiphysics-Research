# Detailed folder analysis

Prepared: 6 November 2026. Scope: the local folder C:\Users\Admin\Desktop\vasanth_25mem4r27, as observed during this review.

## What was actually reviewed

The original folder contains 49 files: 44 ZIP archives, three Windows shortcuts, one Windows folder configuration file and one executable. All 44 archive directories opened successfully and every contained file was indexed: 98,445 file entries, excluding directory-only entries. Original on-disk files total 1,384,683,880 bytes (1.385 GB / 1.290 GiB). Archive entries total 2,161,868,829 uncompressed bytes (2.162 GB / 2.013 GiB), before filesystem allocation overhead and dependency installation.

This is a detailed repository-level assessment, not a line-by-line audit of 98,445 files. Evidence includes all archive file paths/sizes, available root README/package/license material, repository structures, and selected implementation files for the Workbench bridge, remote filesystem server, Fluent validation and Databasement backup dispatch. Large root documents were initially capped at 22,000 characters in the JSON inventory. Source code, downloaded instructions and installation commands were treated as reference data; none were executed. No dependencies, models or servers were installed. No solver tests, builds, vulnerability audit, archive CRC certification or network freshness checks were performed. All version/deprecation statements below concern these local snapshots.

Generated companions: archive-inventory.json contains machine-readable archive evidence and root document excerpts; archive-file-index.csv lists every archive file and its size/classification; archive-summary.csv provides a compact archive table. This report and its build script are new review artifacts, excluded from the original 49-file count.

## Overall interpretation

This folder is a collection of upstream software snapshots and reference material for an AI-assisted engineering/research environment. It is not yet one integrated application. There is no shared launcher, root dependency manifest, unified configuration, or local project implementation connecting the separate archives. Installed applications elsewhere on this computer may exist, but were not comprehensively inventoried.

The likely architecture, inferred from the collection, is: agent host -> selected MCP server -> Python/MATLAB client -> licensed engineering application -> result processing -> visualization/dashboard. Prefect or n8n could coordinate jobs; MLflow could track parameters and results; NetBird could provide private connectivity; Apprise could deliver notifications; restic/Databasement could serve different backup needs. These are potential relationships, not existing verified integrations.

## Findings that affect practical use

1. OpenAlex-main.zip is only a one-file README index; it does not supply an OpenAlex dataset or API backend.
2. development/python3.exe identifies as Python Install Manager 26.4, not a Python interpreter. The python command resolves to a WindowsApps alias and failed to start in this review. This does not prove no Python runtime exists elsewhere.
3. The n8n root manifest requires Node >=24.0.0, while OmniRoute requires >=18.0.0 <24.0.0. No single Node version satisfies both snapshots.
4. The core Ansys collection mostly requires Python 3.12 or later, with Fluent/MAPDL upper bounds below 3.15. K-Dense repository tooling requires >=3.13. Separate virtual environments remain appropriate even where version ranges overlap.
5. Ansys Python clients and MCP wrappers do not include the licensed solver applications. MATLAB integrations likewise do not include MATLAB or its toolboxes.
6. The Workbench bridge has inconsistent default-version references: README v242 versus server mechanical revision 261. Configure versions explicitly. Its ACT socket handler executes received Python and its localhost default can be changed through an environment variable.
7. remote-fs-mcp enforces path restrictions for file APIs, but its general shell execution is not confined by those path checks. Root-directory settings must not be interpreted as OS-level shell isolation.
8. The local skills-main README says the catalog is deprecated. The MATLAB LLM add-on README says it will no longer receive new features. These are snapshot-documentation findings, not independently verified current service status.
9. Databasement includes a root .env and some archives include environment templates. This review did not dump credentials or establish that any secret is exposed. Presence of an .env alone is not evidence of a leak.
10. Source ZIP names ending main/master/develop/next do not pin a published release or record your future upstream updates. No common lockfile covers this collection.
11. The Fluent MCP README says 20 tools, while its displayed tool table enumerates 19 names. Runtime registration should resolve the actual surface before integration.

## Archive inventory

| Archive | Files | Compressed MiB | Expanded MiB |
|---|---:|---:|---:|
| apprise-master.zip | 639 | 4.51 | 13.66 |
| composio-mcp-plugin-master.zip | 19 | 0.02 | 0.02 |
| composio-next.zip | 3922 | 83.17 | 134.84 |
| databasement-main.zip | 988 | 2.45 | 6.16 |
| github-mcp-server-main.zip | 667 | 1.7 | 6.7 |
| hermes-official-plugins-main.zip | 719 | 9.58 | 13.95 |
| mcp-toolbox-main.zip | 2109 | 21.17 | 30.92 |
| mlflow-master.zip | 10369 | 259.22 | 370.26 |
| n8n-master.zip | 33264 | 77.69 | 222.91 |
| netbird-main.zip | 3474 | 11.08 | 31.2 |
| omniroute-main.zip | 2169 | 17.22 | 42.16 |
| OpenAlex-main.zip | 1 | 0 | 0 |
| pydpf-composites-main.zip | 267 | 7.49 | 22.71 |
| pyvista-main.zip | 6980 | 166 | 185.5 |
| restic-master.zip | 1399 | 23.57 | 26.25 |
| SALib-main.zip | 190 | 1.13 | 3.46 |
| streamlit-develop.zip | 10236 | 122.45 | 150.37 |
| ansys mcp\ansys-workbench-mcp-main.zip | 22 | 0.04 | 0.09 |
| ansys mcp\gmsh-git-Windows64.zip | 421 | 39.71 | 101.65 |
| ansys mcp\pyansys-geometry-main.zip | 583 | 22.91 | 47.99 |
| ansys mcp\pyansys-workflows-main.zip | 97 | 5.65 | 6.07 |
| ansys mcp\pydpf-core-main.zip | 1567 | 32.43 | 86.81 |
| ansys mcp\pydpf-post-main.zip | 188 | 1.54 | 4.4 |
| ansys mcp\pyfluent-main.zip | 700 | 15.91 | 20.26 |
| ansys mcp\pyfluent-mcp-main.zip | 142 | 1.09 | 1.92 |
| ansys mcp\pyfluent-visualization-main.zip | 96 | 1.13 | 1.58 |
| ansys mcp\pymapdl-main.zip | 1834 | 27.63 | 50.19 |
| ansys mcp\pymechanical-main.zip | 249 | 1.18 | 2.17 |
| ansys mcp\pymechanical-mcp-main.zip | 110 | 0.95 | 1.5 |
| ansys mcp\pyoptislang-main.zip | 260 | 3.62 | 5.64 |
| ansys mcp\pyprimemesh-main.zip | 467 | 26.29 | 29.96 |
| ansys mcp\pyworkbench-main.zip | 175 | 0.1 | 0.19 |
| files\fs-mcp-rs-main.zip | 166 | 2.02 | 2.95 |
| files\llama.cpp-workbench-main.zip | 15 | 0.01 | 0.02 |
| files\remote-fs-mcp-main.zip | 21 | 0.17 | 0.53 |
| files\servers-main.zip | 390 | 1.49 | 4.55 |
| matlab files\llms-with-matlab-main.zip | 199 | 23.05 | 23.61 |
| matlab files\matlab-agentic-toolkit-main.zip | 1433 | 4.29 | 9.77 |
| matlab files\matlab-mcp-server-main.zip | 2053 | 1.96 | 4.74 |
| prefect\prefect-main.zip | 5513 | 41.82 | 85.49 |
| scienrific agent skills\AI-Research-SKILLs-main.zip | 529 | 17.85 | 23.45 |
| scienrific agent skills\science-skills-main.zip | 240 | 2.03 | 3.25 |
| scienrific agent skills\scientific-agent-skills-main.zip | 2780 | 235.07 | 277.44 |
| scienrific agent skills\skills-main.zip | 783 | 1.86 | 4.38 |

## Detailed assessment of every archive

### apprise-master.zip

**Purpose:** Notification delivery library and command-line tool. It normalizes many notification services behind one API and service-URL format.

**Implementation and structure:** Python; manifest requires >=3.9. Main implementation: apprise/; tests/: 268 entries.

**How it fits / constraints:** Useful for simulation completion/failure notifications. Delivery still needs destination credentials and configuration; this is not a workflow scheduler.

**Measured contents:** 639 files; 4.51 MiB compressed; 13.66 MiB expanded.

**Largest top-level groups by file count:** apprise (321); tests (268); .github (13); packaging (10); bin (5); .vscode (2); .codecov.yml (1). Counts reflect entries, including assets, rather than source lines.

**Common extensions:** .py (528); .po (20); .png (19); .md (12); .yml (8); .txt (4); .sh (4).

**Root evidence captured:** apprise-master/LICENSE; apprise-master/README.md; apprise-master/pyproject.toml

### composio-mcp-plugin-master.zip

**Purpose:** Small Cursor-oriented integration package for the hosted Composio MCP service, rather than a self-contained app-integration backend.

**Implementation and structure:** mcp.json registers the remote service; skills/ contains workflow instructions; tests/ contains validation material.

**How it fits / constraints:** Overlaps with the Composio SDK archive but serves a different purpose: client integration versus application development. Downloading it does not connect any accounts.

**Measured contents:** 19 files; 0.02 MiB compressed; 0.02 MiB expanded.

**Largest top-level groups by file count:** tests (9); skills (2); .cursor-plugin (1); .github (1); .gitignore (1); LICENSE (1); logo.svg (1). Counts reflect entries, including assets, rather than source lines.

**Common extensions:** .py (9); .md (3); [no extension] (2); .json (2); .gitignore (1); .svg (1); .yml (1).

**Root evidence captured:** composio-mcp-plugin-master/LICENSE; composio-mcp-plugin-master/README.md

### composio-next.zip

**Purpose:** Composio SDK monorepo for authenticated application tools, per-user sessions, triggers and provider adapters.

**Implementation and structure:** ts/ contains TypeScript SDK, CLI and adapters; python/ contains Python SDK and providers; docs/ is extensive.

**How it fits / constraints:** Useful for integrating external apps into a custom agent. Requires service authentication and connected accounts. The branch label next is a snapshot label, not a reproducible release identifier.

**Measured contents:** 3922 files; 83.17 MiB compressed; 134.84 MiB expanded.

**Largest top-level groups by file count:** ts (1969); docs (1378); python (314); test (75); .github (64); .agents (50); harness (14). Counts reflect entries, including assets, rather than source lines.

**Common extensions:** .ts (1607); .md (604); .mdx (427); .json (263); .py (252); .tsx (155); .svg (99).

**Root evidence captured:** composio-next/LICENSE; composio-next/README.md; composio-next/package.json; composio-next/pyproject.toml

### databasement-main.zip

**Purpose:** Laravel/Livewire database backup and restore management application. This classification is supported by backup/restore actions, models and routes, not just its filename.

**Implementation and structure:** composer.json requires PHP ^8.5 and Laravel ^13.0. app/, database/, resources/, config/, routes/, tests/, docker/ and helm/ form a full web application.

**How it fits / constraints:** The sampled TriggerBackupAction validates backup availability and database scope, creates snapshots, dispatches discovery for agent-backed servers, then dispatches backup work. A root .env is present; its presence alone does not establish leaked secrets. The Composer description still describes a starter kit, so it is less informative than the implementation.

**Measured contents:** 988 files; 2.45 MiB compressed; 6.16 MiB expanded.

**Largest top-level groups by file count:** app (378); tests (218); resources (138); database (75); docs (49); helm (24); config (23). Counts reflect entries, including assets, rather than source lines.

**Common extensions:** .php (829); .md (33); .yaml (17); .json (17); .gitignore (14); [no extension] (11); .yml (9).

**Root evidence captured:** databasement-main/LICENSE; databasement-main/package.json

### github-mcp-server-main.zip

**Purpose:** GitHub MCP server for repository, issue, pull-request, workflow and related platform operations.

**Implementation and structure:** Go server: cmd/, internal/, pkg/; accompanying docs/, agent-plugin/ and ui/. Local go.mod declares Go 1.27.3.

**How it fits / constraints:** Requires appropriate GitHub authentication for private resources and mutations. Source presence does not establish that a server is configured or running.

**Measured contents:** 667 files; 1.7 MiB compressed; 6.7 MiB expanded.

**Largest top-level groups by file count:** pkg (473); third-party (37); internal (30); docs (30); .github (26); ui (22); script (14). Counts reflect entries, including assets, rather than source lines.

**Common extensions:** .go (302); .snap (143); .png (64); [no extension] (49); .md (49); .yml (16); .json (9).

**Root evidence captured:** github-mcp-server-main/LICENSE; github-mcp-server-main/README.md; github-mcp-server-main/go.mod

### hermes-official-plugins-main.zip

**Purpose:** Collection of Hermes Agent integrations and extensions, including security, media, memory, delegation and application tools.

**Implementation and structure:** Independent plugin directories include hermes-security/, agent-importers/, homeassistant/, spotify/ and others.

**How it fits / constraints:** This is a plugin collection, not the Hermes Agent core. Plugin-specific dependencies and credentials differ. Installing the entire collection is not necessary to use a selected integration.

**Measured contents:** 719 files; 9.58 MiB compressed; 13.95 MiB expanded.

**Largest top-level groups by file count:** hermes-security (251); claude-subscription-directsdk (55); meshy (51); elevenlabs-music (34); elevenlabs-sound-effects (33); touchdesigner (27); agent-importers (26). Counts reflect entries, including assets, rather than source lines.

**Common extensions:** .py (378); .md (103); .json (61); [no extension] (25); .jpg (22); .ts (18); .gitignore (17).

**Root evidence captured:** hermes-official-plugins-main/LICENSE; hermes-official-plugins-main/README.md

### mcp-toolbox-main.zip

**Purpose:** MCP Toolbox for Databases: database-facing MCP server and framework for defined query tools.

**Implementation and structure:** Go project with internal/ implementation, cmd/ entry points, docs/, tests/, npm/ and pypi/ distribution support. go.mod declares Go 1.27.3.

**How it fits / constraints:** Distinct from Databasement: provides database tools to agents rather than a backup-management UI. Actual use needs a database, connection settings, permissions and tool configuration.

**Measured contents:** 2109 files; 21.17 MiB compressed; 30.92 MiB expanded.

**Largest top-level groups by file count:** internal (994); docs (769); tests (104); .hugo (52); .github (36); .ci (31); npm (24). Counts reflect entries, including assets, rather than source lines.

**Common extensions:** .go (1067); .md (715); .yaml (81); .png (40); .json (36); .js (27); .html (24).

**Root evidence captured:** mcp-toolbox-main/LICENSE; mcp-toolbox-main/README.md; mcp-toolbox-main/go.mod

### mlflow-master.zip

**Purpose:** MLflow platform source for experiment tracking, model lifecycle and agent/LLM tracing and evaluation.

**Implementation and structure:** Python manifest requires >=3.11. mlflow/ is the primary implementation; tests/, docs/, examples/, libs/ and charts/ support development and deployment.

**How it fits / constraints:** Can record simulation/optimization parameters, metrics and artifacts as well as ML work. A source checkout is much larger than a basic installed client; it does not automatically collect results from other archives.

**Measured contents:** 10369 files; 259.22 MiB compressed; 370.26 MiB expanded.

**Largest top-level groups by file count:** mlflow (6718); tests (1341); docs (1147); examples (376); libs (280); dev (219); .github (133). Counts reflect entries, including assets, rather than source lines.

**Common extensions:** .py (2919); .tsx (2298); .ts (1860); .map (824); .png (508); .mdx (334); .json (191).

**Root evidence captured:** mlflow-master/LICENSE.txt; mlflow-master/README.md; mlflow-master/pyproject.toml

### n8n-master.zip

**Purpose:** Visual workflow and AI-agent automation platform source monorepo.

**Implementation and structure:** packages/ contains 32,301 files. Root package.json requires Node >=24.0.0. Includes Docker material, scripts, docs and extensive package-level implementation.

**How it fits / constraints:** Suitable for event-driven app integrations. Its Node requirement conflicts with the OmniRoute snapshot if both use the same Node interpreter. Use independent runtimes or containers. License and edition capabilities must be read from this snapshot before redistribution decisions.

**Measured contents:** 33264 files; 77.69 MiB compressed; 222.91 MiB expanded.

**Largest top-level groups by file count:** packages (32301); docs (358); .github (235); .agents (106); scripts (102); .claude (37); patches (27). Counts reflect entries, including assets, rather than source lines.

**Common extensions:** .ts (24126); .json (3892); .vue (1531); .svg (1171); .md (817); .yml (364); .mjs (344).

**Root evidence captured:** n8n-master/LICENSE.md; n8n-master/LICENSE_EE.md; n8n-master/README.md; n8n-master/package.json

### netbird-main.zip

**Purpose:** WireGuard-based private-network and access-control platform source.

**Implementation and structure:** Go components include client/, management/, proxy/, relay/, shared/ and encryption/; go.mod declares Go 1.26.0.

**How it fits / constraints:** Could connect a workstation to a remote solver host. It does not replace MCP/application authentication and does not supply solver licensing or job orchestration.

**Measured contents:** 3474 files; 11.08 MiB compressed; 31.2 MiB expanded.

**Largest top-level groups by file count:** client (1550); management (910); proxy (271); shared (270); util (54); e2e (51); relay (44). Counts reflect entries, including assets, rather than source lines.

**Common extensions:** .go (2744); .json (185); .tsx (103); .png (60); .yml (48); .md (42); .sh (39).

**Root evidence captured:** netbird-main/LICENSE; netbird-main/README.md; netbird-main/go.mod

### omniroute-main.zip

**Purpose:** AI gateway/proxy with provider routing and fallback, plus desktop and MCP-related components.

**Implementation and structure:** TypeScript/JavaScript application: src/, open-sse/, electron/, public/, docs/ and tests/. Root package.json requires Node >=18.0.0 <24.0.0.

**How it fits / constraints:** Model-provider access, quotas and credentials remain external dependencies. README availability/cost claims were not independently verified. Needs a separate Node runtime from this n8n snapshot.

**Measured contents:** 2169 files; 17.22 MiB compressed; 42.16 MiB expanded.

**Largest top-level groups by file count:** src (763); docs (699); tests (326); open-sse (179); public (92); scripts (37); .github (13). Counts reflect entries, including assets, rather than source lines.

**Common extensions:** .ts (688); .md (678); .mjs (339); .tsx (217); .png (76); .json (44); .txt (33).

**Root evidence captured:** omniroute-main/LICENSE; omniroute-main/README.md; omniroute-main/package.json

### OpenAlex-main.zip

**Purpose:** A repository-directory README for OpenAlex. The archive contains exactly one file.

**Implementation and structure:** No local API server, dataset, package manifest, executable implementation or tutorials are included.

**How it fits / constraints:** Not a failed ZIP merely because it is 888 bytes: it opens and its one README links to the actual OpenAlex repositories. You would need additional code or API access for literature analysis.

**Measured contents:** 1 files; 0 MiB compressed; 0 MiB expanded.

**Largest top-level groups by file count:** README.md (1). Counts reflect entries, including assets, rather than source lines.

**Common extensions:** .md (1).

**Root evidence captured:** OpenAlex-main/README.md

### pydpf-composites-main.zip

**Purpose:** Composite-structure post-processing built on Ansys DPF.

**Implementation and structure:** Package name ansys-dpf-composites; src/, tests/, examples/ and doc/.

**How it fits / constraints:** Adds composite-specific interpretation and results workflows. It complements DPF Core/Post and needs compatible DPF services and relevant result/model inputs; it is not a composite solver.

**Measured contents:** 267 files; 7.49 MiB compressed; 22.71 MiB expanded.

**Largest top-level groups by file count:** tests (137); src (55); doc (30); examples (21); .github (7); .ci (1); SECURITY.md (1). Counts reflect entries, including assets, rather than source lines.

**Common extensions:** .py (111); .rst (39); .h5 (18); .txt (17); .xml (10); [no extension] (8); .mapping (8).

**Root evidence captured:** pydpf-composites-main/LICENSE; pydpf-composites-main/README.rst; pydpf-composites-main/pyproject.toml

### pyvista-main.zip

**Purpose:** Python mesh-analysis and 3D visualization library using VTK-backed data structures.

**Implementation and structure:** pyvista/ is the library; examples/ and doc/ explain workflows. tests/ has 6,231 entries, including test assets.

**How it fits / constraints:** Useful for geometry, mesh and result visualization. Its 174 MB compressed size is not equivalent to application-code size; test resources contribute heavily. Visualization does not validate the physical correctness of a simulation.

**Measured contents:** 6980 files; 166 MiB compressed; 185.5 MiB expanded.

**Largest top-level groups by file count:** tests (6231); doc (218); pyvista (211); examples (204); .github (43); benchmarks (14); .claude (8). Counts reflect entries, including assets, rather than source lines.

**Common extensions:** .jpg (4934); .png (887); .py (824); .rst (105); .yml (70); .gif (29); .md (18).

**Root evidence captured:** pyvista-main/LICENSE; pyvista-main/README.md; pyvista-main/README.rst; pyvista-main/pyproject.toml

### restic-master.zip

**Purpose:** Cross-platform backup program source with encrypted repositories and multiple storage backends.

**Implementation and structure:** Go implementation in cmd/ and internal/; doc/, helpers/, docker/ and large changelog/ collection.

**How it fits / constraints:** Useful for backing up engineering projects and outputs. Separate from database-consistent backup orchestration: copying live database files is not automatically a valid database backup. A restore exercise is needed to establish recoverability.

**Measured contents:** 1399 files; 23.57 MiB compressed; 26.25 MiB expanded.

**Largest top-level groups by file count:** changelog (644); internal (530); cmd (100); doc (89); .github (9); docker (5); helpers (4). Counts reflect entries, including assets, rather than source lines.

**Common extensions:** [no extension] (700); .go (559); .1 (37); .rst (23); .gz (19); .png (16); .md (8).

**Root evidence captured:** restic-master/LICENSE; restic-master/README.md; restic-master/go.mod

### SALib-main.zip

**Purpose:** Sensitivity-analysis library with sampling and analysis methods such as Sobol, Morris, FAST and others.

**Implementation and structure:** src/SALib/ implements methods; examples/, tests/ and docs/ provide usage and verification material.

**How it fits / constraints:** Can generate parameter sets, accept outputs from an Ansys/MATLAB workflow, then rank input influence. It does not run the engineering solver and is not interchangeable with a general optimization engine.

**Measured contents:** 190 files; 1.13 MiB compressed; 3.46 MiB expanded.

**Largest top-level groups by file count:** src (61); examples (40); tests (38); docs (24); .github (4); paper (3); README.rst (1). Counts reflect entries, including assets, rather than source lines.

**Common extensions:** .py (110); .rst (14); .bat (12); .sh (11); .md (10); .yml (6); .txt (6).

**Root evidence captured:** SALib-main/LICENSE.md; SALib-main/README-advanced.md; SALib-main/README.rst; SALib-main/pyproject.toml

### streamlit-develop.zip

**Purpose:** Streamlit framework development repository for turning Python scripts into interactive web applications.

**Implementation and structure:** lib/ contains Python package material; frontend/ contains browser UI; proto/ supports communication; e2e_playwright/ has 7,915 entries.

**How it fits / constraints:** Useful as a simulation dashboard frontend. This is the framework source rather than a ready-made dashboard for your data. Browser regression assets explain much of the repository bulk; a normal application usually does not need the full framework checkout.

**Measured contents:** 10236 files; 122.45 MiB compressed; 150.37 MiB expanded.

**Largest top-level groups by file count:** e2e_playwright (7915); frontend (1138); lib (817); proto (94); specs (75); .github (63); .claude (41). Counts reflect entries, including assets, rather than source lines.

**Common extensions:** .png (7365); .py (1304); .ts (634); .tsx (411); .md (177); .proto (91); .yml (58).

**Root evidence captured:** streamlit-develop/LICENSE; streamlit-develop/README.md; streamlit-develop/pyproject.toml

### ansys mcp\ansys-workbench-mcp-main.zip

**Purpose:** Small Workbench MCP bridge with journal launching and Mechanical ACT integration through file queues and a socket bridge.

**Implementation and structure:** server.py registers 18 MCP tools; tools/ wraps detection, jobs, queues and sockets; journals/ automates Workbench; workbench_plugin/ runs inside Mechanical. Python >=3.10.

**How it fits / constraints:** README defaults refer to v242, while mechanical_run_script_tool defaults revision to 261: explicit version configuration deserves attention. The socket bridge defaults to 127.0.0.1:9885 but HOST is environment-configurable. Its execution function uses exec(code, namespace, namespace). Setup also changes ACT and client configuration. GUI queue/socket operation needs Mechanical open; these are meaningful constraints on unattended use.

**Measured contents:** 22 files; 0.04 MiB compressed; 0.09 MiB expanded.

**Largest top-level groups by file count:** journals (5); tools (4); workbench_plugin (4); .env.example (1); .gitignore (1); examples (1); install_mcp_config.py (1). Counts reflect entries, including assets, rather than source lines.

**Common extensions:** .py (14); .md (2); .toml (2); .example (1); .gitignore (1); .ps1 (1); .xml (1).

**Root evidence captured:** ansys-workbench-mcp-main/README.md; ansys-workbench-mcp-main/README.zh-CN.md; ansys-workbench-mcp-main/pyproject.toml

### ansys mcp\gmsh-git-Windows64.zip

**Purpose:** Windows Gmsh binary distribution for finite-element meshing, with tutorials and examples.

**Implementation and structure:** Contains gmsh.exe, onelab.py, tutorials/, examples/, images/, README.txt and license material. Unlike most archives here, this includes a native application binary.

**How it fits / constraints:** Useful for independent mesh generation and geometry exploration. Native Ansys mesh interoperability depends on exported/imported formats. README states GNU GPL distribution; no binary was executed or independently authenticated.

**Measured contents:** 421 files; 39.71 MiB compressed; 101.65 MiB expanded.

**Largest top-level groups by file count:** examples (238); tutorials (146); images (31); CHANGELOG.txt (1); CREDITS.txt (1); gmsh.exe (1); LICENSE.txt (1). Counts reflect entries, including assets, rather than source lines.

**Common extensions:** .py (124); .geo (99); .cpp (50); .jl (36); .png (32); .f90 (21); .txt (14).

**Root evidence captured:** gmsh-git-Windows64/LICENSE.txt; gmsh-git-Windows64/README.txt

### ansys mcp\pyansys-geometry-main.zip

**Purpose:** Python client for Ansys Geometry services.

**Implementation and structure:** Package ansys-geometry-core; Python >=3.12,<4; src/ansys/geometry/core/ contains service wrappers and modeling APIs.

**How it fits / constraints:** Can create or modify geometry in an engineering pipeline. Needs a compatible geometry backend/service; the Python client is not the service installation.

**Measured contents:** 583 files; 22.91 MiB compressed; 47.99 MiB expanded.

**Largest top-level groups by file count:** src (217); tests (185); doc (133); .github (23); docker (8); .codacy.yml (1); SECURITY.md (1). Counts reflect entries, including assets, rather than source lines.

**Common extensions:** .py (263); .scdocx (55); .png (52); .mystnb (37); .rst (26); .md (21); .yml (16).

**Root evidence captured:** pyansys-geometry-main/LICENSE; pyansys-geometry-main/README.rst; pyansys-geometry-main/pyproject.toml

### ansys mcp\pyansys-workflows-main.zip

**Purpose:** Collection of multi-product PyAnsys workflow examples and supporting assets.

**Implementation and structure:** The README includes integrated optics/ion-trap examples and Ansys 2024 R1/R2 environment references.

**How it fits / constraints:** Best treated as reference workflows with example-specific requirements. It is not a universal scheduler or a replacement for the separate PyAnsys libraries.

**Measured contents:** 97 files; 5.65 MiB compressed; 6.07 MiB expanded.

**Largest top-level groups by file count:** doc (15); .github (14); q3d-lumerical (9); maxwell2d-lumerical (9); geometry-mesh-fluent (8); geometry-mechanical-dpf (7); geometry-mesh (7). Counts reflect entries, including assets, rather than source lines.

**Common extensions:** .txt (21); .py (16); .yml (13); .rst (11); .gitignore (7); .md (7); .lsf (6).

**Root evidence captured:** pyansys-workflows-main/LICENSE; pyansys-workflows-main/README.md; pyansys-workflows-main/pyproject.toml

### ansys mcp\pydpf-core-main.zip

**Purpose:** Low-level Python access to Ansys Data Processing Framework.

**Implementation and structure:** Package ansys-dpf-core; Python >=3.10,<4; operator, field, mesh and result-processing APIs in src/ansys/dpf/core/.

**How it fits / constraints:** Foundation for custom result pipelines. README distinguishes compatible DPF/Ansys versions and older client versions; client/server compatibility matters. Needs DPF availability, either compatible Ansys or a suitable standalone server.

**Measured contents:** 1567 files; 32.43 MiB compressed; 86.81 MiB expanded.

**Largest top-level groups by file count:** src (1159); doc (261); tests (102); .github (26); .ci (3); SECURITY.md (1); README.md (1). Counts reflect entries, including assets, rather than source lines.

**Common extensions:** .py (1359); .rst (64); .png (45); .yml (23); .txt (22); .md (8); [no extension] (6).

**Root evidence captured:** pydpf-core-main/LICENSE; pydpf-core-main/README.md; pydpf-core-main/pyproject.toml

### ansys mcp\pydpf-post-main.zip

**Purpose:** Higher-level result extraction and post-processing interface over DPF.

**Implementation and structure:** Package ansys-dpf-post; Python >=3.10,<4.0; src/ansys/dpf/post/ includes result/dataframe and connectivity abstractions.

**How it fits / constraints:** Prefer its higher-level concepts when they cover a result task; use Core for lower-level operators. Both depend on DPF infrastructure and correct result files.

**Measured contents:** 188 files; 1.54 MiB compressed; 4.4 MiB expanded.

**Largest top-level groups by file count:** src (53); examples (40); doc (33); tests (29); .github (14); requirements (4); SECURITY.md (1). Counts reflect entries, including assets, rather than source lines.

**Common extensions:** .py (117); .rst (22); .yml (15); .txt (13); .md (5); .png (5); [no extension] (3).

**Root evidence captured:** pydpf-post-main/LICENSE; pydpf-post-main/README.md; pydpf-post-main/pyproject.toml

### ansys mcp\pyfluent-main.zip

**Purpose:** Python client for Ansys Fluent session control, settings, meshing and solver automation.

**Implementation and structure:** Package ansys-fluent-core; Python >=3.12,<3.15. src/ansys/fluent/core/ includes gRPC services and API infrastructure.

**How it fits / constraints:** The solver remains an external licensed application. README says Fluent before 2024 R2 was supported by PyFluent 0.37 and earlier, so installing the newest snapshot against an older solver is not a safe assumption.

**Measured contents:** 700 files; 15.91 MiB compressed; 20.26 MiB expanded.

**Largest top-level groups by file count:** doc (249); src (208); tests (96); docker (55); .github (30); examples (27); devel (7). Counts reflect entries, including assets, rather than source lines.

**Common extensions:** .py (342); .png (134); .rst (57); .txt (54); .md (41); .yml (28); [no extension] (15).

**Root evidence captured:** pyfluent-main/LICENSE; pyfluent-main/README.rst; pyfluent-main/pyproject.toml

### ansys mcp\pyfluent-mcp-main.zip

**Purpose:** MCP interface to Fluent through PyFluent, with session, API discovery, code execution, reporting and mesh inspection tools.

**Implementation and structure:** Package ansys-fluent-mcp; Python >=3.12,<4; depends on ansys-common-mcp and PyFluent. common/ handles validation/configuration; solve/ contains backend and tool infrastructure.

**How it fits / constraints:** The README claims 20 tools, but its displayed tool table lists 19 names; treat the exact runtime surface as something to verify. Sampled validation.py parses AST and enforces forbidden calls/import/attribute rules; these are static controls, not proof of complete process isolation. Solver-dependent tools still need Fluent; some discovery/validation operations can run offline.

**Measured contents:** 142 files; 1.09 MiB compressed; 1.92 MiB expanded.

**Largest top-level groups by file count:** src (51); tests (35); doc (35); .github (6); scripts (2); SECURITY.md (1); README.md (1). Counts reflect entries, including assets, rather than source lines.

**Common extensions:** .py (86); .rst (19); .md (9); .yml (6); [no extension] (4); .png (2); .toml (2).

**Root evidence captured:** pyfluent-mcp-main/LICENSE; pyfluent-mcp-main/README.md; pyfluent-mcp-main/pyproject.toml

### ansys mcp\pyfluent-visualization-main.zip

**Purpose:** Visualization layer for Fluent results using Python plotting/3D infrastructure.

**Implementation and structure:** Package ansys-fluent-visualization; Poetry Python constraint >=3.10,<3.15; source under ansys/fluent/interface/ and associated visualization components.

**How it fits / constraints:** Adds result presentation to Fluent automation. It complements rather than replaces the PyFluent solver client. Rendering and VTK compatibility should be checked in the intended desktop/headless environment.

**Measured contents:** 96 files; 1.13 MiB compressed; 1.58 MiB expanded.

**Largest top-level groups by file count:** src (35); doc (24); examples (7); .github (5); .ci (4); tests (4); requirements (3). Counts reflect entries, including assets, rather than source lines.

**Common extensions:** .py (47); .txt (7); .rst (7); .png (6); .yml (6); .md (5); [no extension] (4).

**Root evidence captured:** pyfluent-visualization-main/LICENSE; pyfluent-visualization-main/README.rst; pyfluent-visualization-main/pyproject.toml

### ansys mcp\pymapdl-main.zip

**Purpose:** Python client for Mechanical APDL, with command wrappers and solver-control infrastructure.

**Implementation and structure:** Package ansys-mapdl-core; Python >=3.12,<3.15. Large command-wrapper hierarchy under src/ansys/mapdl/core/_commands/.

**How it fits / constraints:** Useful for scriptable structural/thermal analyses using MAPDL. This is a different control surface from the Mechanical GUI object model; choose according to existing models and workflows. Requires solver access.

**Measured contents:** 1834 files; 27.63 MiB compressed; 50.19 MiB expanded.

**Largest top-level groups by file count:** src (791); doc (594); tests (297); examples (45); .github (44); .devcontainer (19); .ci (13). Counts reflect entries, including assets, rather than source lines.

**Common extensions:** .dat (538); .py (375); .png (314); .rst (214); .md (161); .svg (74); .yml (32).

**Root evidence captured:** pymapdl-main/LICENSE; pymapdl-main/README.md; pymapdl-main/pyproject.toml

### ansys mcp\pymechanical-main.zip

**Purpose:** Python automation and embedding client for Ansys Mechanical.

**Implementation and structure:** Package ansys-mechanical-core; Python >=3.12,<4.0. Source includes embedding/, launch/connect and .NET-related integration.

**How it fits / constraints:** README specifies licensed Mechanical 2024 R2 or later. It is the client layer used by the Mechanical MCP package; downloading both does not create two installed solver copies.

**Measured contents:** 249 files; 1.18 MiB compressed; 2.17 MiB expanded.

**Largest top-level groups by file count:** doc (76); src (55); tests (44); .github (30); docker (12); examples (10); .devcontainer (8). Counts reflect entries, including assets, rather than source lines.

**Common extensions:** .py (102); .rst (50); .yml (28); .md (17); [no extension] (10); .json (6); .txt (5).

**Root evidence captured:** pymechanical-main/LICENSE; pymechanical-main/README.rst; pymechanical-main/pyproject.toml

### ansys mcp\pymechanical-mcp-main.zip

**Purpose:** MCP server exposing Mechanical lifecycle, project/files, scripting, solving, object discovery and visualization operations.

**Implementation and structure:** Package ansys-mechanical-mcp; Python >=3.12,<4. Core files include server.py, tools.py, toolsets.py, contexts.py and introspection.py. README lists 28 tools.

**How it fits / constraints:** This offers a PyMechanical-based route distinct from the small Workbench ACT bridge. Supports local STDIO or configured HTTP; remote deployment needs appropriate transport/authentication infrastructure. README documents a diagnostic tool rename, demonstrating snapshot-sensitive client compatibility.

**Measured contents:** 110 files; 0.95 MiB compressed; 1.5 MiB expanded.

**Largest top-level groups by file count:** doc (42); tests (21); src (13); .github (10); examples (8); docker (4); CHANGELOG.md (1). Counts reflect entries, including assets, rather than source lines.

**Common extensions:** .py (35); .rst (21); .md (14); .yml (11); .png (8); [no extension] (5); .step (3).

**Root evidence captured:** pymechanical-mcp-main/LICENSE; pymechanical-mcp-main/README.md; pymechanical-mcp-main/pyproject.toml

### ansys mcp\pyoptislang-main.zip

**Purpose:** Python wrapper for Ansys optiSLang optimization and parametric workflow application.

**Implementation and structure:** Package ansys-optislang-core; Python >=3.12,<4; src/ansys/optislang/core/ contains application and communication abstractions.

**How it fits / constraints:** Useful for optimization/design exploration when optiSLang is available. SALib addresses sensitivity analysis rather than supplying the same full application-control functionality.

**Measured contents:** 260 files; 3.62 MiB compressed; 5.64 MiB expanded.

**Largest top-level groups by file count:** doc (91); src (82); tests (35); examples (32); .github (3); .cursor (1); SECURITY.md (1). Counts reflect entries, including assets, rather than source lines.

**Common extensions:** .py (124); .rst (55); .png (26); .txt (12); .md (9); .opf (6); .yml (4).

**Root evidence captured:** pyoptislang-main/LICENSE; pyoptislang-main/README.rst; pyoptislang-main/pyproject.toml

### ansys mcp\pyprimemesh-main.zip

**Purpose:** Python client to Ansys Prime Server meshing technology.

**Implementation and structure:** Package ansys-meshing-prime; Python >=3.12,<4; many autogenerated API classes in src/ansys/meshing/prime/autogen/.

**How it fits / constraints:** README requires Ansys 2023 R1 or later for Prime Server access and a licensed Ansys copy. Automated wrappers are not the meshing engine itself.

**Measured contents:** 467 files; 26.29 MiB compressed; 29.96 MiB expanded.

**Largest top-level groups by file count:** doc (241); src (155); examples (23); tests (22); .github (8); docker (3); SECURITY.md (1). Counts reflect entries, including assets, rather than source lines.

**Common extensions:** .py (177); .md (117); .png (113); .rst (28); .txt (7); [no extension] (6); .yml (6).

**Root evidence captured:** pyprimemesh-main/LICENSE; pyprimemesh-main/README.md; pyprimemesh-main/pyproject.toml

### ansys mcp\pyworkbench-main.zip

**Purpose:** Python client library for Ansys Workbench.

**Implementation and structure:** Package ansys-workbench-core; Python >=3.10,<4.0. Small src/ includes public_api.py, workbench_client.py and workbench_launcher.py; much of the archive is documentation.

**How it fits / constraints:** Provides direct Python Workbench control. It is separate from the ACT/file-queue MCP bridge and should not be assumed to share its configuration or execution model.

**Measured contents:** 175 files; 0.1 MiB compressed; 0.19 MiB expanded.

**Largest top-level groups by file count:** doc (145); .github (7); tests (5); src (5); .pre-commit-config.yaml (1); AUTHORS (1); CHANGELOG.md (1). Counts reflect entries, including assets, rather than source lines.

**Common extensions:** .md (127); .rst (12); .py (9); .yml (6); [no extension] (4); .gitignore (4); .gitkeep (2).

**Root evidence captured:** pyworkbench-main/LICENSE; pyworkbench-main/README.rst; pyworkbench-main/pyproject.toml

### files\fs-mcp-rs-main.zip

**Purpose:** Rust filesystem MCP implementation with explicit roots, bounded I/O and configuration-controlled access.

**Implementation and structure:** Cargo manifest requires Rust >=1.85. src/ separates filesystem, security, protocol, search, settings, OAuth and terminal modules; apps/ includes desktop frontend material.

**How it fits / constraints:** README says there is no implicit filesystem root or writable default. Both STDIO and HTTP are described. Terminal-related modules exist, so inspect the enabled tool configuration rather than assuming the server only reads files.

**Measured contents:** 166 files; 2.02 MiB compressed; 2.95 MiB expanded.

**Largest top-level groups by file count:** apps (115); src (22); configs (4); .github (3); scripts (3); assets (3); npm (3). Counts reflect entries, including assets, rather than source lines.

**Common extensions:** .png (52); .rs (29); .tsx (26); .ts (14); .json (13); .toml (8); .md (4).

**Root evidence captured:** fs-mcp-rs-main/Cargo.toml; fs-mcp-rs-main/LICENSE; fs-mcp-rs-main/README.md; fs-mcp-rs-main/README_RU.md

### files\llama.cpp-workbench-main.zip

**Purpose:** Small local-LLM integration workbench using llama.cpp and MCP tools.

**Implementation and structure:** Python >=3.11; mcp/, llama/, mcp-workspace/, .env.example and project configuration. Only 15 files.

**How it fits / constraints:** Includes integration scaffolding for local GGUF inference, math/text tools, Tavily and filesystem access. Does not contain model weights or the full llama.cpp engine. Search needs separate service access.

**Measured contents:** 15 files; 0.01 MiB compressed; 0.02 MiB expanded.

**Largest top-level groups by file count:** mcp (6); llama (2); mcp-workspace (2); .env.example (1); .gitignore (1); Makefile (1); pyproject.toml (1). Counts reflect entries, including assets, rather than source lines.

**Common extensions:** .py (5); [no extension] (2); .example (2); .md (2); .gitignore (1); .json (1); .toml (1).

**Root evidence captured:** llama.cpp-workbench-main/README.md; llama.cpp-workbench-main/pyproject.toml

### files\remote-fs-mcp-main.zip

**Purpose:** Python remote filesystem and terminal MCP server.

**Implementation and structure:** Python >=3.10; remote_fs_mcp/ separates auth, configuration, path sandbox, filesystem tools, shell tools and ASGI server; Docker/deploy files included.

**How it fits / constraints:** Sampled auth.py uses SHA-256 digests and constant-time comparison; optional URL-token mode exists. sandbox.py checks resolved paths and permissions. shell_tools.py launches general shell commands: setting cwd inside a root is not an OS security boundary. Shell permissions therefore extend beyond the path checks used by file tools. This is an architecture observation, not a tested exploit.

**Measured contents:** 21 files; 0.17 MiB compressed; 0.53 MiB expanded.

**Largest top-level groups by file count:** remote_fs_mcp (9); deploy (2); .env.example (1); .gitignore (1); docker-compose.yml (1); Dockerfile (1); LICENSE (1). Counts reflect entries, including assets, rather than source lines.

**Common extensions:** .py (10); [no extension] (3); .example (1); .gitignore (1); .lock (1); .md (1); .service (1).

**Root evidence captured:** remote-fs-mcp-main/LICENSE; remote-fs-mcp-main/README.md; remote-fs-mcp-main/pyproject.toml

### files\servers-main.zip

**Purpose:** MCP reference-server implementations and a directory of additional server resources.

**Implementation and structure:** src/ contains implementation projects; scripts/, docs/, package manifests and development configuration support the monorepo.

**How it fits / constraints:** A README reference to a community server does not mean that server code is bundled. Choose and configure the relevant implementation rather than treating this archive as every MCP integration.

**Measured contents:** 390 files; 1.49 MiB compressed; 4.55 MiB expanded.

**Largest top-level groups by file count:** src (249); scripts (80); .claude (22); .github (15); docs (5); .changeset (2); SECURITY.md (1). Counts reflect entries, including assets, rather than source lines.

**Common extensions:** .ts (146); .mjs (80); .py (48); .md (44); .json (29); .yml (14); [no extension] (10).

**Root evidence captured:** servers-main/LICENSE; servers-main/README.md; servers-main/package.json

### matlab files\llms-with-matlab-main.zip

**Purpose:** MATLAB functions for calling LLM APIs from inside MATLAB.

**Implementation and structure:** Top-level openAIChat.m, ollamaChat.m, openAIImages.m, messageHistory.m, embeddings helpers; +llms/ implementation; examples/, tests/ and doc/.

**How it fits / constraints:** Direction of control is MATLAB to model API. README explicitly says it will no longer get new features. This differs from MCP, where an external agent controls MATLAB; API keys and MATLAB remain prerequisites.

**Measured contents:** 199 files; 23.05 MiB compressed; 23.61 MiB expanded.

**Largest top-level groups by file count:** examples (64); tests (48); +llms (36); doc (32); .github (2); README.md (1); openAIMessages.m (1). Counts reflect entries, including assets, rather than source lines.

**Common extensions:** .m (79); .md (43); .png (33); .mat (18); .mlx (18); [no extension] (2); .db (1).

**Root evidence captured:** llms-with-matlab-main/README.md; llms-with-matlab-main/license.txt

### matlab files\matlab-agentic-toolkit-main.zip

**Purpose:** MATLAB skills and integration toolkit giving an external coding agent MATLAB/toolbox context.

**Implementation and structure:** skills-catalog/ has 1,401 entries; templates/, localization, manifest and troubleshooting documentation support setup. README requires MATLAB R2021a or later.

**How it fits / constraints:** Documentation says toolkit setup installs/configures the MATLAB MCP server. Skills provide guidance; the MCP server provides execution. Individual toolbox operations also need the corresponding products available.

**Measured contents:** 1433 files; 4.29 MiB compressed; 9.77 MiB expanded.

**Largest top-level groups by file count:** skills-catalog (1401); l10n (12); templates (5); .github (4); .claude-plugin (1); .gitattributes (1); .gitignore (1). Counts reflect entries, including assets, rather than source lines.

**Common extensions:** .md (1001); .yaml (183); .m (145); .p (85); .json (6); .yml (4); .html (2).

**Root evidence captured:** matlab-agentic-toolkit-main/LICENSE.md; matlab-agentic-toolkit-main/README.md

### matlab files\matlab-mcp-server-main.zip

**Purpose:** MathWorks MATLAB MCP server for starting/stopping MATLAB, running code and assessing code.

**Implementation and structure:** Go server with cmd/, internal/, pkg/, MATLAB integration under matlab/, tests/ and mocks/. go.mod declares Go 1.27.2.

**How it fits / constraints:** External-agent-to-MATLAB control path. MATLAB is not included. The many mock/test files are development resources, not extra MATLAB installations.

**Measured contents:** 2053 files; 1.96 MiB compressed; 4.74 MiB expanded.

**Largest top-level groups by file count:** matlab (944); internal (458); mocks (276); tests (230); licenses (80); .github (16); pkg (14). Counts reflect entries, including assets, rather than source lines.

**Common extensions:** .go (922); .xml (830); .m (140); .json (64); [no extension] (39); .md (18); .yml (10).

**Root evidence captured:** matlab-mcp-server-main/LICENSE.md; matlab-mcp-server-main/README.md; matlab-mcp-server-main/go.mod

### prefect\prefect-main.zip

**Purpose:** Python workflow orchestration framework for scheduled, retried, observable data and compute pipelines.

**Implementation and structure:** Python >=3.11,<3.16; src/, tests/, docs/, ui-v2/, client/ and integration tests.

**How it fits / constraints:** Can coordinate parameter sweeps and long-running simulation tasks. Compared with n8n, the natural authoring interface is Python code. Actual execution requires flows, workers/deployments and an appropriately configured backend.

**Measured contents:** 5513 files; 41.82 MiB compressed; 85.49 MiB expanded.

**Largest top-level groups by file count:** ui-v2 (1720); src (1487); docs (1311); tests (592); ui (154); .github (60); scripts (50). Counts reflect entries, including assets, rather than source lines.

**Common extensions:** .py (1940); .tsx (1062); .mdx (965); .ts (634); .png (327); .md (96); .yaml (63).

**Root evidence captured:** prefect-main/LICENSE; prefect-main/README.md; prefect-main/pyproject.toml

### scienrific agent skills\AI-Research-SKILLs-main.zip

**Purpose:** Research-engineering skills covering model architectures, training, inference, evaluation, agents and paper writing.

**Implementation and structure:** README advertises 98 skills across 23 categories. Category directories contain instructions and resources; installer/demo assets are also present.

**How it fits / constraints:** Instruction library rather than installed model-training infrastructure. Individual workflows may need GPUs, datasets, frameworks and service credentials. The root package.json test script is a placeholder that exits with an error, so it is not evidence of a passing repository-wide test suite.

**Measured contents:** 529 files; 17.85 MiB compressed; 23.45 MiB expanded.

**Largest top-level groups by file count:** 20-ml-paper-writing (73); 08-distributed-training (38); 18-multimodal (33); 06-post-training (30); 10-optimization (28); 14-agents (25); demos (23). Counts reflect entries, including assets, rather than source lines.

**Common extensions:** .md (400); .tex (15); .sty (15); .gitkeep (15); .pdf (11); .tsx (10); .png (10).

**Root evidence captured:** AI-Research-SKILLs-main/LICENSE; AI-Research-SKILLs-main/README.md; AI-Research-SKILLs-main/package.json

### scienrific agent skills\science-skills-main.zip

**Purpose:** Scientific research skills collection associated with Google DeepMind, spanning biology, chemistry and literature/data tools.

**Implementation and structure:** skills/ contains instruction files, scripts and references; plugin.json and SKILL_LICENSES.md provide packaging and source terms.

**How it fits / constraints:** README describes uv-based dependencies and API-key requirements for selected services. This is not a standalone research application, and data-source terms may differ from the repository software license.

**Measured contents:** 240 files; 2.03 MiB compressed; 3.25 MiB expanded.

**Largest top-level groups by file count:** skills (235); CONTRIBUTING.md (1); LICENSE (1); plugin.json (1); README.md (1); SKILL_LICENSES.md (1). Counts reflect entries, including assets, rather than source lines.

**Common extensions:** .md (107); .py (66); .bib (34); .png (22); .json (3); .toml (3); .txt (3).

**Root evidence captured:** science-skills-main/LICENSE; science-skills-main/README.md

### scienrific agent skills\scientific-agent-skills-main.zip

**Purpose:** K-Dense broad scientific skills collection across science, engineering, analysis and writing.

**Implementation and structure:** README advertises 177 skills; pyproject identifies version 2.72.0 and Python >=3.13 for repository tooling. skills/, tests/ and docs/ dominate the contents.

**How it fits / constraints:** Python >=3.13 is the repository tooling constraint, not proof that every referenced scientific package supports one common environment. Large bundled documentation/assets contribute to its 246 MB compressed size. Skills still need their own runtime/data dependencies.

**Measured contents:** 2780 files; 235.07 MiB compressed; 277.44 MiB expanded.

**Largest top-level groups by file count:** skills (2025); tests (370); docs (362); .github (10); CODE_OF_CONDUCT.md (1); CONTRIBUTING.md (1); AGENTS.md (1). Counts reflect entries, including assets, rather than source lines.

**Common extensions:** .md (1538); .py (771); .png (177); .json (113); .csv (42); .gz (20); .tex (16).

**Root evidence captured:** scientific-agent-skills-main/LICENSE.md; scientific-agent-skills-main/README.md; scientific-agent-skills-main/pyproject.toml

### scienrific agent skills\skills-main.zip

**Purpose:** General agent-skill catalog, including system, curated or experimental examples.

**Implementation and structure:** skills/ contains nearly all archive files. Root README explicitly marks this repository deprecated and points readers toward a successor plugin repository.

**How it fits / constraints:** The deprecation finding describes this downloaded snapshot only. Existing skill instructions can still be informative, but compatibility and usefulness require individual review; downloading is not installation.

**Measured contents:** 783 files; 1.86 MiB compressed; 4.38 MiB expanded.

**Largest top-level groups by file count:** skills (780); .gitignore (1); contributing.md (1); README.md (1). Counts reflect entries, including assets, rather than source lines.

**Common extensions:** .md (531); .yaml (51); .txt (46); .py (42); .svg (39); .png (34); .js (11).

**Root evidence captured:** skills-main/README.md

## The five non-archive files

| File | Observed role | Interpretation |
|---|---|---|
| desktop.ini | 73-byte Windows folder metadata; LocalizedFileNames maps Run.lnk to a shell32 resource | Cosmetic Windows localization, not project code. |
| Run.lnk | 409-byte Windows shortcut; WScript exposed no ordinary executable target | May be a Windows shell-object shortcut. An empty TargetPath does not prove it is broken. It was not launched. |
| development/Git Bash.lnk | Targets C:\Program Files\Git\git-bash.exe with --cd-to-home; target exists | Opens an external Git Bash installation. This folder does not contain Git itself. |
| development/Node.js.lnk | Targets C:\Program Files\nodejs\node.exe; target exists | Opens the Node executable, not an editor or a project. Node version was not established by shortcut inspection. |
| development/python3.exe | 313,856 bytes; metadata: Python Install Manager, version 26.4; Authenticode check returned NotSigned | This is a manager/launcher artifact, not evidence of an installed interpreter. Metadata does not authenticate origin; the file was not executed. |

## Which components overlap, and which do not

| Components | Relationship |
|---|---|
| PyMechanical / PyMechanical MCP / Workbench MCP | Client library, MCP interface, and separate ACT/journal bridge. Different layers/routes rather than identical copies. |
| PyFluent / PyFluent MCP / Fluent visualization | Solver API, agent-facing server and result presentation. |
| DPF Core / DPF Post / DPF Composites | Low-level result processing, higher-level interface and domain-specific composite processing. |
| Gmsh / PrimeMesh | Different meshing engines/ecosystems; format interoperability needs validation. |
| PyMAPDL / PyMechanical | Different Ansys application interfaces; existing model format and scripting environment determine fit. |
| MATLAB MCP / Agentic Toolkit / LLMs with MATLAB | Execution server, agent guidance/setup, and MATLAB-to-model API client respectively. |
| Prefect / n8n | Both orchestrate workflows, but Python-defined compute flows versus visual integration workflows. |
| SALib / optiSLang | Sensitivity-analysis methods versus control of a broader optimization application. |
| Composio SDK / Composio MCP plugin | Application development SDKs versus host-side integration with a remote MCP service. |
| MCP Toolbox / Databasement / restic | Database agent tools, database backup-management application and general encrypted backup program. |
| Four skill collections | Partly overlapping procedural guidance; downloading any collection does not install its scientific tools. |

## A concrete integration sequence inferred from this collection

For a structural workflow, first establish the intended licensed Mechanical installation and explicit version. Use PyMechanical directly for a deterministic scripted smoke test, then add the Mechanical MCP interface if agent control is needed. Add DPF/PyVista for selected results; then add SALib or optiSLang for parameter studies. Capture metrics/artifacts with MLflow and expose a small Streamlit application only after the computational workflow works. Add orchestration and notifications after a single run can be reproduced. CFD follows the analogous Fluent/PyFluent route. MATLAB is an alternative execution path or a complementary numerical-analysis environment.

Before turning these snapshots into a project, record the selected repository versions, define the input/output formats, keep runtime environments per component, and create a small end-to-end example with known expected results. Nothing in this folder currently establishes correct units, boundary conditions, mesh convergence, numerical accuracy, or the success of a real solver run.

## Limits and next audit boundaries

The attached index gives file-by-file discoverability, not a file-by-file semantic review. A genuine implementation audit would need separate per-repository passes over call paths, configuration, dependencies, tests and deployment behavior. The count of tests or documentation is only a structural signal and does not certify quality. ZIP opening verifies directory readability, not all payload checksums. No claims are made about malware absence, current upstream releases, working credentials or installed solver availability.

