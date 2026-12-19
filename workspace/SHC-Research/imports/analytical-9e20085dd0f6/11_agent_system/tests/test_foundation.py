from __future__ import annotations

from datetime import datetime, timedelta, timezone
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from shm_agents.config import Config
from shm_agents.contracts import hash_bundle, hash_file, utc_now, validate_approval, validate_evidence
from shm_agents.errors import ApprovalError, ConfigurationError, ContractError, PathSafetyError, ProviderError
from shm_agents.providers import OllamaGenerator
from shm_agents.storage import ensure_within, write_json_once


class FoundationTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)

    def tearDown(self):
        self.temp.cleanup()

    def approval(self, digest="a" * 64):
        # Explicitly synthetic human-attested unit fixture; no user review implied.
        return {"actor_type": "human", "reviewer": "synthetic-unit-test-reviewer", "approved": True,
                "review_type": "evidence", "artifact_sha256": digest, "reviewed_at": utc_now()}

    def test_immutable_artifact_cannot_overwrite_failed_attempt(self):
        target = self.root / "run" / "attempt.json"
        before = write_json_once(target, {"status": "FAILED"}, self.root)
        with self.assertRaises(FileExistsError):
            write_json_once(target, {"status": "PASSED"}, self.root)
        self.assertEqual(before, hash_file(target))
        self.assertEqual(json.loads(target.read_text())["status"], "FAILED")

    def test_confine_traversal_and_protected_directories(self):
        for bad in (self.root / ".." / "escape.json", self.root / ".git" / "config"):
            with self.assertRaises(PathSafetyError):
                ensure_within(bad, self.root)

    def test_reject_symlink_output(self):
        real = self.root / "real"
        real.mkdir()
        link = self.root / "link"
        try:
            link.symlink_to(real, target_is_directory=True)
        except OSError:
            self.skipTest("Creating symlinks requires Windows developer mode or a privilege")
        with self.assertRaises(PathSafetyError):
            ensure_within(link / "file.json", self.root)

    def test_approval_cannot_replay_against_other_content_or_operation(self):
        value = self.approval()
        validate_approval(value, "a" * 64, "evidence")
        for digest, kind in (("b" * 64, "evidence"), ("a" * 64, "matlab_execution")):
            with self.assertRaises(ApprovalError):
                validate_approval(value, digest, kind)
        value["reviewed_at"] = (datetime.now(timezone.utc) + timedelta(days=1)).isoformat()
        with self.assertRaises(ApprovalError):
            validate_approval(value, "a" * 64, "evidence")

    def test_bundle_digest_changes_for_added_or_modified_files(self):
        bundle = self.root / "bundle"
        bundle.mkdir()
        (bundle / "model.m").write_text("function y=model(x)\ny=x;\nend", encoding="utf-8")
        first = hash_bundle(bundle)
        (bundle / "tests.m").write_text("assert(false)", encoding="utf-8")
        self.assertNotEqual(first, hash_bundle(bundle))
        second = hash_bundle(bundle)
        (bundle / "model.m").write_text("function y=model(x)\ny=2*x;\nend", encoding="utf-8")
        self.assertNotEqual(second, hash_bundle(bundle))

    def test_agents_cannot_self_promote_evidence(self):
        with self.assertRaises(ContractError):
            validate_evidence({"records": [{"review_status": "SUPPORTED"}]})
        with self.assertRaises(ContractError):
            validate_evidence({"records": [{"review_status": "NEEDS_REVIEW"}]})
        validate_evidence({"records": []})

    def test_configuration_rejects_corpus_overwrite_and_secrets(self):
        config_path = self.root / "config.json"
        for raw in ({"output_root": "research/PAPER_BY_PAPER_EXTRACTION"},
                    {"provider": {"mode": "ollama", "api_key": "fixture-secret"}}):
            raw["workspace"] = str(self.root)
            config_path.write_text(json.dumps(raw), encoding="utf-8")
            with self.assertRaises(ConfigurationError):
                Config.load(config_path)

    def test_provider_uses_documented_chat_contract_and_parses_json(self):
        class Response:
            def __enter__(self): return self
            def __exit__(self, *args): return False
            def read(self, *args): return b'{"message":{"content":"{\\"records\\":[]}"}}'
        captured = []
        def open_fixture(request, timeout):
            captured.append(json.loads(request.data))
            return Response()
        with patch("shm_agents.providers.urlopen", side_effect=open_fixture):
            result = OllamaGenerator("http://localhost:11434", "fixture-model").generate_json("system", {"query": "test"})
        self.assertEqual(result, {"records": []})
        self.assertEqual(captured[0]["format"], "json")
        self.assertIs(captured[0]["stream"], False)
        self.assertEqual([x["role"] for x in captured[0]["messages"]], ["system", "user"])

    def test_provider_rejects_malformed_json_without_silent_fallback(self):
        class Response:
            def __enter__(self): return self
            def __exit__(self, *args): return False
            def read(self, *args): return b'{"message":{"content":"invalid"}}'
        with patch("shm_agents.providers.urlopen", return_value=Response()):
            with self.assertRaises(ProviderError):
                OllamaGenerator("http://localhost:11434", "fixture-model").generate_json("system", {})


if __name__ == "__main__":
    unittest.main()
