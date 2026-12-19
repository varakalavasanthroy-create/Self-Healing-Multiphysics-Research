# MCP inventory

Project candidates: mcp/codex.candidate.toml. All candidates are disabled until live host configuration is reviewed; existing Codex configuration was not replaced. Candidate Hermes metadata is separate and deliberately not represented as a verified native Hermes schema. MATLAB and solver MCP expose powerful code execution; STDIO alone does not impose an OS sandbox. Restricted project evidence server exposes only bounded text reads in docs/reports/materials, no shell or writes.

## MATLAB

{
  "protocol": "2025-11-25",
  "tools": [
    "check_matlab_code",
    "detect_matlab_toolboxes",
    "evaluate_matlab_code",
    "run_matlab_file",
    "run_matlab_test_file"
  ],
  "schemas": [
    {
      "name": "check_matlab_code",
      "title": "Check MATLAB Code",
      "description": "Perform static code analysis on a MATLAB script (`script_path`) using MATLAB's built-in Code Analyzer function in an existing MATLAB session. Returns warnings about coding style, potential errors, deprecated functions, performance issues, and best practice violations. It also includes information about where each issue occurs and how it can be fixed in MATLAB. This is a non-destructive, read-only operation that helps identify code quality issues without executing the script.",
      "inputSchema": {
        "type": "object",
        "properties": {
          "script_path": {
            "type": "string",
            "description": "The full absolute path to the MATLAB script file to analyze. Must be a .m file that exists. File is not modified during analysis. Example: C:\\Users\\username\\matlab\\myFunction.m or /home/user/scripts/analysis.m."
          }
        },
        "required": [
   

## Mechanical

{
  "protocol": "2025-11-25",
  "tools": [
    "get_guidelines_for",
    "check_mechanical_status",
    "check_mechanical_installed",
    "launch_mechanical",
    "connect_to_mechanical",
    "list_mechanical_instances"
  ],
  "schemas": [
    {
      "name": "get_guidelines_for",
      "title": "Get Guidelines For",
      "description": "Get Mechanical workflow guidance, scripting examples, and execution notes.\n\nTopics:\nworkflow, geometry, materials, meshing, analysis_setup, boundary_conditions,\nsolution, postprocessing, named_selections, general. Bundled text with official\nreference links; no network requests. Use describe_api for version-matched help.",
      "inputSchema": {
        "properties": {
          "content": {
            "enum": [
              "workflow",
              "geometry",
              "materials",
              "meshing",
              "analysis_setup",
              "boundary_conditions",
              "solution",
              "postprocessing",
              "named_selections",
              "general"
            ],
            "type": "string",
            "description": "Topic from the list above."
          }
        },
        "required": [
   

## Restricted evidence

{
  "protocol": "2025-11-25",
  "tools": [
    "read_research_evidence"
  ],
  "schemas": [
    {
      "name": "read_research_evidence",
      "title": "Read Research Evidence",
      "description": "Read bounded text evidence from docs, reports or materials.",
      "inputSchema": {
        "properties": {
          "path": {
            "type": "string"
          }
        },
        "required": [
          "path"
        ],
        "type": "object",
        "additionalProperties": false
      },
      "execution": null,
      "outputSchema": {
        "properties": {
          "result": {
            "type": "string"
          }
        },
        "required": [
          "result"
        ],
        "type": "object",
        "x-fastmcp-wrap-result": true
      },
      "icons": null,
      "annotations": null,
      "_meta": {
        "fastmcp": {
          "tags": []
        }
      }
    }
  ],
  "call": {
    "_meta": null,
    "content": [
      {
        "type": "text",
        "text": "Error calling tool 'read_research_evidence': Path not allowlisted",
        "annotations": null,
        "_meta": null
      }
    ],
    "structuredContent": null,
    "isError": true,
    

Tool discovery can change after Mechanical connection. GitHub/Zotero/Prefect MCP are DEFERRED or NOT REQUIRED for the current deterministic bar pipeline. Direct Prefect API is sufficient. No agent automatically inherits another agent configuration.


A project-local .codex/config.toml now registers ONLY the read-only shc_evidence server with enabled_tools allowlist. This new project config does not alter the user-level Codex configuration. Loading by a new Codex session has not been separately tested. The broader candidate file remains disabled.
