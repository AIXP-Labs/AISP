"""Literal mode gates and stdin-only examples must fail closed on bad input."""
import importlib.util
import itertools
import io
import json
import math
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

from tools import aisp_validate as validator
from tools.aisp_readme import render_readme
from tools.aisp_skill_md import render_skill_md


ROOT = Path(__file__).resolve().parents[1]
STOCK = ROOT / "examples/aisp/stock_analysis_aisp"
RESEARCH = ROOT / "examples/aisp/aisp_creator_evolution_aisp/scripts/check_research_result.py"
INDICATORS = STOCK / "scripts/indicators.py"
SEED = ROOT / "tests/fixtures/valid/simple_aisp/aisp.aisop.json"
spec = importlib.util.spec_from_file_location("review_indicators", INDICATORS)
indicators = importlib.util.module_from_spec(spec)
spec.loader.exec_module(indicators)


class ResourceUsageAndExampleInputTests(unittest.TestCase):
    def codes(self, step, path="scripts/tool.py", mode="read_only"):
        report = validator.Reporter()
        resources = {validator._normalize_rel(path): {"mode": mode}}
        validator._check_resource_usage(resources, {"node": {"step1": step}}, report, Path("aisp.aisop.json"))
        return {r.code for r in report.results}

    def run_script(self, script, raw):
        if isinstance(raw, str):
            raw = raw.encode("utf-8")
        result = subprocess.run([sys.executable, "-B", str(script)], input=raw, capture_output=True,
                                env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1", "PYTHONIOENCODING": "utf-8"})
        self.assertNotIn(b"Traceback", result.stderr)
        # CLI data can contain finite measurements beyond the AISOP program
        # number range. Still reject duplicate JSON keys and non-finite floats.
        def unique(pairs):
            self.assertEqual(len(pairs), len(dict(pairs)))
            return dict(pairs)

        def finite(value):
            number = float(value)
            self.assertTrue(math.isfinite(number))
            return number

        data = json.loads(result.stdout.decode("utf-8"), object_pairs_hook=unique,
                          parse_float=finite, parse_constant=finite)
        return result.returncode, data

    def test_local_readback_is_not_a_missing_package_resource(self):
        write = "sys.io.write('note.txt', 'checked')"
        read = "sys.io.read('note.txt') -> observed"

        def codes(functions, resources=None):
            report = validator.Reporter()
            validator._check_resource_usage(resources or {}, functions, report, Path("aisp.aisop.json"))
            return {r.code for r in report.results}

        same = {"save": {"step5": read, "step4": write}}
        self.assertFalse(codes(same))
        self.assertFalse(codes({"save": {"step9": write.replace("note.txt", "便笺.txt"),
                                         "step10": read.replace("note.txt", "便笺.txt")}}))
        self.assertIn("AISP_E_SE3_MODE_GATE", codes(same, {"note.txt": {"mode": "read_only"}}))
        for functions in (
            {"save": {"step1": read, "step2": write}},
            {"save": {"step1": write}, "check": {"step2": read}},
            {"save": {"step1": write.replace("note", "other"), "step2": read}},
            {"save": {"step1": write + " then continue", "step2": read}},
            {"save": {"step1": write, "step3": read}},
            {"save": {"step1": write.replace("note.txt", "../out"), "step2": read.replace("note.txt", "../out")}},
            {"save": {"step1": "sys.io.write('note.txt')", "step2": read}},
            {"save": {"step1": write.replace("note.txt", "no' 'te.txt"), "step2": read}},
            {"save": {"step1": write.replace("checked", "check' 'ed"), "step2": read}},
            {"save": {"step1": write.replace("'note.txt'", "('note.txt')"), "step2": read}},
            {"save": {"step1": write, "step2": "sys.io.read('note.txt', 'other')"}},
            {"save": {"step1": write, "step2": "sys.io.read('note.txt' '2')"}},
            {"save": {"step1": write, "step2": read + ".field"}},
        ):
            with self.subTest(functions=functions):
                self.assertIn("AISP_W_M5_UNDECLARED_USE", codes(functions))

    def test_aisop_string_escapes_resolve_to_the_declared_resource(self):
        path = "cards/\U0001F4DA.txt"
        literal = r"cards/\ud83d\udcda.txt"
        for form in ("sys.run", "sys.run.bg", "sys.run.timeout"):
            timeout = ", 30" if form.endswith(".timeout") else ""
            step = f'{form}(\'python "{literal}"\'{timeout})'
            with self.subTest(step=step):
                self.assertEqual(validator._extract_sys_run_scripts(step), [path])
                self.assertEqual(self.codes(step, path), {"AISP_E_SE3_MODE_GATE"})
                self.assertEqual(self.codes(step, path, "execute_only"), set())
        read = f'sys.io.read("{literal}") -> card'
        write = f"sys.io.write('{literal}', data)"
        self.assertEqual(self.codes(read, path, "execute_only"), {"AISP_E_SE3_MODE_GATE"})
        self.assertEqual(self.codes(read, path), set())
        self.assertEqual(self.codes(write, path, "read_and_execute"), {"AISP_E_SE3_MODE_GATE"})
        self.assertEqual(validator._extract_call_paths(r"sys.io.read('cards\/it\'s.txt')", "sys.io.read"),
                         ["cards/it's.txt"])

    def test_literal_prefix_is_not_a_complete_file_or_command_argument(self):
        for name, value in (("sys.io.read", "card"), ("sys.io.write", "card"), ("sys.run", "python card")):
            with self.subTest(name=name):
                self.assertEqual(validator._extract_call_paths(f"{name}('{value}' + suffix)", name), [])
        self.assertEqual(validator._extract_call_paths("sys.io.write('a,b)' , data)", "sys.io.write"), ["a,b)"])

    def test_dynamic_command_does_not_depend_on_receiver_or_quoted_spaces(self):
        for name in ("sys.run", "sys.run.bg", "sys.run.timeout"):
            timeout = ", 30" if name.endswith(".timeout") else ""
            for receiver in ("", " -> result", " -> result.field"):
                with self.subTest(name=name, receiver=receiver):
                    command = '\'python "my script.py"\''
                    exact = f"{name}({command}{timeout}){receiver}"
                    dynamic = f"{name}({command} + suffix{timeout}){receiver}"
                    self.assertEqual(self.codes(exact, "my script.py"), {"AISP_E_SE3_MODE_GATE"})
                    self.assertEqual(self.codes(dynamic, "my script.py"), set())
                    self.assertEqual(self.codes(f"{name}(cmd{timeout}){receiver}", "my script.py"), set())

    def test_declared_command_is_an_execution_operand_even_without_a_suffix(self):
        for form in ("sys.run", "sys.run.bg", "sys.run.timeout"):
            timeout = ", 25" if form.endswith(".timeout") else ""
            for path in ("report", "生成 报告"):
                step = f'{form}(\'"{path}" input\'{timeout})'
                with self.subTest(step=step):
                    self.assertEqual(self.codes(step, path), {"AISP_E_SE3_MODE_GATE"})
                    self.assertEqual(self.codes(step, path, "execute_only"), set())
                    self.assertEqual(self.codes(step, "input"), set())
        self.assertEqual(self.codes("sys.run('reporting report')", "report"), set())

    def test_declared_interpreter_and_its_script_are_checked_separately(self):
        step = "sys.run('python scripts/tool.py input.py')"
        self.assertEqual(self.codes(step, "python"), {"AISP_E_SE3_MODE_GATE", "AISP_W_M5_UNDECLARED_USE"})
        report = validator.Reporter()
        resources = {"python": {"mode": "read_only"}, "scripts/tool.py": {"mode": "read_only"}}
        validator._check_resource_usage(resources, {"run": {"step1": step}}, report, Path("aisp.aisop.json"))
        self.assertEqual([r.code for r in report.results], ["AISP_E_SE3_MODE_GATE"] * 2)
        self.assertIn("'python'", report.results[0].message)
        self.assertIn("'scripts/tool.py'", report.results[1].message)
        self.assertEqual(self.codes("sys.run('python --version')", "python"), {"AISP_E_SE3_MODE_GATE"})
        self.assertEqual(self.codes("sys.run('echo python')", "python"), set())
        self.assertEqual(validator._extract_sys_run_scripts("sys.run('scripts/tool.py')", resources), ["scripts/tool.py"])

    def test_shell_end_of_options_names_a_script_not_its_data(self):
        for command in ("sh -- scripts/tool.sh data.py", "bash -- scripts/tool.sh data.py"):
            step = f"sys.run('{command}')"
            self.assertEqual(validator._extract_sys_run_scripts(step), ["scripts/tool.sh"])
            self.assertEqual(self.codes(step, "scripts/tool.sh"), {"AISP_E_SE3_MODE_GATE"})
        self.assertEqual(validator._extract_sys_run_scripts("sys.run('sh --')"), [])
        self.assertEqual(validator._extract_sys_run_scripts("sys.run('sh -c -- file.sh')"), [])

    def test_whitespace_read_calls_cannot_read_execute_only_resources(self):
        for step in ("sys.io.read ('scripts/tool.py')", "sys.io.read\t(\n'scripts/tool.py')"):
            with self.subTest(step=step):
                self.assertIn("AISP_E_SE3_MODE_GATE", self.codes(step, mode="execute_only"))

    def test_run_forms_detect_read_only_script_execution(self):
        cases = [
            "sys.run ('python scripts/tool.py')",
            "sys.run.bg ('python scripts/tool.py')",
            '''sys.run('python "scripts/tool.py"')''',
            '''sys.run('"C:/Program Files/Python/python.exe" -B "scripts/tool.py"')''',
            '''sys.run('/usr/bin/python3 -B scripts/tool.py')''',
            r'''sys.run('python "scripts\\tool.py"')''',
        ]
        for step in cases:
            with self.subTest(step=step):
                self.assertEqual(self.codes(step), {"AISP_E_SE3_MODE_GATE"})
                self.assertEqual(self.codes(step, mode="execute_only"), set())

    def test_quoted_space_paths_and_lexical_aliases_keep_their_modes(self):
        for path in ("scripts/tool.py", "scripts/my tool.py"):
            for used in (path, path.replace("/", "/./"), path.replace("/", "//")):
                with self.subTest(path=path, used=used):
                    step = 'sys.run(' + repr('python "' + used + '"') + ')'
                    self.assertEqual(self.codes(step, path), {"AISP_E_SE3_MODE_GATE"})
        self.assertNotEqual(validator._normalize_rel(".env"), validator._normalize_rel("env"))
        self.assertNotEqual(validator._normalize_rel("/env"), validator._normalize_rel("env"))
        self.assertIn("..", validator._normalize_rel("scripts/../tool.py"))

    def test_similarly_named_calls_are_not_system_calls(self):
        for name in ("not_sys.run", "other.sys.run", "sys.run_fake"):
            self.assertEqual(validator._extract_sys_run_scripts(name + "('python scripts/tool.py')"), [])
        self.assertEqual(validator._extract_sys_run_scripts('sys.run(' + repr('python "scripts/tool.py') + ')'), [])

    def test_python_arguments_do_not_override_an_earlier_non_python_script(self):
        for command in ("bash scripts/driver.sh data/config.py", "scripts/driver.sh data/config.py"):
            with self.subTest(command=command):
                step = "sys.run(" + repr(command) + ")"
                self.assertEqual(validator._extract_sys_run_scripts(step), ["scripts/driver.sh"])
                self.assertEqual(self.codes(step, path="scripts/driver.sh"), {"AISP_E_SE3_MODE_GATE"})

    def test_python_command_module_and_help_arguments_are_not_script_operands(self):
        for command in ('python -c "print(1)" data/config.py', "python -m package data/config.py",
                        "python --help data/config.py", "python --version data/config.py"):
            with self.subTest(command=command):
                self.assertEqual(validator._extract_sys_run_scripts("sys.run(" + repr(command) + ")"), [])

    def test_combined_python_mode_and_help_flags_do_not_execute_data_arguments(self):
        for command in ('python -Bc "print(1)" data/config.py', "python -Bm package data/config.py",
                        "python -hB data/config.py", "python -BV data/config.py",
                        "python --help-env data/config.py", "python -B - data/config.py"):
            with self.subTest(command=command):
                self.assertEqual(validator._extract_sys_run_scripts("sys.run(" + repr(command) + ")"), [])

    def test_combined_python_options_still_find_the_actual_file(self):
        for command in ('python -BWignore scripts/tool.py data/config.py',
                        'python -BXutf8 scripts/tool.py',
                        'python -IBW data/filter.py scripts/tool.py',
                        'python -IBX utf8 scripts/tool.py'):
            with self.subTest(command=command):
                step = "sys.run(" + repr(command) + ")"
                self.assertEqual(validator._extract_sys_run_scripts(step), ["scripts/tool.py"])
                self.assertEqual(self.codes(step), {"AISP_E_SE3_MODE_GATE"})

    def test_python_file_boundary_and_option_values_are_not_reparsed_as_modes(self):
        cases = [
            (["python", "-IB", "scripts/tool.py", "--help", "data/config.py"], "scripts/tool.py"),
            (["python", "-W", "--help", "scripts/tool.py"], "scripts/tool.py"),
            (["python", "-X", "--help", "scripts/tool.py"], "scripts/tool.py"),
            (["python", "--", "-W", "data/config.py"], "-W"),
            (["python", "--", "-", "data/config.py"], None),
            (["python", "-IBmc", "data/config.py"], None),
        ]
        for parts, expected in cases:
            with self.subTest(parts=parts):
                self.assertEqual(validator._command_script(parts), expected)

    def test_data_arguments_of_unclassified_tools_are_not_called_executed_scripts(self):
        for command in ("cat data/config.py", "grep key data/config.py", "echo scripts/tool.py",
                        'bash -c "cat data/config.py"', "node --help data/config.py"):
            with self.subTest(command=command):
                self.assertEqual(validator._extract_sys_run_scripts("sys.run(" + repr(command) + ")"), [])
        for command, expected in (("bash scripts/tool.sh data/config.py", "scripts/tool.sh"),
                                  ("/bin/sh scripts/tool.sh data/config.py", "scripts/tool.sh"),
                                  ("./scripts/tool.sh data/config.py", "./scripts/tool.sh")):
            with self.subTest(command=command):
                self.assertEqual(validator._extract_sys_run_scripts("sys.run(" + repr(command) + ")"), [expected])

    def test_real_python_combined_c_mode_keeps_later_filename_as_data(self):
        code = "import json,sys; print(json.dumps(sys.argv))"
        proc = subprocess.run([sys.executable, "-Bc", code, "data/config.py"], capture_output=True)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertEqual(json.loads(proc.stdout), ["-c", "data/config.py"])
        self.assertEqual(validator._command_script([sys.executable, "-Bc", code, "data/config.py"]), None)

    def test_python_option_values_do_not_steal_the_script_operand(self):
        for command in (
            'python -W "data/filter.py" -B "scripts/my tool.py" data/config.py',
            'python -X "data/option.py" "scripts/my tool.py"',
            'python --check-hash-based-pycs always "scripts/my tool.py"',
            'python -Xutf8 -Wignore "scripts/my tool.py"',
            'python -IB "scripts/my tool.py"',
            'py -3.11 -B "scripts/my tool.py"',
        ):
            with self.subTest(command=command):
                step = "sys.run(" + repr(command) + ")"
                self.assertEqual(validator._extract_sys_run_scripts(step), ["scripts/my tool.py"])
                self.assertEqual(self.codes(step, path="scripts/my tool.py"), {"AISP_E_SE3_MODE_GATE"})

    def test_python_end_of_options_and_extensionless_script_operands(self):
        for command, path in (("python -- scripts/driver.py data/argument.py", "scripts/driver.py"),
                              ("python driver data/argument.py", "driver")):
            with self.subTest(command=command):
                step = "sys.run(" + repr(command) + ")"
                self.assertEqual(validator._extract_sys_run_scripts(step), [path])
                self.assertEqual(self.codes(step, path=path), {"AISP_E_SE3_MODE_GATE"})
        for command in ("python -X", "python --"):
            self.assertEqual(validator._extract_sys_run_scripts("sys.run(" + repr(command) + ")"), [])

    def test_conflicting_normalized_alias_modes_cannot_override_permissions(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            skill = root / "simple_aisp"
            (skill / "scripts").mkdir(parents=True)
            (skill / "scripts/tool.py").write_text("pass", encoding="utf-8")
            for first, second in (("execute_only", "read_only"), ("read_only", "execute_only"),
                                  ("read_only", "read_and_execute")):
                with self.subTest(first=first, second=second):
                    contract = {"resources": [
                        {"id": "one", "path": "scripts/tool.py", "kind": "script", "mode": first, "requires_tools": ["shell"]},
                        {"id": "two", "path": "scripts/./tool.py", "kind": "script", "mode": second, "requires_tools": ["shell"]},
                    ]}
                    report = validator.Reporter()
                    resources = validator._check_resources(contract, {}, skill, root, report, skill / "aisp.aisop.json")
                    self.assertIn("AISP_E_SE3_MODE_GATE", {r.code for r in report.results})
                    self.assertEqual(resources["scripts/tool.py"]["mode"], first)

    def test_consistent_modes_still_reject_duplicate_normalized_paths(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            skill = root / "simple_aisp"
            (skill / "scripts").mkdir(parents=True)
            (skill / "scripts/tool.py").write_text("pass", encoding="utf-8")
            contract = {"resources": [
                {"id": "one", "path": "scripts/tool.py", "kind": "script", "mode": "execute_only", "requires_tools": ["shell"]},
                {"id": "two", "path": "scripts//./tool.py", "kind": "script", "mode": "execute_only", "requires_tools": ["shell"]},
            ]}
            report = validator.Reporter()
            resources = validator._check_resources(contract, {}, skill, root, report, skill / "aisp.aisop.json")
            self.assertEqual([(r.code, r.severity) for r in report.results],
                             [("AISP_E_M5_DUPLICATE_PATH", "FAIL")])
            self.assertEqual(len(resources), 1)

    def scoped_inventory(self, root):
        skill = root / "simple_aisp"
        (skill / "scripts").mkdir(parents=True)
        (root / "_shared/scripts").mkdir(parents=True)
        for path in (skill / "scripts/tool.py", root / "_shared/scripts/tool.py"):
            path.write_text("pass", encoding="utf-8")
        entries = [
            {"id": "local", "path": "scripts/tool.py", "kind": "script", "mode": "execute_only", "requires_tools": ["shell"]},
            {"id": "shared", "path": "scripts/tool.py", "scope": "shared", "kind": "script", "mode": "read_only", "requires_tools": ["shell"]},
            {"id": "local_alias", "path": "scripts/./tool.py", "kind": "script", "mode": "read_only", "requires_tools": ["shell"]},
        ]
        return skill, entries

    def test_interleaved_scopes_cannot_hide_conflicts_in_any_order(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            skill, entries = self.scoped_inventory(root)
            for order in itertools.permutations(entries):
                with self.subTest(ids=[row["id"] for row in order]):
                    report = validator.Reporter()
                    validator._check_resources({"resources": list(order)}, {}, skill, root, report, skill / "aisp.aisop.json")
                    self.assertIn("AISP_E_SE3_MODE_GATE", {r.code for r in report.results})

    def test_distinct_scopes_still_require_distinct_resource_names(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            skill, entries = self.scoped_inventory(root)
            for order in (entries[:2], entries[1::-1]):
                with self.subTest(ids=[row["id"] for row in order]):
                    report = validator.Reporter()
                    resources = validator._check_resources({"resources": order}, {}, skill, root, report, skill / "aisp.aisop.json")
                    self.assertEqual({r.code for r in report.results},
                                     {"AISP_E_M5_DUPLICATE_PATH", "AISP_E_SE3_MODE_GATE"})
                    self.assertTrue(all(r.severity == "FAIL" for r in report.results))
                    self.assertEqual(resources["scripts/tool.py"]["mode"], order[0]["mode"])
                    use = validator.Reporter()
                    validator._check_resource_usage(resources, {"node": {
                        "step1": "sys.io.read('scripts/tool.py')",
                        "step2": "sys.run('python scripts/tool.py')",
                    }}, use, skill / "aisp.aisop.json")
                    self.assertEqual([r.code for r in use.results], ["AISP_E_SE3_MODE_GATE"])
                    self.assertIn("step1" if order[0]["mode"] == "execute_only" else "step2", use.results[0].message)

    def test_cross_scope_duplicate_fails_even_if_one_or_both_modes_allow_use(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            skill, entries = self.scoped_inventory(root)
            modes = ("read_only", "execute_only", "read_and_execute")
            actions = (("sys.io.read('scripts/tool.py')", validator.READ_MODES),
                       ("sys.run('python scripts/tool.py')", validator.EXEC_MODES))
            for local_mode, shared_mode, (step, permitted), reverse in itertools.product(modes, modes, actions, (False, True)):
                with self.subTest(local=local_mode, shared=shared_mode, step=step, reverse=reverse):
                    rows = [dict(entries[0], mode=local_mode), dict(entries[1], mode=shared_mode)]
                    if reverse:
                        rows.reverse()
                    report = validator.Reporter()
                    resources = validator._check_resources({"resources": rows}, {}, skill, root, report, skill / "aisp.aisop.json")
                    expected = {"AISP_E_M5_DUPLICATE_PATH"}
                    if local_mode != shared_mode:
                        expected.add("AISP_E_SE3_MODE_GATE")
                    self.assertEqual({r.code for r in report.results}, expected)
                    self.assertTrue(all(r.severity == "FAIL" for r in report.results))
                    use = validator.Reporter()
                    validator._check_resource_usage(resources, {"node": {"step1": step}}, use, skill / "aisp.aisop.json")
                    self.assertEqual([r.code for r in use.results],
                                     [] if rows[0]["mode"] in permitted else ["AISP_E_SE3_MODE_GATE"])

    def test_unique_scoped_paths_enforce_each_mode_independently_in_either_order(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            skill, entries = self.scoped_inventory(root)
            shared = root / "_shared/scripts/shared.py"
            shared.write_text("pass", encoding="utf-8")
            modes = ("read_only", "execute_only", "read_and_execute")
            for local, other, reverse in itertools.product(modes, modes, (False, True)):
                with self.subTest(local=local, shared=other, reverse=reverse):
                    rows = [dict(entries[0], mode=local), dict(entries[1], path="scripts/shared.py", mode=other)]
                    if reverse:
                        rows.reverse()
                    report = validator.Reporter()
                    resources = validator._check_resources({"resources": rows}, {}, skill, root, report, skill / "aisp.aisop.json")
                    validator._check_undeclared_files(resources, skill, report)
                    self.assertEqual(report.results, [])
                    for path, mode in (("scripts/tool.py", local), ("scripts/shared.py", other)):
                        for call, allowed in ((f"sys.io.read('{path}')", mode != "execute_only"),
                                              (f"sys.run('python {path}')", mode != "read_only"),
                                              (f"sys.io.write('{path}', 'data')", False)):
                            use = validator.Reporter()
                            validator._check_resource_usage(resources, {"node": {"step1": call}}, use, skill / "aisp.aisop.json")
                            self.assertEqual([(r.code, r.severity) for r in use.results],
                                             [] if allowed else [("AISP_E_SE3_MODE_GATE", "FAIL")])

    def write_scoped_skill(self, root, local_mode, shared_mode, step, *, duplicate=False):
        skill, entries = self.scoped_inventory(root)
        if not duplicate:
            entries[1]["path"] = "scripts/shared.py"
            (root / "_shared/scripts/shared.py").write_text("pass", encoding="utf-8")
        doc = json.loads(SEED.read_text(encoding="utf-8"))
        doc[1]["content"]["aisp_contract"]["resources"] = [dict(entries[0], mode=local_mode), dict(entries[1], mode=shared_mode)]
        doc[1]["content"]["functions"]["end_node"]["step1"] = step
        (skill / "aisp.aisop.json").write_text(json.dumps(doc), encoding="utf-8")
        (skill / "SKILL.md").write_text(render_skill_md(skill, executor_version_requirement=">=1.0.1"), encoding="utf-8")
        (skill / "README.md").write_text(render_readme(skill), encoding="utf-8")
        return skill

    def test_core_all_denied_scopes_fail_without_ambiguity_only_success(self):
        for mode, step in (("read_only", "sys.run('python scripts/tool.py')"),
                           ("execute_only", "sys.io.read('scripts/tool.py')")):
            with self.subTest(mode=mode), tempfile.TemporaryDirectory() as tmp:
                skill = self.write_scoped_skill(Path(tmp), mode, mode, step, duplicate=True)
                report = validator.validate_skill(skill, strict_readme=True)
                self.assertFalse(report["conformant"])
                self.assertEqual({r["code"] for r in report["results"] if r["severity"] == "FAIL"},
                                 {"AISP_E_M5_DUPLICATE_PATH", "AISP_E_SE3_MODE_GATE"})
                self.assertNotIn("AISP_W_M5_AMBIGUOUS_USE", {r["code"] for r in report["results"]})

    def test_warning_exit_policy_is_distinct_from_scope_and_tools_checks(self):
        with tempfile.TemporaryDirectory() as tmp:
            skill = self.write_scoped_skill(Path(tmp), "execute_only", "read_only", "sys.io.read('undeclared.txt')")
            for flags, expected_exit in (([], 0), (["--warnings-fail"], 1), (["--strict-tools"], 0),
                                         (["--strict-readme"], 0), (["--strict-tools", "--warnings-fail"], 1)):
                with self.subTest(flags=flags):
                    output = io.StringIO()
                    with redirect_stdout(output):
                        code = validator.main(["--json", *flags, str(skill)])
                    report = json.loads(output.getvalue())["reports"][0]
                    self.assertEqual(code, expected_exit)
                    self.assertTrue(report["conformant"])
                    self.assertEqual(report["fail_count"], 0)
                    self.assertEqual(report["warning_count"], 1)
                    warnings = [r for r in report["results"] if r["severity"] == "WARN"]
                    self.assertEqual([r["code"] for r in warnings], ["AISP_W_M5_UNDECLARED_USE"])
                    self.assertNotIn("_declared_modes", output.getvalue())

    def test_warning_help_describes_exit_policy_not_severity_rewriting(self):
        output = io.StringIO()
        with redirect_stdout(output), self.assertRaises(SystemExit) as stopped:
            validator.main(["--help"])
        self.assertEqual(stopped.exception.code, 0)
        text = " ".join(output.getvalue().split())
        self.assertIn("Return exit code 1 when warnings remain", text)
        self.assertIn("keep report severity and conformance unchanged", text)

    def test_missing_scoped_files_do_not_remove_declarations_from_mode_checks(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            skill, entries = self.scoped_inventory(root)
            paths = (skill / "scripts/tool.py", root / "_shared/scripts/tool.py")
            for absent, all_denied in itertools.product(((), (0,), (1,), (0, 1)), (False, True)):
                with self.subTest(absent=absent, all_denied=all_denied):
                    for index, path in enumerate(paths):
                        path.write_text("pass", encoding="utf-8")
                        if index in absent:
                            path.unlink()
                    rows = [dict(entries[0]), dict(entries[1])]
                    if all_denied:
                        rows[1]["mode"] = "execute_only"
                    report = validator.Reporter()
                    resources = validator._check_resources({"resources": rows}, {}, skill, root, report, skill / "aisp.aisop.json")
                    self.assertEqual(resources["scripts/tool.py"]["mode"], "execute_only")
                    self.assertEqual(sum(r.code == "AISP_E_M5_MISSING_RESOURCE" for r in report.results), len(absent))
                    self.assertTrue(all(r.severity == "FAIL" for r in report.results))
                    expected = {"AISP_E_M5_DUPLICATE_PATH"}
                    if absent:
                        expected.add("AISP_E_M5_MISSING_RESOURCE")
                    if not all_denied:
                        expected.add("AISP_E_SE3_MODE_GATE")
                    self.assertEqual({r.code for r in report.results}, expected)
                    use = validator.Reporter()
                    validator._check_resource_usage(resources, {"node": {"step1": "sys.io.read('scripts/tool.py')"}}, use, skill / "aisp.aisop.json")
                    self.assertEqual([r.code for r in use.results], ["AISP_E_SE3_MODE_GATE"])

    def test_missing_single_resource_fails_regardless_of_scope_or_mode(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            skill, entries = self.scoped_inventory(root)
            for row, mode in itertools.product(entries[:2], ("read_only", "execute_only", "read_and_execute")):
                with self.subTest(scope=row.get("scope", "skill"), mode=mode):
                    contract = {"resources": [dict(row, path="scripts/absent.py", mode=mode)]}
                    report = validator.Reporter()
                    resources = validator._check_resources(contract, {}, skill, root, report, skill / "aisp.aisop.json")
                    self.assertEqual([(r.code, r.severity) for r in report.results],
                                     [("AISP_E_M5_MISSING_RESOURCE", "FAIL")])
                    self.assertEqual(resources["scripts/absent.py"]["mode"], mode)
                    use = validator.Reporter()
                    validator._check_resource_usage(resources, {"node": {
                        "step1": "sys.io.read('scripts/absent.py')",
                        "step2": "sys.run('python scripts/absent.py')",
                    }}, use, skill / "aisp.aisop.json")
                    self.assertEqual([r.code for r in use.results],
                                     [] if mode == "read_and_execute" else ["AISP_E_SE3_MODE_GATE"])

    def test_user_extension_fields_cannot_replace_internal_candidate_permissions(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            skill, entries = self.scoped_inventory(root)
            rows = [dict(row, mode="read_only", _declared_modes=["read_and_execute"], _resolved_paths=[], _resolved="synthetic")
                    for row in entries[:2]]
            contract = {"resources": rows}
            before = json.dumps(contract, sort_keys=True)
            report = validator.Reporter()
            resources = validator._check_resources(contract, {}, skill, root, report, skill / "aisp.aisop.json")
            self.assertEqual([r.code for r in report.results], ["AISP_E_M5_DUPLICATE_PATH"])
            self.assertEqual(resources["scripts/tool.py"]["_resolved"], (skill / "scripts/tool.py").resolve())
            use = validator.Reporter()
            validator._check_resource_usage(resources, {"node": {"step1": "sys.run('python scripts/tool.py')"}}, use, skill / "aisp.aisop.json")
            self.assertEqual([r.code for r in use.results], ["AISP_E_SE3_MODE_GATE"])
            self.assertEqual(json.dumps(contract, sort_keys=True), before)

    def test_user_extension_paths_do_not_change_the_file_inventory(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            skill, entries = self.scoped_inventory(root)
            extra = skill / "scripts/extra.py"
            extra.write_text("pass", encoding="utf-8")
            row = dict(entries[0], _resolved_paths=[str(extra)], _resolved=str(extra))
            report = validator.Reporter()
            resources = validator._check_resources({"resources": [row]}, {}, skill, root, report, skill / "aisp.aisop.json")
            validator._check_undeclared_files(resources, skill, report)
            self.assertEqual([r.code for r in report.results], ["AISP_W_M5_UNDECLARED_FILE"])
            self.assertIn("extra.py", report.results[0].message)

    def assert_undeclared_files(self, skill, expected):
        report = validator.Reporter()
        validator._check_undeclared_files({}, skill, report)
        self.assertCountEqual(
            [(r.code, r.severity, Path(r.path).relative_to(skill).as_posix()) for r in report.results],
            [("AISP_W_M5_UNDECLARED_FILE", "WARN", name) for name in expected],
        )

    def test_history_exclusion_preserves_ordinary_resource_warnings(self):
        with tempfile.TemporaryDirectory() as tmp:
            skill = Path(tmp)
            ordinary = ["data/unlisted.json", ".version_history_notes/current.json", ".evolution_snapshot.bak/extra.json"]
            for name in [*ordinary, ".version_history/old.json", ".evolution_snapshot/old.json"]:
                path = skill / name
                path.parent.mkdir(exist_ok=True)
                path.write_text("{}", encoding="utf-8")
            self.assert_undeclared_files(skill, ordinary)

    def test_root_history_names_on_regular_files_still_warn(self):
        with tempfile.TemporaryDirectory() as tmp:
            skill = Path(tmp)
            files = [".version_history", ".evolution_snapshot"]
            for name in files:
                (skill / name).write_bytes(b"ordinary data")
            self.assert_undeclared_files(skill, files)

    def test_history_directory_links_warn_without_scanning_targets(self):
        with tempfile.TemporaryDirectory() as tmp:
            skill = Path(tmp) / "simple_aisp"
            skill.mkdir()
            target = Path(tmp) / "outside"
            target.mkdir()
            (target / "outside.json").write_bytes(b"{}")
            names = [".version_history", ".evolution_snapshot"]
            for name in names:
                link = skill / name
                if os.name == "nt":
                    # Windows junctions need no symbolic-link privilege.
                    import _winapi
                    _winapi.CreateJunction(str(target), str(link))
                else:
                    link.symlink_to(target, target_is_directory=True)
            self.assert_undeclared_files(skill, names)

    def test_nested_history_directories_remain_in_resource_inventory(self):
        with tempfile.TemporaryDirectory() as tmp:
            skill = Path(tmp)
            files = ["data/.version_history/table.json", "data/old/.evolution_snapshot/config.txt"]
            for name in files:
                path = skill / name
                path.parent.mkdir(parents=True)
                path.write_bytes(b"{}")
            self.assert_undeclared_files(skill, files)

    def test_local_history_versions_do_not_add_resource_warnings(self):
        with tempfile.TemporaryDirectory() as tmp:
            skill = Path(tmp) / SEED.parent.name
            shutil.copytree(SEED.parent, skill)
            for history, version in itertools.product((".version_history", ".evolution_snapshot"), ("1.0.0", "1.1.0")):
                path = skill / history / version / "data/table.json"
                path.parent.mkdir(parents=True)
                path.write_text(json.dumps({"version": version}), encoding="utf-8")
            report = validator.validate_skill(skill, strict_readme=True)
            self.assertTrue(report["conformant"], report)
            self.assertEqual(report["warning_count"], 0, report)

    def test_local_history_still_blocks_generated_candidate_release(self):
        creator = ROOT / "examples/aisp/aisp_creator_evolution_aisp"
        with tempfile.TemporaryDirectory() as tmp:
            skill = Path(tmp).resolve() / SEED.parent.name
            shutil.copytree(SEED.parent, skill)
            histories = (".version_history", ".evolution_snapshot")
            for history in histories:
                (skill / history).mkdir()
                (skill / history / "old.json").write_bytes(b"{}")
            proc = subprocess.run(
                [sys.executable, "-B", str(creator / "scripts/check_generated_candidate.py"), str(skill),
                 "--workspace", str(skill.parent), "--creator-root", str(creator)],
                capture_output=True,
            )
            self.assertEqual(proc.returncode, 1, proc.stderr)
            result = json.loads(proc.stdout)
            self.assertFalse(result["pass"])
            failures = [r for r in result["results"] if r["severity"] == "FAIL"]
            self.assertEqual([r["code"] for r in failures], ["AISP_E_CANDIDATE_CACHE_RESIDUE"])
            for history in histories:
                self.assertIn(history, failures[0]["message"])

    def test_duplicate_path_fails_even_when_scopes_resolve_to_one_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            skill, entries = self.scoped_inventory(root)
            shared = root / "_shared"
            original = Path.resolve
            def resolve(path, *args, **kwargs):
                if path == shared or shared in path.parents:
                    return original(skill / path.relative_to(shared), *args, **kwargs)
                return original(path, *args, **kwargs)
            rows = [dict(row, mode="read_and_execute") for row in entries[:2]]
            report = validator.Reporter()
            with patch.object(Path, "resolve", resolve):
                resources = validator._check_resources({"resources": rows}, {}, skill, root, report, skill / "aisp.aisop.json")
                validator._check_resource_usage(resources, {"node": {
                    "step1": "sys.io.read('scripts/tool.py')", "step2": "sys.run('python scripts/tool.py')",
                }}, report, skill / "aisp.aisop.json")
            self.assertEqual(resources["scripts/tool.py"]["_resolved"], (skill / "scripts/tool.py").resolve())
            self.assertEqual([r.code for r in report.results], ["AISP_E_M5_DUPLICATE_PATH"])

    def test_physical_aliases_with_distinct_names_must_agree_on_mode(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            skill, entries = self.scoped_inventory(root)
            alias = root / "_shared/scripts/alias.py"
            os.link(skill / "scripts/tool.py", alias)
            for mode, reverse in itertools.product(("execute_only", "read_only", "read_and_execute"), (False, True)):
                with self.subTest(mode=mode, reverse=reverse):
                    rows = [entries[0], dict(entries[1], path="scripts/alias.py", mode=mode)]
                    if reverse:
                        rows.reverse()
                    report = validator.Reporter()
                    validator._check_resources({"resources": rows}, {}, skill, root, report, skill / "aisp.aisop.json")
                    self.assertEqual([(r.code, r.severity) for r in report.results],
                                     [] if mode == "execute_only" else [("AISP_E_SE3_MODE_GATE", "FAIL")])

    def test_repeated_consistent_aliases_do_not_change_one_use_severity_or_count(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            skill, entries = self.scoped_inventory(root)
            for all_denied in (False, True):
                rows = [dict(entries[0]), dict(entries[1])]
                if all_denied:
                    rows[1]["mode"] = "execute_only"
                for count in (1, 3):
                    with self.subTest(all_denied=all_denied, count=count):
                        report = validator.Reporter()
                        resources = validator._check_resources({"resources": rows * count}, {}, skill, root, report, skill / "aisp.aisop.json")
                        self.assertEqual(sum(r.code == "AISP_E_M5_DUPLICATE_PATH" for r in report.results),
                                         len(rows) * count - 1)
                        self.assertTrue(all(r.severity == "FAIL" for r in report.results))
                        use = validator.Reporter()
                        validator._check_resource_usage(resources, {"node": {"step1": "sys.io.read('scripts/tool.py')"}}, use, skill / "aisp.aisop.json")
                        self.assertEqual([(r.code, r.severity) for r in use.results], [("AISP_E_SE3_MODE_GATE", "FAIL")])

    def test_multi_target_exit_code_keeps_failures_and_warnings_in_any_position(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            targets = {
                "clean": self.write_scoped_skill(root / "clean", "read_only", "read_only", "Return complete."),
                "warning": self.write_scoped_skill(root / "warning", "execute_only", "read_only", "sys.io.read('undeclared.txt')"),
                "failure": self.write_scoped_skill(root / "failure", "read_only", "read_only", "sys.run('python scripts/tool.py')"),
                "missing": root / "missing",
            }
            orders = [("clean",), ("warning",), ("failure",), ("clean", "warning"), ("warning", "clean"),
                      ("clean", "failure"), ("failure", "warning"), ("warning", "failure"),
                      ("clean", "missing"), ("missing", "warning")]
            for labels, warnings_fail in itertools.product(orders, (False, True)):
                with self.subTest(labels=labels, warnings_fail=warnings_fail):
                    output = io.StringIO()
                    args = ["--json", *(["--warnings-fail"] if warnings_fail else []), *[str(targets[label]) for label in labels]]
                    with redirect_stdout(output):
                        code = validator.main(args)
                    reports = json.loads(output.getvalue())["reports"]
                    self.assertEqual(len(reports), len(labels))
                    self.assertEqual(code, int(any(label in {"failure", "missing"} for label in labels)
                                               or (warnings_fail and "warning" in labels)))
                    for label, report in zip(labels, reports):
                        self.assertEqual(report["conformant"], label in {"clean", "warning"})
                        self.assertEqual(report["warning_count"], int(label == "warning"))

    def test_real_cli_exit_status_matches_warning_policy_without_rewriting_reports(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            cases = [
                ("clean", "read_only", "read_only", "Return complete.", ["--warnings-fail"], 0, True),
                ("warning", "execute_only", "read_only", "sys.io.read('undeclared.txt')", ["--warnings-fail"], 1, True),
                ("failure", "read_only", "read_only", "sys.run('python scripts/tool.py')", [], 1, False),
            ]
            for name, local_mode, shared_mode, step, flags, expected_exit, conformant in cases:
                with self.subTest(name=name):
                    skill = self.write_scoped_skill(root / name, local_mode, shared_mode, step)
                    proc = subprocess.run([sys.executable, "-B", str(ROOT / "tools/aisp_validate.py"), "--json", *flags, str(skill)],
                                          capture_output=True, env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"})
                    self.assertEqual(proc.returncode, expected_exit, proc.stderr)
                    self.assertNotIn(b"Traceback", proc.stderr)
                    self.assertEqual(json.loads(proc.stdout)["reports"][0]["conformant"], conformant)

    def test_internal_candidate_modes_never_mutate_or_merge_contract_permissions(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            skill, entries = self.scoped_inventory(root)
            contract = {"resources": entries[:2]}
            before = json.dumps(contract, sort_keys=True)
            report = validator.Reporter()
            resources = validator._check_resources(contract, {}, skill, root, report, skill / "aisp.aisop.json")
            self.assertEqual(json.dumps(contract, sort_keys=True), before)
            self.assertNotIn("_declared_modes", resources["scripts/tool.py"])
            self.assertEqual(resources["scripts/tool.py"]["mode"], "execute_only")
            self.assertEqual({r.code for r in report.results}, {"AISP_E_M5_DUPLICATE_PATH", "AISP_E_SE3_MODE_GATE"})
            use = validator.Reporter()
            validator._check_resource_usage(resources, {"node": {"step1": "sys.io.read('scripts/tool.py')"}}, use, skill / "aisp.aisop.json")
            self.assertEqual([r.code for r in use.results], ["AISP_E_SE3_MODE_GATE"])
            self.assertEqual(json.dumps(contract, sort_keys=True), before)

    def test_core_conflict_and_duplicate_reports_do_not_depend_on_projection_drift(self):
        for conflict in (False, True):
            with self.subTest(conflict=conflict), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                skill, entries = self.scoped_inventory(root)
                doc = json.loads(SEED.read_text(encoding="utf-8"))
                doc[1]["content"]["aisp_contract"]["resources"] = entries if conflict else [dict(row, mode="read_only") for row in entries[:2]]
                doc[1]["content"]["functions"]["end_node"]["step1"] = "sys.io.read('scripts/tool.py')"
                (skill / "aisp.aisop.json").write_text(json.dumps(doc), encoding="utf-8")
                (skill / "SKILL.md").write_text(render_skill_md(skill, executor_version_requirement=">=1.0.1"), encoding="utf-8")
                (skill / "README.md").write_text(render_readme(skill), encoding="utf-8")
                report = validator.validate_skill(skill, strict_readme=True)
                self.assertFalse(report["conformant"])
                self.assertEqual(report["warning_count"], 0)
                expected = {"AISP_E_M5_DUPLICATE_PATH"}
                if conflict:
                    expected.add("AISP_E_SE3_MODE_GATE")
                self.assertEqual({r["code"] for r in report["results"] if r["severity"] == "FAIL"}, expected)

    def test_core_rejects_alias_mode_conflict_with_other_projections_current(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            skill = root / "simple_aisp"
            (skill / "scripts").mkdir(parents=True)
            (skill / "scripts/tool.py").write_text("pass", encoding="utf-8")
            doc = json.loads(SEED.read_text(encoding="utf-8"))
            doc[1]["content"]["aisp_contract"]["resources"] = [
                {"id": "one", "path": "scripts/tool.py", "kind": "script", "mode": "execute_only", "requires_tools": ["shell"]},
                {"id": "two", "path": "scripts/./tool.py", "kind": "script", "mode": "read_only", "requires_tools": ["shell"]},
            ]
            (skill / "aisp.aisop.json").write_text(json.dumps(doc), encoding="utf-8")
            (skill / "SKILL.md").write_text(render_skill_md(skill, executor_version_requirement=">=1.0.1"), encoding="utf-8")
            (skill / "README.md").write_text(render_readme(skill), encoding="utf-8")
            report = validator.validate_skill(skill, strict_readme=True)
            self.assertFalse(report["conformant"])
            self.assertEqual({r["code"] for r in report["results"] if r["severity"] == "FAIL"},
                                 {"AISP_E_M5_DUPLICATE_PATH", "AISP_E_SE3_MODE_GATE"})

    def test_core_validator_wires_background_literal_mode_checks(self):
        with tempfile.TemporaryDirectory() as tmp:
            skill = Path(tmp) / "simple_aisp"
            (skill / "scripts").mkdir(parents=True)
            (skill / "scripts/tool.py").write_text("raise RuntimeError('must never execute during static validation')", encoding="utf-8")
            doc = json.loads(SEED.read_text(encoding="utf-8"))
            doc[1]["content"]["aisp_contract"]["resources"] = [{"id": "tool", "path": "scripts/tool.py", "mode": "read_only", "kind": "script", "requires_tools": ["shell"]}]
            doc[1]["content"]["functions"]["end_node"]["step1"] = '''sys.run.bg ('python "scripts/./tool.py"')'''
            (skill / "aisp.aisop.json").write_text(json.dumps(doc), encoding="utf-8")
            report = validator.validate_skill(skill)
            self.assertFalse(report["conformant"])
            self.assertIn("AISP_E_SE3_MODE_GATE", {r["code"] for r in report["results"]})

    def test_research_checker_rejects_duplicate_keys_and_non_json_constants(self):
        for raw in (
            '{"status":"incomplete","status":"complete","findings":[],"citations":[]}',
            '{"status":"complete","findings":[],"citations":[],"extra":NaN}',
            '{"status":"complete","findings":[],"citations":[],"extra":Infinity}',
            '{bad',
        ):
            with self.subTest(raw=raw):
                code, result = self.run_script(RESEARCH, raw)
                self.assertEqual(code, 1)
                self.assertFalse(result["valid"])
                self.assertTrue(result["errors"])

    def test_research_checker_stays_an_envelope_check_not_grounding_proof(self):
        for status in ("incomplete", "complete"):
            value = {"status": status, "findings": [], "citations": []}
            code, result = self.run_script(RESEARCH, b"\xef\xbb\xbf" + json.dumps(value).encode("utf-8"))
            self.assertEqual(code, 0)
            self.assertTrue(result["valid"])

    def test_indicators_compute_known_population_statistics(self):
        result = indicators.compute([{"close": str(x)} for x in (1, 2, 3)])
        self.assertEqual(result, {"moving_average": 2.0, "volatility": 0.8165, "trend": "up", "first_close": 1.0, "last_close": 3.0, "samples": 3})
        self.assertEqual(indicators.compute([{"close": "3"}])["volatility"], 0.0)

    def test_volatility_does_not_use_a_prematurely_rounded_mean(self):
        result = indicators.compute([{"close": "0.000001"}, {"close": "0.000099"}])
        self.assertEqual(result["volatility"], 0.0)

    def test_invalid_price_series_are_nonzero_strict_json_errors(self):
        for raw in ("close\nNaN\n", "close\nInfinity\n", "close\n1e999\n", "close\nabc\n",
                    "close\n1\n \n", "date,close\n2026-01-01,\n", "close\n1,2\n"):
            with self.subTest(raw=raw):
                code, result = self.run_script(INDICATORS, raw)
                self.assertEqual(code, 1)
                self.assertIn("error", result)
                self.assertNotIn("moving_average", result)

    def test_empty_missing_duplicate_and_malformed_close_columns_fail(self):
        for raw in ("", "date,close\n", "date,open\n2026-01-01,10\n", "close,close\n10,20\n", 'close\n"1\n'):
            with self.subTest(raw=raw):
                code, result = self.run_script(INDICATORS, raw)
                self.assertEqual(code, 1)
                self.assertIn("error", result)

    def test_indicators_accept_utf8_bom_and_large_finite_samples(self):
        code, result = self.run_script(INDICATORS, b"\xef\xbb\xbfclose,note\n1,fixture\n3,fixture\n")
        self.assertEqual(code, 0)
        self.assertEqual(result["moving_average"], 2.0)
        self.assertEqual(result["volatility"], 1.0)
        code, result = self.run_script(INDICATORS, "close\n-1e308\n1e308\n")
        self.assertEqual(code, 0)
        self.assertEqual(result["volatility"], 1e308)
        self.assertTrue(all(math.isfinite(x) for x in result.values() if isinstance(x, float)))
        code, result = self.run_script(INDICATORS, (STOCK / "data/sample_prices.csv").read_bytes())
        self.assertEqual(code, 0)
        self.assertGreater(result["samples"], 0)

    def test_csv_lf_crlf_and_cr_newlines_remain_equivalent(self):
        expected = None
        for newline in ("\n", "\r\n", "\r"):
            for bom in (b"", b"\xef\xbb\xbf"):
                with self.subTest(newline=newline, bom=bool(bom)):
                    raw = bom + newline.join(("close", "1", "3", "")).encode("utf-8")
                    code, result = self.run_script(INDICATORS, raw)
                    self.assertEqual(code, 0)
                    if expected is None:
                        expected = result
                    self.assertEqual(result, expected)

    def test_quoted_csv_embedded_newlines_do_not_split_data_rows(self):
        for newline in ("\n", "\r\n", "\r"):
            with self.subTest(newline=newline):
                raw = "close,note" + newline + '1,"first' + newline + 'second"' + newline + "3,fixture" + newline
                code, result = self.run_script(INDICATORS, raw)
                self.assertEqual(code, 0)
                self.assertEqual(result["samples"], 2)
                self.assertEqual(result["moving_average"], 2.0)

    def test_csv_error_policy_is_identical_for_all_supported_line_endings(self):
        cases = [("close", "NaN", ""), ("close", "abc", ""), ("close", "", ""),
                 ("close,close", "1,3", ""), ("close", '"1', "")]
        for newline, lines, bom in itertools.product(("\n", "\r\n", "\r"), cases, (b"", b"\xef\xbb\xbf")):
            with self.subTest(newline=newline, lines=lines, bom=bool(bom)):
                code, result = self.run_script(INDICATORS, bom + newline.join(lines).encode("utf-8"))
                self.assertEqual(code, 1)
                self.assertIn("error", result)

    def test_csv_escaped_quotes_commas_and_mixed_newlines_remain_valid(self):
        raw = 'close,note\r\n1,"first ""quoted"", line\rsecond"\n3,end\r'
        code, result = self.run_script(INDICATORS, raw)
        self.assertEqual(code, 0)
        self.assertEqual(result["samples"], 2)
        self.assertEqual(result["moving_average"], 2.0)


if __name__ == "__main__":
    unittest.main()
