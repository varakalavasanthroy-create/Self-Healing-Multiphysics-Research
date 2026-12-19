"""Agent orchestration with append-only attempts and explicit review boundaries."""
from __future__ import annotations

from copy import deepcopy
from pathlib import Path
from typing import Any, Callable
from uuid import uuid4

from .config import Config
from .contracts import hash_bundle, hash_file, utc_now, validate_approval, validate_evidence
from .errors import AgentError, ApprovalError
from .providers import create_generator
from .storage import ensure_within, read_json, write_json_once


def file_input(path: Path) -> dict:
    try:
        return {"path": str(path), "sha256": hash_file(path)}
    except OSError as exc:
        return {"path": str(path), "unavailable": type(exc).__name__}


def result_reason(result: dict, success_reason: str) -> str:
    if result.get("status") == "FAILED":
        error = result.get("error")
        return result.get("reason") or (error.get("message") if isinstance(error, dict) else None) or "Agent failed; inspect the saved attempt and diagnostics"
    return success_reason


class AgentManager:
    def __init__(self, config: Config):
        self.config = config
        self.generator = create_generator(config.provider)
        self.run_id = "run-" + uuid4().hex
        self.run_dir = ensure_within(config.output_root / self.run_id, config.workspace)
        self.artifacts: list[dict[str, str]] = []
        self.attempts: list[dict[str, Any]] = []
        self.started_at = utc_now()

    def _persist(self, name: str, value: dict) -> Path:
        path = self.run_dir / name
        digest = write_json_once(path, value, self.config.workspace)
        self.artifacts.append({"path": str(path), "sha256": digest})
        return path

    def _attempt(self, agent: str, inputs: dict, action: Callable[[], dict]) -> tuple[dict, Path]:
        number = len(self.attempts) + 1
        started = utc_now()
        try:
            result = action()
            if not isinstance(result, dict):
                raise AgentError(f"{agent} returned a non-object result")
            artifact = self._persist(f"{number:02d}-{agent}.json", result)
            status = result.get("status", "NEEDS_REVIEW")
            error = None
        except Exception as exc:
            error = {"class": type(exc).__name__, "message": str(exc) if isinstance(exc, AgentError) else "Agent failed; inspect configuration and retained inputs"}
            result = {"status": "FAILED", "error": error}
            artifact = self._persist(f"{number:02d}-{agent}.json", result)
            status = "FAILED"
        attempt = {"run_id": self.run_id, "attempt": number, "agent": agent,
                   "started_at": started, "ended_at": utc_now(), "status": status,
                   "inputs": inputs, "output": {"path": str(artifact), "sha256": hash_file(artifact)}, "error": error}
        self._persist(f"attempt-{number:02d}.json", attempt)
        self.attempts.append(attempt)
        return result, artifact

    def finish(self, status: str, reason: str, **extra) -> dict:
        report = {"run_id": self.run_id, "status": status, "reason": reason,
                  "started_at": self.started_at, "ended_at": utc_now(),
                  "scientific_validation": "NOT_EXECUTED", "provider_mode": self.config.provider.get("mode", "offline"),
                  "attempts": self.attempts, "artifacts": self.artifacts.copy(), **extra}
        path = self._persist("run.json", report)
        return {"run_id": self.run_id, "status": status, "reason": reason, "report_path": str(path),
                "scientific_validation": "NOT_EXECUTED", **extra}

    def _index(self, index_path: Path | None = None):
        from .retrieval import CorpusIndex
        inventory = self.config.workspace / "01_literature/full_corpus/MASTER_PDF_INVENTORY.csv"
        index = CorpusIndex(self.config.corpus_roots, inventory_path=inventory if inventory.is_file() else None)
        if index_path:
            result, artifact = self._attempt("index-load", {"index": file_input(index_path)},
                                            lambda: {"status": "INDEXED", "loaded": bool(index.load(index_path))})
            if result.get("status") == "FAILED":
                raise AgentError(f"Corpus index loading failed; see {artifact}")
            return index, {**file_input(index_path), "status": "INDEXED", "coverage": index.data.get("coverage", {})}
        target = ensure_within(self.run_dir / "corpus-index.json", self.config.workspace)
        target.parent.mkdir(parents=True, exist_ok=True)
        result, artifact = self._attempt("index", {}, lambda: index.build(target))
        if result.get("status") == "FAILED":
            raise AgentError(f"Corpus indexing failed; see {artifact}")
        if target.exists():
            self.artifacts.append({"path": str(target), "sha256": hash_file(target)})
        return index, {"path": str(target), "sha256": hash_file(target), "status": result.get("status"),
                       "coverage": result.get("coverage", {})}

    def index(self) -> dict:
        try:
            _, reference = self._index()
            status = "EMPTY_CORPUS" if reference.get("status") == "EMPTY_CORPUS" else (
                "COMPLETED" if reference.get("coverage", {}).get("complete") else "PARTIAL")
            return self.finish(status, "Corpus index created; inspect coverage and unreadable sources", index_path=reference["path"],
                               coverage=reference.get("coverage", {}))
        except AgentError as exc:
            return self.finish("FAILED", str(exc))

    def research(self, query: str, *, top_k: int = 5, online: bool = False, index_path: Path | None = None) -> dict:
        from .research import ResearchAgent
        try:
            index, reference = self._index(index_path)
        except AgentError as exc:
            return self.finish("FAILED", str(exc))
        result, artifact = self._attempt("research", {"query": query, "index": reference},
            lambda: ResearchAgent(index, self.generator).run(query, top_k=top_k, online=online))
        return self.finish(result.get("status", "NEEDS_REVIEW"), result_reason(result, "Research shortlist requires source-level review"), research_path=str(artifact))

    def extract(self, query: str, *, top_k: int = 8, requested_material: str | None = None,
                index_path: Path | None = None) -> dict:
        from .extraction import RAGExtractionAgent
        try:
            index, reference = self._index(index_path)
        except AgentError as exc:
            return self.finish("FAILED", str(exc))
        def extract_action():
            result = RAGExtractionAgent(index, self.generator).run(query, top_k=top_k, requested_material=requested_material)
            validate_evidence(result)
            return result
        result, artifact = self._attempt("extraction", {"query": query, "index": reference}, extract_action)
        return self.finish(result.get("status", "NEEDS_REVIEW"), result_reason(result, "Extracted records are drafts requiring human review"), evidence_path=str(artifact))

    def _reviewed_evidence(self, evidence: dict, evidence_path: Path | None, approval_path: Path | None) -> dict:
        validate_evidence(evidence)
        reviewed = deepcopy(evidence)
        if approval_path:
            if not evidence_path:
                raise ApprovalError("Evidence approval requires the exact saved evidence artifact")
            digest = hash_file(evidence_path)
            approval = read_json(approval_path)
            validate_approval(approval, digest, "evidence")
            reviewed["human_review"] = approval
            reviewed["artifact_sha256"] = digest
            reviewed["artifact_path"] = str(evidence_path)
        return reviewed

    def _implementation(self, spec_path: Path, evidence_path: Path | None, approval_path: Path | None) -> tuple[dict, Path]:
        from .matlab import MatlabImplementationAgent
        inputs = {"spec": file_input(spec_path)}
        if evidence_path:
            inputs["evidence"] = file_input(evidence_path)
        if approval_path:
            inputs["evidence_approval"] = file_input(approval_path)
        def create():
            evidence = read_json(evidence_path) if evidence_path else {"status": "NEEDS_REVIEW", "records": []}
            reviewed = self._reviewed_evidence(evidence, evidence_path, approval_path)
            target = ensure_within(self.run_dir / "matlab-bundle", self.config.workspace)
            return MatlabImplementationAgent(self.generator, output_root=self.config.output_root).create_bundle(read_json(spec_path), reviewed, target)
        result, artifact = self._attempt("matlab-implementation", inputs, create)
        if result.get("bundle_dir"):
            bundle = ensure_within(Path(result["bundle_dir"]), self.config.workspace)
            self.artifacts.append({"path": str(bundle), "sha256": hash_bundle(bundle)})
        return result, artifact

    def implement(self, spec_path: Path, evidence_path: Path | None = None, approval_path: Path | None = None) -> dict:
        result, artifact = self._implementation(spec_path, evidence_path, approval_path)
        return self.finish(result.get("status", "NEEDS_REVIEW"), result_reason(result, "MATLAB bundle staged for code and benchmark review"),
                           implementation_path=str(artifact), bundle_dir=result.get("bundle_dir"))

    def _testing(self, bundle_dir: Path, execute: bool, approval_path: Path | None) -> tuple[dict, Path]:
        from .matlab_testing import MatlabTestingAgent
        inputs = {"bundle": {"path": str(bundle_dir)}, "execute_requested": execute}
        if approval_path:
            inputs["execution_approval"] = file_input(approval_path)
        def test():
            bundle = ensure_within(bundle_dir, self.config.workspace)
            digest = hash_bundle(bundle)
            inputs["bundle"]["sha256"] = digest
            approval = read_json(approval_path) if approval_path else None
            if execute:
                validate_approval(approval, digest, "matlab_execution")
            return MatlabTestingAgent(self.config.matlab_executable, self.config.matlab_timeout,
                                      output_root=self.config.output_root).run(bundle, execute=execute, approval=approval)
        return self._attempt("matlab-testing", inputs, test)

    def test(self, bundle_dir: Path, execute: bool = False, approval_path: Path | None = None) -> dict:
        result, artifact = self._testing(bundle_dir, execute, approval_path)
        return self.finish(result.get("status", "NOT_EXECUTED"),
            result_reason(result, "MATLAB verification report; physical validation remains unavailable"), testing_path=str(artifact))

    def pipeline(self, query: str, *, spec_path: Path | None = None, top_k: int = 8,
                 online: bool = False, index_path: Path | None = None, requested_material: str | None = None) -> dict:
        from .research import ResearchAgent
        from .extraction import RAGExtractionAgent
        try:
            index, reference = self._index(index_path)
        except AgentError as exc:
            return self.finish("FAILED", str(exc))
        research, research_path = self._attempt("research", {"query": query, "index": reference},
            lambda: ResearchAgent(index, self.generator).run(query, top_k=top_k, online=online))
        if research.get("status") == "FAILED":
            return self.finish("FAILED", "Research failed; extraction was not started")
        if research.get("status") in {"NO_EVIDENCE", "NEEDS_EVIDENCE", "EMPTY_CORPUS"}:
            return self.finish(research["status"], "No relevant source evidence; narrow the query or configure the corpus",
                               research_path=str(research_path))
        def extract_action():
            result = RAGExtractionAgent(index, self.generator).run(query, top_k=top_k, requested_material=requested_material)
            validate_evidence(result)
            return result
        evidence, evidence_path = self._attempt("extraction", {"query": query, "research_sha256": hash_file(research_path)}, extract_action)
        if evidence.get("status") == "FAILED":
            return self.finish("FAILED", "Extraction failed; implementation was not started", evidence_path=str(evidence_path))
        if evidence.get("status") in {"NO_EVIDENCE", "NEEDS_EVIDENCE", "EMPTY_CORPUS"} or not evidence.get("records"):
            return self.finish("NEEDS_EVIDENCE", "No extractable cited records; inspect diagnostics and research a narrower question",
                               evidence_path=str(evidence_path))
        if not spec_path:
            return self.finish("NEEDS_REVIEW", "Review evidence and provide a MATLAB specification to continue", evidence_path=str(evidence_path))
        # Source mode can stage an exact source without scientific promotion. All new
        # equation implementation waits for a separate explicit evidence review.
        if read_json(spec_path).get("mode") != "source":
            return self.finish("NEEDS_REVIEW", "Save a human evidence review, then run implement with the same evidence artifact",
                evidence_path=str(evidence_path), spec_path=str(spec_path))
        implementation, implementation_path = self._implementation(spec_path, evidence_path, None)
        if implementation.get("status") == "FAILED" or not implementation.get("bundle_dir"):
            return self.finish("FAILED", "MATLAB staging failed", implementation_path=str(implementation_path))
        tests, test_path = self._testing(Path(implementation["bundle_dir"]), False, None)
        return self.finish("FAILED" if tests.get("status") == "FAILED" else "NEEDS_REVIEW",
            "Four-agent workflow staged; MATLAB execution requires a separate reviewed bundle approval",
            evidence_path=str(evidence_path), bundle_dir=implementation["bundle_dir"], testing_path=str(test_path))


def record_review(config: Config, artifact: Path, reviewer: str, review_type: str,
                  record_ids: list[str] | None = None) -> dict:
    """Record a decision explicitly asserted by a human invoking the review command."""
    artifact = ensure_within(artifact, config.workspace)
    digest = hash_bundle(artifact) if artifact.is_dir() else hash_file(artifact)
    approval = {"actor_type": "human", "reviewer": reviewer, "approved": True,
                "review_type": review_type, "reviewed_at": utc_now(), "artifact_sha256": digest,
                "artifact_path": str(artifact), "reviewed_record_ids": record_ids or []}
    validate_approval(approval, digest, review_type)
    if review_type == "evidence" and not record_ids:
        raise ApprovalError("Evidence review must name the reviewed records using --record-id")
    if review_type == "evidence":
        evidence = read_json(artifact)
        known = {str(row.get("evidence_id", row.get("record_id", row.get("id", ""))))
                 for key in ("records", "equations", "parameters", "assumptions", "evidence")
                 for row in evidence.get(key, []) if isinstance(row, dict)}
        missing = set(record_ids or []) - known
        if missing:
            raise ApprovalError(f"Review names unknown evidence records: {sorted(missing)}")
    path = config.output_root / ("review-" + uuid4().hex) / "approval.json"
    write_json_once(path, approval, config.workspace)
    return {"status": "COMPLETED", "approval_path": str(path), "artifact_sha256": digest,
            "review_type": review_type, "reason": "Human-attested review recorded for the exact artifact digest"}
