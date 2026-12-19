"""Independent MATLAB static checks and approval-bound real batch execution."""
from __future__ import annotations

import json
import os
from pathlib import Path
import subprocess
import uuid

from .contracts import hash_bundle, hash_file, utc_now, validate_approval, validate_evidence
from .errors import AgentError, ContractError
from .matlab import PACKAGE_ROOT, build_runner, bundle_scope, evidence_records, trace_record, validate_reviewed_evidence, validate_spec
from .matlab_security import preflight
from .storage import ensure_within, read_json, write_json_once


class MatlabTestingAgent:
    def __init__(self, executable: Path | None = None, timeout: int = 120, *, output_root: Path | None = None):
        if isinstance(timeout, bool) or not isinstance(timeout, (int, float)) or timeout <= 0:
            raise ContractError("MATLAB timeout must be positive")
        self.executable = Path(executable) if executable else None
        self.timeout = timeout
        self.output_root = output_root

    def _static(self, bundle_dir: Path) -> tuple[dict, dict]:
        problems: list[str] = []
        scope = bundle_scope(bundle_dir, self.output_root)
        root = ensure_within(bundle_dir, scope)
        digest = hash_bundle(root)
        manifest, spec = read_json(root / "manifest.json"), read_json(root / "spec.json")
        validate_spec(spec)
        evidence = read_json(root / "evidence.json")
        validate_evidence(evidence)
        if manifest.get("schema_version") != 1 or manifest.get("agent") != "MATLAB_IMPLEMENTATION":
            problems.append("Unsupported bundle manifest protocol")
        if manifest.get("review_status") != "NEEDS_REVIEW" or manifest.get("status") != "NEEDS_REVIEW":
            problems.append("Implementation cannot self-promote its review status")
        if manifest.get("function_specification") != spec:
            problems.append("Manifest/spec disagreement")
        expected_files = {spec["function_name"] + ".m", "agent_runner.m", "spec.json", "evidence.json"}
        entries = manifest.get("files", [])
        if not isinstance(entries, list):
            problems.append("Manifest files must be an array")
            entries = []
        recorded = set()
        for entry in entries:
            if not isinstance(entry, dict):
                problems.append("Malformed file manifest entry")
                continue
            name = entry.get("path")
            if not isinstance(name, str) or name not in expected_files or Path(name).name != name:
                problems.append("File manifest contains an unexpected/path-traversing file")
                continue
            if name in recorded:
                problems.append("Duplicate file manifest entry")
            recorded.add(name)
            if not (root / name).is_file() or hash_file(root / name) != entry.get("sha256"):
                problems.append("File checksum mismatch: " + name)
        if recorded != expected_files:
            problems.append("Required files missing from manifest")
        actual_files = {p.name for p in root.iterdir()}
        if actual_files != expected_files | {"manifest.json"}:
            problems.append("Bundle must contain only the five protocol files")
        records = evidence_records(evidence)
        if not set(spec["evidence_ids"]).issubset(records):
            problems.append("Source-to-evidence traceability is incomplete")
        import hashlib
        from .storage import canonical_json
        if manifest.get("evidence_sha256") != hashlib.sha256(canonical_json(evidence)).hexdigest():
            problems.append("Evidence snapshot checksum mismatch")
        traces = manifest.get("source_evidence", [])
        if {row.get("evidence_id") for row in traces if isinstance(row, dict)} != set(spec["evidence_ids"]):
            problems.append("Evidence trace IDs do not match the function specification")
        for row in traces:
            if not isinstance(row, dict) or row.get("evidence_id") not in records:
                problems.append("Malformed source evidence trace")
            elif row.get("record_sha256") != hashlib.sha256(canonical_json(records[row["evidence_id"]])).hexdigest():
                problems.append("Source evidence record checksum mismatch")
            else:
                try:
                    trace = trace_record(records[row["evidence_id"]])
                    if any(row.get(key) != value for key, value in trace.items()):
                        problems.append("Source citation/trace differs from the saved evidence record")
                except AgentError as exc:
                    problems.append(str(exc))
        if manifest.get("mode") in {"template", "llm"}:
            try:
                validate_reviewed_evidence(evidence, spec["evidence_ids"])
            except AgentError as exc:
                problems.append(str(exc))
        code = (root / (spec["function_name"] + ".m")).read_text(encoding="utf-8-sig")
        if manifest.get("mode") == "source":
            origin = manifest.get("source_origin")
            if not isinstance(origin, dict) or origin.get("sha256") != hash_file(root / (spec["function_name"] + ".m")):
                problems.append("Exact-source copy does not match source origin checksum")
        problems.extend(preflight(code, spec["function_name"], spec["inputs"], spec["outputs"]))
        runner = (root / "agent_runner.m").read_text(encoding="utf-8")
        if runner != build_runner(spec):
            problems.append("Runner differs from the trusted independent test driver")
        return ({"status": "FAILED" if problems else "PASSED", "issues": sorted(set(problems)),
                 "bundle_hash": digest, "criterion_count": len(spec["benchmarks"]) + len(spec.get("negative_tests", [])),
                 "scope": "Protocol, checksum, signature and conservative pure-function preflight"}, spec)

    def run(self, bundle_dir: Path, execute: bool = False, approval: dict | None = None) -> dict:
        bundle_dir = Path(bundle_dir)
        report = {"agent": "MATLAB_TESTING", "created_at": utc_now(), "status": "NOT_EXECUTED",
                  "executed": False, "scientific_validation": "NOT_PERFORMED"}
        try:
            static, spec = self._static(bundle_dir)
            report["static_checks"] = static
        except (AgentError, ValueError, OSError, KeyError, TypeError) as exc:
            report.update(status="FAILED", error=str(exc), static_checks={"status": "FAILED", "issues": [str(exc)]})
            return report
        if static["status"] != "PASSED":
            report.update(status="FAILED", reason="Static checks failed; execution prohibited")
            return report
        if not execute:
            report["reason"] = "Static checks passed; MATLAB has not been executed"
            return report
        try:
            validate_approval(approval, static["bundle_hash"], "matlab_execution")
        except AgentError as exc:
            report.update(status="BLOCKED", reason=str(exc))
            return report
        executable = self.executable
        if executable is None or not executable.is_file():
            report.update(status="NOT_EXECUTED", reason="MATLAB executable is not configured or unavailable")
            return report
        if executable.name.lower() != "matlab.exe" or executable.parent.name.lower() != "bin" or executable.is_symlink():
            report.update(status="BLOCKED", reason="Executable must be a configured MATLAB installation bin/matlab.exe")
            return report
        if hash_bundle(bundle_dir) != static["bundle_hash"]:
            report.update(status="BLOCKED", reason="Bundle changed after preflight/approval")
            return report
        scope = bundle_scope(bundle_dir, self.output_root)
        attempt = ensure_within(bundle_dir.parent / "attempts" / uuid.uuid4().hex, scope)
        attempt.mkdir(parents=True, exist_ok=False)
        # Support-documented startup workaround, not an officially supported API:
        # https://www.mathworks.com/matlabcentral/answers/93696
        # A fresh child-only directory avoids writing the user's AppData prefs.
        preferences = ensure_within(attempt / "preferences", scope)
        preferences.mkdir(exist_ok=False)
        nonce = uuid.uuid4().hex
        env = dict(os.environ, SHM_TEST_OUTPUT=str(attempt), SHM_RUN_NONCE=nonce,
                   MATLAB_PREFDIR=str(preferences))
        # Suppress user MATLABPATH entries; pure source never extends paths.
        env["MATLABPATH"] = ""
        command = [str(executable.resolve()), "-wait", "-noFigureWindows", "-batch", "agent_runner"]
        report.update(attempt_dir=str(attempt), preferences_dir=str(preferences), command=command,
                      executable_sha256=hash_file(executable), executed=True)
        process = None
        try:
            process = subprocess.Popen(command, cwd=str(bundle_dir.resolve()), env=env, stdout=subprocess.PIPE,
                                       stderr=subprocess.PIPE, text=True, encoding="utf-8", errors="replace", shell=False,
                                       creationflags=subprocess.CREATE_NEW_PROCESS_GROUP if os.name == "nt" else 0)
            try:
                stdout, stderr = process.communicate(timeout=self.timeout)
            except subprocess.TimeoutExpired:
                self._terminate_tree(process)
                stdout, stderr = process.communicate(timeout=15)
                (attempt / "stdout.log").write_text(stdout, encoding="utf-8")
                (attempt / "stderr.log").write_text(stderr, encoding="utf-8")
                report.update(status="FAILED", reason="MATLAB timed out; process tree terminated", timeout=True)
                write_json_once(attempt / "test_report.json", report, scope)
                return report
            (attempt / "stdout.log").write_text(stdout, encoding="utf-8")
            (attempt / "stderr.log").write_text(stderr, encoding="utf-8")
            report["returncode"] = process.returncode
            result_file = attempt / "runtime_result.json"
            if not result_file.is_file():
                report.update(status="FAILED", reason="MATLAB did not produce a runtime result")
            else:
                result = read_json(result_file)
                checks = result.get("checks", [])
                if isinstance(checks, dict):
                    checks = [checks]  # MATLAB jsonencode scalar struct versus struct array.
                expected_names = [x["name"] for x in spec["benchmarks"] + spec.get("negative_tests", [])]
                valid = (result.get("nonce") == nonce and result.get("schema_version") == 1 and
                         not isinstance(result.get("test_count"), bool) and result.get("test_count") == len(expected_names) and isinstance(checks, list) and
                         len(checks) == len(expected_names) and len(checks) > 0 and
                         [x.get("name") for x in checks if isinstance(x, dict)] == expected_names and
                         all(isinstance(x, dict) and x.get("passed") is True for x in checks) and
                         result.get("all_passed") is True and "checkcode" in result and
                         isinstance(result.get("environment"), dict) and bool(result["environment"].get("matlab_version")))
                report.update(runtime=result, runtime_result_sha256=hash_file(result_file))
                report.update(status="PASSED" if valid and process.returncode == 0 else "FAILED",
                              reason="Independent benchmark/guard verification" if valid and process.returncode == 0
                                     else "MATLAB error, invalid/empty/forged result, or failed independent checks")
            if hash_bundle(bundle_dir) != static["bundle_hash"]:
                report.update(status="FAILED", reason="Immutable bundle changed during execution")
        except (OSError, ValueError, TypeError, subprocess.SubprocessError) as exc:
            if process is not None and process.poll() is None:
                self._terminate_tree(process)
            report.update(status="FAILED", reason=str(exc))
        write_json_once(attempt / "test_report.json", report, scope)
        return report

    @staticmethod
    def _terminate_tree(process: subprocess.Popen) -> None:
        if os.name == "nt":
            # Fixed executable/flags and numeric PID; no shell or computed file deletions.
            killer = Path(os.environ.get("SystemRoot", "C:/Windows")) / "System32" / "taskkill.exe"
            subprocess.run([str(killer), "/PID", str(process.pid), "/T", "/F"], capture_output=True,
                           timeout=15, check=False, shell=False)
        else:
            process.kill()
        if process.poll() is None:
            process.kill()
