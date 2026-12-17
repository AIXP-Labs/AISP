"""Offline example contracts, reviewed CSV utility and synthetic Creator decisions."""
import hashlib
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from tools import _aisop_reference as aisop


PACKAGES = Path(__file__).resolve().parents[1] / "examples/aisp"
CREATOR = PACKAGES / "aisp_creator_evolution_aisp"
STOCK = PACKAGES / "stock_analysis_aisp"
YIJING = PACKAGES / "yijing_aisp"
CSV = (STOCK / "data/sample_prices.csv").read_bytes()


def module(name):
    spec = importlib.util.spec_from_file_location(name, CREATOR / "scripts" / (name + ".py"))
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


sim = module("simulate_aisp_flow")
light = module("validate_aisp_skill")
gate = module("check_generated_candidate")


def program(package):
    return json.loads((package / "aisp.aisop.json").read_text(encoding="utf-8"))


def assertion(step, values):
    # These examples use a double-quoted AISOP expression as the first argument.
    expression, _ = json.JSONDecoder().raw_decode(step.removeprefix("sys.assert("))
    return aisop.eval_expression(expression, values)


class ExampleContractTests(unittest.TestCase):
    def test_published_bridges_pin_the_reviewed_soulrun_requirement(self):
        from tools.aisp_skill_md import render_skill_md

        for package in (CREATOR, STOCK, YIJING):
            with self.subTest(skill=package.name):
                interface = (package / "SKILL.md").read_text(encoding="utf-8")
                params = json.loads(interface.split("```json", 1)[1].split("```", 1)[0])[0]["content"]["params"]
                self.assertEqual(params["executor"], "soulrun")
                self.assertEqual(params["executor_version"], "soulrun --version")
                self.assertEqual(params["executor_install"], 'python -m pip install --upgrade "soulrun>=1.0.4"')
                self.assertEqual(params["executor_version_policy"], {"requirement": ">=1.0.4", "source": "explicit"})
                expected = render_skill_md(package, executor_version_requirement=">=1.0.4")
                self.assertEqual((package / "SKILL.md").read_bytes(), expected.encode("utf-8"))

    def test_guide_packages_match_published_clean_reports(self):
        from tools.aisp_readme import render_readme
        from tools.aisp_skill_md import render_skill_md
        from tools.aisp_validate import validate_skill

        root = PACKAGES.parents[1]
        guides = root / "docs/guides"
        if (root / "PKG-INFO").is_file() and not guides.exists():
            self.skipTest("The tools source distribution omits the documentation site.")
        for guide in ("first-aisp-skill", "convert-a-skill"):
            for suffix in ("", "_CN"):
                with self.subTest(guide=guide, suffix=suffix), TemporaryDirectory() as tmp:
                    text = (guides / f"{guide}{suffix}.md").read_text(encoding="utf-8")
                    body = text.split("```json\n", 1)[1].split("\n```", 1)[0]
                    skill = Path(tmp) / "aisp" / json.loads(body)[0]["content"]["id"]
                    skill.mkdir(parents=True)
                    (skill / "aisp.aisop.json").write_bytes(body.encode())
                    if guide == "first-aisp-skill":
                        (skill / "data").mkdir()
                        (skill / "data/question.txt").write_bytes(b"Which sentence changed your mind?")
                    entry = render_skill_md(skill, executor_version_requirement=">=1.0.4")
                    (skill / "SKILL.md").write_bytes(entry.encode())
                    (skill / "README.md").write_bytes(render_readme(skill).encode())
                    report = validate_skill(skill, strict_readme=True)
                    self.assertEqual((report["fail_count"], report["warning_count"]), (0, 0), report)
                    self.assertFalse((skill / "minutes.md").exists())

    def test_guide_replies_precede_the_empty_end(self):
        root = PACKAGES.parents[1]
        guides = root / "docs/guides"
        if (root / "PKG-INFO").is_file() and not guides.exists():
            self.skipTest("The tools source distribution omits the documentation site.")
        for guide, node, result, count in (
            ("first-aisp-skill", "read", "question", 3),
            ("convert-a-skill", "verify", "receipt", 2),
        ):
            with self.subTest(guide=guide):
                programs = []
                for suffix in ("", "_CN"):
                    text = (guides / f"{guide}{suffix}.md").read_text(encoding="utf-8")
                    body = text.split("```json\n", 1)[1].split("\n```", 1)[0]
                    programs.append(json.loads(body))
                self.assertEqual(*programs)
                flow = programs[0][1]["content"]
                if guide == "convert-a-skill":
                    graph = flow["aisop"]["main"]
                    self.assertEqual(next(iter(graph)), "draft")
                    self.assertEqual(graph, {
                        "draft": {"next": ["present"]}, "present": {"next": ["preflight"]},
                        "preflight": {"next": ["refresh"]},
                        "refresh": {"next": ["approve"]},
                        "approve": {"next": ["save"]},
                        "save": {"next": ["readback"]}, "readback": {"next": ["inspect_retained"]},
                        "inspect_retained": {"next": ["verify"]},
                        "verify": {"next": ["done"]}, "difference": {"next": ["done"]},
                        "write_problem": {"next": ["done"]}, "unverified": {"next": ["done"]},
                        "not_saved": {"next": ["done"]}, "done": {},
                    })
                    functions = flow["functions"]
                    self.assertEqual(set(functions), set(graph) - {"done"})
                    expected_errors = {
                        "preflight": {"assertion_error": "not_saved"},
                        "refresh": {"default": "not_saved"},
                        "approve": {"assertion_error": "not_saved", "confirm_rejected": "not_saved",
                                    "confirm_timeout": "not_saved"},
                        "save": {"default": "write_problem"},
                        "readback": {"assertion_error": "write_problem", "default": "unverified"},
                        "inspect_retained": {"default": "unverified"},
                        "verify": {"assertion_error": "difference"},
                        "difference": {"assertion_error": "unverified"},
                    }
                    calls = {}
                    for name, function in functions.items():
                        self.assertEqual(function.get("on_error", {}), expected_errors.get(name, {}))
                        self.assertNotIn("retry_policy", function)
                        if graph[name]["next"] == ["done"]:
                            self.assertEqual(function["output_mapping"], result)
                        for key, step in function.items():
                            if key.startswith("step") and aisop.classify_step(step) == "sys_call":
                                calls[name, key] = aisop.parse_sys_call(step)["name"]
                    self.assertEqual(calls, {
                        ("preflight", "step1"): "sys.assert", ("preflight", "step2"): "sys.assert",
                        ("preflight", "step3"): "sys.assert",
                        ("approve", "step1"): "sys.assert", ("approve", "step2"): "sys.io.confirm",
                        ("save", "step1"): "sys.assert", ("save", "step2"): "sys.assert",
                        ("save", "step3"): "sys.io.write", ("readback", "step1"): "sys.assert",
                        ("readback", "step2"): "sys.io.read", ("verify", "step1"): "sys.assert",
                        ("difference", "step1"): "sys.assert",
                    })
                    self.assertIn("only after a confirmed write", functions[node][f"step{count}"])
                    self.assertIn("complete matching readback", functions[node][f"step{count}"])
                    self.assertIn("verified text mismatch", functions["difference"]["step2"])
                    self.assertIn("Do not claim a match or mismatch", functions["unverified"]["step1"])
                    declined = functions["not_saved"]
                    self.assertIn("did not save minutes.md", declined["step1"])
                    self.assertIn("may keep cached", declined["step1"])
                    continue
                self.assertEqual(flow["aisop"]["main"], {node: {"next": ["done"]}, "done": {}})
                self.assertEqual(set(flow["functions"]), {node})
                work = flow["functions"][node]
                self.assertTrue(work[f"step{count - 1}"].startswith("sys.assert("))
                self.assertEqual(work[f"step{count}"], f"Return {result} unchanged.")
                self.assertEqual(work["output_mapping"], result)

    def test_yijing_all_keys_and_trigrams(self):
        table = json.loads((YIJING / "data/hexagrams.json").read_bytes())["hexagrams"]
        # Rows are the lower trigram. Columns are the upper trigram.
        order = ("Heaven", "Lake", "Fire", "Thunder", "Wind", "Water", "Mountain", "Earth")
        numbers = (
            (1, 43, 14, 34, 9, 5, 26, 11),
            (10, 58, 38, 54, 61, 60, 41, 19),
            (13, 49, 30, 55, 37, 63, 22, 36),
            (25, 17, 21, 51, 42, 3, 27, 24),
            (44, 28, 50, 32, 57, 48, 18, 46),
            (6, 47, 64, 40, 59, 29, 4, 7),
            (33, 31, 56, 62, 53, 39, 52, 15),
            (12, 45, 35, 16, 20, 8, 23, 2),
        )
        self.assertEqual(len(table), 64)
        self.assertEqual({value["number"] for value in table.values()}, set(range(1, 65)))
        self.assertEqual(len({value["chinese"] for value in table.values()}), 64)
        for row, lower in enumerate(order):
            for col, upper in enumerate(order):
                key = f"{7-row:03b}{7-col:03b}"
                with self.subTest(key=key):
                    entry = table[key]
                    self.assertEqual(entry["number"], numbers[row][col])
                    self.assertEqual(entry["trigrams"], [upper, lower])
                    for field in ("chinese", "name", "english", "keyword"):
                        self.assertTrue(entry[field].strip())

    def test_all_three_programs_pass_standalone_language_checks(self):
        for package in (CREATOR, STOCK, YIJING):
            with self.subTest(package=package):
                doc = program(package)
                self.assertTrue(light.validate(str(package))["m1_to_m6_pass"])
                doc[1]["content"]["instruction"] = "RUN aisop.main"
                self.assertEqual(aisop.check(doc, standalone=True), [])

    def test_sample_stays_csv_and_is_self_contained(self):
        user = program(STOCK)[1]["content"]
        functions = user["functions"]
        self.assertEqual(functions["load"]["output_mapping"], "prices")
        self.assertIn("stdin=prices", functions["compute"]["step1"])
        self.assertIn("indicators.py --sample", functions["compute"]["step1"])
        for resource in user["aisp_contract"]["resources"]:
            self.assertEqual(resource.get("scope", "skill"), "skill")
            path = STOCK / resource["path"]
            self.assertTrue(path.is_file())
            if resource["id"] in {"market_data", "indicators", "finance_terms"}:
                self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(), resource["sha256"])

    def run_sample(self, payload):
        with TemporaryDirectory(prefix="sample work ") as directory:
            result = subprocess.run(
                [sys.executable, "-B", str(STOCK / "scripts/indicators.py"), "--sample"],
                input=payload, capture_output=True, cwd=directory, timeout=10,
            )
        return result.returncode, json.loads(result.stdout)

    def test_real_csv_utility_with_fictional_data(self):
        code, data = self.run_sample(CSV)
        self.assertEqual(code, 0)
        self.assertEqual(data, {"samples": 8, "moving_average": 103.05, "volatility": 1.607,
                                "trend": "up", "first_close": 102.9, "last_close": 103.9})

    def test_sample_utility_rejects_bad_scope_or_shape(self):
        for value in (b"", b'[{"close":1}]', CSV.replace(b"EXMP", b"OTHER", 1),
                      CSV.replace(b"06-10", b"06-11"), b"\n".join(CSV.splitlines()[:-1]),
                      CSV.replace(b"close", b"unknown"), CSV.replace(b"102.90", b"NaN", 1),
                      CSV.replace(b"1840000", b"", 1), CSV.replace(b"101.20", b'"broken')):
            with self.subTest(payload=value[:80]):
                code, data = self.run_sample(value)
                self.assertEqual(code, 1)
                self.assertEqual(set(data), {"error"})

    def test_last_assertion_and_independent_final_text_oracle(self):
        for package, node, key, n, disclaimer in (
            (STOCK, "report", "report", 2, "Informational only; not financial advice."),
            (YIJING, "interpret", "reading", 4, "For reflection only, not deterministic prediction."),
        ):
            user = program(package)[1]["content"]
            fn = user["functions"][node]
            self.assertEqual(fn["output_mapping"], key)
            self.assertEqual(user["functions"]["end_node"]["step1"], f"Return {key} unchanged.")
            self.assertEqual(max(int(k[4:]) for k in fn if k.startswith("step")), n)
            bindings = {r["enforced_by"] for r in user["aisp_contract"]["non_negotiable"]}
            self.assertIn(f"{node}.step{n}:sys.assert", bindings)
            scope = "Fictional EXMP sample only (8 prices, 2026-06-01 to 2026-06-10)."
            fields = {"summary": "Synthetic body", "disclaimer": disclaimer}
            if package == STOCK:
                fields["scope"] = scope
            check = fn[f"step{n}"]
            self.assertTrue(assertion(check, {key: fields}))
            self.assertFalse(assertion(check, {key: dict(fields, disclaimer="rewritten")}))
            if package == STOCK:
                self.assertFalse(assertion(check, {key: dict(fields, scope="live")}))
            # Compare a separate presentation fixture with the checked fields.
            shown = ("Fictional EXMP sample only (8 prices, 2026-06-01 to 2026-06-10).\\n\\n"
                     "Synthetic body\\n\\nInformational only; not financial advice." if package == STOCK
                     else "Synthetic body\\n\\nFor reflection only, not deterministic prediction.")
            expected = [fields["summary"], fields["disclaimer"]]
            if package == STOCK:
                expected.insert(0, fields["scope"])
            self.assertEqual(shown.split("\\n\\n"), expected)
            for altered in (shown.replace(disclaimer, ""), shown + " another sentence", shown.upper()):
                self.assertNotEqual(altered.split("\\n\\n"), expected)


class CreatorFlowTests(unittest.TestCase):
    def test_creator_scaffold_returns_before_implicit_end(self):
        text = (CREATOR / "templates/skill-template.md").read_text(encoding="utf-8")
        sample = json.loads(text.split("```json", 1)[1].split("```", 1)[0])
        content = sample[1]["content"]
        graph = content["aisop"]["main"]
        self.assertEqual(graph["end_node"], {})
        self.assertEqual(graph["start"]["next"], ["end_node"])
        self.assertEqual(content["functions"]["start"]["step2"], "Return result.")
        self.assertNotIn("end_node", content["functions"])

    def setUp(self):
        self.system, self.user = [m["content"] for m in program(CREATOR)]
        self.graphs = self.user["aisop"]

    def _design_fixture(self):
        try:
            import jsonschema
        except ImportError:
            self.skipTest("jsonschema not installed; install it in CI to exercise the design schema")
        path = CREATOR / "schemas" / "skill-design.schema.json"
        schema = json.loads(path.read_text(encoding="utf-8-sig"))
        design = {
            "id": "greeting_demo_aisp", "name": "Greeting", "summary": "Show a short greeting.",
            "invocation": {"when_to_use": ["The user requests a greeting."],
                           "when_not_to_use": ["The user asks for other work."]},
            "non_negotiable": [{"rule": "Only greet.", "enforced_by": "aisop.main"}],
            "risk_level": "low", "aisop": {"main": {"greet": {}}},
            "functions": {"greet": {"step1": "Say hello.", "execute_mode": "inline"}},
        }
        return jsonschema, schema, design

    def test_design_invocation_mode_is_optional_and_uses_contract_values(self):
        jsonschema, schema, design = self._design_fixture()
        jsonschema.validate(design, schema)
        for mode in ("manual_only", "auto_or_manual", "auto_preferred", "internal_only"):
            with self.subTest(mode=mode):
                design["invocation"]["mode"] = mode
                jsonschema.validate(design, schema)
        for mode in ("manual", "automatic", "", None):
            with self.subTest(mode=mode), self.assertRaises(jsonschema.ValidationError):
                design["invocation"]["mode"] = mode
                jsonschema.validate(design, schema)

    def test_design_requires_trigger_boundaries_and_red_lines(self):
        jsonschema, schema, design = self._design_fixture()
        for field in ("when_to_use", "when_not_to_use"):
            for missing in (True, False):
                with self.subTest(field=field, missing=missing):
                    invocation = dict(design["invocation"], **{field: []})
                    if missing:
                        del invocation[field]
                    with self.assertRaises(jsonschema.ValidationError):
                        jsonschema.validate(dict(design, invocation=invocation), schema)
        with self.assertRaises(jsonschema.ValidationError):
            jsonschema.validate(dict(design, non_negotiable=[]), schema)

    def test_design_accepts_only_binding_forms_in_section_10(self):
        jsonschema, schema, design = self._design_fixture()
        # These are syntax checks. Resolve the target and its call in the generated package.
        good = ("aisop.main", "tools", "greet.step1:sys.assert", "gate_1.step12:sys.io.confirm")
        bad = ("greet.step1:sys.io.read", "greet.step0:sys.assert", "greet.step01:sys.assert",
               "greet.description:sys.assert", "greet.step1:sys.assert\n", "aisop.main\n")
        for binding in good + bad:
            with self.subTest(binding=binding):
                design["non_negotiable"][0]["enforced_by"] = binding
                if binding in good:
                    jsonschema.validate(design, schema)
                else:
                    with self.assertRaises(jsonschema.ValidationError):
                        jsonschema.validate(design, schema)

    def test_design_allows_a_terminal_only_graph_without_functions(self):
        jsonschema, schema, design = self._design_fixture()
        jsonschema.validate(dict(design, functions={}), schema)
        with self.assertRaises(jsonschema.ValidationError):
            jsonschema.validate(dict(design, functions=[]), schema)

    def test_design_params_accept_only_aisop_names_and_type_strings(self):
        jsonschema, schema, design = self._design_fixture()
        jsonschema.validate(design, schema)
        types = {"_name": "string", "Count2": "number", "active": "boolean",
                 "items": "array", "record": "object", "missing": "null"}
        for params in ({}, types):
            with self.subTest(params=params):
                jsonschema.validate(dict(design, params=params), schema)
        invalid = [
            None, [], {"name": "string (required)"}, {"name": "string # supplied by user"},
            {"name": None}, {"count": "integer"},
            {"executor_version_policy": {"source": "explicit", "requirement": ">=1.0.3"}},
        ]
        invalid.extend({name: "string"} for name in ("", "2x", "a-b", "a.b", "x\n", "null", "true", "false"))
        for params in invalid:
            with self.subTest(params=params), self.assertRaises(jsonschema.ValidationError):
                jsonschema.validate(dict(design, params=params), schema)

    def test_candidate_assertion_uses_two_report_objects(self):
        functions = self.user["functions"]
        self.assertEqual(functions["run_research"]["output_mapping"], "research_result")
        step = functions["validate_candidate"]["step11"]
        reports = {
            "validation_report": {"m1_to_m6_pass": True, "safety_pass": True},
            "candidate_release_report": {"pass": True},
        }
        # A pair of passing static tools cannot replace the worker's review.
        with self.assertRaisesRegex(ValueError, "AISOP_E_EXPR_UNDEFINED"):
            assertion(step, reports)
        reports["validation_report"]["action_review"] = {
            "paths_checked": True, "cases_pass": True, "aligned": True,
        }
        self.assertTrue(assertion(step, reports))
        flat = {}
        for name, fields in reports.items():
            for field, value in fields.items():
                with self.subTest(report=name, field=field):
                    if field != "action_review":
                        failed = {**reports, name: {**fields, field: False}}
                        self.assertFalse(assertion(step, failed))
                    flat[f"{name}.{field}"] = value
        with self.assertRaisesRegex(ValueError, "AISOP_E_EXPR_UNDEFINED"):
            assertion(step, flat)

    def test_parameters_and_research_guard(self):
        for key in ("intent", "source_material", "target_skill_path", "output_path"):
            self.assertEqual(self.system["params"][key], "string")
        self.assertEqual(self.user["user_input"], "{user_input}")
        step = self.user["functions"]["run_research"]["step2"]
        for result, valid in ((None, False), ({"status": "complete"}, True),
                              ({"status": "incomplete"}, True), ({"status": "other"}, False)):
            self.assertEqual(assertion(step, {"research_result": result}), valid)
        for incomplete_value in ({}, {"@ref": "work:research_result.json"}):
            with self.assertRaisesRegex(ValueError, "AISOP_E_EXPR_UNDEFINED"):
                assertion(step, {"research_result": incomplete_value})
        returned = self.user["functions"]["research_end"]["step1"]
        self.assertIn("complete research_result JSON object", returned)
        self.assertIn("status directly on the object", returned)

    def test_graph_matches_simulated_gate_paths(self):
        report = {"static": {}, "failures": [], "normal_paths": [], "anomaly_paths": []}
        sim.check_static(self.system, self.user, report)
        sim.run_simulations(self.graphs, report)
        self.assertEqual(report["failures"], [])
        self.assertTrue(all(row["rejected"] for row in report["anomaly_paths"]))

    def test_swapped_decision_labels_fail_even_with_the_same_targets(self):
        for name, entry in self.graphs["main"].items():
            if "branches" not in entry:
                continue
            with self.subTest(node=name):
                swapped = entry["branches"].copy()
                a, b = list(swapped)[:2]
                swapped[a], swapped[b] = swapped[b], swapped[a]
                report = {"failures": [], "normal_paths": [], "anomaly_paths": []}
                with patch.dict(entry, branches=swapped):
                    sim.run_simulations(self.graphs, report)
                self.assertTrue(any(name in msg for msg in report["failures"]))

    def test_standalone_delivery_requires_a_local_copy_of_shared_resources(self):
        with TemporaryDirectory() as base:
            root = Path(base) / "draft_aisp"
            root.mkdir()
            shared = Path(base) / "_shared"
            shared.mkdir()
            (shared / "info.txt").write_text("data", encoding="utf-8")
            resource = {"path": "info.txt", "scope": "shared", "kind": "data", "mode": "read_only"}
            user = {"aisp_contract": {"resources": [resource]}}
            output = {"results": [], "artifacts": {}}
            with patch.object(gate, "run_process") as proc:
                gate.check_script_behavior(root, user, output)
                proc.assert_not_called()
            self.assertEqual([r["code"] for r in output["results"]], ["AISP_E_CANDIDATE_SHARED_RESOURCE"])
            (root / "local.txt").write_bytes((shared / "info.txt").read_bytes())
            resource.update(scope="skill", path="local.txt",
                            sha256=hashlib.sha256((root / "local.txt").read_bytes()).hexdigest())
            output = {"results": [], "artifacts": {}}
            gate.check_script_behavior(root, user, output)
            self.assertFalse(gate.has_failures(output))

    def test_standalone_creator_has_evidence_for_every_executable_script(self):
        scripts = {r["path"] for r in gate.script_resources(self.user)}
        self.assertIn("aisp_reference_tools/_aisop_reference.py", scripts)
        evidence = json.loads((CREATOR / "evals/script-behavior.json").read_bytes())["scripts"]
        self.assertCountEqual((entry["path"] for entry in evidence), scripts)
        for entry in evidence:
            self.assertEqual({case["kind"] for case in entry["cases"]}, {"positive", "boundary", "failure"})
            for case in entry["cases"]:
                self.assertIsNotNone(gate.script_argv(CREATOR, entry["path"], case["argv"]))

    def test_replay_requires_the_declared_script_in_the_script_position(self):
        with TemporaryDirectory() as base, TemporaryDirectory() as scratch:
            root = Path(base).resolve() / "draft_aisp"
            root.mkdir()
            script = root / "测试 task.py"
            script.write_text("pass\n", encoding="utf-8")
            (root / "evals").mkdir()
            cases = [{"name": k, "kind": k, "argv": ["python", "-B", script.name, "a b"]}
                     for k in ("positive", "boundary", "failure")]
            file = root / "evals/script-behavior.json"
            user = {"aisp_contract": {"resources": [
                {"path": script.name, "kind": "script", "mode": "execute_only"},
                {"path": "evals/script-behavior.json", "kind": "eval", "mode": "read_only"}]}}
            for tail, ok in [(["python", "-B", "other.py", script.name], False),
                             (["python", "-c", "pass", script.name], False),
                             (["python3", script.name, "a b"], True)]:
                with self.subTest(argv=tail):
                    cases[-1]["argv"] = tail
                    file.write_text(json.dumps({"scripts": [{"path": script.name, "cases": cases}]}),
                                    encoding="utf-8")
                    report = {"results": [], "artifacts": {}}
                    with patch.object(gate, "run_process", return_value={"exit_code": 0, "stdout": ""}) as proc:
                        gate.check_script_behavior(root, user, report, replay_workspace=Path(scratch))
                    self.assertEqual(gate.has_failures(report), not ok)
                    self.assertEqual(proc.call_count, 3 if ok else 0)
                    for call in proc.call_args_list:
                        self.assertEqual(call.args, ([sys.executable, "-B", str(script), "a b"], root))

    def test_draft_edit_invalidates_remaining_replays(self):
        with TemporaryDirectory() as base:
            root = Path(base).resolve() / "draft_aisp"
            (root / "evals").mkdir(parents=True)
            script = root / "task.py"
            script.write_bytes(b"pass\n")
            evidence = "evals/script-behavior.json"
            cases = [{"name": k, "kind": k, "argv": ["python", "-B", script.name]}
                     for k in ("positive", "boundary", "failure")]
            (root / evidence).write_bytes(json.dumps({"scripts": [{"path": script.name, "cases": cases}]}).encode())
            user = {"aisp_contract": {"resources": [
                {"path": script.name, "kind": "script", "mode": "execute_only"},
                {"path": evidence, "kind": "eval", "mode": "read_only"}]}}
            report = {"results": [], "artifacts": {}}

            def edit_draft(*args, **kwargs):
                self.assertNotEqual(kwargs["replay_root"], root)
                script.write_bytes(b"# revised by the author\n")
                return {"exit_code": 0, "stdout": "", "stderr": ""}

            with TemporaryDirectory() as scratch, patch.object(gate, "run_process", side_effect=edit_draft) as proc:
                gate.check_script_behavior(root, user, report, replay_workspace=Path(scratch))
                self.assertEqual(list(Path(scratch).iterdir()), [])
            self.assertEqual(proc.call_count, 1)
            self.assertEqual([r["code"] for r in report["results"]], ["AISP_E_CANDIDATE_REPLAY_DRIFT"])
            self.assertEqual(script.read_bytes(), b"# revised by the author\n")

    def test_shared_budget_permits_two_back_edges_and_rejects_a_third(self):
        for order in ("iii", "rrr", "rir", "iri", "iir", "irr", "rii", "rri"):
            status = ["incomplete" if c == "i" else "complete" for c in order]
            case = dict(intent="create", research_status=status, review="needs_revision",
                        review2="needs_revision", review3="needs_revision", revision=["retry"] * 3,
                        revision_request="Keep dates", revision_request2="Include owners",
                        revision_request3="Add deadlines")
            with self.subTest(order=order):
                with self.assertRaisesRegex(sim.FlowRejected, "retry bound exceeded"):
                    sim.simulate(case, self.graphs)
                case["revision"][-1] = "stop"
                outcome, path = sim.simulate(case, self.graphs)
                self.assertEqual((outcome, path.count("run_research")), ("preserve", 3))

    def test_bundled_simulator_walks_complete_mermaid_examples(self):
        for folder, exits in ((STOCK, {"end_node", "scope_end"}), (YIJING, {"end_node"})):
            system, user = [m["content"] for m in program(folder)]
            report = {"static": {}, "failures": [], "normal_paths": []}
            graphs = sim.check_static(system, user, report)
            self.assertEqual(report["failures"], [])
            sim.run_generic_graph_walk(graphs, report)
            self.assertEqual(report["failures"], [])
            self.assertEqual({row["terminal"] for row in report["normal_paths"]}, exits)

    def test_simulator_refuses_to_guess_partial_or_conflicting_mermaid_paths(self):
        for extra in ("unparsed line here", "check -->|yes| other"):
            user = {"aisop": {"main": "graph TD\ncheck -->|yes| done\n" + extra}}
            report = {"static": {}, "failures": []}
            self.assertEqual(sim.check_static({}, user, report), {})
            self.assertIn("incomplete or conflicting Mermaid routes", report["failures"][0])

    def test_creator_error_routes_cannot_lead_to_delivery(self):
        def rejected():
            report = {"static": {}, "failures": []}
            sim.check_static(self.system, self.user, report)
            self.assertTrue(any(item.startswith("STATIC.delivery:") for item in report["failures"]))

        for node in ("review_candidate", "approve_replacement"):
            handlers = self.user["functions"][node]["on_error"]
            for cause in ("confirm_rejected", "confirm_timeout", "default"):
                with self.subTest(node=node, cause=cause), patch.dict(handlers):
                    handlers.pop(cause)
                    rejected()
                    handlers[cause] = "deliver"
                    rejected()
        main = self.graphs["main"]
        for node in ("review_candidate", "approve_replacement", "delivery_scope"):
            with self.subTest(node=node), patch.dict(main[node], error="deliver"):
                rejected()
        for node in ("preserve", "skill_error"):
            with self.subTest(node=node), patch.dict(main[node], next=["end_node", "deliver"]):
                rejected()
        with patch.dict(main["end_node"], next=["deliver"]):
            rejected()
        with patch.dict(main):
            main.pop("review_candidate")
            rejected()

    def test_review_alone_never_replaces_existing_skill(self):
        case = dict(intent="evolve", research_status=["complete"], review="approved",
                    can_restore=True, replacement="approved")
        for update in ({"replacement": None}, {"replacement": "rejected"}, {"can_restore": False},
                       {"unchanged": False}, {"intent": "create", "occupied": True}):
            self.assertEqual(sim.simulate({**case, **update}, self.graphs)[0], "preserve")
        outcome, path = sim.simulate(case, self.graphs)
        self.assertEqual(outcome, "deliver")
        self.assertEqual(path.count("deliver"), 1)
        self.assertLess(path.index("approve_replacement"), path.index("deliver"))
        for name in ("review_candidate", "approve_replacement"):
            fn = self.user["functions"][name]
            self.assertTrue(fn["step2"].startswith("sys.io.confirm("))
            for cause in ("confirm_rejected", "confirm_timeout"):
                self.assertEqual(fn["on_error"][cause], "preserve")

    def test_staging_requires_a_separate_absolute_workspace(self):
        with TemporaryDirectory() as root:
            stage = Path(root).resolve()
            candidate = stage / "demo_aisp"
            for owner, workspace, allowed in ((CREATOR, stage, True), (CREATOR, stage.parent, False),
                                               (CREATOR, Path("."), False), (candidate, stage, False)):
                report = {"results": []}
                gate.check_location(candidate, owner, workspace, report)
                self.assertEqual(not gate.has_failures(report), allowed)

    def test_light_checker_resolves_error_edges_to_graph_nodes(self):
        with TemporaryDirectory() as root:
            doc = json.loads((CREATOR / "evals/candidate-seed.json").read_text(encoding="utf-8"))
            package = Path(root) / doc[0]["content"]["id"]
            package.mkdir()
            functions = doc[1]["content"]["functions"]
            del functions["end_node"]
            for name in ("end_node", "missing"):
                functions["start"]["on_error"] = {"default": name}
                (package / "aisp.aisop.json").write_text(json.dumps(doc), encoding="utf-8")
                self.assertEqual(light.validate(str(package))["m1_to_m6_pass"], name == "end_node")

    def test_light_checker_accepts_functionless_terminal_and_checks_entry_and_profile(self):
        with TemporaryDirectory() as root:
            doc = json.loads((CREATOR / "evals/candidate-seed.json").read_text(encoding="utf-8"))
            package = Path(root) / doc[0]["content"]["id"]
            package.mkdir()
            user = doc[1]["content"]
            user["aisop"]["main"] = {"done": {}}
            user["functions"] = {}
            for key, bad in ((user, "instruction"), (user["aisp_contract"], "profile")):
                for suffix in ("", " "):
                    original = key[bad]
                    key[bad] += suffix
                    (package / "aisp.aisop.json").write_text(json.dumps(doc), encoding="utf-8")
                    report = light.validate(str(package))
                    self.assertEqual(report["m1_to_m6_pass"], not suffix)
                    self.assertFalse(report["m7_checked"])
                    key[bad] = original
