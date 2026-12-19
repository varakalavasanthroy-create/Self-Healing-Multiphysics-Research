"""Staged MATLAB authoring with evidence-bound contracts and independent criteria."""
from __future__ import annotations

import hashlib
import json
import math
from pathlib import Path
from typing import Any

from .contracts import hash_bundle, hash_file, utc_now, validate_approval, validate_evidence
from .errors import ContractError
from .matlab_security import BUILTINS, DENIED, KEYWORDS, identifier, preflight, signature
from .storage import canonical_json, ensure_within, write_json_once

PACKAGE_ROOT = Path(__file__).resolve().parents[2]
STAGING_ROOT = PACKAGE_ROOT / "staging"
RESERVED = {"agent_runner", "startup", "finish", "pathdef", "Contents", "pi", "NaN", "Inf", "eps",
            "strcmp", "version", "computer"}
HARNESS_ERROR_IDS = {"shm:RunnerEnvironment", "shm:BenchmarkMismatch", "shm:ExpectedErrorMissing",
                     "shm:ResultWrite", "shm:TestsFailed"}


def bundle_scope(path: Path, output_root: Path | None = None) -> Path:
    roots = [PACKAGE_ROOT / "runs", STAGING_ROOT]
    if output_root is not None:
        roots.append(ensure_within(output_root, PACKAGE_ROOT.parent))
    resolved = Path(path).resolve()
    for root in roots:
        if root.resolve() in resolved.parents:
            ensure_within(path, root)
            return root.resolve()
    raise ContractError("Bundle/output must be inside a dedicated runs or staging directory")


def _literal(value: Any) -> str:
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, (int, float)) and math.isfinite(value):
        return repr(value)
    if isinstance(value, list):
        if not value:
            return "[]"
        if len(value) > 10000:
            raise ContractError("Numeric arguments are limited to 10000 elements")
        if all(isinstance(x, list) for x in value):
            lengths = {len(x) for x in value}
            if len(lengths) != 1 or any(isinstance(y, list) for x in value for y in x):
                raise ContractError("Only rectangular vectors/matrices are supported")
            return "[" + "; ".join(" ".join(_literal(y) for y in x) for x in value) + "]"
        if any(isinstance(x, list) for x in value):
            raise ContractError("Mixed scalar/nested arrays are not supported")
        return "[" + " ".join(_literal(x) for x in value) + "]"
    raise ContractError("MATLAB arguments/expectations must be finite numeric or logical literals")


def _name(value: Any, label: str = "identifier") -> str:
    try:
        return identifier(value, label)
    except ValueError as exc:
        raise ContractError(str(exc)) from exc


def validate_spec(spec: dict) -> None:
    if not isinstance(spec, dict):
        raise ContractError("Function spec must be an object")
    name = _name(spec.get("function_name"), "function name")
    reserved_lower = DENIED | {x.lower() for x in BUILTINS | RESERVED | KEYWORDS}
    if name.lower() in reserved_lower:
        raise ContractError("Function name shadows a reserved MATLAB name")
    for key in ("inputs", "outputs"):
        names = spec.get(key)
        if not isinstance(names, list) or not names or len(names) != len(set(names)):
            raise ContractError(f"{key} must contain unique MATLAB identifier names")
        for item in names:
            _name(item)
            if item.lower() in reserved_lower:
                raise ContractError(f"Reserved {key} name: {item}")
    if set(spec["inputs"]) & set(spec["outputs"]):
        raise ContractError("Input/output names must be distinct")
    evidence_ids = spec.get("evidence_ids")
    if not isinstance(evidence_ids, list) or not evidence_ids or any(not isinstance(x, str) or not x for x in evidence_ids):
        raise ContractError("At least one source evidence ID is mandatory")
    benchmarks = spec.get("benchmarks", [])
    negatives = spec.get("negative_tests", [])
    if not isinstance(benchmarks, list) or not benchmarks or not isinstance(negatives, list):
        raise ContractError("At least one independent benchmark is required")
    if len(benchmarks) + len(negatives) > 200:
        raise ContractError("At most 200 independent checks per bundle")
    names = []
    for test in benchmarks + negatives:
        if not isinstance(test, dict) or not isinstance(test.get("name"), str) or not test["name"]:
            raise ContractError("Every test requires a unique nonempty name")
        if len(test["name"]) > 200:
            raise ContractError("Test name exceeds 200 characters")
        names.append(test["name"])
        args = test.get("args")
        if not isinstance(args, list) or not args or len(args) > len(spec["inputs"]):
            raise ContractError("Test args must match the declared numeric inputs")
        for value in args:
            _literal(value)
        named = test.get("named_args", {})
        if not isinstance(named, dict):
            raise ContractError("named_args must be a mapping")
        for key, value in named.items():
            _name(key)
            _literal(value)
    if len(names) != len(set(names)):
        raise ContractError("Test names must be unique")
    for test in benchmarks:
        if set(test) - {"name", "args", "named_args", "expected", "atol", "rtol", "reference"}:
            raise ContractError("Benchmark has unsupported fields; expected-error checks belong in negative_tests")
        expected = test.get("expected")
        if not isinstance(expected, dict) or not expected:
            raise ContractError("Benchmark requires independent expected output values")
        for key, value in expected.items():
            parts = key.split(".")
            if parts[0] not in spec["outputs"]:
                raise ContractError("Expected output must name a declared function output")
            for part in parts:
                _name(part)
            _literal(value)
        for tol in (test.get("atol", 1e-12), test.get("rtol", 1e-10)):
            if isinstance(tol, bool) or not isinstance(tol, (int, float)) or not math.isfinite(tol) or tol < 0:
                raise ContractError("Benchmark tolerances must be finite and nonnegative")
        if not isinstance(test.get("reference"), str) or not test["reference"].strip():
            raise ContractError("Every benchmark must identify its independent reference")
    for test in negatives:
        if set(test) - {"name", "args", "named_args", "error_id", "reference"}:
            raise ContractError("Negative test has unsupported fields; numeric expectations belong in benchmarks")
        if not re_error_id(test.get("error_id")):
            raise ContractError("Negative test requires an exact MATLAB error identifier")
        if test["error_id"] in HARNESS_ERROR_IDS:
            raise ContractError("A negative test cannot expect a test-harness error identifier")


def re_error_id(value: Any) -> bool:
    import re
    return isinstance(value, str) and bool(re.fullmatch(r"[A-Za-z]\w*(?::[A-Za-z]\w*)+", value))


def _mstring(value: str) -> str:
    return '"' + value.replace('"', '""').replace("\r", " ").replace("\n", " ") + '"'


def _logical_literal(value: Any) -> bool:
    return isinstance(value, bool) or (isinstance(value, list) and bool(value) and all(_logical_literal(x) for x in value))


def build_runner(spec: dict) -> str:
    """Trusted driver: only spec literals are interpolated, never provider code."""
    validate_spec(spec)
    lines = [
        "% Trusted shm_agents benchmark driver. Execution output is outside the immutable bundle.",
        "outputDir = getenv('SHM_TEST_OUTPUT');", "nonce = getenv('SHM_RUN_NONCE');",
        "assert(~isempty(outputDir) && ~isempty(nonce), 'shm:RunnerEnvironment', 'Missing runner environment');",
        "report = struct();", "report.nonce = nonce;", "report.schema_version = 1;",
        "report.environment = struct('matlab_version',version,'computer',computer);",
        f"report.checkcode = checkcode('{spec['function_name']}.m','-id');",
        "report.checks = struct('name',{},'passed',{},'message',{});",
    ]
    cases = [("benchmark", test) for test in spec["benchmarks"]]
    cases += [("negative", test) for test in spec.get("negative_tests", [])]
    for i, (test_kind, test) in enumerate(cases, 1):
        args = [_literal(value) for value in test["args"]]
        args += [f"{key}={_literal(value)}" for key, value in test.get("named_args", {}).items()]
        call = f"[{', '.join(spec['outputs'])}] = {spec['function_name']}({', '.join(args)});"
        lines += [f"report.checks({i}).name = {_mstring(test['name'])};", f"report.checks({i}).passed = false;",
                  f"report.checks({i}).message = '';", "try"]
        if test_kind == "benchmark":
            lines.append("    " + call)
            for key, value in test["expected"].items():
                literal = _literal(value)
                if _logical_literal(value):
                    expression = f"islogical({key}) && isequal({key}, {literal})"
                else:
                    lines += [f"    expectedValue = {literal};", f"    actualValue = {key};"]
                    expression = ("isnumeric(actualValue) && isreal(actualValue) && "
                                  "isequal(size(actualValue),size(expectedValue)) && "
                                  "all(isfinite(actualValue(:))) && "
                                  f"all(abs(actualValue(:)-expectedValue(:)) <= {test.get('atol',1e-12)!r} + "
                                  f"{test.get('rtol',1e-10)!r}*abs(expectedValue(:)))")
                lines.append(f"    assert({expression}, 'shm:BenchmarkMismatch', {_mstring(key + ' differs from independent expected value')});")
            lines.append(f"    report.checks({i}).passed = true;")
        else:
            lines += ["    " + call, "    error('shm:ExpectedErrorMissing','Expected guard error was not raised');"]
        lines += ["catch exception"]
        if test_kind == "negative":
            lines += [f"    report.checks({i}).passed = strcmp(exception.identifier, {_mstring(test['error_id'])});"]
        lines += [f"    report.checks({i}).message = [exception.identifier ': ' exception.message];", "end"]
    lines += ["report.test_count = numel(report.checks);",
              "report.all_passed = report.test_count > 0 && all([report.checks.passed]);",
              "fileId = fopen(fullfile(outputDir,'runtime_result.json'),'w');",
              "assert(fileId ~= -1,'shm:ResultWrite','Could not create runtime report');",
              "fprintf(fileId,'%s',jsonencode(report));", "fclose(fileId);",
              "if ~report.all_passed", "    error('shm:TestsFailed','Independent MATLAB checks failed');", "end", ""]
    return "\n".join(lines)


def evidence_records(evidence: dict) -> dict[str, dict]:
    rows = []
    for key in ("records", "equations", "parameters", "assumptions", "evidence"):
        value = evidence.get(key, [])
        if isinstance(value, list):
            rows.extend(value)
    found: dict[str, dict] = {}
    for row in rows:
        if isinstance(row, dict):
            identity = row.get("evidence_id") or row.get("record_id") or row.get("equation_id") or row.get("parameter_id") or row.get("id")
            if identity:
                if identity in found and found[identity] != row:
                    raise ContractError("Conflicting evidence ID: " + str(identity))
                found[identity] = row
    return found


def validate_reviewed_evidence(evidence: dict, evidence_ids: list[str]) -> None:
    review = evidence.get("human_review")
    artifact_path = evidence.get("artifact_path")
    if not artifact_path:
        raise ContractError("Scientific authoring requires the exact saved evidence artifact_path")
    artifact = ensure_within(Path(artifact_path), PACKAGE_ROOT.parent)
    from .storage import read_json
    digest = hash_file(artifact)
    if digest != evidence.get("artifact_sha256"):
        raise ContractError("Reviewed evidence file changed after review")
    validate_approval(review, digest, "evidence")
    original = {k: v for k, v in evidence.items() if k not in {"human_review", "artifact_path", "artifact_sha256"}}
    if canonical_json(original) != canonical_json(read_json(artifact)):
        raise ContractError("Evidence payload differs from the reviewed artifact")
    if not set(evidence_ids).issubset(set(review.get("reviewed_record_ids", []))):
        raise ContractError("Human evidence review must explicitly cover each equation/parameter ID")


def trace_record(record: dict) -> dict:
    """Require a cited source location and a real content hash, never citation-only truth."""
    import re
    source_name, digest = record.get("source_path"), record.get("source_sha256")
    if not isinstance(source_name, str) or not source_name or not isinstance(digest, str) or not re.fullmatch(r"[a-f0-9]{64}", digest):
        raise ContractError("Every source evidence record needs source_path and source_sha256")
    location = {key: record[key] for key in ("page", "page_or_section", "section", "line_start", "line_end")
                if record.get(key) is not None}
    if not location:
        raise ContractError("Source evidence must cite a page, section or line location")
    if not isinstance(record.get("quote"), str) or not record["quote"].strip():
        raise ContractError("Source evidence must contain its cited passage")
    source = Path(source_name)
    if not source.is_absolute():
        source = PACKAGE_ROOT.parent / source
    source = ensure_within(source, PACKAGE_ROOT.parent)
    if not source.is_file() or hash_file(source) != digest:
        raise ContractError("Cited source is missing or changed: " + source_name)
    normalize = lambda value: " ".join(value.split())
    if source.suffix.lower() in {".m", ".md", ".txt", ".rst", ".csv"}:
        text = source.read_text(encoding="utf-8-sig")
        start, end = location.get("line_start"), location.get("line_end")
        if isinstance(start, bool) or isinstance(end, bool) or not isinstance(start, int) or not isinstance(end, int) or start <= 0 or end < start:
            raise ContractError("Text source citations require a valid line span")
        lines = text.splitlines()
        if end > len(lines):
            raise ContractError("Evidence line span exceeds its source")
        quoted_span = "\n".join(lines[start-1:end])
        if normalize(record["quote"]) not in normalize(quoted_span):
            raise ContractError("Evidence quote is absent from the cited source span")
    elif source.suffix.lower() == ".pdf":
        page = location.get("page")
        if isinstance(page, bool) or not isinstance(page, int) or page <= 0:
            raise ContractError("PDF evidence requires a positive page number")
        try:
            from pypdf import PdfReader
        except ImportError as exc:
            raise ContractError("PDF citation verification requires the optional pypdf dependency") from exc
        try:
            pdf = PdfReader(str(source))
            if page > len(pdf.pages):
                raise ContractError("Evidence PDF page exceeds its source")
            text = pdf.pages[page - 1].extract_text() or ""
        except ContractError:
            raise
        except Exception as exc:
            raise ContractError("Could not read the cited PDF page") from exc
        if not normalize(text) or normalize(record["quote"]) not in normalize(text):
            raise ContractError("Evidence quote is absent from the cited PDF page")
    else:
        raise ContractError("Unsupported cited source type; exact quote verification is required")
    return {"source_path": str(source), "source_sha256": digest, "location": location,
            "Doc_ID": record.get("Doc_ID"), "material": record.get("material"), "quote": record["quote"]}


class MatlabImplementationAgent:
    def __init__(self, generator=None, *, output_root: Path | None = None):
        self.generator = generator
        self.output_root = output_root

    def create_bundle(self, spec: dict, evidence: dict, output_dir: Path) -> dict:
        validate_spec(spec)
        validate_evidence(evidence)
        records = evidence_records(evidence)
        missing = set(spec["evidence_ids"]) - records.keys()
        if missing:
            raise ContractError("Missing source evidence records: " + ", ".join(sorted(missing)))
        traces = {x: trace_record(records[x]) for x in spec["evidence_ids"]}
        mode = spec.get("mode", "template")
        if mode not in {"template", "source", "llm"}:
            raise ContractError("mode must be template, source or llm")
        if mode != "source":
            validate_reviewed_evidence(evidence, spec["evidence_ids"])
        scope = bundle_scope(Path(output_dir), self.output_root)
        target = ensure_within(Path(output_dir), scope)
        if target.exists():
            raise ContractError("Bundle must be a new named directory inside staging")
        source_origin = None
        if mode == "source":
            source = Path(spec.get("source_path", ""))
            if not source.is_absolute():
                source = PACKAGE_ROOT.parent / source
            source = ensure_within(source, PACKAGE_ROOT.parent)
            if source.suffix.lower() != ".m" or not source.is_file():
                raise ContractError("source_path must identify an existing workspace MATLAB file")
            source_bytes = source.read_bytes()
            code = source_bytes.decode("utf-8-sig")
            source_origin = {"path": str(source), "sha256": hashlib.sha256(source_bytes).hexdigest()}
        elif mode == "template":
            if spec.get("template") != "mode_i_stress" or spec["function_name"] != "modeIStress" or spec["inputs"] != ["stressIntensity", "distance"] or spec["outputs"] != ["p"]:
                raise ContractError("Vetted mode_i_stress template has fixed function signature")
            code = (PACKAGE_ROOT / "templates" / "modeIStress.m").read_text(encoding="utf-8")
        else:
            if self.generator is None:
                raise ContractError("LLM authoring requires a configured JSON generator")
            generated = self.generator.generate_json(
                "Produce JSON {code:string, reasoning:string} containing one pure numeric MATLAB function matching the supplied spec. "
                "Implement only human-reviewed source equations. No files, networking, paths, eval, handles, scripts, objects or external calls. "
                "Tests/expected values are independent reviewer inputs and must not be generated or altered. Use double-quoted strings.",
                {"spec": spec, "reviewed_evidence": [records[x] for x in spec["evidence_ids"]]},
            )
            code = generated.get("code")
            if not isinstance(code, str) or not code.strip():
                raise ContractError("Generator did not return MATLAB function code")
        try:
            if signature(code) != (spec["function_name"], spec["inputs"], spec["outputs"]):
                raise ContractError("Source/generated function signature differs from specification")
        except ValueError as exc:
            raise ContractError(str(exc)) from exc
        issues = preflight(code, spec["function_name"], spec["inputs"], spec["outputs"])
        if mode != "source" and issues:
            raise ContractError("Generated/template source fails conservative preflight: " + "; ".join(issues))
        target.mkdir(parents=True, exist_ok=False)
        code_path = target / (spec["function_name"] + ".m")
        if mode == "source":
            # Preserve original bytes and checksum, including CRLF/encoding.
            code_path.write_bytes(source_bytes)
        else:
            code_path.write_text(code, encoding="utf-8", newline="\n")
        (target / "agent_runner.m").write_text(build_runner(spec), encoding="utf-8", newline="\n")
        write_json_once(target / "spec.json", spec, scope)
        write_json_once(target / "evidence.json", evidence, scope)
        files = [{"path": p.name, "sha256": hash_file(p)} for p in sorted(target.iterdir())]
        manifest = {
            "schema_version": 1, "agent": "MATLAB_IMPLEMENTATION", "created_at": utc_now(),
            "status": "NEEDS_REVIEW", "review_status": "NEEDS_REVIEW", "mode": mode,
            "function_specification": spec, "evidence_ids": spec["evidence_ids"],
            "evidence_sha256": hashlib.sha256(canonical_json(evidence)).hexdigest(),
            "source_evidence": [{"evidence_id": x, "record_sha256": hashlib.sha256(canonical_json(records[x])).hexdigest(), **traces[x]}
                                for x in spec["evidence_ids"]],
            "source_origin": source_origin, "files": files, "preflight_issues": issues,
            "claim": "Staged implementation; execution verification and physical validation are separate.",
        }
        write_json_once(target / "manifest.json", manifest, scope)
        return {"status": "NEEDS_REVIEW", "bundle_dir": str(target), "bundle_hash": hash_bundle(target),
                "manifest_path": str(target / "manifest.json"), "files": files}
