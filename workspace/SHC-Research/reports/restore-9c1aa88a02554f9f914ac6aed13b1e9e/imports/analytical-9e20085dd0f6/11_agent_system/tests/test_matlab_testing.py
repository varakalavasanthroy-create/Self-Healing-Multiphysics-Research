from __future__ import annotations

from copy import deepcopy
import json
import os
from pathlib import Path
import subprocess
from unittest.mock import Mock, patch

from shm_agents.contracts import hash_bundle, hash_file
from shm_agents.matlab_testing import MatlabTestingAgent
from shm_agents.storage import canonical_json, read_json
from test_matlab import MatlabFixture, fixture_approval


class TestMatlabTesting(MatlabFixture):
    def setUp(self):
        super().setUp()
        self.created = self.bundle()
        self.bundle_path = Path(self.created["bundle_dir"])
        self.executable = self.root / "bin" / "matlab.exe"
        self.executable.parent.mkdir()
        self.executable.write_bytes(b"synthetic mock executable: NEVER launch")
        self.agent = MatlabTestingAgent(self.executable, timeout=1)
        self.approval = fixture_approval(hash_bundle(self.bundle_path))

    def fake_popen(self, *, kind="valid", returncode=0):
        def launch(command, **kwargs):
            self.assertFalse(kwargs["shell"])
            self.assertEqual(command[-1], "agent_runner")
            attempt = Path(kwargs["env"]["SHM_TEST_OUTPUT"])
            names = [x["name"] for x in self.spec["benchmarks"] + self.spec["negative_tests"]]
            result = {"nonce": kwargs["env"]["SHM_RUN_NONCE"], "schema_version": 1,
                      "environment": {"matlab_version": "synthetic test fixture"}, "checkcode": [],
                      "checks": [{"name": name, "passed": True, "message": ""} for name in names],
                      "test_count": len(names), "all_passed": True}
            if kind == "empty":
                result.update(checks=[], test_count=0)
            elif kind == "failed":
                result["checks"][0]["passed"] = False
                result["all_passed"] = False
            elif kind == "forged":
                result["nonce"] = "not-this-attempt"
            elif kind == "renamed":
                result["checks"][0]["name"] = "unapproved criterion"
            if kind != "missing":
                (attempt / "runtime_result.json").write_text(json.dumps(result), encoding="utf-8")
            process = Mock()
            process.returncode = returncode
            process.poll.return_value = returncode
            process.communicate.return_value = ("stdout", "stderr")
            return process
        return launch

    def test_static_pass_never_implies_matlab_execution(self):
        result = self.agent.run(self.bundle_path)
        self.assertEqual(result["status"], "NOT_EXECUTED")
        self.assertFalse(result["executed"])
        self.assertEqual(result["static_checks"]["status"], "PASSED")
        self.assertEqual(result["scientific_validation"], "NOT_PERFORMED")

    def test_execution_without_exact_bundle_human_approval_blocked(self):
        for approval in (None, {**self.approval, "artifact_sha256": "0"*64},
                         {**self.approval, "actor_type": "agent"}):
            with self.subTest(approval=approval), patch("shm_agents.matlab_testing.subprocess.Popen") as process:
                result = self.agent.run(self.bundle_path, execute=True, approval=approval)
                self.assertEqual(result["status"], "BLOCKED")
                process.assert_not_called()

    def test_missing_matlab_is_not_executed(self):
        result = MatlabTestingAgent(None).run(self.bundle_path, execute=True, approval=self.approval)
        self.assertEqual(result["status"], "NOT_EXECUTED")
        self.assertFalse(result["executed"])

    def test_renamed_executable_is_blocked(self):
        wrong = self.root / "tool.exe"
        wrong.write_bytes(b"fixture")
        result = MatlabTestingAgent(wrong).run(self.bundle_path, execute=True, approval=self.approval)
        self.assertEqual(result["status"], "BLOCKED")

    def test_tampered_source_fails_checksum_before_launch(self):
        path = self.bundle_path / "crackPlaneStressField.m"
        path.write_text(path.read_text() + "\n% changed", encoding="utf-8")
        result = self.agent.run(self.bundle_path, execute=True, approval=self.approval)
        self.assertEqual(result["status"], "FAILED")
        self.assertFalse(result["executed"])

    def test_forged_runner_with_rehashed_manifest_still_fails(self):
        runner = self.bundle_path / "agent_runner.m"
        runner.write_text('system("echo unauthorized");', encoding="utf-8")
        manifest_path = self.bundle_path / "manifest.json"
        manifest = read_json(manifest_path)
        for entry in manifest["files"]:
            if entry["path"] == runner.name:
                entry["sha256"] = hash_file(runner)
        manifest_path.write_bytes(canonical_json(manifest))
        result = self.agent.run(self.bundle_path)
        self.assertEqual(result["status"], "FAILED")
        self.assertIn("Runner differs", " ".join(result["static_checks"]["issues"]))

    def test_path_traversal_manifest_is_rejected(self):
        manifest_path = self.bundle_path / "manifest.json"
        manifest = read_json(manifest_path)
        manifest["files"][0]["path"] = "../../secret.m"
        manifest_path.write_bytes(canonical_json(manifest))
        result = self.agent.run(self.bundle_path)
        self.assertEqual(result["status"], "FAILED")

    def test_sideeffects_source_cannot_execute_even_if_approval_rehashed(self):
        source = self.bundle_path / "crackPlaneStressField.m"
        source.write_text('function field = crackPlaneStressField(stressIntensity, distance, options)\nsystem("echo x");\nfield=struct();\nend', encoding="utf-8")
        manifest_path = self.bundle_path / "manifest.json"
        manifest = read_json(manifest_path)
        for entry in manifest["files"]:
            if entry["path"] == source.name:
                entry["sha256"] = hash_file(source)
        manifest["source_origin"]["sha256"] = hash_file(source)
        manifest_path.write_bytes(canonical_json(manifest))
        result = self.agent.run(self.bundle_path, execute=True, approval=fixture_approval(hash_bundle(self.bundle_path)))
        self.assertEqual(result["status"], "FAILED")
        self.assertFalse(result["executed"])

    def test_actual_success_requires_all_independent_criteria(self):
        with patch("shm_agents.matlab_testing.subprocess.Popen", side_effect=self.fake_popen()):
            result = self.agent.run(self.bundle_path, execute=True, approval=self.approval)
        self.assertEqual(result["status"], "PASSED")
        self.assertTrue(result["executed"])
        self.assertEqual(hash_bundle(self.bundle_path), self.approval["artifact_sha256"])
        self.assertNotIn(self.bundle_path, Path(result["attempt_dir"]).parents)

    def test_matlab_preferences_are_attempt_scoped_child_environment_only(self):
        original_environment = dict(os.environ)
        launch = self.fake_popen()
        observed = {}
        def inspect_launch(command, **kwargs):
            preferences = Path(kwargs["env"]["MATLAB_PREFDIR"])
            attempt = Path(kwargs["env"]["SHM_TEST_OUTPUT"])
            self.assertEqual(preferences.parent, attempt)
            self.assertTrue(preferences.is_dir())
            self.assertNotIn(self.bundle_path, preferences.parents)
            self.assertEqual(dict(os.environ), original_environment)
            observed["preferences"] = preferences
            return launch(command, **kwargs)
        with patch("shm_agents.matlab_testing.subprocess.Popen", side_effect=inspect_launch):
            result = self.agent.run(self.bundle_path, execute=True, approval=self.approval)
        self.assertEqual(result["status"], "PASSED")
        self.assertEqual(result["preferences_dir"], str(observed["preferences"]))
        self.assertEqual(dict(os.environ), original_environment)

    def test_missing_empty_forged_failed_or_nonzero_runtime_never_pass(self):
        for kind, returncode in (("missing", 0), ("empty", 0), ("forged", 0), ("renamed", 0),
                                 ("failed", 0), ("valid", 1)):
            with self.subTest(kind=kind, returncode=returncode), patch(
                    "shm_agents.matlab_testing.subprocess.Popen", side_effect=self.fake_popen(kind=kind, returncode=returncode)):
                result = self.agent.run(self.bundle_path, execute=True, approval=self.approval)
                self.assertEqual(result["status"], "FAILED")

    def test_timeout_terminates_tree_and_records_failure(self):
        process = Mock()
        process.communicate.side_effect = [subprocess.TimeoutExpired("matlab", 1), ("partial", "timeout")]
        with patch("shm_agents.matlab_testing.subprocess.Popen", return_value=process), patch.object(self.agent, "_terminate_tree") as terminate:
            result = self.agent.run(self.bundle_path, execute=True, approval=self.approval)
        terminate.assert_called_once_with(process)
        self.assertEqual(result["status"], "FAILED")
        self.assertTrue(result["timeout"])
        self.assertTrue((Path(result["attempt_dir"]) / "stdout.log").is_file())
