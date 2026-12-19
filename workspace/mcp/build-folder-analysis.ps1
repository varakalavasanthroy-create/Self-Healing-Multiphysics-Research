Add-Type -AssemblyName System.IO.Compression.FileSystem
$root = (Get-Location).Path
$items = Get-Content -LiteralPath (Join-Path $root 'archive-inventory.json') -Raw | ConvertFrom-Json
$descriptions = @{
'apprise-master.zip' = @('Notification delivery library and command-line tool. It normalizes many notification services behind one API and service-URL format.','Python; manifest requires >=3.9. Main implementation: apprise/; tests/: 268 entries.','Useful for simulation completion/failure notifications. Delivery still needs destination credentials and configuration; this is not a workflow scheduler.')
'composio-mcp-plugin-master.zip' = @('Small Cursor-oriented integration package for the hosted Composio MCP service, rather than a self-contained app-integration backend.','mcp.json registers the remote service; skills/ contains workflow instructions; tests/ contains validation material.','Overlaps with the Composio SDK archive but serves a different purpose: client integration versus application development. Downloading it does not connect any accounts.')
'composio-next.zip' = @('Composio SDK monorepo for authenticated application tools, per-user sessions, triggers and provider adapters.','ts/ contains TypeScript SDK, CLI and adapters; python/ contains Python SDK and providers; docs/ is extensive.','Useful for integrating external apps into a custom agent. Requires service authentication and connected accounts. The branch label next is a snapshot label, not a reproducible release identifier.')
'databasement-main.zip' = @('Laravel/Livewire database backup and restore management application. This classification is supported by backup/restore actions, models and routes, not just its filename.','composer.json requires PHP ^8.5 and Laravel ^13.0. app/, database/, resources/, config/, routes/, tests/, docker/ and helm/ form a full web application.','The sampled TriggerBackupAction validates backup availability and database scope, creates snapshots, dispatches discovery for agent-backed servers, then dispatches backup work. A root .env is present; its presence alone does not establish leaked secrets. The Composer description still describes a starter kit, so it is less informative than the implementation.')
'github-mcp-server-main.zip' = @('GitHub MCP server for repository, issue, pull-request, workflow and related platform operations.','Go server: cmd/, internal/, pkg/; accompanying docs/, agent-plugin/ and ui/. Local go.mod declares Go 1.27.3.','Requires appropriate GitHub authentication for private resources and mutations. Source presence does not establish that a server is configured or running.')
'hermes-official-plugins-main.zip' = @('Collection of Hermes Agent integrations and extensions, including security, media, memory, delegation and application tools.','Independent plugin directories include hermes-security/, agent-importers/, homeassistant/, spotify/ and others.','This is a plugin collection, not the Hermes Agent core. Plugin-specific dependencies and credentials differ. Installing the entire collection is not necessary to use a selected integration.')
'mcp-toolbox-main.zip' = @('MCP Toolbox for Databases: database-facing MCP server and framework for defined query tools.','Go project with internal/ implementation, cmd/ entry points, docs/, tests/, npm/ and pypi/ distribution support. go.mod declares Go 1.27.3.','Distinct from Databasement: provides database tools to agents rather than a backup-management UI. Actual use needs a database, connection settings, permissions and tool configuration.')
'mlflow-master.zip' = @('MLflow platform source for experiment tracking, model lifecycle and agent/LLM tracing and evaluation.','Python manifest requires >=3.11. mlflow/ is the primary implementation; tests/, docs/, examples/, libs/ and charts/ support development and deployment.','Can record simulation/optimization parameters, metrics and artifacts as well as ML work. A source checkout is much larger than a basic installed client; it does not automatically collect results from other archives.')
'n8n-master.zip' = @('Visual workflow and AI-agent automation platform source monorepo.','packages/ contains 32,301 files. Root package.json requires Node >=24.0.0. Includes Docker material, scripts, docs and extensive package-level implementation.','Suitable for event-driven app integrations. Its Node requirement conflicts with the OmniRoute snapshot if both use the same Node interpreter. Use independent runtimes or containers. License and edition capabilities must be read from this snapshot before redistribution decisions.')
'netbird-main.zip' = @('WireGuard-based private-network and access-control platform source.','Go components include client/, management/, proxy/, relay/, shared/ and encryption/; go.mod declares Go 1.26.0.','Could connect a workstation to a remote solver host. It does not replace MCP/application authentication and does not supply solver licensing or job orchestration.')
'omniroute-main.zip' = @('AI gateway/proxy with provider routing and fallback, plus desktop and MCP-related components.','TypeScript/JavaScript application: src/, open-sse/, electron/, public/, docs/ and tests/. Root package.json requires Node >=18.0.0 <24.0.0.','Model-provider access, quotas and credentials remain external dependencies. README availability/cost claims were not independently verified. Needs a separate Node runtime from this n8n snapshot.')
'OpenAlex-main.zip' = @('A repository-directory README for OpenAlex. The archive contains exactly one file.','No local API server, dataset, package manifest, executable implementation or tutorials are included.','Not a failed ZIP merely because it is 888 bytes: it opens and its one README links to the actual OpenAlex repositories. You would need additional code or API access for literature analysis.')
'pydpf-composites-main.zip' = @('Composite-structure post-processing built on Ansys DPF.','Package name ansys-dpf-composites; src/, tests/, examples/ and doc/.','Adds composite-specific interpretation and results workflows. It complements DPF Core/Post and needs compatible DPF services and relevant result/model inputs; it is not a composite solver.')
'pyvista-main.zip' = @('Python mesh-analysis and 3D visualization library using VTK-backed data structures.','pyvista/ is the library; examples/ and doc/ explain workflows. tests/ has 6,231 entries, including test assets.','Useful for geometry, mesh and result visualization. Its 174 MB compressed size is not equivalent to application-code size; test resources contribute heavily. Visualization does not validate the physical correctness of a simulation.')
'restic-master.zip' = @('Cross-platform backup program source with encrypted repositories and multiple storage backends.','Go implementation in cmd/ and internal/; doc/, helpers/, docker/ and large changelog/ collection.','Useful for backing up engineering projects and outputs. Separate from database-consistent backup orchestration: copying live database files is not automatically a valid database backup. A restore exercise is needed to establish recoverability.')
'SALib-main.zip' = @('Sensitivity-analysis library with sampling and analysis methods such as Sobol, Morris, FAST and others.','src/SALib/ implements methods; examples/, tests/ and docs/ provide usage and verification material.','Can generate parameter sets, accept outputs from an Ansys/MATLAB workflow, then rank input influence. It does not run the engineering solver and is not interchangeable with a general optimization engine.')
'streamlit-develop.zip' = @('Streamlit framework development repository for turning Python scripts into interactive web applications.','lib/ contains Python package material; frontend/ contains browser UI; proto/ supports communication; e2e_playwright/ has 7,915 entries.','Useful as a simulation dashboard frontend. This is the framework source rather than a ready-made dashboard for your data. Browser regression assets explain much of the repository bulk; a normal application usually does not need the full framework checkout.')
'ansys mcp\ansys-workbench-mcp-main.zip' = @('Small Workbench MCP bridge with journal launching and Mechanical ACT integration through file queues and a socket bridge.','server.py registers 18 MCP tools; tools/ wraps detection, jobs, queues and sockets; journals/ automates Workbench; workbench_plugin/ runs inside Mechanical. Python >=3.10.','README defaults refer to v242, while mechanical_run_script_tool defaults revision to 261: explicit version configuration deserves attention. The socket bridge defaults to 127.0.0.1:9885 but HOST is environment-configurable. Its execution function uses exec(code, namespace, namespace). Setup also changes ACT and client configuration. GUI queue/socket operation needs Mechanical open; these are meaningful constraints on unattended use.')
'ansys mcp\gmsh-git-Windows64.zip' = @('Windows Gmsh binary distribution for finite-element meshing, with tutorials and examples.','Contains gmsh.exe, onelab.py, tutorials/, examples/, images/, README.txt and license material. Unlike most archives here, this includes a native application binary.','Useful for independent mesh generation and geometry exploration. Native Ansys mesh interoperability depends on exported/imported formats. README states GNU GPL distribution; no binary was executed or independently authenticated.')
'ansys mcp\pyansys-geometry-main.zip' = @('Python client for Ansys Geometry services.','Package ansys-geometry-core; Python >=3.12,<4; src/ansys/geometry/core/ contains service wrappers and modeling APIs.','Can create or modify geometry in an engineering pipeline. Needs a compatible geometry backend/service; the Python client is not the service installation.')
'ansys mcp\pyansys-workflows-main.zip' = @('Collection of multi-product PyAnsys workflow examples and supporting assets.','The README includes integrated optics/ion-trap examples and Ansys 2024 R1/R2 environment references.','Best treated as reference workflows with example-specific requirements. It is not a universal scheduler or a replacement for the separate PyAnsys libraries.')
'ansys mcp\pydpf-core-main.zip' = @('Low-level Python access to Ansys Data Processing Framework.','Package ansys-dpf-core; Python >=3.10,<4; operator, field, mesh and result-processing APIs in src/ansys/dpf/core/.','Foundation for custom result pipelines. README distinguishes compatible DPF/Ansys versions and older client versions; client/server compatibility matters. Needs DPF availability, either compatible Ansys or a suitable standalone server.')
'ansys mcp\pydpf-post-main.zip' = @('Higher-level result extraction and post-processing interface over DPF.','Package ansys-dpf-post; Python >=3.10,<4.0; src/ansys/dpf/post/ includes result/dataframe and connectivity abstractions.','Prefer its higher-level concepts when they cover a result task; use Core for lower-level operators. Both depend on DPF infrastructure and correct result files.')
'ansys mcp\pyfluent-main.zip' = @('Python client for Ansys Fluent session control, settings, meshing and solver automation.','Package ansys-fluent-core; Python >=3.12,<3.15. src/ansys/fluent/core/ includes gRPC services and API infrastructure.','The solver remains an external licensed application. README says Fluent before 2024 R2 was supported by PyFluent 0.37 and earlier, so installing the newest snapshot against an older solver is not a safe assumption.')
'ansys mcp\pyfluent-mcp-main.zip' = @('MCP interface to Fluent through PyFluent, with session, API discovery, code execution, reporting and mesh inspection tools.','Package ansys-fluent-mcp; Python >=3.12,<4; depends on ansys-common-mcp and PyFluent. common/ handles validation/configuration; solve/ contains backend and tool infrastructure.','The README claims 20 tools, but its displayed tool table lists 19 names; treat the exact runtime surface as something to verify. Sampled validation.py parses AST and enforces forbidden calls/import/attribute rules; these are static controls, not proof of complete process isolation. Solver-dependent tools still need Fluent; some discovery/validation operations can run offline.')
'ansys mcp\pyfluent-visualization-main.zip' = @('Visualization layer for Fluent results using Python plotting/3D infrastructure.','Package ansys-fluent-visualization; Poetry Python constraint >=3.10,<3.15; source under ansys/fluent/interface/ and associated visualization components.','Adds result presentation to Fluent automation. It complements rather than replaces the PyFluent solver client. Rendering and VTK compatibility should be checked in the intended desktop/headless environment.')
'ansys mcp\pymapdl-main.zip' = @('Python client for Mechanical APDL, with command wrappers and solver-control infrastructure.','Package ansys-mapdl-core; Python >=3.12,<3.15. Large command-wrapper hierarchy under src/ansys/mapdl/core/_commands/.','Useful for scriptable structural/thermal analyses using MAPDL. This is a different control surface from the Mechanical GUI object model; choose according to existing models and workflows. Requires solver access.')
'ansys mcp\pymechanical-main.zip' = @('Python automation and embedding client for Ansys Mechanical.','Package ansys-mechanical-core; Python >=3.12,<4.0. Source includes embedding/, launch/connect and .NET-related integration.','README specifies licensed Mechanical 2024 R2 or later. It is the client layer used by the Mechanical MCP package; downloading both does not create two installed solver copies.')
'ansys mcp\pymechanical-mcp-main.zip' = @('MCP server exposing Mechanical lifecycle, project/files, scripting, solving, object discovery and visualization operations.','Package ansys-mechanical-mcp; Python >=3.12,<4. Core files include server.py, tools.py, toolsets.py, contexts.py and introspection.py. README lists 28 tools.','This offers a PyMechanical-based route distinct from the small Workbench ACT bridge. Supports local STDIO or configured HTTP; remote deployment needs appropriate transport/authentication infrastructure. README documents a diagnostic tool rename, demonstrating snapshot-sensitive client compatibility.')
'ansys mcp\pyoptislang-main.zip' = @('Python wrapper for Ansys optiSLang optimization and parametric workflow application.','Package ansys-optislang-core; Python >=3.12,<4; src/ansys/optislang/core/ contains application and communication abstractions.','Useful for optimization/design exploration when optiSLang is available. SALib addresses sensitivity analysis rather than supplying the same full application-control functionality.')
'ansys mcp\pyprimemesh-main.zip' = @('Python client to Ansys Prime Server meshing technology.','Package ansys-meshing-prime; Python >=3.12,<4; many autogenerated API classes in src/ansys/meshing/prime/autogen/.','README requires Ansys 2023 R1 or later for Prime Server access and a licensed Ansys copy. Automated wrappers are not the meshing engine itself.')
'ansys mcp\pyworkbench-main.zip' = @('Python client library for Ansys Workbench.','Package ansys-workbench-core; Python >=3.10,<4.0. Small src/ includes public_api.py, workbench_client.py and workbench_launcher.py; much of the archive is documentation.','Provides direct Python Workbench control. It is separate from the ACT/file-queue MCP bridge and should not be assumed to share its configuration or execution model.')
'files\fs-mcp-rs-main.zip' = @('Rust filesystem MCP implementation with explicit roots, bounded I/O and configuration-controlled access.','Cargo manifest requires Rust >=1.85. src/ separates filesystem, security, protocol, search, settings, OAuth and terminal modules; apps/ includes desktop frontend material.','README says there is no implicit filesystem root or writable default. Both STDIO and HTTP are described. Terminal-related modules exist, so inspect the enabled tool configuration rather than assuming the server only reads files.')
'files\llama.cpp-workbench-main.zip' = @('Small local-LLM integration workbench using llama.cpp and MCP tools.','Python >=3.11; mcp/, llama/, mcp-workspace/, .env.example and project configuration. Only 15 files.','Includes integration scaffolding for local GGUF inference, math/text tools, Tavily and filesystem access. Does not contain model weights or the full llama.cpp engine. Search needs separate service access.')
'files\remote-fs-mcp-main.zip' = @('Python remote filesystem and terminal MCP server.','Python >=3.10; remote_fs_mcp/ separates auth, configuration, path sandbox, filesystem tools, shell tools and ASGI server; Docker/deploy files included.','Sampled auth.py uses SHA-256 digests and constant-time comparison; optional URL-token mode exists. sandbox.py checks resolved paths and permissions. shell_tools.py launches general shell commands: setting cwd inside a root is not an OS security boundary. Shell permissions therefore extend beyond the path checks used by file tools. This is an architecture observation, not a tested exploit.')
'files\servers-main.zip' = @('MCP reference-server implementations and a directory of additional server resources.','src/ contains implementation projects; scripts/, docs/, package manifests and development configuration support the monorepo.','A README reference to a community server does not mean that server code is bundled. Choose and configure the relevant implementation rather than treating this archive as every MCP integration.')
'matlab files\llms-with-matlab-main.zip' = @('MATLAB functions for calling LLM APIs from inside MATLAB.','Top-level openAIChat.m, ollamaChat.m, openAIImages.m, messageHistory.m, embeddings helpers; +llms/ implementation; examples/, tests/ and doc/.','Direction of control is MATLAB to model API. README explicitly says it will no longer get new features. This differs from MCP, where an external agent controls MATLAB; API keys and MATLAB remain prerequisites.')
'matlab files\matlab-agentic-toolkit-main.zip' = @('MATLAB skills and integration toolkit giving an external coding agent MATLAB/toolbox context.','skills-catalog/ has 1,401 entries; templates/, localization, manifest and troubleshooting documentation support setup. README requires MATLAB R2021a or later.','Documentation says toolkit setup installs/configures the MATLAB MCP server. Skills provide guidance; the MCP server provides execution. Individual toolbox operations also need the corresponding products available.')
'matlab files\matlab-mcp-server-main.zip' = @('MathWorks MATLAB MCP server for starting/stopping MATLAB, running code and assessing code.','Go server with cmd/, internal/, pkg/, MATLAB integration under matlab/, tests/ and mocks/. go.mod declares Go 1.27.2.','External-agent-to-MATLAB control path. MATLAB is not included. The many mock/test files are development resources, not extra MATLAB installations.')
'prefect\prefect-main.zip' = @('Python workflow orchestration framework for scheduled, retried, observable data and compute pipelines.','Python >=3.11,<3.16; src/, tests/, docs/, ui-v2/, client/ and integration tests.','Can coordinate parameter sweeps and long-running simulation tasks. Compared with n8n, the natural authoring interface is Python code. Actual execution requires flows, workers/deployments and an appropriately configured backend.')
'scienrific agent skills\AI-Research-SKILLs-main.zip' = @('Research-engineering skills covering model architectures, training, inference, evaluation, agents and paper writing.','README advertises 98 skills across 23 categories. Category directories contain instructions and resources; installer/demo assets are also present.','Instruction library rather than installed model-training infrastructure. Individual workflows may need GPUs, datasets, frameworks and service credentials. The root package.json test script is a placeholder that exits with an error, so it is not evidence of a passing repository-wide test suite.')
'scienrific agent skills\science-skills-main.zip' = @('Scientific research skills collection associated with Google DeepMind, spanning biology, chemistry and literature/data tools.','skills/ contains instruction files, scripts and references; plugin.json and SKILL_LICENSES.md provide packaging and source terms.','README describes uv-based dependencies and API-key requirements for selected services. This is not a standalone research application, and data-source terms may differ from the repository software license.')
'scienrific agent skills\scientific-agent-skills-main.zip' = @('K-Dense broad scientific skills collection across science, engineering, analysis and writing.','README advertises 177 skills; pyproject identifies version 2.72.0 and Python >=3.13 for repository tooling. skills/, tests/ and docs/ dominate the contents.','Python >=3.13 is the repository tooling constraint, not proof that every referenced scientific package supports one common environment. Large bundled documentation/assets contribute to its 246 MB compressed size. Skills still need their own runtime/data dependencies.')
'scienrific agent skills\skills-main.zip' = @('General agent-skill catalog, including system, curated or experimental examples.','skills/ contains nearly all archive files. Root README explicitly marks this repository deprecated and points readers toward a successor plugin repository.','The deprecation finding describes this downloaded snapshot only. Existing skill instructions can still be informative, but compatibility and usefulness require individual review; downloading is not installation.')
}

$report = [Text.StringBuilder]::new()
function Line([string]$value='') { [void]$report.AppendLine($value) }
Line '# Detailed folder analysis'
Line
Line 'Prepared: 6 November 2026. Scope: the local folder C:\Users\Admin\Desktop\vasanth_25mem4r27, as observed during this review.'
Line
Line '## What was actually reviewed'
Line
Line 'The original folder contains 49 files: 44 ZIP archives, three Windows shortcuts, one Windows folder configuration file and one executable. All 44 archive directories opened successfully and every contained file was indexed: 98,445 file entries, excluding directory-only entries. Original on-disk files total 1,384,683,880 bytes (1.385 GB / 1.290 GiB). Archive entries total 2,161,868,829 uncompressed bytes (2.162 GB / 2.013 GiB), before filesystem allocation overhead and dependency installation.'
Line
Line 'This is a detailed repository-level assessment, not a line-by-line audit of 98,445 files. Evidence includes all archive file paths/sizes, available root README/package/license material, repository structures, and selected implementation files for the Workbench bridge, remote filesystem server, Fluent validation and Databasement backup dispatch. Large root documents were initially capped at 22,000 characters in the JSON inventory. Source code, downloaded instructions and installation commands were treated as reference data; none were executed. No dependencies, models or servers were installed. No solver tests, builds, vulnerability audit, archive CRC certification or network freshness checks were performed. All version/deprecation statements below concern these local snapshots.'
Line
Line 'Generated companions: archive-inventory.json contains machine-readable archive evidence and root document excerpts; archive-file-index.csv lists every archive file and its size/classification; archive-summary.csv provides a compact archive table. This report and its build script are new review artifacts, excluded from the original 49-file count.'
Line
Line '## Overall interpretation'
Line
Line 'This folder is a collection of upstream software snapshots and reference material for an AI-assisted engineering/research environment. It is not yet one integrated application. There is no shared launcher, root dependency manifest, unified configuration, or local project implementation connecting the separate archives. Installed applications elsewhere on this computer may exist, but were not comprehensively inventoried.'
Line
Line 'The likely architecture, inferred from the collection, is: agent host -> selected MCP server -> Python/MATLAB client -> licensed engineering application -> result processing -> visualization/dashboard. Prefect or n8n could coordinate jobs; MLflow could track parameters and results; NetBird could provide private connectivity; Apprise could deliver notifications; restic/Databasement could serve different backup needs. These are potential relationships, not existing verified integrations.'
Line
Line '## Findings that affect practical use'
Line
Line '1. OpenAlex-main.zip is only a one-file README index; it does not supply an OpenAlex dataset or API backend.'
Line '2. development/python3.exe identifies as Python Install Manager 26.4, not a Python interpreter. The python command resolves to a WindowsApps alias and failed to start in this review. This does not prove no Python runtime exists elsewhere.'
Line '3. The n8n root manifest requires Node >=24.0.0, while OmniRoute requires >=18.0.0 <24.0.0. No single Node version satisfies both snapshots.'
Line '4. The core Ansys collection mostly requires Python 3.12 or later, with Fluent/MAPDL upper bounds below 3.15. K-Dense repository tooling requires >=3.13. Separate virtual environments remain appropriate even where version ranges overlap.'
Line '5. Ansys Python clients and MCP wrappers do not include the licensed solver applications. MATLAB integrations likewise do not include MATLAB or its toolboxes.'
Line '6. The Workbench bridge has inconsistent default-version references: README v242 versus server mechanical revision 261. Configure versions explicitly. Its ACT socket handler executes received Python and its localhost default can be changed through an environment variable.'
Line '7. remote-fs-mcp enforces path restrictions for file APIs, but its general shell execution is not confined by those path checks. Root-directory settings must not be interpreted as OS-level shell isolation.'
Line '8. The local skills-main README says the catalog is deprecated. The MATLAB LLM add-on README says it will no longer receive new features. These are snapshot-documentation findings, not independently verified current service status.'
Line '9. Databasement includes a root .env and some archives include environment templates. This review did not dump credentials or establish that any secret is exposed. Presence of an .env alone is not evidence of a leak.'
Line '10. Source ZIP names ending main/master/develop/next do not pin a published release or record your future upstream updates. No common lockfile covers this collection.'
Line '11. The Fluent MCP README says 20 tools, while its displayed tool table enumerates 19 names. Runtime registration should resolve the actual surface before integration.'
Line
Line '## Archive inventory'
Line
Line '| Archive | Files | Compressed MiB | Expanded MiB |'
Line '|---|---:|---:|---:|'
foreach ($a in $items) { Line ('| '+$a.path+' | '+$a.count+' | '+[Math]::Round($a.compressed/1MB,2)+' | '+[Math]::Round($a.uncompressed/1MB,2)+' |') }
Line
Line '## Detailed assessment of every archive'
foreach ($a in $items) {
 Line
 Line ('### '+$a.path)
 Line
 $d=$descriptions[$a.path]
 if(-not $d){throw ('Missing description: '+$a.path)}
 Line ('**Purpose:** '+$d[0])
 Line
 Line ('**Implementation and structure:** '+$d[1])
 Line
 Line ('**How it fits / constraints:** '+$d[2])
 Line
 Line ('**Measured contents:** '+$a.count+' files; '+[Math]::Round($a.compressed/1MB,2)+' MiB compressed; '+[Math]::Round($a.uncompressed/1MB,2)+' MiB expanded.')
 Line
 Line ('**Largest top-level groups by file count:** '+(($a.topDirs | Select-Object -First 7 | ForEach-Object {$_.Name+' ('+$_.Count+')'}) -join '; ')+'. Counts reflect entries, including assets, rather than source lines.')
 Line
 Line ('**Common extensions:** '+(($a.extensions | Select-Object -First 7 | ForEach-Object {$(if($_.Name){$_.Name}else{'[no extension]'})+' ('+$_.Count+')'}) -join '; ')+'.')
 Line
 $evidence=@($a.docs.path | Where-Object {$_ -notmatch '/AGENTS.md$'})
 Line ('**Root evidence captured:** '+$(if($evidence.Count){$evidence -join '; '}else{'No root README/package/license matched the initial capture pattern; classification uses archive layout and separately inspected files where described.'}))
}
Line
Line '## The five non-archive files'
Line
Line '| File | Observed role | Interpretation |'
Line '|---|---|---|'
Line '| desktop.ini | 73-byte Windows folder metadata; LocalizedFileNames maps Run.lnk to a shell32 resource | Cosmetic Windows localization, not project code. |'
Line '| Run.lnk | 409-byte Windows shortcut; WScript exposed no ordinary executable target | May be a Windows shell-object shortcut. An empty TargetPath does not prove it is broken. It was not launched. |'
Line '| development/Git Bash.lnk | Targets C:\Program Files\Git\git-bash.exe with --cd-to-home; target exists | Opens an external Git Bash installation. This folder does not contain Git itself. |'
Line '| development/Node.js.lnk | Targets C:\Program Files\nodejs\node.exe; target exists | Opens the Node executable, not an editor or a project. Node version was not established by shortcut inspection. |'
Line '| development/python3.exe | 313,856 bytes; metadata: Python Install Manager, version 26.4; Authenticode check returned NotSigned | This is a manager/launcher artifact, not evidence of an installed interpreter. Metadata does not authenticate origin; the file was not executed. |'
Line
Line '## Which components overlap, and which do not'
Line
Line '| Components | Relationship |'
Line '|---|---|'
Line '| PyMechanical / PyMechanical MCP / Workbench MCP | Client library, MCP interface, and separate ACT/journal bridge. Different layers/routes rather than identical copies. |'
Line '| PyFluent / PyFluent MCP / Fluent visualization | Solver API, agent-facing server and result presentation. |'
Line '| DPF Core / DPF Post / DPF Composites | Low-level result processing, higher-level interface and domain-specific composite processing. |'
Line '| Gmsh / PrimeMesh | Different meshing engines/ecosystems; format interoperability needs validation. |'
Line '| PyMAPDL / PyMechanical | Different Ansys application interfaces; existing model format and scripting environment determine fit. |'
Line '| MATLAB MCP / Agentic Toolkit / LLMs with MATLAB | Execution server, agent guidance/setup, and MATLAB-to-model API client respectively. |'
Line '| Prefect / n8n | Both orchestrate workflows, but Python-defined compute flows versus visual integration workflows. |'
Line '| SALib / optiSLang | Sensitivity-analysis methods versus control of a broader optimization application. |'
Line '| Composio SDK / Composio MCP plugin | Application development SDKs versus host-side integration with a remote MCP service. |'
Line '| MCP Toolbox / Databasement / restic | Database agent tools, database backup-management application and general encrypted backup program. |'
Line '| Four skill collections | Partly overlapping procedural guidance; downloading any collection does not install its scientific tools. |'
Line
Line '## A concrete integration sequence inferred from this collection'
Line
Line 'For a structural workflow, first establish the intended licensed Mechanical installation and explicit version. Use PyMechanical directly for a deterministic scripted smoke test, then add the Mechanical MCP interface if agent control is needed. Add DPF/PyVista for selected results; then add SALib or optiSLang for parameter studies. Capture metrics/artifacts with MLflow and expose a small Streamlit application only after the computational workflow works. Add orchestration and notifications after a single run can be reproduced. CFD follows the analogous Fluent/PyFluent route. MATLAB is an alternative execution path or a complementary numerical-analysis environment.'
Line
Line 'Before turning these snapshots into a project, record the selected repository versions, define the input/output formats, keep runtime environments per component, and create a small end-to-end example with known expected results. Nothing in this folder currently establishes correct units, boundary conditions, mesh convergence, numerical accuracy, or the success of a real solver run.'
Line
Line '## Limits and next audit boundaries'
Line
Line 'The attached index gives file-by-file discoverability, not a file-by-file semantic review. A genuine implementation audit would need separate per-repository passes over call paths, configuration, dependencies, tests and deployment behavior. The count of tests or documentation is only a structural signal and does not certify quality. ZIP opening verifies directory readability, not all payload checksums. No claims are made about malware absence, current upstream releases, working credentials or installed solver availability.'

$report.ToString() | Set-Content -LiteralPath (Join-Path $root 'FOLDER_ANALYSIS.md') -Encoding utf8
$items | Select-Object path,count,compressed,uncompressed | Export-Csv -LiteralPath (Join-Path $root 'archive-summary.csv') -NoTypeInformation -Encoding utf8
$rows = foreach($a in $items) {
 $zip=[IO.Compression.ZipFile]::OpenRead((Join-Path $root $a.path))
 foreach($e in $zip.Entries){
  if(-not $e.Name){continue}
  $p=$e.FullName
  $kind=switch -Regex ($p) {
   '/(tests?|__tests__|e2e[^/]*|mocks)/' {'Test or fixture';break}
   '/(docs?|wiki)/|\.(md|rst|txt)$' {'Documentation or text';break}
   '/examples?/|/tutorials?/' {'Example or tutorial';break}
   '\.(py|rs|go|ts|tsx|js|jsx|php|m|c|cpp|h|cs|vue|svelte)$' {'Source code';break}
   '\.(png|jpg|jpeg|gif|svg|webp|mp4|pdf|ico)$' {'Media or document asset';break}
   '\.(exe|dll|so|dylib|bin|whl)$' {'Binary or packaged artifact';break}
   '(^|/)(Dockerfile|Makefile|.*\.toml|.*\.json|.*\.ya?ml|.*\.lock|.*\.ini|.*\.cfg|\.env[^/]*)$' {'Configuration or manifest';break}
   default {'Other data or resource'}
  }
  [pscustomobject]@{archive=$a.path;entry=$p;bytes=$e.Length;compressedBytes=$e.CompressedLength;classification=$kind;review='Indexed; no individual semantic audit implied'}
 }
 $zip.Dispose()
}
$rows | Export-Csv -LiteralPath (Join-Path $root 'archive-file-index.csv') -NoTypeInformation -Encoding utf8
Write-Output ('Report written; archives='+$items.Count+'; index rows='+$rows.Count+'; descriptions='+$descriptions.Count)
