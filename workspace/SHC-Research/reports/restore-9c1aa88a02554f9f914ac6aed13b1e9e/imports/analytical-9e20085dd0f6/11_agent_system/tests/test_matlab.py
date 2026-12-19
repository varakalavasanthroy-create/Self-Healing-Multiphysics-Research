from __future__ import annotations

from copy import deepcopy
from pathlib import Path
import tempfile
import unittest

from shm_agents.contracts import hash_file, utc_now
from shm_agents.errors import AgentError
from shm_agents.matlab import MatlabImplementationAgent, PACKAGE_ROOT, validate_spec, build_runner, trace_record, HARNESS_ERROR_IDS
from shm_agents.matlab_security import preflight
from shm_agents.storage import read_json, write_json_once


def fixture_approval(digest, kind="matlab_execution", record_ids=None):
    """Synthetic test input only; never authorize a real MATLAB process."""
    return {"approved": True, "artifact_sha256": digest, "reviewer": "Synthetic unit-test fixture",
            "reviewed_at": utc_now(), "actor_type": "human", "review_type": kind,
            "reviewed_record_ids": record_ids or []}


class MatlabFixture(unittest.TestCase):
    def setUp(self):
        (PACKAGE_ROOT / "staging").mkdir(exist_ok=True)
        self.temp = tempfile.TemporaryDirectory(prefix="unit-matlab-", dir=PACKAGE_ROOT / "staging")
        self.root = Path(self.temp.name)
        self.spec = read_json(PACKAGE_ROOT / "examples" / "matlab_spec_source.json")
        self.evidence = read_json(PACKAGE_ROOT / "examples" / "matlab_source_evidence.json")

    def tearDown(self):
        self.temp.cleanup()

    def bundle(self, name="bundle", spec=None, evidence=None, generator=None):
        return MatlabImplementationAgent(generator).create_bundle(spec or self.spec, evidence or self.evidence, self.root / name)

    def reviewed_evidence(self):
        original = self.root / "review-input.json"
        write_json_once(original, self.evidence, self.root)
        result = deepcopy(self.evidence)
        result.update(artifact_path=str(original), artifact_sha256=hash_file(original),
                      human_review=fixture_approval(hash_file(original), "evidence", self.spec["evidence_ids"]))
        return result


class TestMatlabImplementation(MatlabFixture):
    def test_exact_source_preserved_in_immutable_package(self):
        result = self.bundle()
        bundle = Path(result["bundle_dir"])
        original = PACKAGE_ROOT.parent / self.spec["source_path"]
        self.assertEqual(hash_file(original), hash_file(bundle / "crackPlaneStressField.m"))
        self.assertEqual(result["status"], "NEEDS_REVIEW")
        manifest = read_json(bundle / "manifest.json")
        self.assertEqual(manifest["source_origin"]["sha256"], hash_file(original))
        self.assertEqual(len(manifest["files"]), 4)
        self.assertEqual(manifest["source_evidence"][0]["source_sha256"], hash_file(original))
        with self.assertRaises(AgentError):
            self.bundle()

    def test_staging_escape_rejected(self):
        with self.assertRaises(AgentError):
            MatlabImplementationAgent().create_bundle(self.spec, self.evidence, PACKAGE_ROOT.parent / "outside-agent-output")

    def test_invalid_main_name_signature_and_empty_tests_rejected(self):
        for mutation in ({"function_name": "../escape"}, {"function_name": "assert"}, {"function_name": "Assert"}, {"function_name": "for"},
                         {"benchmarks": []}, {"function_name": "otherFunction"}):
            with self.subTest(mutation=mutation), self.assertRaises(AgentError):
                self.bundle(spec={**self.spec, **mutation})

    def test_missing_citation_hash_location_or_identity_rejected(self):
        for missing in ("source_sha256", "source_path", "line_start", "quote", "evidence_id"):
            evidence = deepcopy(self.evidence)
            evidence["records"][0].pop(missing)
            if missing == "evidence_id":
                evidence["records"][0].pop("record_id")
            if missing == "line_start":
                evidence["records"][0].pop("line_end")
            with self.subTest(missing=missing), self.assertRaises(AgentError):
                self.bundle(evidence=evidence)

    def test_template_requires_exact_reviewed_evidence(self):
        spec = read_json(PACKAGE_ROOT / "examples" / "matlab_spec_template.json")
        with self.assertRaises(AgentError):
            self.bundle(spec=spec)
        evidence = self.reviewed_evidence()
        result = self.bundle(spec=spec, evidence=evidence)
        self.assertTrue((Path(result["bundle_dir"]) / "modeIStress.m").exists())
        altered = deepcopy(evidence)
        altered["records"][0]["expression"] = "invented equation"
        with self.assertRaises(AgentError):
            self.bundle(name="altered", spec=spec, evidence=altered)

    def test_different_or_stale_evidence_review_rejected(self):
        spec = read_json(PACKAGE_ROOT / "examples" / "matlab_spec_template.json")
        reviewed = self.reviewed_evidence()
        reviewed["human_review"]["reviewed_record_ids"] = ["OTHER-ID"]
        with self.assertRaises(AgentError):
            self.bundle(spec=spec, evidence=reviewed)

    def test_false_quote_or_bad_line_span_rejected(self):
        for mutation in ({"quote": "fabricated scientific equation"}, {"line_start": 9999, "line_end": 9999}):
            evidence = deepcopy(self.evidence)
            evidence["records"][0].update(mutation)
            with self.subTest(mutation=mutation), self.assertRaises(AgentError):
                self.bundle(evidence=evidence)

    def test_llm_function_real_authoring_without_model_generated_tests(self):
        spec = {**read_json(PACKAGE_ROOT / "examples" / "matlab_spec_template.json"), "mode": "llm"}
        calls = []
        class Generator:
            def generate_json(inner, system, payload):
                calls.append((system, payload))
                return {"code": "function p = modeIStress(stressIntensity, distance)\np = stressIntensity./sqrt(2*pi*distance);\nend\n",
                        "benchmarks": [{"expected": {"p": 999}}]}
        result = self.bundle(spec=spec, evidence=self.reviewed_evidence(), generator=Generator())
        bundled = read_json(Path(result["bundle_dir"]) / "spec.json")
        self.assertEqual(bundled["benchmarks"], spec["benchmarks"])
        self.assertEqual(len(calls), 1)

    def test_unsafe_llm_code_rejected_before_any_bundle_write(self):
        spec = {**read_json(PACKAGE_ROOT / "examples" / "matlab_spec_template.json"), "mode": "llm"}
        class Generator:
            def generate_json(inner, system, payload):
                return {"code": 'function p = modeIStress(stressIntensity, distance)\nsystem("echo unsafe");\np=1;\nend'}
        with self.assertRaises(AgentError):
            self.bundle(spec=spec, evidence=self.reviewed_evidence(), generator=Generator())
        self.assertFalse((self.root / "bundle").exists())

    def test_benchmark_injection_nonfinite_or_bad_reference_rejected(self):
        for changes in ({"expected": {"field.p);system(\"x\")": 1}}, {"args": [float("inf"), 1]},
                        {"rtol": float("nan")}, {"reference": ""}):
            spec = deepcopy(self.spec)
            spec["benchmarks"][0].update(changes)
            with self.subTest(changes=changes), self.assertRaises(AgentError):
                validate_spec(spec)

    def test_benchmark_cannot_turn_mismatch_exception_into_pass(self):
        spec = deepcopy(self.spec)
        spec["benchmarks"][0].update(expected={"field.p": -999}, error_id="shm:BenchmarkMismatch")
        with self.assertRaisesRegex(AgentError, "unsupported fields"):
            build_runner(spec)

    def test_test_kinds_are_disjoint_and_cannot_expect_harness_failures(self):
        spec = deepcopy(self.spec)
        spec["negative_tests"][0]["expected"] = {"field.p": 1}
        with self.assertRaisesRegex(AgentError, "unsupported fields"):
            validate_spec(spec)
        for error_id in HARNESS_ERROR_IDS:
            spec = deepcopy(self.spec)
            spec["negative_tests"][0]["error_id"] = error_id
            with self.subTest(error_id=error_id), self.assertRaisesRegex(AgentError, "test-harness"):
                build_runner(spec)

    def test_unsupported_evidence_source_type_is_not_accepted_on_hash_alone(self):
        source = self.root / "unverified.bin"
        source.write_bytes(b"real content")
        record = {**self.evidence["records"][0], "source_path": str(source), "source_sha256": hash_file(source)}
        with self.assertRaisesRegex(AgentError, "Unsupported cited source"):
            trace_record(record)

    def test_pdf_citation_checks_page_and_actual_quote(self):
        try:
            from pypdf import PdfWriter
            from pypdf.generic import DictionaryObject, NameObject, DecodedStreamObject
        except ImportError:
            self.skipTest("Optional pypdf is unavailable")
        source = self.root / "evidence.pdf"
        writer = PdfWriter()
        page = writer.add_blank_page(width=300, height=200)
        font = DictionaryObject({NameObject("/Type"): NameObject("/Font"), NameObject("/Subtype"): NameObject("/Type1"),
                                 NameObject("/BaseFont"): NameObject("/Helvetica")})
        page[NameObject("/Resources")] = DictionaryObject({NameObject("/Font"): DictionaryObject({NameObject("/F1"): writer._add_object(font)})})
        stream = DecodedStreamObject()
        stream.set_data(b"BT /F1 12 Tf 20 100 Td (Verified E = 3 MPa) Tj ET")
        page[NameObject("/Contents")] = writer._add_object(stream)
        with source.open("wb") as handle:
            writer.write(handle)
        record = {**self.evidence["records"][0], "source_path": str(source), "source_sha256": hash_file(source),
                  "quote": "E = 3 MPa", "page": 1, "line_start": None, "line_end": None}
        self.assertEqual(trace_record(record)["location"], {"page": 1})
        for mutation in ({"page": 2}, {"page": 0}, {"page": True}, {"quote": "E = 100 MPa"}):
            with self.subTest(mutation=mutation), self.assertRaises(AgentError):
                trace_record({**record, **mutation})


class TestMatlabSecurity(unittest.TestCase):
    def test_pure_function_passes(self):
        code = 'function p = stressField(k,r)\np=k./sqrt(2*pi*r);\nend'
        self.assertEqual(preflight(code, "stressField", ["k", "r"], ["p"]), [])

    def test_sideeffect_families_denied(self):
        for statement in ('system("echo")', 'delete("x")', 'eval("1")', 'fopen("x")',
                          'addpath("x")', 'javaObject("x")', 'pyrun("x")', 'p=@sqrt',
                          'unlistedFunction(k)', 'foo bar', 'p = builtin("system","x")',
                          'p = str2func("system")', '!echo unsafe'):
            code = f'function p = stressField(k,r)\n{statement};\np=1;\nend'
            with self.subTest(statement=statement):
                self.assertTrue(preflight(code, "stressField", ["k", "r"], ["p"]))

    def test_comment_is_not_executed_code(self):
        code = 'function p = stressField(k,r)\n% system delete eval\np=k./sqrt(r);\nend'
        self.assertEqual(preflight(code, "stressField", ["k", "r"], ["p"]), [])

    def test_bare_and_forward_references_cannot_invoke_external_functions(self):
        for body in ("p = unlistedExternalFunction;", "p = later; later = 1;",
                     "if k>0\nlater=1;\nend\np=later;", "for j=1:k\nlater=1;\nend\np=later;",
                     "if unlistedExternalFunction\np=1;\nelse\np=2;\nend",
                     "p=unlistedExternalFunction + k;", "p=unlistedExternalFunction();"):
            code = "function p=stressField(k,r)\n" + body + "\nend"
            with self.subTest(body=body):
                self.assertTrue(preflight(code, "stressField", ["k", "r"], ["p"]))

    def test_defined_local_and_both_branch_assignments_remain_supported(self):
        for body in ("value=2e-3; p=k.*value;", "if k>0\nvalue=1;\nelse\nvalue=2;\nend\np=value;",
                     "p=[1e-3,2E+1;3,4];", "value=sqrt(r);p=value+k;"):
            code = "function p=stressField(k,r)\n" + body + "\nend"
            with self.subTest(body=body):
                self.assertEqual(preflight(code, "stressField", ["k", "r"], ["p"]), [])
