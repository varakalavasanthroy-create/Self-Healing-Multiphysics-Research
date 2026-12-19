"""Independent protocol integration checks and opt-in real MATLAB fixture runs.

Live harness stages only existing vetted numeric functions. It deliberately does
not create a human approval or exercise the approval-gated manager execution.
The retained artifacts are SOFTWARE_VERIFICATION_FIXTURE records, not science.
"""
from __future__ import annotations

import json
import os
from pathlib import Path
import subprocess
import sys
import unittest
import uuid

from shm_agents.contracts import hash_bundle, hash_file
from shm_agents.matlab import MatlabImplementationAgent, build_runner
from shm_agents.matlab_testing import MatlabTestingAgent
from shm_agents.storage import read_json, write_json_once


PACKAGE = Path(__file__).resolve().parents[1]
WORKSPACE = PACKAGE.parent
EXECUTABLE = Path("C:/Program Files/MATLAB/R2025a/bin/matlab.exe")


class IndependentIntegrationVerification(unittest.TestCase):
    def test_real_example_evidence_source_checksum_and_exact_quote(self):
        evidence = read_json(PACKAGE / "examples/matlab_source_evidence.json")
        from shm_agents.matlab import trace_record
        trace = trace_record(evidence["records"][0])
        self.assertEqual(trace["source_sha256"], hash_file(Path(trace["source_path"])))
        self.assertEqual(trace["quote"], "p = KI / sqrt(2*pi*R)")

    def test_source_example_independent_driver_covers_original_flag_defects(self):
        spec = read_json(PACKAGE / "examples/matlab_spec_source.json")
        runner = build_runner(spec)
        names = {criterion["name"] for criterion in spec["benchmarks"]}
        self.assertIn("unchecked_geometry_must_not_claim_valid", names)
        self.assertIn("zero_capsule_radius_must_not_claim_valid", names)
        self.assertIn("negative_crack_length_must_not_claim_valid", names)
        self.assertIn("'shm:TestsFailed'", runner)
        self.assertIn("getenv('SHM_RUN_NONCE')", runner)


def run_live_fixture(kind: str, baseline_bundle: Path | None = None) -> dict:
    """Run canonical driver directly for a separately vetted software fixture."""
    run_dir = PACKAGE / "runs" / ("run-independent-live-" + uuid.uuid4().hex)
    run_dir.mkdir(parents=True, exist_ok=False)
    if kind == "positive":
        source = PACKAGE / "templates/modeIStress.m"
        formula_quote = "p = stressIntensity ./ sqrt(2*pi*distance);"
        formula_line = next(number for number, line in enumerate(source.read_text(encoding="utf-8").splitlines(), 1)
                            if formula_quote in line)
        spec = {
            "fixture_kind": "SOFTWARE_VERIFICATION_FIXTURE",
            "mode": "source", "source_path": str(source), "function_name": "modeIStress",
            "inputs": ["stressIntensity", "distance"], "outputs": ["p"],
            "evidence_ids": ["FIXTURE-vetted-modeIStress"],
            "benchmarks": [
                {"name": "unit distance hand calculation", "args": [1, 1],
                 "expected": {"p": 0.3989422804014327}, "atol": 1e-12, "rtol": 1e-12,
                 "reference": "Independent fixture hand calculation 1/sqrt(2*pi); software arithmetic only"},
                {"name": "fourfold distance halves stress", "args": [1, 4],
                 "expected": {"p": 0.19947114020071635}, "atol": 1e-12, "rtol": 1e-12,
                 "reference": "Independent fixture hand calculation 1/sqrt(8*pi); software arithmetic only"},
                {"name": "distance vector", "args": [1, [1, 4]],
                 "expected": {"p": [0.3989422804014327, 0.19947114020071635]},
                 "atol": 1e-12, "rtol": 1e-12,
                 "reference": "Independent scalar closed-form values assembled as a row vector"}
            ],
            "negative_tests": [
                {"name": "zero distance guard", "args": [1, 0], "error_id": "shm:InvalidDistance"},
                {"name": "negative distance guard", "args": [1, -1], "error_id": "shm:InvalidDistance"},
                {"name": "zero intensity guard", "args": [0, 1], "error_id": "shm:InvalidStressIntensity"}
            ]
        }
        evidence = {
            "status": "NEEDS_REVIEW", "fixture_kind": "SOFTWARE_VERIFICATION_FIXTURE",
            "records": [{"evidence_id": "FIXTURE-vetted-modeIStress", "record_id": "FIXTURE-vetted-modeIStress",
                         "kind": "EQUATION", "source_path": str(source), "source_sha256": hash_file(source),
                         "line_start": formula_line, "line_end": formula_line, "quote": formula_quote,
                         "expression": formula_quote,
                         "passage_id": "LOCAL_SOURCE-modeIStress-line" + str(formula_line), "page": None,
                         "material": None, "unresolved_fields": ["independent_literature_review", "physical_validation"],
                         "review_status": "NEEDS_REVIEW", "Doc_ID": "SOFTWARE_VERIFICATION_FIXTURE",
                         "limitations": "Existing template source citation only; no independent literature or physical validation."}]
        }
        bundle = Path(MatlabImplementationAgent().create_bundle(spec, evidence, run_dir / "matlab-bundle")["bundle_dir"])
    elif kind == "baseline" and baseline_bundle is not None:
        bundle = baseline_bundle.resolve()
        spec = read_json(bundle / "spec.json")
    else:
        raise ValueError("Use positive, or baseline with a previously staged vetted bundle")

    static = MatlabTestingAgent().run(bundle)
    if static["static_checks"]["status"] != "PASSED":
        raise RuntimeError("Fixture preflight failed: " + json.dumps(static))
    if (bundle / "agent_runner.m").read_text(encoding="utf-8") != build_runner(spec):
        raise RuntimeError("Driver differs from the trusted canonical generator")
    digest_before = hash_bundle(bundle)
    attempt = run_dir / "attempt"
    attempt.mkdir()
    preferences = attempt / "preferences"
    preferences.mkdir()
    nonce = uuid.uuid4().hex
    # Child-only workspace preferences avoid changing the user's global settings.
    # MathWorks Support documents MATLAB_PREFDIR for nonwritable settings folders:
    # https://www.mathworks.com/matlabcentral/answers/93696-how-do-i-change-the-matlab-preferences-directory-location
    env = dict(os.environ, SHM_TEST_OUTPUT=str(attempt), SHM_RUN_NONCE=nonce,
               MATLABPATH="", MATLAB_PREFDIR=str(preferences))
    command = [str(EXECUTABLE), "-wait", "-noFigureWindows", "-batch", "agent_runner"]
    startup = subprocess.STARTUPINFO() if os.name == "nt" else None
    if startup is not None:
        startup.dwFlags |= subprocess.STARTF_USESHOWWINDOW
        startup.wShowWindow = subprocess.SW_HIDE
    process = subprocess.Popen(command, cwd=str(bundle), env=env, stdout=subprocess.PIPE,
                               stderr=subprocess.PIPE, text=True, encoding="utf-8", errors="replace",
                               shell=False, startupinfo=startup,
                               creationflags=(subprocess.CREATE_NEW_PROCESS_GROUP | subprocess.CREATE_NO_WINDOW) if os.name == "nt" else 0)
    try:
        stdout, stderr = process.communicate(timeout=140)
    except subprocess.TimeoutExpired:
        MatlabTestingAgent._terminate_tree(process)
        stdout, stderr = process.communicate(timeout=15)
        (attempt / "stdout.log").write_text(stdout, encoding="utf-8")
        (attempt / "stderr.log").write_text(stderr, encoding="utf-8")
        raise RuntimeError("Live MATLAB timed out; process tree terminated, raw logs retained at " + str(attempt))
    (attempt / "stdout.log").write_text(stdout, encoding="utf-8")
    (attempt / "stderr.log").write_text(stderr, encoding="utf-8")
    runtime_path = attempt / "runtime_result.json"
    runtime = read_json(runtime_path) if runtime_path.is_file() else None
    checks = runtime.get("checks", []) if runtime else []
    if isinstance(checks, dict):
        checks = [checks]
    expected_names = [x["name"] for x in spec["benchmarks"] + spec.get("negative_tests", [])]
    valid_protocol = (runtime is not None and runtime.get("nonce") == nonce and
                      runtime.get("schema_version") == 1 and runtime.get("test_count") == len(expected_names) and
                      [x.get("name") for x in checks] == expected_names and hash_bundle(bundle) == digest_before)
    passed = valid_protocol and process.returncode == 0 and runtime.get("all_passed") is True and all(x.get("passed") is True for x in checks)
    report = {"fixture_kind": "SOFTWARE_VERIFICATION_FIXTURE", "kind": kind,
              "scientific_validation": "NOT_PERFORMED", "execution_route": "independent explicitly vetted fixture; no fabricated human approval",
              "command": command, "bundle": str(bundle), "bundle_sha256": digest_before,
              "source_sha256": hash_file(bundle / (spec["function_name"] + ".m")),
              "executable_sha256": hash_file(EXECUTABLE), "returncode": process.returncode,
              "protocol_valid": valid_protocol, "status": "PASSED" if passed else "FAILED",
              "passed_checks": sum(x.get("passed") is True for x in checks), "test_count": len(checks),
              "attempt_dir": str(attempt), "runtime": runtime}
    write_json_once(run_dir / "verification.json", report, PACKAGE / "runs")
    return report


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--live":
        kind = sys.argv[2]
        baseline = Path(sys.argv[3]) if len(sys.argv) > 3 else None
        print(json.dumps(run_live_fixture(kind, baseline), indent=2))
    else:
        unittest.main()
