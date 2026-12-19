from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from shm_agents.research import ResearchAgent
from shm_agents.retrieval import CorpusIndex


class Generator:
    def __init__(self, response):
        self.response = response

    def generate_json(self, system, payload):
        return self.response(payload) if callable(self.response) else self.response


class ResearchTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.corpus = self.root / "literature"
        self.corpus.mkdir()
        (self.corpus / "paper.md").write_text("# Microcapsule rupture\nEpoxy shell E = 3.2 GPa.\n", encoding="utf-8")
        self.index = CorpusIndex([self.corpus])
        self.index.build(self.root / "index.json")

    def tearDown(self):
        self.temp.cleanup()

    def test_offline_report_contains_ranked_grounded_sources_and_gaps(self):
        report = ResearchAgent(self.index).run("shell rupture")
        self.assertEqual(report["status"], "RESEARCH_READY")
        self.assertEqual(len(report["ranked_sources"]), 1)
        self.assertIn("NEEDS_REVIEW", report["ranked_sources"][0]["applicability"])
        self.assertTrue(report["research_gaps"])
        self.assertEqual(report["online_metadata"], [])

    def test_llm_real_contract_accepts_exact_claim(self):
        def response(payload):
            p = payload["passages"][0]
            return {"claims": [{"statement": "Epoxy shell E = 3.2 GPa.", "quote": "Epoxy shell E = 3.2 GPa.", "passage_id": p["passage_id"]}]}
        report = ResearchAgent(self.index, Generator(response)).run("shell")
        self.assertEqual(len(report["claims"]), 1)
        self.assertEqual(report["claims"][0]["review_status"], "NEEDS_REVIEW")

    def test_false_citation_and_unsupported_summary_rejected(self):
        def response(payload):
            p = payload["passages"][0]
            return {"claims": [{"statement": "Epoxy shell E = 3.2 GPa.", "quote": "Epoxy shell E = 3.2 GPa.", "passage_id": "FAKE"},
                               {"statement": "Healing performance is experimentally validated.", "quote": p["text"], "passage_id": p["passage_id"]}]}
        report = ResearchAgent(self.index, Generator(response)).run("shell")
        self.assertEqual(report["claims"], [])
        self.assertEqual(report["status"], "PARTIAL")
        self.assertEqual(len(report["rejected_claims"]), 2)

    def test_malformed_provider_reports_failure_preserving_retrieval(self):
        report = ResearchAgent(self.index, Generator("not JSON object")).run("shell")
        self.assertEqual(report["status"], "FAILED")
        self.assertEqual(report["diagnostics"][0]["error"], "GENERATION_FAILED")
        self.assertTrue(report["cited_passages"])

    def test_no_hits_returns_no_evidence(self):
        report = ResearchAgent(self.index).run("unicornfood")
        self.assertEqual(report["status"], "NO_EVIDENCE")
        self.assertEqual(report["ranked_sources"], [])

    def test_online_metadata_kept_separate_and_network_failure_visible(self):
        agent = ResearchAgent(self.index)
        with patch.object(agent, "_online", return_value=[{"doi": "10.test/example", "evidence_kind": "DOI_METADATA_ONLY", "fulltext_verified": False}]):
            report = agent.run("shell", online=True)
            self.assertFalse(report["online_metadata"][0]["fulltext_verified"])
            self.assertTrue(all("doi" not in item for item in report["cited_passages"]))
        with patch.object(agent, "_online", side_effect=OSError("offline test")):
            self.assertEqual(agent.run("shell", online=True)["status"], "PARTIAL")

    def test_generation_failure_cannot_be_downgraded_by_metadata_result(self):
        for network_failure in (False, True):
            with self.subTest(network_failure=network_failure):
                agent = ResearchAgent(self.index, Generator("not JSON object"))
                patch_args = {"side_effect": OSError("offline test")} if network_failure else {"return_value": []}
                with patch.object(agent, "_online", **patch_args):
                    report = agent.run("shell", online=True)
                self.assertEqual(report["status"], "FAILED")
                self.assertEqual(report["claims"], [])
                self.assertTrue(report["cited_passages"])
                errors = {item["error"] for item in report["diagnostics"]}
                self.assertIn("GENERATION_FAILED", errors)
                self.assertEqual("ONLINE_METADATA_FAILED" in errors, network_failure)

    def test_no_hit_does_not_call_generator_or_become_partial_on_metadata_failure(self):
        def forbidden_call(_):
            self.fail("Generation must not run without retrieved evidence")
        agent = ResearchAgent(self.index, Generator(forbidden_call))
        with patch.object(agent, "_online", side_effect=OSError("offline test")):
            report = agent.run("unicornfood", online=True)
        self.assertEqual(report["status"], "NO_EVIDENCE")
        self.assertEqual(report["cited_passages"], [])
        self.assertEqual(report["diagnostics"][0]["error"], "ONLINE_METADATA_FAILED")


if __name__ == "__main__":
    unittest.main()
