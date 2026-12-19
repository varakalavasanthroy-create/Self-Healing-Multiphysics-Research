from pathlib import Path
import tempfile
import unittest

from shm_agents.extraction import RAGExtractionAgent, _numeric_parameters
from shm_agents.retrieval import CorpusIndex


class Generator:
    def __init__(self, function):
        self.function = function

    def generate_json(self, system, payload):
        return self.function(payload)


class ExtractionTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.corpus = self.root / "literature"
        self.corpus.mkdir()
        (self.corpus / "paper.md").write_text("# Shell modulus and rupture\nEpoxy shell E = 3.2 GPa.\nnu = 0.35\nsigma = F / A\nThe shell is assumed isotropic.\n", encoding="utf-8")
        self.index = CorpusIndex([self.corpus])
        self.index.build(self.root / "index.json")

    def tearDown(self):
        self.temp.cleanup()

    def generator(self, alterations):
        def response(payload):
            p = payload["passages"][0]
            candidate = {"kind": "PARAMETER", "passage_id": p["passage_id"], "quote": "Epoxy shell E = 3.2 GPa.",
                         "name": "E", "value": "3.2", "units": "GPa", "material": "Epoxy"}
            candidate.update(alterations)
            return {"candidates": [candidate]}
        return Generator(response)

    def test_offline_extracts_parameters_equations_assumptions_with_draft_status(self):
        report = RAGExtractionAgent(self.index).run("shell modulus")
        self.assertEqual(len(report["parameters"]), 2)
        self.assertEqual(len(report["equations"]), 1)
        self.assertEqual(len(report["assumptions"]), 1)
        parameter = next(p for p in report["parameters"] if p["name"] == "E")
        self.assertEqual((parameter["value"], parameter["units"]), ("3.2", "GPa"))
        self.assertEqual((parameter["line_start"], parameter["line_end"]), (2, 2))
        for record in report["records"]:
            self.assertEqual(record["review_status"], "NEEDS_REVIEW")
            self.assertIsNotNone(record["source_sha256"])
            self.assertEqual(record["evidence_id"], record["record_id"])
        dimensionless = next(p for p in report["parameters"] if p["name"] == "nu")
        self.assertIsNone(dimensionless["units"])
        self.assertIn("units_or_dimensionless_definition", dimensionless["unresolved_fields"])

    def test_wrong_requested_material_is_flagged_without_guessing(self):
        report = RAGExtractionAgent(self.index).run("shell", requested_material="PMMA")
        for record in report["records"]:
            self.assertEqual(record["applicability"], "REQUESTED_MATERIAL_NOT_ESTABLISHED")
            self.assertIsNone(record["material"])
            self.assertIn("requested_material_match", record["unresolved_fields"])

    def test_grounded_generation_accepted_and_hallucinations_rejected(self):
        agent = RAGExtractionAgent(self.index, self.generator({}))
        report = agent.run("shell")
        self.assertEqual(report["mode"], "RETRIEVAL_AUGMENTED_GENERATION")
        self.assertEqual(len(report["parameters"]), 1)
        for alterations, expected in (({"value": "32"}, "PARAMETER_VALUE_OR_UNIT_NOT_GROUNDED"),
                                     ({"units": "MPa"}, "PARAMETER_VALUE_OR_UNIT_NOT_GROUNDED"),
                                     ({"material": "PMMA"}, "MATERIAL_NOT_IN_QUOTE"),
                                     ({"passage_id": "FAKE"}, "UNKNOWN_PASSAGE_ID"),
                                     ({"line_end": 999}, "CITATION_FIELD_MISMATCH:line_end"),
                                     ({"Doc_ID": "D01"}, "CITATION_FIELD_MISMATCH:Doc_ID"),
                                     ({"quote": "E = 999 GPa"}, "QUOTE_NOT_IN_PASSAGE")):
            with self.subTest(alterations=alterations):
                report = RAGExtractionAgent(self.index, self.generator(alterations)).run("shell")
                self.assertEqual(report["records"], [])
                self.assertEqual(report["rejected_candidates"][0]["reason"], expected)

    def test_scalar_substring_and_ocr_reconstruction_rejected(self):
        (self.corpus / "other.md").write_text("# Other shell\nE = 13.2 GPa\nK = �� / �\n", encoding="utf-8")
        index = CorpusIndex([self.corpus])
        index.build(self.root / "other_index.json")
        def response(payload):
            p = next(p for p in payload["passages"] if "13.2" in p["text"])
            return {"candidates": [{"kind": "PARAMETER", "passage_id": p["passage_id"], "quote": "E = 13.2 GPa", "name": "E", "value": "3.2", "units": "GPa"},
                                   {"kind": "EQUATION", "passage_id": p["passage_id"], "quote": "K = �� / �", "expression": "K = F / A"}]}
        report = RAGExtractionAgent(index, Generator(response)).run("shell")
        self.assertEqual(report["records"], [])
        self.assertEqual(len(report["rejected_candidates"]), 2)

    def test_malformed_provider_fails_without_offline_substitution(self):
        agent = RAGExtractionAgent(self.index, Generator(lambda _: "bad JSON"))
        report = agent.run("shell")
        self.assertEqual(report["status"], "FAILED")
        self.assertEqual(report["records"], [])
        self.assertEqual(report["mode"], "RETRIEVAL_AUGMENTED_GENERATION_FAILED")

    def test_overlap_records_are_deduplicated_and_ids_stable(self):
        agent = RAGExtractionAgent(self.index)
        first = agent.run("shell")
        second = agent.run("shell")
        self.assertEqual([r["record_id"] for r in first["records"]], [r["record_id"] for r in second["records"]])
        self.assertEqual(len(first["records"]), len(set(r["record_id"] for r in first["records"])))

    def test_ambiguous_ranges_arithmetic_and_unreadable_formula_not_guessed(self):
        (self.corpus / "range.md").write_text("shell E = 3.2 ± 0.1 GPa\na = 2-5 mm\nb = 2 * x\nK = � / �", encoding="utf-8")
        index = CorpusIndex([self.corpus / "range.md"])
        index.build(self.root / "range_index.json")
        report = RAGExtractionAgent(index).run("shell")
        self.assertEqual(report["parameters"], [])
        self.assertEqual([record["expression"] for record in report["equations"]], ["b = 2 * x"])

    def test_no_hits_returns_no_evidence(self):
        self.assertEqual(RAGExtractionAgent(self.index).run("unicornfood")["status"], "NO_EVIDENCE")

    def test_compound_units_are_preserved_without_truncation(self):
        (self.corpus / "units.md").write_text("# Viscosity\nmu = 1 Pa·s\neta = 1.2 mPa*s\ng = 9.8 m/s^2\nbad = 2 MPa*s\n", encoding="utf-8")
        index = CorpusIndex([self.corpus / "units.md"])
        index.build(self.root / "units_index.json")
        records = RAGExtractionAgent(index).run("viscosity")["parameters"]
        by_name = {r["name"]: r for r in records}
        self.assertEqual(by_name["mu"]["units"], "Pa·s")
        self.assertEqual(by_name["eta"]["units"], "mPa*s")
        self.assertEqual(by_name["g"]["units"], "m/s^2")
        self.assertNotIn("bad", by_name)

    def test_arithmetic_ranges_and_uncertainty_are_not_scalar_parameters(self):
        ambiguous = (
            "E = 3 + 2 MPa", "E = 3 MPa + 2 MPa", "E = 3 - x",
            "E = 3 − 2 MPa", "E = 3 to 5 MPa", "E = 3 MPa through 5 MPa",
            "E = 3 between 5 and 7 MPa", "E = between 3 and 5 MPa",
            "E = 3 ± 0.2 MPa", "E = 3 (0.2) MPa", "E = 3.2(1) GPa",
            "E = 3 e -2 GPa", "E = 3 e+ GPa", "E = 3e+ GPa",
            "E = 3e GPa", "E = 3 e", "E = −3 MPa",
        )
        for text in ambiguous:
            with self.subTest(text=text):
                self.assertEqual(list(_numeric_parameters(text)), [])

    def test_explicit_scalars_and_complete_exponents_remain_verbatim(self):
        examples = (
            ("E = 3 MPa", "E", "3", "MPa"),
            ("E = -3.2e-2 GPa", "E", "-3.2e-2", "GPa"),
            ("nu = 0.35", "nu", "0.35", None),
            ("mu = 1.2 Pa·s", "mu", "1.2", "Pa·s"),
            ("g = 9.8 m/s^2", "g", "9.8", "m/s^2"),
            ("E = 3 MPa (measured).", "E", "3", "MPa"),
        )
        for text, name, value, units in examples:
            with self.subTest(text=text):
                self.assertEqual(list(_numeric_parameters(text)),
                                 [{"name": name, "value": value, "units": units}])

    def test_llm_scalar_cut_from_arithmetic_is_rejected(self):
        (self.corpus / "arithmetic.md").write_text("# Arithmetic shell\nE = 3 + 2 MPa\n", encoding="utf-8")
        index = CorpusIndex([self.corpus / "arithmetic.md"])
        index.build(self.root / "arithmetic_index.json")
        def response(payload):
            p = payload["passages"][0]
            return {"candidates": [{"kind": "PARAMETER", "passage_id": p["passage_id"],
                                    "quote": quote, "name": "E", "value": "3", "units": None}
                                   for quote in ("E = 3 + 2 MPa", "E = 3")]}
        report = RAGExtractionAgent(index, Generator(response)).run("shell")
        self.assertEqual(report["parameters"], [])
        self.assertEqual(len(report["rejected_candidates"]), 2)
        self.assertTrue(all(item["reason"] == "PARAMETER_VALUE_OR_UNIT_NOT_GROUNDED"
                            for item in report["rejected_candidates"]))

    def test_source_quoted_pure_math_function_is_allowed_no_execution(self):
        (self.corpus / "formula.md").write_text("# Crack stress\nsigma = K / sqrt(2*pi*r)\n", encoding="utf-8")
        index = CorpusIndex([self.corpus / "formula.md"])
        index.build(self.root / "formula_index.json")
        report = RAGExtractionAgent(index).run("stress")
        self.assertEqual(report["equations"][0]["expression"], "sigma = K / sqrt(2*pi*r)")


if __name__ == "__main__":
    unittest.main()
