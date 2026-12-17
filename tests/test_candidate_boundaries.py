"""Candidate replay is executable engineering evidence, not a safety sandbox."""
import copy
import hashlib
import importlib.util
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

from tools import check_doc_sync
from tools.aisp_validate import _normalize_rel, validate_skill


ROOT = Path(__file__).resolve().parents[1]
CREATOR = ROOT / "examples/aisp/aisp_creator_evolution_aisp"
SPEC = importlib.util.spec_from_file_location("candidate_boundary_gate", CREATOR / "scripts/check_generated_candidate.py")
gate = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(gate)


def report():
    return {"results": [], "artifacts": {}}


def evidence(root, cases, entries=None):
    (root / "evals").mkdir(exist_ok=True)
    entries = entries if entries is not None else [{"path": "task.py", "cases": cases}]
    (root / "evals/script-behavior.json").write_text(json.dumps({"scripts": entries}), encoding="utf-8")
    return {"aisp_contract": {"resources": [
        {"path": "task.py", "kind": "script", "mode": "execute_only"},
        {"path": "evals/script-behavior.json", "kind": "eval", "mode": "read_only"},
    ]}}


def good_cases():
    return [{"name": kind, "kind": kind, "argv": ["python", "-B", "task.py"], "expected_exit": 0}
            for kind in ("positive", "boundary", "failure")]


class CandidateBoundaryTests(unittest.TestCase):
    def test_runtime_caches_fail_both_package_residue_checks(self):
        spec = importlib.util.spec_from_file_location("privacy_cache_simulator", CREATOR / "scripts/simulate_aisp_flow.py")
        simulator = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(simulator)
        for folder, forbidden in ((".soulrun_cache", True), (".execution_cache", True),
                                  (".SOULRUN_CACHE", True), (".Execution_Cache", True),
                                  (".SOULRUN_CACHE_notes", False),
                                  (".evolution_snapshot", True), (".version_history", True),
                                  ("__pycache__", True), ("evals/runtime-traces", False),
                                  ("data", False), ("aisp_reports", False)):
            with self.subTest(folder=folder), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                path = root / "nested" / folder
                path.mkdir(parents=True)
                (path / "fixture.json").write_text("{}", encoding="utf-8")
                result = report()
                gate.check_cache(root, result)
                self.assertEqual(gate.has_failures(result), forbidden)
                if forbidden:
                    self.assertEqual({item["code"] for item in result["results"]}, {"AISP_E_CANDIDATE_CACHE_RESIDUE"})
                simulation = {"static": {}, "failures": []}
                simulator.check_no_cache_residue(root, simulation)
                self.assertEqual(bool(simulation["failures"]), forbidden)
                self.assertEqual(simulation["static"]["cache_residue_dirs"], int(forbidden))

    def test_cache_names_are_case_insensitive_in_validation_and_recovery(self):
        spec = importlib.util.spec_from_file_location("privacy_recovery", CREATOR / "scripts/simulate_aisp_flow.py")
        simulator = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(simulator)
        for name, forbidden in (("data/.SOULRUN_CACHE/run.json", True), ("data/script.PyC", True),
                                ("data/script.PYO", True), ("data/script.pyc.txt", False)):
            with self.subTest(name=name), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                item = root / name
                item.parent.mkdir(parents=True)
                item.write_bytes(b"fixture")
                result = report()
                gate.check_cache(root, result)
                self.assertEqual(gate.has_failures(result), forbidden)
                simulation = {"static": {}, "failures": []}
                simulator.check_no_cache_residue(root, simulation)
                self.assertEqual(bool(simulation["failures"]), forbidden)
                after = {name: "a" * 64}
                plan = simulator.recovery_plan({}, after, after, after, set())
                self.assertEqual(plan["unresolved"], [name] if forbidden else [])
                self.assertEqual(plan["restore"], [] if forbidden else [name])

    def test_private_draft_files_stop_before_inventory_and_remain_untouched(self):
        with tempfile.TemporaryDirectory() as tmp:
            workspace = Path(tmp).resolve()
            root = workspace / "simple_aisp"
            shutil.copytree(ROOT / "tests/fixtures/valid/simple_aisp", root)
            extra = root / "data"
            extra.mkdir(exist_ok=True)
            for name in (".env.example", "id_rsa.pub", "certificate.pem", "secrets.example.json"):
                (extra / name).write_text("placeholder", encoding="utf-8")
            for name in ("history.jsonl", ".claude/history.jsonl.example",
                         ".codex/archived_sessions_notes/.env.example", "docs/archived_sessions/example.jsonl"):
                item = extra / name
                item.parent.mkdir(parents=True, exist_ok=True)
                item.write_bytes(b"placeholder")
            gate.reject_private_inputs(root)
            for name in (".env.local", ".env", "id_ed25519", "key.private.pem", "credentials.yaml",
                         "sensitive.LOG.1", "unshared.har", ".git", "private.jks",
                         ".claude/history.jsonl", ".CLAUDE/HISTORY.JSONL",
                         ".codex/archived_sessions/case.jsonl", ".CODEX/Archived_Sessions/.env.example"):
                with self.subTest(name=name):
                    item = extra / name
                    item.parent.mkdir(parents=True, exist_ok=True)
                    item.write_bytes(b"draft-marker")
                    output = io.StringIO()
                    with patch.object(gate, "replay_inventory", side_effect=AssertionError) as inventory, \
                            patch.object(gate, "run_process", side_effect=AssertionError) as launch, redirect_stdout(output):
                        rc = gate.main([str(root), "--workspace", str(workspace), "--creator-root", str(CREATOR)])
                    inventory.assert_not_called()
                    launch.assert_not_called()
                    self.assertEqual(rc, 1)
                    self.assertIn("Private file or directory", output.getvalue())
                    self.assertNotIn(name, output.getvalue())
                    self.assertNotIn("draft-marker", output.getvalue())
                    self.assertEqual(item.read_bytes(), b"draft-marker")
                    item.unlink()
                    if item.parent.name.casefold() == "archived_sessions":
                        item.parent.rmdir()
            for name in (".env.example", ".ssh", ".codex/sessions", ".codex/archived_sessions", ".claude/projects"):
                path = extra / name
                if path.is_file():
                    path.unlink()
                path.mkdir(parents=True)
                with self.assertRaisesRegex(ValueError, "Private file or directory"):
                    gate.reject_private_inputs(root)
                path.rmdir()

    def test_replay_does_not_inherit_parent_secrets_or_echo_assertions(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            script = root / "case.py"
            script.write_text("import os\nprint('AISP_PRIVATE_TEST' in os.environ)\n", encoding="utf-8")
            with patch.dict(os.environ, AISP_PRIVATE_TEST="synthetic"):
                proc = gate.run_process([sys.executable, "-B", str(script)], root, replay_root=root)
            self.assertEqual(proc["exit_code"], 0)
            self.assertEqual(proc["stdout"].strip(), "False")
            spec = importlib.util.spec_from_file_location("private_projection", CREATOR / "scripts/simulate_aisp_flow.py")
            simulator = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(simulator)
            with patch.dict(os.environ, AISP_PRIVATE_TEST="synthetic"):
                self.assertEqual(gate.child_environment(), simulator.child_environment())
                self.assertNotIn("AISP_PRIVATE_TEST", simulator.child_environment())
            failures = gate.case_matches(proc, {"expect_stdout_contains": ["case-marker"],
                                                "forbid_stdout_contains": ["False"]})
            self.assertEqual(len(failures), 2)
            self.assertNotIn("case-marker", str(failures))
            self.assertNotIn("False", str(failures))

    def test_dotfiles_do_not_alias_visible_files_or_absolute_paths(self):
        self.assertNotEqual(_normalize_rel(".env"), _normalize_rel("env"))
        self.assertEqual(_normalize_rel("././.env"), ".env")
        self.assertNotEqual(_normalize_rel("/env"), _normalize_rel("env"))
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "simple_aisp"
            root.mkdir()
            doc = json.loads((ROOT / "tests/fixtures/valid/simple_aisp/aisp.aisop.json").read_text(encoding="utf-8"))
            resources = [
                {"id": "visible", "path": "env", "kind": "data", "mode": "execute_only"},
                {"id": "hidden", "path": ".env", "kind": "data", "mode": "read_only"},
            ]
            doc[1]["content"]["aisp_contract"]["resources"] = resources
            for name in ("env", ".env"):
                (root / name).write_text("fixture", encoding="utf-8")
            for name, forbidden in (("env", True), (".env", False)):
                doc[1]["content"]["functions"]["start"]["step1"] = f"sys.io.read('{name}')"
                (root / "aisp.aisop.json").write_text(json.dumps(doc), encoding="utf-8")
                codes = {r["code"] for r in validate_skill(root)["results"]}
                self.assertEqual("AISP_E_SE3_MODE_GATE" in codes, forbidden)

    def test_snapshot_malformed_manifests_return_failures(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            snapshot = root / "snapshot"
            snapshot.mkdir()
            (snapshot / "README.md").write_text("Snapshot", encoding="utf-8")
            for raw in ("[]", "null", "{bad", '{"files":[],"files":[]}'):
                with self.subTest(raw=raw), patch.object(check_doc_sync, "SNAPSHOT_DIRS", [Path("snapshot")]):
                    (snapshot / "MANIFEST.sha256.json").write_text(raw, encoding="utf-8")
                    self.assertTrue(check_doc_sync.check_snapshot_metadata(root))
                    self.assertTrue(check_doc_sync.check_snapshot_manifest_integrity(root))

    def test_snapshot_escape_is_rejected_before_reading_file_bytes(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            snapshot = root / "snapshot"
            snapshot.mkdir()
            for path in ("../outside.txt", "..\\outside.txt", "/outside.txt", "C:/outside.txt"):
                manifest = {"files": [{"path": path, "bytes": 7, "sha256": hashlib.sha256(b"outside").hexdigest()}]}
                (snapshot / "MANIFEST.sha256.json").write_text(json.dumps(manifest), encoding="utf-8")
                with self.subTest(path=path), patch.object(check_doc_sync, "SNAPSHOT_DIRS", [Path("snapshot")]), patch.object(Path, "read_bytes") as read:
                    self.assertTrue(check_doc_sync.check_snapshot_manifest_integrity(root))
                    read.assert_not_called()

    def test_static_failures_skip_candidate_replay(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            output = io.StringIO()
            fail = lambda a, b, r: gate.add(r, "FAIL", "test_static_failure", "controlled failure")
            with patch.object(gate, "load_skill", return_value=({"id": root.name}, {"aisp_contract": {}})), \
                    patch.object(gate, "check_reference_tools", side_effect=fail), \
                    patch.object(gate, "check_sidecar"), patch.object(gate, "check_schema_resources"), \
                    patch.object(gate, "check_behavior_cases"), patch.object(gate, "check_cache"), \
                    patch.object(gate, "check_script_behavior") as replay, redirect_stdout(output):
                code = gate.main([str(root), "--creator-root", str(root), "--workspace", str(root.parent)])
            self.assertEqual(code, 1)
            replay.assert_not_called()
            self.assertEqual(json.loads(output.getvalue())["artifacts"]["script_cases_skipped"], "static preflight failed")

    def test_behavior_requires_expectations_and_declared_inputs_even_with_no_params(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "evals").mkdir()
            cases = [{"name": k, "kind": k, "input_params": {"undeclared": 1}, "expected_behavior": []}
                     for k in ("positive", "boundary", "failure")]
            (root / "evals/behavior-cases.json").write_text(json.dumps({"cases": cases}), encoding="utf-8")
            user = {"aisp_contract": {"resources": [
                {"path": "evals/behavior-cases.json", "kind": "eval", "mode": "read_only"},
            ]}}
            r = report()
            gate.check_behavior_cases(root, {"params": {}}, user, r)
            codes = {item["code"] for item in r["results"]}
            self.assertIn("AISP_E_CANDIDATE_BEHAVIOR_CASE_EXPECTED", codes)
            self.assertIn("AISP_E_CANDIDATE_BEHAVIOR_CASE_PARAM", codes)
            cases[0]["kind"] = []
            (root / "evals/behavior-cases.json").write_text(json.dumps({"cases": cases}), encoding="utf-8")
            gate.check_behavior_cases(root, {"params": {}}, user, report())

    def test_behavior_evidence_requires_read_only_eval_declaration(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "evals").mkdir()
            cases = [{"name": k, "kind": k, "input_params": {}, "expected_behavior": ["Review"]}
                     for k in ("positive", "boundary", "failure")]
            path = "evals/behavior-cases.json"
            (root / path).write_text(json.dumps({"cases": cases}), encoding="utf-8")
            for kind, mode in (("data", "read_only"), ("eval", "execute_only"), ("eval", "read_and_execute")):
                with self.subTest(kind=kind, mode=mode):
                    resource = {"path": path, "kind": kind, "mode": mode}
                    r = report()
                    gate.check_behavior_cases(root, {}, {"aisp_contract": {"resources": [resource]}}, r)
                    self.assertIn("AISP_E_CANDIDATE_BEHAVIOR_EVIDENCE_UNDECLARED", {e["code"] for e in r["results"]})

    def test_script_evidence_requires_read_only_eval_before_replay(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            user = evidence(root, good_cases())
            declaration = user["aisp_contract"]["resources"][1]
            for kind, mode in (("data", "read_only"), ("eval", "execute_only"), ("eval", "read_and_execute")):
                with self.subTest(kind=kind, mode=mode):
                    declaration.update(kind=kind, mode=mode)
                    r = report()
                    with patch.object(gate, "run_process", return_value={"exit_code": 0, "stdout": ""}) as run:
                        gate.check_script_behavior(root, user, r)
                    self.assertIn("AISP_E_CANDIDATE_SCRIPT_EVIDENCE_UNDECLARED", {e["code"] for e in r["results"]})
                    run.assert_not_called()

    def test_all_script_evidence_preflights_before_any_execution(self):
        bad_cases = [None, {"kind": []}, {**good_cases()[0], "argv": "task.py"},
                     {**good_cases()[0], "expected_exit": True},
                     {**good_cases()[0], "timeout_seconds": False},
                     {**good_cases()[0], "expect_stdout_contains": "text"}]
        for bad in bad_cases:
            with self.subTest(bad=bad), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                user = evidence(root, [*good_cases(), bad])
                r = report()
                with patch.object(gate, "run_process") as run:
                    gate.check_script_behavior(root, user, r)
                run.assert_not_called()
                self.assertTrue(gate.has_failures(r))

    def test_duplicate_script_entries_fail_without_running(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            entry = {"path": "task.py", "cases": good_cases()}
            user = evidence(root, [], [entry, copy.deepcopy(entry)])
            r = report()
            with patch.object(gate, "run_process") as run:
                gate.check_script_behavior(root, user, r)
            run.assert_not_called()
            self.assertTrue(gate.has_failures(r))

    def test_unused_script_entries_block_all_replay(self):
        valid = {"path": "./task.py", "cases": good_cases()}
        extras = [
            {"path": "old.py", "cases": [None]},
            {"path": "notes.py", "cases": [
                dict(case, argv=["python", "-B", "notes.py"]) for case in good_cases()
            ]},
        ]
        for extra in extras:
            with self.subTest(path=extra["path"]), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp).resolve()
                user = evidence(root, [], [valid, extra])
                user["aisp_contract"]["resources"].append(
                    {"path": "notes.py", "kind": "script", "mode": "read_only"})
                r = report()
                with patch.object(gate, "run_process", return_value={"exit_code": 0, "stdout": ""}) as run:
                    gate.check_script_behavior(root, user, r)
                run.assert_not_called()
                self.assertIn("AISP_E_CANDIDATE_SCRIPT_EVIDENCE_SHAPE", {e["code"] for e in r["results"]})
                self.assertEqual(r["artifacts"]["script_cases_skipped"], "script evidence preflight failed")

    def test_no_executable_scripts_keep_the_missing_review_cases_warning(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            user = {"aisp_contract": {"resources": [{"path": "notes.py", "kind": "script", "mode": "read_only"}]}}
            r = report()
            gate.check_behavior_cases(root, {}, user, r)
            gate.check_script_behavior(root, user, r)
            self.assertEqual([(e["severity"], e["code"]) for e in r["results"]],
                             [("WARN", "AISP_W_CANDIDATE_BEHAVIOR_EVIDENCE_MISSING")])

    def test_replay_requires_separate_authorized_space_before_running_any_case(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp).resolve()
            root = base / "drafts" / "demo_aisp"
            root.mkdir(parents=True)
            creator = base / "creator"
            creator.mkdir()
            nested = root.parent / "scratch"
            nested.mkdir()
            existing = base / "busy"
            existing.mkdir()
            sentinel = existing / "previous"
            sentinel.write_bytes(b"keep")
            user = evidence(root, good_cases())
            before = gate.replay_inventory(base)
            for workspace in (None, Path("relative"), base / "missing", sentinel, existing,
                              base, root.parent, root, nested, creator):
                with self.subTest(workspace=workspace), patch.object(gate, "run_process") as run, \
                        patch.object(gate.tempfile, "TemporaryDirectory") as create:
                    result = report()
                    gate.check_script_behavior(root, user, result, replay_workspace=workspace,
                                               creator_root=creator)
                    create.assert_not_called()
                    run.assert_not_called()
                    self.assertEqual([item["code"] for item in result["results"]],
                                     ["AISP_E_CANDIDATE_LOCATION"])
            self.assertEqual(gate.replay_inventory(base), before)

    def test_replay_cleanup_after_exception_allows_reuse_of_private_space(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp).resolve()
            root = base / "drafts" / "demo_aisp"
            root.mkdir(parents=True)
            replay = base / "private replay"
            replay.mkdir()
            user = evidence(root, good_cases())
            (root / "task.py").write_bytes(b"pass")
            before = gate.replay_inventory(base)

            def execute(*args, replay_root, **kwargs):
                self.assertEqual(replay_root.parent.parent, replay)
                self.assertEqual(list(root.parent.iterdir()), [root])
                self.assertEqual(gate.replay_inventory(replay_root), gate.replay_inventory(root))
                if fail:
                    raise TimeoutError("simulated timeout")
                return {"exit_code": 0, "stdout": "", "stderr": ""}

            for fail in (True, False):
                with self.subTest(fail=fail), patch.object(gate, "run_process", side_effect=execute) as run:
                    result = report()
                    gate.check_script_behavior(root, user, result, replay_workspace=replay)
                    self.assertEqual(run.call_count, 1 if fail else 3)
                    self.assertEqual([item["code"] for item in result["results"]],
                                     ["AISP_E_CANDIDATE_SCRIPT_CASE_RUN"] if fail else [])
                    self.assertEqual(gate.replay_inventory(base), before)

    def test_timeout_reports_both_replay_changes_before_cleanup(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp).resolve()
            root, private = base / "drafts" / "demo_aisp", base / "private"
            root.mkdir(parents=True)
            private.mkdir()
            user = evidence(root, good_cases())
            (root / "task.py").write_bytes(b"pass")

            def timeout(argv, cwd, *, replay_root, **kwargs):
                (replay_root / "partial.txt").write_bytes(b"incomplete")
                (root / "task.py").write_bytes(b"edit")
                raise subprocess.TimeoutExpired([*argv, "arg-marker"], 10)

            result = report()
            with patch.object(gate, "run_process", side_effect=timeout) as run:
                gate.check_script_behavior(root, user, result, replay_workspace=private)
            run.assert_called_once()
            self.assertEqual(list(private.iterdir()), [])
            self.assertEqual((root / "task.py").read_bytes(), b"edit")
            self.assertNotIn("script_cases", result["artifacts"])
            self.assertEqual([item["code"] for item in result["results"]],
                             ["AISP_E_CANDIDATE_SCRIPT_CASE_RUN", "AISP_E_CANDIDATE_REPLAY_DRIFT",
                              "AISP_E_CANDIDATE_REPLAY_DRIFT"])
            error, replica, draft = result["results"]
            self.assertIn("timed out", error["message"])
            self.assertNotIn(str(root), error["message"])
            self.assertNotIn("arg-marker", error["message"])
            self.assertIn("partial.txt", replica["message"])
            self.assertEqual(draft["path"], root.as_posix())
            self.assertIn("task.py", draft["message"])

    def test_launch_error_checks_draft_even_when_replica_cannot_be_read(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp).resolve()
            root, private = base / "drafts" / "demo_aisp", base / "private"
            root.mkdir(parents=True)
            private.mkdir()
            user = evidence(root, good_cases())
            inventory = gate.replay_inventory

            def launch_error(*args, **kwargs):
                (root / "draft_change").write_bytes(b"changed")
                raise OSError("launch failed")

            def inspect(path):
                if run.called and path.is_relative_to(private):
                    raise PermissionError("replica unavailable")
                return inventory(path)

            result = report()
            with patch.object(gate, "run_process", side_effect=launch_error) as run, \
                    patch.object(gate, "replay_inventory", side_effect=inspect):
                gate.check_script_behavior(root, user, result, replay_workspace=private)
            run.assert_called_once()
            self.assertEqual(list(private.iterdir()), [])
            self.assertEqual([item["code"] for item in result["results"]],
                             ["AISP_E_CANDIDATE_SCRIPT_CASE_RUN", "AISP_E_CANDIDATE_INPUT",
                              "AISP_E_CANDIDATE_REPLAY_DRIFT"])
            error, replica, draft = result["results"]
            self.assertIn("launch failed", error["message"])
            self.assertIn("replica unavailable", replica["message"])
            self.assertIn("draft_change", draft["message"])

    def test_unexpected_script_failure_stops_remaining_cases(self):
        with tempfile.TemporaryDirectory() as tmp, tempfile.TemporaryDirectory() as scratch:
            root = Path(tmp) / "demo_aisp"
            root.mkdir()
            user = evidence(root, good_cases())
            r = report()
            with patch.object(gate, "run_process", return_value={"exit_code": 9, "stdout": "", "stderr": ""}) as run:
                gate.check_script_behavior(root, user, r, replay_workspace=Path(scratch))
            self.assertEqual(run.call_count, 1)
            self.assertEqual(list(Path(scratch).iterdir()), [])
            self.assertTrue(gate.has_failures(r))

    def test_reference_warnings_remain_visible_in_candidate_summary(self):
        for code in ("AISP_W_R6_TOOLS_CONDITIONAL", "AISP_W_M4_BROAD_TOOL"):
            with self.subTest(code=code):
                payload = {"reports": [{"conformant": True, "fail_count": 0, "warning_count": 1, "results": [
                    {"severity": "WARN", "passed": False, "code": code, "message": "not independently proved"}]}]}
                r = report()
                proc = {"exit_code": 0, "stdout": json.dumps(payload), "stderr": ""}
                with patch.object(gate, "run_process", return_value=proc):
                    gate.check_reference_tools(CREATOR, CREATOR, r)
                self.assertIn(code, {item["code"] for item in r["results"]})
                self.assertFalse(gate.has_failures(r))

    def test_shared_schema_resources_follow_declared_scope(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            skill = root / "simple_aisp"
            skill.mkdir()
            shared = root / "_shared"
            shared.mkdir()
            (shared / "schema.json").write_text(json.dumps({"$schema": "https://json-schema.org/draft/2020-12/schema", "type": "object"}), encoding="utf-8")
            user = {"aisp_contract": {"resources": [{"path": "schema.json", "kind": "schema", "scope": "shared"}]}}
            r = report()
            gate.check_schema_resources(skill, user, r)
            self.assertFalse(gate.has_failures(r), r)

    def test_subprocess_unicode_is_utf8_without_global_environment_changes(self):
        text = "Unicode: \u7814\u7a76"
        result = gate.run_process([sys.executable, "-B", "-c", "import sys; print(sys.stdin.read(), end='')"], ROOT, stdin=text)
        self.assertEqual(result["exit_code"], 0)
        self.assertEqual(result["stdout"], text)
