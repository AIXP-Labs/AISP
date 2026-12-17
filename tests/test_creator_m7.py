"""Offline consumer regression; no Creator/model workflow is invoked."""
import hashlib
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
CREATOR = ROOT / "examples/aisp/aisp_creator_evolution_aisp"
GATE = CREATOR / "scripts/check_generated_candidate.py"
ENV = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1", "PYTHONIOENCODING": "utf-8"}


def run(*args):
    return subprocess.run([sys.executable, "-B", *map(str, args)], cwd=ROOT,
                          capture_output=True, text=True, encoding="utf-8", env=ENV)


class CreatorM7Tests(unittest.TestCase):
    def make_candidate(self, parent, summary=None, *, resources=(), files=None, run_script=False):
        skill = parent / "regression_aisp"
        skill.mkdir()
        body = json.loads((CREATOR / "evals/candidate-seed.json").read_text(encoding="utf-8"))
        body[0]["content"]["id"] = skill.name
        if summary is not None:
            body[0]["content"]["summary"] = summary
        user = body[1]["content"]
        user["aisp_contract"]["resources"] = list(resources)
        if run_script:
            body[0]["content"]["tools"] = ["shell"]
            user["functions"]["start"]["step1"] = "sys.run('python -B scripts/task.py') -> response"
        for path, content in (files or {}).items():
            target = skill / path
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(content)
        (skill / "aisp.aisop.json").write_text(json.dumps(body), encoding="utf-8")
        self.regenerate(skill)
        return skill

    def regenerate(self, skill):
        for tool in ("aisp_skill_md.py", "aisp_readme.py"):
            args = [skill, "--write"]
            if tool == "aisp_skill_md.py":
                args += ["--executor-version-requirement", ">=1.0.0"]
            result = run(CREATOR / "aisp_reference_tools" / tool, *args)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def gate(self, skill, creator=CREATOR, explicit=True, replay=False):
        args = [GATE, skill, "--creator-root", creator]
        if explicit:
            args += ["--workspace", skill.parent]
        if replay:
            with tempfile.TemporaryDirectory(prefix="private replay ") as tmp:
                result = run(*args, "--replay-workspace", Path(tmp).resolve())
                self.assertEqual(list(Path(tmp).iterdir()), [])
        else:
            result = run(*args)
        return result, json.loads(result.stdout)

    def test_create_edit_and_derived_description_use_authoritative_projection(self):
        with tempfile.TemporaryDirectory() as tmp:
            skill = self.make_candidate(Path(tmp), "An inert long summary. " * 90)
            result, report = self.gate(skill)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertTrue(report["pass"])
            path = skill / "aisp.aisop.json"
            body = json.loads(path.read_text(encoding="utf-8"))
            body[0]["content"]["summary"] = "A controlled manual update to an inert regression."
            path.write_text(json.dumps(body), encoding="utf-8")
            self.assertNotEqual(self.gate(skill)[0].returncode, 0)
            self.regenerate(skill)
            self.assertEqual(self.gate(skill)[0].returncode, 0)

    def test_missing_interface_cannot_use_removed_opt_out(self):
        with tempfile.TemporaryDirectory() as tmp:
            skill = self.make_candidate(Path(tmp))
            (skill / "SKILL.md").unlink()
            result, report = self.gate(skill)
            self.assertEqual(result.returncode, 1)
            self.assertIn("AISP_E_M7_SKILL_MD_MISSING", json.dumps(report))
            self.assertIn("AISP_E_CANDIDATE_SIDECAR_MISSING_DEFAULT", json.dumps(report))
            bypass = run(GATE, skill, "--creator-root", CREATOR, "--allow-missing-sidecar")
            self.assertEqual(bypass.returncode, 2)

    def test_legacy_corrupt_and_drifted_interfaces_reject_without_rewrite(self):
        with tempfile.TemporaryDirectory() as tmp:
            skill = self.make_candidate(Path(tmp))
            path = skill / "SKILL.md"
            original = path.read_text(encoding="utf-8")
            cases = [
                original.replace('bridge_mode: "agent_skills_bridge"', 'bridge_mode: "native_sidecar"'),
                original.replace('"executor_version": "soulrun --version"', '"executor_version": null'),
                original + "\nUnapproved fixed-body addition.\n",
            ]
            for text in cases:
                with self.subTest(text=text[-60:]):
                    self.assertNotEqual(text, original)
                    path.write_text(text, encoding="utf-8")
                    before = path.read_bytes()
                    result, report = self.gate(skill)
                    self.assertEqual(result.returncode, 1, report)
                    self.assertEqual(path.read_bytes(), before)

    def test_draft_needs_its_own_explicit_run_workspace(self):
        with tempfile.TemporaryDirectory() as tmp:
            skill = self.make_candidate(Path(tmp))
            missing = run(GATE, skill, "--creator-root", CREATOR)
            self.assertEqual(missing.returncode, 2)
            self.assertIn("--workspace", missing.stderr)
            wrong = run(GATE, skill, "--creator-root", CREATOR, "--workspace", skill)
            self.assertEqual(wrong.returncode, 1)
            self.assertIn("AISP_E_CANDIDATE_LOCATION", wrong.stdout)
            self.assertEqual(self.gate(skill)[0].returncode, 0)

    def test_lightweight_validation_explicitly_does_not_check_m7(self):
        with tempfile.TemporaryDirectory() as tmp:
            skill = self.make_candidate(Path(tmp))
            (skill / "SKILL.md").unlink()
            result = run(CREATOR / "scripts/validate_aisp_skill.py", skill)
            report = json.loads(result.stdout)
            self.assertTrue(report["m1_to_m6_pass"])
            self.assertFalse(report["m7_checked"])
            self.assertIn("M7", report["coverage_note"])
            self.assertEqual(self.gate(skill)[0].returncode, 1)

    def test_executable_modes_require_evidence_regardless_of_kind(self):
        for mode in ("execute_only", "read_and_execute"):
            with self.subTest(mode=mode), tempfile.TemporaryDirectory() as tmp:
                resource = {"id": "task", "kind": "python", "mode": mode,
                            "path": "scripts/task.py", "requires_tools": ["shell"]}
                skill = self.make_candidate(Path(tmp), resources=[resource], run_script=True,
                                            files={"scripts/task.py": b"print('ok')\n"})
                result, report = self.gate(skill)
                self.assertEqual(result.returncode, 1, report)
                self.assertIn("AISP_E_CANDIDATE_SCRIPT_EVIDENCE_MISSING",
                              {item["code"] for item in report["results"]})
                self.assertNotIn("script_cases", report["artifacts"])

    def test_creator_evidence_instructions_cover_both_branches(self):
        body = json.loads((CREATOR / "aisp.aisop.json").read_bytes())
        generate = body[1]["content"]["functions"]["generate_candidate"]
        self.assertNotIn("optional evals/", generate["step4"])
        for step, file in (("step5", "script-behavior"), ("step6", "behavior-cases")):
            with self.subTest(step=step):
                self.assertIn(f"evals/{file}.json", generate[step])
                self.assertIn("read_only eval", generate[step])

    def test_scaffold_behavior_example_passes_the_real_gate(self):
        template = (CREATOR / "templates/skill-template.md").read_text(encoding="utf-8")
        block = template.split("## Review cases for a skill without executable scripts", 1)
        self.assertEqual(len(block), 2)
        cases = json.loads(block[1].split("```json", 1)[1].split("```", 1)[0])
        path = "evals/behavior-cases.json"
        resource = {"id": "checks", "path": path, "kind": "eval", "mode": "read_only"}
        with tempfile.TemporaryDirectory() as tmp:
            skill = self.make_candidate(Path(tmp), resources=[resource],
                                        files={path: json.dumps(cases).encode()})
            result, report = self.gate(skill)
            self.assertEqual(result.returncode, 0, report)
            self.assertEqual(report["artifacts"]["behavior_cases"]["cases_checked"], 3)
            for doc, code in (
                (cases["cases"], "AISP_E_CANDIDATE_BEHAVIOR_EVIDENCE_JSON"),
                ({"cases": [dict(item, name=" ") for item in cases["cases"]]},
                 "AISP_E_CANDIDATE_BEHAVIOR_CASE_NAME"),
            ):
                with self.subTest(code=code):
                    (skill / path).write_text(json.dumps(doc), encoding="utf-8")
                    self.regenerate(skill)
                    result, report = self.gate(skill)
                    self.assertEqual(result.returncode, 1)
                    self.assertIn(code, {issue["code"] for issue in report["results"]})

    def test_normalized_behavior_declaration_with_read_only_script(self):
        with tempfile.TemporaryDirectory() as tmp:
            resources = [
                {"id": "reference", "path": "task.py", "kind": "script", "mode": "read_only"},
                {"id": "cases", "path": "./evals//./behavior-cases.json", "kind": "eval", "mode": "read_only"},
            ]
            cases = [{"kind": kind, "name": kind, "input_params": {}, "expected_behavior": ["Return a result."]}
                     for kind in ("positive", "boundary", "failure")]
            files = {"task.py": b"# Reference only.\n", "evals/behavior-cases.json": json.dumps({"cases": cases}).encode()}
            skill = self.make_candidate(Path(tmp), resources=resources, files=files)
            result, report = self.gate(skill)
            self.assertEqual(result.returncode, 0, report)
            self.assertEqual(report["artifacts"]["behavior_cases"]["cases_checked"], 3)
            self.assertEqual(report["artifacts"]["script_resources"], [])

    def make_replay_candidate(self, parent, change="", duplicate=False):
        original = b'{"value": 42}\n'
        resources = [
            {"id": "task", "kind": "python", "mode": "execute_only",
             "path": "./scripts/task.py", "requires_tools": ["shell"]},
            {"id": "cases", "kind": "eval", "mode": "read_only", "path": ".\\evals\\script-behavior.json"},
            {"id": "sample", "kind": "data", "mode": "read_only",
             "path": "data/latest.json", "sha256": hashlib.sha256(original).hexdigest()},
        ]
        script = (
            "from pathlib import Path\n"
            "import sys\n"
            "assert Path(__file__).resolve().parents[1] == Path.cwd()\n"
            "assert Path('data/latest.json').read_bytes() == " + repr(original) + "\n"
            + change + "\n"
            "print(sys.argv[1])\n"
            "sys.exit(1 if sys.argv[1] == 'failure' else 0)\n"
        )
        cases = [{"name": kind, "kind": kind, "argv": ["python", "-B", "scripts//./task.py", kind],
                  "expected_exit": int(kind == "failure"), "expect_stdout_contains": [kind]}
                 for kind in ("positive", "boundary", "failure")]
        entries = [{"path": "scripts/task.py", "cases": cases}]
        if duplicate:
            entries.append({"path": "./scripts\\task.py", "cases": cases})
        files = {"data/latest.json": original, "scripts/task.py": script.encode(),
                 "evals/script-behavior.json": json.dumps({"scripts": entries}).encode()}
        return self.make_candidate(parent, resources=resources, files=files, run_script=True)

    def test_normalized_script_paths_and_duplicate_evidence(self):
        for duplicate in (False, True):
            with self.subTest(duplicate=duplicate), tempfile.TemporaryDirectory() as tmp:
                skill = self.make_replay_candidate(Path(tmp), duplicate=duplicate)
                if not duplicate:
                    denied, skipped = self.gate(skill)
                    self.assertEqual(denied.returncode, 1)
                    self.assertIn("AISP_E_CANDIDATE_LOCATION", {i["code"] for i in skipped["results"]})
                    self.assertNotIn("script_cases", skipped["artifacts"])
                result, report = self.gate(skill, replay=True)
                if duplicate:
                    self.assertEqual(result.returncode, 1, report)
                    self.assertIn("AISP_E_CANDIDATE_SCRIPT_EVIDENCE_SHAPE",
                                  {item["code"] for item in report["results"]})
                    self.assertNotIn("script_cases", report["artifacts"])
                else:
                    self.assertEqual(result.returncode, 0, report)
                    self.assertEqual([case["exit_code"] for case in report["artifacts"]["script_cases"]], [0, 0, 1])

    def test_replay_drift_stops_before_next_case_and_leaves_draft_intact(self):
        def contents(root):
            return {p.relative_to(root): p.read_bytes() for p in root.rglob("*") if p.is_file()}

        for change, name in (
            ("Path('data/latest.json').write_bytes(b'changed')", "data/latest.json"),
            ("Path('SKILL.md').write_bytes(b'edited')", "SKILL.md"),
            ("Path('new.txt').write_bytes(b'generated')", "new.txt"),
        ):
            with self.subTest(name=name), tempfile.TemporaryDirectory() as tmp:
                skill = self.make_replay_candidate(Path(tmp), change)
                before = contents(skill)
                result, report = self.gate(skill, replay=True)
                self.assertEqual(result.returncode, 1, report)
                self.assertFalse(report["pass"])
                self.assertTrue(any(item["code"] == "AISP_E_CANDIDATE_REPLAY_DRIFT" and name in item["message"]
                                    for item in report["results"]), report)
                self.assertEqual([case["name"] for case in report["artifacts"]["script_cases"]], ["positive"])
                self.assertEqual(contents(skill), before)
                self.assertEqual(list(skill.parent.iterdir()), [skill])


if __name__ == "__main__":
    unittest.main()
