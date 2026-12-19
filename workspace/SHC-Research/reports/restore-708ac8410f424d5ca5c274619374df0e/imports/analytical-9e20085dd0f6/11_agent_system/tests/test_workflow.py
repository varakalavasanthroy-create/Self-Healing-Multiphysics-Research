from __future__ import annotations

import json
from pathlib import Path
import tempfile
import unittest

from shm_agents.config import Config
from shm_agents.contracts import hash_file
from shm_agents.manager import AgentManager, record_review
from shm_agents.errors import ApprovalError


PROJECT = Path(__file__).resolve().parents[2]
PACKAGE = PROJECT / "11_agent_system"


class WorkflowTests(unittest.TestCase):
    def setUp(self):
        runs = PACKAGE / "runs"
        runs.mkdir(exist_ok=True)
        self.temp = tempfile.TemporaryDirectory(prefix="run-synthetic-unit-fixture-", dir=runs)
        self.root = Path(self.temp.name)
        self.corpus = self.root / "corpus"
        self.corpus.mkdir()
        (self.corpus / "F01_fixture.md").write_text(
            "# Synthetic test fixture, not literature evidence\n"
            "Mode I crack stress for a homogeneous isotropic material.\n"
            "p = K_I / (2*pi*r)^0.5\n"
            "E = 3.0 GPa\n"
            "Assume homogeneous isotropic behavior.\n", encoding="utf-8")
        self.config = Config(PROJECT, (self.corpus,), self.root / "outputs")

    def tearDown(self):
        self.temp.cleanup()

    def test_offline_workflow_has_hashed_provenance_and_stops_at_review(self):
        manager = AgentManager(self.config)
        report = manager.pipeline("Mode I crack stress modulus")
        self.assertEqual(report["status"], "NEEDS_REVIEW")
        evidence = json.loads(Path(report["evidence_path"]).read_text())
        self.assertTrue(evidence["records"])
        self.assertTrue(all(row["review_status"] == "NEEDS_REVIEW" for row in evidence["records"]))
        run = json.loads(Path(report["report_path"]).read_text())
        self.assertEqual([row["agent"] for row in run["attempts"]], ["index", "research", "extraction"])
        for row in run["attempts"]:
            self.assertEqual(row["output"]["sha256"], hash_file(Path(row["output"]["path"])))
        self.assertEqual(run["scientific_validation"], "NOT_EXECUTED")

    def test_empty_corpus_does_not_become_completed_research(self):
        for file in self.corpus.iterdir():
            file.unlink()
        index_report = AgentManager(self.config).index()
        self.assertEqual(index_report["status"], "EMPTY_CORPUS")
        report = AgentManager(self.config).pipeline("shell rupture")
        self.assertIn(report["status"], {"NO_EVIDENCE", "NEEDS_EVIDENCE", "EMPTY_CORPUS"})

    def test_four_agents_stage_template_with_explicit_synthetic_review_only(self):
        extracted = AgentManager(self.config).extract("Mode I crack stress")
        evidence_path = Path(extracted["evidence_path"])
        evidence = json.loads(evidence_path.read_text())
        equation = next(row for row in evidence["records"] if row["kind"] == "EQUATION")
        # Unit fixture approvals exercise code paths; they never claim actual
        # user approval or promote the project's scientific corpus.
        review = record_review(self.config, evidence_path, "synthetic-unit-test-reviewer", "evidence", [equation["evidence_id"]])
        spec_path = self.root / "spec.json"
        spec_path.write_text(json.dumps({
            "mode": "template", "template": "mode_i_stress", "function_name": "modeIStress",
            "inputs": ["stressIntensity", "distance"], "outputs": ["p"],
            "evidence_ids": [equation["evidence_id"]],
            "benchmarks": [{"name": "closed form unit radius", "args": [1, 1],
                "expected": {"p": 0.3989422804014327}, "atol": 1e-12, "rtol": 1e-10,
                "reference": "Independent fixture hand calculation 1/sqrt(2*pi)"}],
            "negative_tests": [{"name": "zero distance", "args": [1, 0], "error_id": "shm:InvalidDistance"}]
        }), encoding="utf-8")
        implemented = AgentManager(self.config).implement(spec_path, evidence_path, Path(review["approval_path"]))
        self.assertEqual(implemented["status"], "NEEDS_REVIEW")
        bundle = Path(implemented["bundle_dir"])
        self.assertTrue((bundle / "modeIStress.m").is_file())
        tested = AgentManager(self.config).test(bundle)
        self.assertEqual(tested["status"], "NOT_EXECUTED")
        self.assertEqual(tested["scientific_validation"], "NOT_EXECUTED")

    def test_modified_evidence_blocks_old_review_and_retains_failed_attempt(self):
        report = AgentManager(self.config).extract("Mode I crack stress")
        evidence_path = Path(report["evidence_path"])
        evidence = json.loads(evidence_path.read_text())
        identity = evidence["records"][0]["evidence_id"]
        review = record_review(self.config, evidence_path, "synthetic-unit-test-reviewer", "evidence", [identity])
        # Simulate accidental external edit; application writes are append-only.
        evidence["query"] = "changed artifact"
        evidence_path.write_text(json.dumps(evidence), encoding="utf-8")
        with self.assertRaises(ApprovalError):
            AgentManager(self.config)._reviewed_evidence(evidence, evidence_path, Path(review["approval_path"]))

    def test_review_rejects_unknown_record_and_missing_record_selection(self):
        report = AgentManager(self.config).extract("Mode I crack stress")
        for ids in ([], ["EVID-invented"]):
            with self.assertRaises(ApprovalError):
                record_review(self.config, Path(report["evidence_path"]), "synthetic-unit-test-reviewer", "evidence", ids)

    def test_missing_spec_failure_is_auditable(self):
        report = AgentManager(self.config).implement(self.root / "missing.json")
        self.assertEqual(report["status"], "FAILED")
        run = json.loads(Path(report["report_path"]).read_text())
        self.assertEqual(run["attempts"][0]["status"], "FAILED")
        self.assertTrue(Path(run["attempts"][0]["output"]["path"]).is_file())


if __name__ == "__main__":
    unittest.main()
