"""CLI discovery, text encoding, Markdown and validation regressions."""
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest.mock import patch

from tools import aisp_readme, aisp_skill_md, aisp_validate
from tools.check_markdown_links import check_links


ROOT = Path(__file__).resolve().parents[1]
SEED = ROOT / "tests/fixtures/valid/simple_aisp"
PROGRAM = "aisp.aisop.json"


def tree(root):
    return {p.relative_to(root): p.read_bytes() if p.is_file() else None for p in root.rglob("*")}


class CloseoutToolTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()

    def cli(self, name, *args, cwd=ROOT, status=0, cp1252=False):
        env = dict(os.environ, PYTHONUTF8="0" if cp1252 else "1",
                   PYTHONIOENCODING="cp1252" if cp1252 else "utf-8")
        proc = subprocess.run([sys.executable, "-B", str(ROOT / "tools" / (name + ".py")), *map(str, args)],
                              cwd=cwd, env=env, capture_output=True)
        stdout, stderr = proc.stdout.decode("utf-8"), proc.stderr.decode("utf-8")
        self.assertEqual(proc.returncode, status, (stdout, stderr))
        self.assertNotIn("Traceback", stderr)
        return stdout, stderr

    def test_missing_entry_is_a_skill_failure_even_from_dot(self):
        for kind in ("empty", "readme", "deleted", "renamed"):
            folder = self.root / kind / SEED.name
            if kind in {"empty", "readme"}:
                folder.mkdir(parents=True)
                if kind == "readme":
                    (folder / "README.md").write_bytes(b"only a readme")
            else:
                shutil.copytree(SEED, folder)
                if kind == "deleted":
                    (folder / PROGRAM).unlink()
                else:
                    (folder / PROGRAM).rename(folder / "aisp.json")
            for target in (folder, "."):
                with self.subTest(kind=kind, target=target):
                    text, _ = self.cli("aisp_validate", target, cwd=folder, status=1)
                    self.assertIn(folder.as_posix(), text)
                    self.assertIn("AISP_E_M2_FILENAME", text)
                    data, _ = self.cli("aisp_validate", "--json", target, cwd=folder, status=1)
                    report, = json.loads(data)["reports"]
                    self.assertEqual(report["target"], folder.as_posix())
                    self.assertEqual([r["code"] for r in report["results"]], ["AISP_E_M2_FILENAME"])

    def test_valid_directory_file_and_collection_and_mixed_reports(self):
        (self.root / "README.md").write_bytes(b"catalog")
        skill = shutil.copytree(SEED, self.root / SEED.name)
        other = shutil.copytree(SEED, self.root / "second_aisp")
        program = other / PROGRAM
        program.write_bytes(program.read_bytes().replace(b"simple_aisp", b"second_aisp"))
        (other / "SKILL.md").write_bytes(aisp_skill_md.render_skill_md(other).encode("utf-8"))
        result, _ = self.cli("aisp_validate", "--json", skill, skill / PROGRAM, self.root)
        reports = json.loads(result)["reports"]
        self.assertEqual([r["conformant"] for r in reports], [True, True, True])
        self.assertEqual(len(reports[2]["skill_reports"]), 2)
        program.unlink()
        result, _ = self.cli("aisp_validate", "--json", other, skill, self.root, status=1)
        reports = json.loads(result)["reports"]
        self.assertEqual([r["conformant"] for r in reports], [False, True, False])
        self.assertEqual([r["conformant"] for r in reports[2]["skill_reports"]], [False, True])

    def test_backticks_in_prose_and_reading_paths(self):
        path = self.root / "AISP_Protocol.md"
        path.write_text(
            "````markdown\n```\n`ignored\n```\n````\n~~~\n`ignored\n~~~\n"
            "`code` and ``a ` b`` and \\`\n"
            "| Skill author | Read §§5-13, then §§20-23 |\n"
            "| 技能作者 | 读 §§5-13，然后读 §§20-23 |\n"
            "`incomplete\n"
            "| Skill author | Read `5-13, then `20-23 |\n"
            "| 技能作者 | 读 §§5-13，然后读 §§20-24 |\n",
            encoding="utf-8")
        problems = check_links(self.root, [path.name])
        self.assertEqual([r["line"] for r in problems], [12, 13, 14])
        self.assertIn("backtick", problems[0]["message"])
        self.assertIn("§§20-23", problems[1]["message"])

    def test_history_is_pruned_but_hidden_hosts_and_similar_names_are_active(self):
        active = [shutil.copytree(SEED, self.root / host / SEED.name)
                  for host in (".claude/skills", ".version_history_notes")]
        for marker in (".git", ".version_history", ".evolution_snapshot"):
            for version in ("v1", "v2/simple_aisp"):
                old = shutil.copytree(SEED, self.root / marker / version)
                (old / "README.md").write_bytes(b"old readme")
                interface = old / "SKILL.md"
                interface.write_bytes(interface.read_bytes().replace(b'name: "simple"', b'name: "old"'))
        expected = tree(self.root)
        for name in ("aisp_readme", "aisp_skill_md", "aisp_validate_agent_skill_bridge"):
            flag = "--strict-readme" if name.endswith("bridge") else "--check-all"
            output, _ = self.cli(name, self.root, flag)
            self.assertEqual(output.count("PASS "), len(active))
            for folder in active:
                self.assertIn(folder.as_posix(), output.replace("\\", "/"))
        self.assertEqual(tree(self.root), expected)
        for folder in active:
            (folder / "README.md").write_bytes(b"regenerate")
            interface = folder / "SKILL.md"
            interface.write_bytes(interface.read_bytes().replace(b'name: "simple"', b'name: "stale"'))
        self.cli("aisp_readme", self.root, "--write-all")
        self.cli("aisp_skill_md", self.root, "--write-all", "--executor-version-requirement", ">=1.0.4")
        self.assertEqual(tree(self.root), expected)
        # Explicit single-package inspection still reports the old projection.
        self.cli("aisp_readme", old, "--check", status=1)
        self.cli("aisp_skill_md", old, "--check", status=1)
        self.cli("aisp_validate_agent_skill_bridge", old, "--strict-readme", status=1)

    def test_cli_outputs_utf8_even_with_cp1252_stdio(self):
        folder = self.root / "中文 路径"
        skill = shutil.copytree(SEED, folder / SEED.name)
        trace = folder / "trace.json"
        template = ROOT / "examples/aisp/stock_analysis_aisp/evals/runtime-traces/hard-pass.json"
        trace.write_bytes(template.read_bytes().replace(b"stock_analysis_aisp", b"simple_aisp"))
        for name, args, status in (
            ("aisp_validate", ("--json", skill), 0),
            ("aisp_validate", ("--json", folder / "missing"), 1),
            ("aisp_check_runtime_trace", ("--json", skill, trace), 0),
            ("aisp_hash", ("--json", "--source", folder, skill), 0),
            ("aisp_readme", (skill, "--check"), 0),
            ("aisp_skill_md", (skill, "--check"), 0),
            ("aisp_validate_agent_skill_bridge", (skill,), 0),
            ("check_markdown_links", ("--root", self.root, folder.name + "/missing.md"), 1),
            ("check_doc_sync", ("--root", folder), 1),
        ):
            with self.subTest(tool=name, status=status):
                stdout, stderr = self.cli(name, *args, status=status, cp1252=True)
                self.assertIn(folder.name, stdout + stderr)
                if "--json" in args:
                    self.assertIsInstance(json.loads(stdout), dict)

    def test_working_folder_is_not_a_package_resource(self):
        for path, warn in (("<working folder>/minutes.md", False), ("<working folder>/a b/file", False),
                           ("<working folder>/../secret", True), ("<working folder>/", True),
                           ("<working folder>//absolute", True), ("<your working folder>/file", True),
                           ("<other>/file", True), ("data/file", True)):
            with self.subTest(path=path):
                report = aisp_validate.Reporter()
                steps = {"step1": f"sys.io.read('{path}')", "step2": f"""sys.run('python "{path}"')"""}
                aisp_validate._check_resource_usage({}, {"start": steps}, report, SEED / PROGRAM)
                self.assertEqual([r.code for r in report.results], ["AISP_W_M5_UNDECLARED_USE"] * (2 if warn else 0))
        report = aisp_validate.Reporter()
        aisp_validate._check_resource_usage({"data/file": {"mode": "read_only"}},
                                            {"start": {"step1": "sys.io.write('./data/file', 'x')"}},
                                            report, SEED / PROGRAM)
        self.assertEqual([r.code for r in report.results], ["AISP_E_SE3_MODE_GATE"])

    def test_deep_program_and_over_limit_input_keep_individual_results(self):
        (self.root / "README.md").write_bytes(b"catalog")
        skill = shutil.copytree(SEED, self.root / SEED.name)
        program = skill / PROGRAM
        doc = json.loads(program.read_bytes())
        doc[0]["content"]["extension"] = json.loads("[" * 600 + "0" + "]" * 600)
        original = json.dumps(doc)
        program.write_text(original, encoding="utf-8")
        (skill / "README.md").write_bytes(aisp_readme.render_readme(skill).encode("utf-8"))
        with patch.object(aisp_validate, "_load_json", return_value=doc):
            result = aisp_validate.validate_skill(skill, strict_readme=True)
        self.assertTrue(result["conformant"], result)
        self.assertEqual(json.dumps(doc), original)
        broken = self.root / "broken_aisp"
        broken.mkdir()
        # The JSON decoder's nesting limit differs across Python builds, even
        # with the same sys.getrecursionlimit(). Confirm a real decoder failure.
        for depth in (3000, 6000, 12000, 24000, 48000):
            nested = "[" * depth + "0" + "]" * depth
            try:
                aisp_validate.strict_json_loads(nested)
            except RecursionError:
                break
        else:
            self.fail("No JSON decoder recursion limit reached by this fixture")
        (broken / PROGRAM).write_text(nested, encoding="utf-8")
        data, _ = self.cli("aisp_validate", "--json", self.root, status=1)
        bad, good = json.loads(data)["reports"][0]["skill_reports"]
        self.assertEqual(bad["results"][0]["code"], "AISP_E_M1_JSON")
        self.assertTrue(good["conformant"], good)

    def test_batch_configuration_failure_names_the_package_before_any_write(self):
        first = shutil.copytree(SEED, self.root / "a" / SEED.name)
        second = shutil.copytree(SEED, self.root / "z" / SEED.name)
        interface = second / "SKILL.md"
        interface.write_bytes(interface.read_bytes().replace(b'"source": "explicit"', b'"source": "invalid"'))
        expected = tree(self.root)
        for action in ("--check-all", "--write-all"):
            output = io.StringIO()
            with redirect_stdout(output), redirect_stderr(output), patch.object(aisp_skill_md, "write_lf") as write:
                self.assertEqual(aisp_skill_md.main([str(self.root), action]), 1)
                write.assert_not_called()
            self.assertIn(str(second), output.getvalue())
            self.assertIn("AISP_E_M7_SKILL_MD_VERSION", output.getvalue())
            if action == "--check-all":
                self.assertIn(f"PASS ok {first}", output.getvalue())
            self.assertEqual(tree(self.root), expected)

    def test_appendix_g_is_the_exact_simple_skill_interface(self):
        expected = (SEED / "SKILL.md").read_bytes()
        self.assertTrue(expected.endswith(b"\n"))
        for name, heading in (("AISP_Protocol.md", "## Appendix G:"), ("AISP_Protocol_cn.md", "## 附录 G：")):
            with self.subTest(name=name):
                spec = (ROOT / "specification" / name).read_bytes()
                appendix = spec.split(heading.encode("utf-8"), 1)[1]
                block, end, _ = appendix.split(b"````markdown\n", 1)[1].partition(b"````\n")
                self.assertTrue(end)
                self.assertEqual(block, expected)
