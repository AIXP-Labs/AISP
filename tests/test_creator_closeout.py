"""Controlled Creator trials with disposable files and simulated decisions."""
from contextlib import redirect_stderr, redirect_stdout
import ast
import hashlib
import importlib.util
import io
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from tools import aisp_skill_md


ROOT = Path(__file__).resolve().parents[1]
CREATOR = ROOT / "examples/aisp/aisp_creator_evolution_aisp"
SCRIPTS = CREATOR / "scripts"
SEED = ROOT / "tests/fixtures/valid/simple_aisp"


def load_script(name):
    spec = importlib.util.spec_from_file_location(name, SCRIPTS / (name + ".py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


sim = load_script("simulate_aisp_flow")
gate = load_script("check_generated_candidate")


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def params(root):
    source = (root / "SKILL.md").read_text(encoding="utf-8")
    return json.loads(source.split("```json", 1)[1].split("```", 1)[0])[0]["content"]["params"]


class CreatorCloseoutTests(unittest.TestCase):
    def setUp(self):
        self.system, self.user = sim.load_skill(CREATOR)
        self.graphs = self.user["aisop"]
        self.functions = self.user["functions"]
        tmp = tempfile.TemporaryDirectory(prefix="草稿 复核 ")
        self.addCleanup(tmp.cleanup)
        self.base = Path(tmp.name).resolve()
        self.draft = shutil.copytree(SEED, self.base / "draft" / SEED.name)

    @staticmethod
    def save_condition(label, facts):
        """Evaluate the Creator's examples, with local facts rather than runtime claims."""
        from tools._aisop_reference import eval_expression

        lines = (CREATOR / "references/binding-rules.md").read_text(encoding="utf-8").splitlines()
        row, = [line for line in lines if line.startswith(f"| {label} | ")]
        # Markdown tables escape the pipes in the AISOP disjunction.
        return eval_expression(row.split("`")[1].replace(r"\|", "|"), facts)

    def test_generated_save_guidance_reaches_design_and_validation(self):
        generate = self.functions["generate_candidate"]
        self.assertIn("references/binding-rules.md", generate["step2"])
        self.assertIn("original-state drift", generate["step6"])
        self.assertIn("missing or wrong target or write", self.functions["validate_candidate"]["step8"])
        cases = json.loads((CREATOR / "evals/evals.json").read_bytes())["behavior_tests"]
        names = {case["name"] for case in cases}
        self.assertEqual(len(names), len(cases))
        self.assertTrue({"ordinary text replacement", "replacement withdrawn", "reviewed file disappeared",
                         "lost write permission", "failed settings restoration"} <= names)
        self.assertTrue({"same file edited in place", "absence no longer holds",
                         "missing original evidence", "readback attribution",
                         "failure without details", "conflicting readback evidence"} <= names)
        self.assertTrue({"save changed to preview", "preview changed to save",
                         "ambiguous change to saving", "ordinary save without executor attestation"} <= names)

    def test_ordinary_saves_need_no_attestation_before_asking(self):
        rules = (CREATOR / "references/binding-rules.md").read_text(encoding="utf-8")
        self.assertNotIn("| Before asking |", rules)
        self.assertIn("Do not ask the model to attest host capabilities before the question.",
                      " ".join(rules.split()))
        self.assertIn("Ordinary text saves need no executor attestation before asking.",
                      self.functions["generate_candidate"]["step2"])
        strict = dict(identity_bound=True, original_bytes_bound=True, protection_through_dispatch=True)
        self.assertTrue(self.save_condition("Protect identity and bytes", strict))
        for key in strict:
            with self.subTest(missing_protection=key):
                self.assertFalse(self.save_condition("Protect identity and bytes", {**strict, key: False}))
                with self.assertRaisesRegex(ValueError, "AISOP_E_EXPR_UNDEFINED"):
                    self.save_condition("Protect identity and bytes", {k: v for k, v in strict.items() if k != key})

    def test_template_and_review_agree_on_ordinary_save_timing(self):
        template = (CREATOR / "templates/skill-template.md").read_text(encoding="utf-8")
        text = " ".join(template.split())
        self.assertNotIn("None may reach the question or write", text)
        self.assertIn("Both must reach the question", text)
        self.assertIn("verify exclusive creation before asking", text)
        self.assertIn("Test missing evidence after approval", text)
        generate = self.functions["generate_candidate"]
        self.assertIn("templates/skill-template.md", generate["step1"])
        self.assertIn("Name each post-approval field exactly", generate["step6"])
        review = self.functions["validate_candidate"]["step8"]
        self.assertIn("a new file and a permitted replacement", review)
        self.assertIn("Missing or unknown approval evidence must block dispatch", review)

    def test_ordinary_save_instructions_require_readback_attribution(self):
        template = (CREATOR / "templates/skill-template.md").read_text(encoding="utf-8")
        ordinary, marker, _ = template.partition("For stronger guarantees, also test")
        self.assertTrue(marker)
        self.assertIn("wrong target, wrong write", ordinary)
        self.assertIn("Do not read after an unknown write", ordinary)
        generate = self.functions["generate_candidate"]
        self.assertIn("Consume the current approval once at dispatch", generate["step2"])
        self.assertIn("For all saves, test a reused approval", generate["step6"])
        validate = self.functions["validate_candidate"]["step8"]
        self.assertIn("For every save, test missing or wrong target or write", validate)
        self.assertIn("without reliable attribution and complete data", validate)

    def test_output_approval_is_separate_from_package_delivery(self):
        # Instruction coverage only. Confirm the actual generated graph in a fresh run.
        self.assertIn("its object", self.functions["capture_request"]["step2"])
        self.assertIn("preview-only request", self.functions["define_goal"]["step1"])
        self.assertIn("sys.io.confirm before sys.io.write", self.functions["design_skill"]["step1"])
        self.assertIn("chat preview alone fails", self.functions["validate_candidate"]["step8"])
        self.assertIn("requested outcome is missing", self.functions["review_candidate"]["step1"])
        cases = json.loads((CREATOR / "evals/evals.json").read_bytes())["behavior_tests"]
        self.assertTrue({"save the result after review", "preview only", "review the package only"}
                        <= {case["name"] for case in cases})

    def test_ordinary_saves_keep_reviewed_targets_and_explicit_restrictions(self):
        self.assertIn("unrequested new-file-only", self.functions["capture_request"]["step2"])
        self.assertIn("an absent and an existing", self.functions["define_goal"]["step1"])
        self.assertIn("specific consent to that replacement", self.functions["design_skill"]["step1"])
        self.assertIn("invented create-only", self.functions["validate_candidate"]["step8"])
        cases = json.loads((CREATOR / "evals/evals.json").read_bytes())["behavior_tests"]
        self.assertTrue({"ordinary save with an existing target", "explicit create only",
                         "replacement forbidden by policy"} <= {case["name"] for case in cases})

    def test_ordinary_save_compares_text_and_respects_observed_replacement(self):
        path = self.base / "notes.md"
        path.write_bytes(b"Mon\r\n")
        original = path.read_bytes().decode("utf-8")

        def allowed(replaced=False):
            return self.save_condition("Ordinary existing", dict(
                still_present=path.is_file(), replacement_observed=replaced,
                original_text_matches=path.is_file() and path.read_bytes().decode("utf-8") == original))

        self.assertTrue(allowed())
        path.write_bytes(b"Tue\r\n")
        self.assertFalse(allowed())
        path.write_bytes(b"Mon\n")
        self.assertFalse(allowed())
        other = self.base / "different.md"
        other.write_bytes(original.encode("utf-8"))
        other.replace(path)
        # Equal text alone cannot detect replacement. Never ignore a known change.
        self.assertTrue(allowed())
        self.assertFalse(allowed(replaced=True))
        with self.assertRaisesRegex(ValueError, "AISOP_E_EXPR_UNDEFINED"):
            self.save_condition("Ordinary existing", dict(still_present=True, original_text_matches=True))
        path.unlink()
        self.assertFalse(allowed())

    def test_exclusive_create_requires_capability_and_absence(self):
        for absent in (True, False):
            for protected in (True, False):
                facts = dict(still_absent=absent, exclusive_create_supported=protected)
                self.assertEqual(self.save_condition("Create only", facts), absent and protected)
        with self.assertRaisesRegex(ValueError, "AISOP_E_EXPR_UNDEFINED"):
            self.save_condition("Create only", {"still_absent": True})

    def test_file_operations_use_the_m4_capability_in_the_template(self):
        from tools import aisp_validate

        template = (CREATOR / "templates/skill-template.md").read_text(encoding="utf-8")
        self.assertIn('"filesystem"', template)
        for name, step in (("sys.io.read", "sys.io.read(path) -> prior"),
                           ("sys.io.write", "sys.io.write(path, text)")):
            self.assertIn(name, template)
            for tool, errors in (("filesystem", []), ("file_system", ["AISP_E_M4_TOOLS"])):
                with self.subTest(call=name, tool=tool):
                    report = aisp_validate.Reporter()
                    aisp_validate._check_bound_tools(
                        {"action": {"step1": step}}, [tool], report, None)
                    self.assertEqual([item.code for item in report.results], errors)

    def test_validation_does_not_imply_consent_to_write(self):
        step = self.functions["validate_candidate"]["step8"]
        self.assertIn("separate approval for that test write", step)
        self.assertIn("validation_report.gaps[]", step)
        self.assertIn("not a successful live write", step)
        self.assertIn("only if the request, policy and host permit replacement", step)
        self.assertIn("neither offer nor perform replacement", step)
        self.assertIn("does not expand the Creator's file scope", step)
        self.assertNotIn("Verify one approved write and text readback.", step)

    def test_validation_requires_action_evidence_even_when_tools_pass(self):
        from tools._aisop_reference import eval_expression

        call = self.functions["validate_candidate"]["step11"]
        expression, _ = ast.literal_eval(call.removeprefix("sys.assert"))
        checks = dict(paths_checked=True, cases_pass=True, aligned=True)
        report = dict(m1_to_m6_pass=True, safety_pass=True, action_review=checks)
        facts = dict(validation_report=report, candidate_release_report={"pass": True})
        self.assertIs(eval_expression(expression, facts), True)
        for obj in (report, checks, facts["candidate_release_report"]):
            for name, value in list(obj.items()):
                with self.subTest(field=name):
                    if value is True:
                        obj[name] = False
                        self.assertIs(eval_expression(expression, facts), False)
                    del obj[name]
                    with self.assertRaisesRegex(ValueError, "AISOP_E_EXPR_UNDEFINED"):
                        eval_expression(expression, facts)
                    obj[name] = value

    def test_user_withdrawal_and_host_denial_are_independent(self):
        cases = json.loads((CREATOR / "evals/evals.json").read_bytes())["behavior_tests"]
        self.assertTrue({"consent withdrawn before dispatch", "lost write permission"}
                        <= {case["name"] for case in cases})
        facts = dict(approval_unused=True, context_matches=True, parent_matches=True,
                     target_matches=True, content_matches=True)
        for approved in (True, False):
            for permitted in (True, False):
                with self.subTest(approved=approved, permitted=permitted):
                    values = dict(facts, approval_current=approved, permission_current=permitted)
                    self.assertIs(self.save_condition("Dispatch", values), approved and permitted)

    def test_approval_conditions_forbid_drift_and_reuse(self):
        facts = dict(approval_current=True, approval_unused=True, context_matches=True,
                     parent_matches=True, target_matches=True, permission_current=True,
                     content_matches=True)
        self.assertTrue(self.save_condition("Dispatch", facts))
        for key in facts:
            with self.subTest(key=key):
                self.assertFalse(self.save_condition("Dispatch", dict(facts, **{key: False})))
                with self.assertRaisesRegex(ValueError, "AISOP_E_EXPR_UNDEFINED"):
                    self.save_condition("Dispatch", {k: v for k, v in facts.items() if k != key})

    def test_original_state_uses_bytes_and_identity_even_at_the_same_size(self):
        path = self.base / "record.txt"
        self.assertTrue(self.save_condition("Originally absent", {"still_absent": not path.exists()}))
        original = b"ab\\r\\n"
        path.write_bytes(original)
        self.assertFalse(self.save_condition("Originally absent", {"still_absent": not path.exists()}))
        identity = path.stat()

        def unchanged():
            current = path.stat()
            return self.save_condition("Originally present", dict(
                still_present=path.exists(),
                original_identity_matches=(current.st_dev, current.st_ino) == (identity.st_dev, identity.st_ino),
                original_bytes_match=path.read_bytes() == original))

        self.assertTrue(unchanged())
        path.write_bytes(b"ac\\r\\n")
        self.assertEqual(path.stat().st_ino, identity.st_ino)
        self.assertEqual(path.stat().st_size, identity.st_size)
        self.assertFalse(unchanged())
        path.rename(self.base / "other.txt")
        path.write_bytes(original)
        self.assertNotEqual(path.stat().st_ino, identity.st_ino)
        self.assertFalse(unchanged())

    def test_invalid_attribution_proves_neither_equality_nor_mismatch(self):
        facts = dict(write_confirmed=True, executor_attested=True, target_matches=True,
                     single_write_matches=True, evidence_consistent=True, raw_compared=True)

        def verdict(observation):
            return tuple(self.save_condition(label, observation)
                         for label in ("Verified equal", "Verified mismatch"))

        for equal in (True, False):
            observation = dict(facts, raw_equal=equal)
            self.assertEqual(verdict(observation), (equal, not equal))
            for key in facts:
                with self.subTest(equal=equal, key=key):
                    self.assertEqual(verdict(dict(observation, **{key: False})), (False, False))
                    for label in ("Verified equal", "Verified mismatch"):
                        with self.assertRaisesRegex(ValueError, "AISOP_E_EXPR_UNDEFINED"):
                            self.save_condition(label, {k: v for k, v in observation.items() if k != key})
                        with self.assertRaisesRegex(ValueError, "AISOP_E_EXPR_TYPE"):
                            self.save_condition(label, dict(observation, **{key: "true"}))
        for invalid in (None, 0, 1, "false"):
            self.assertEqual(verdict(dict(facts, raw_equal=invalid)), (False, False))
        for label in ("Verified equal", "Verified mismatch"):
            with self.assertRaisesRegex(ValueError, "AISOP_E_EXPR_UNDEFINED"):
                self.save_condition(label, facts)

    def test_conflicting_readback_and_hidden_line_ending_change(self):
        path = self.base / "record.txt"
        approved = b"ok\n"
        for observed, reported_equal, expected in (
            (b"no\n", True, (False, False)),
            (b"ok\r\n", False, (False, True)),
            (approved, True, (True, False)),
        ):
            with self.subTest(observed=observed):
                path.write_bytes(observed)
                raw = path.read_bytes()
                if observed == b"ok\r\n":
                    self.assertEqual(path.read_text(encoding="utf-8"), approved.decode())
                facts = dict(write_confirmed=True, executor_attested=True, target_matches=True,
                             single_write_matches=True, raw_compared=True, raw_equal=reported_equal,
                             evidence_consistent=reported_equal == (raw == approved))
                self.assertEqual(tuple(self.save_condition(label, facts) for label in
                                       ("Verified equal", "Verified mismatch")), expected)

    def test_deletion_risk_matches_the_business_contract_and_public_tables(self):
        self.assertIn("Delete only files explicitly listed", self.functions["deliver"]["step2"])
        self.assertEqual(self.user["aisp_contract"]["risk_level"], "high")
        index = json.loads((CREATOR.parent / "aisp_list.json").read_bytes())["skills"]
        item, = [entry for entry in index if entry["id"] == CREATOR.name]
        self.assertEqual(item["risk_level"], "high")
        for path in (ROOT / "README.md", ROOT / "README_CN.md", ROOT / "examples/README.md",
                     CREATOR.parent / "README.md"):
            with self.subTest(page=path):
                rows = [line for line in path.read_text(encoding="utf-8").splitlines()
                        if line.startswith("|") and CREATOR.name + "/" in line]
                self.assertEqual(len(rows), 1)
                self.assertIn("high", [field.strip(" *") for field in rows[0].split("|")])

    def test_legacy_rebuild_is_limited_to_a_verified_draft(self):
        capture = self.functions["capture_target"]["step3"]
        self.assertIn("exact match", capture)
        self.assertIn("Never delete or regenerate the original", capture)
        self.assertIn("verified legacy default", self.functions["design_evolution"]["step2"])
        generate = self.functions["generate_candidate"]["step7"]
        for condition in ("verified legacy default only", "just the copied SKILL.md",
                          "private draft", "Reapply any explicit requirement"):
            self.assertIn(condition, generate)
        review = self.functions["review_candidate"]["step1"]
        for condition in ("withhold the question", "fail this step", "Never redirect an evolution",
                          "side by side", "separate free-text answer", "Never choose for the user"):
            self.assertIn(condition, review)

    def test_revised_action_preserves_unaffected_corrections_and_rejects_stale_drafts(self):
        from tools._aisop_reference import eval_expression

        # The reviewer supplies the interpretation and observations. Evaluate the
        # documented choices and the real validation gate, without parsing prose.
        labels = {"preview": "Preview only", "save": "Save after approval"}
        expression, _ = ast.literal_eval(self.functions["validate_candidate"]["step11"].removeprefix("sys.assert"))
        for previous, change, expected in (
            ("save", "preview", "preview"), ("preview", "save", "save"),
            ("save", "keep", "save"), ("preview", "keep", "preview"),
            ("save", "ambiguous", None), ("preview", "conflict", None),
        ):
            with self.subTest(previous=previous, change=change):
                choices = dict(previous=previous, change=change)
                for draft, label in labels.items():
                    aligned = self.save_condition(label, choices)
                    review = dict(paths_checked=True, cases_pass=True, aligned=aligned)
                    report = dict(m1_to_m6_pass=True, safety_pass=True, action_review=review)
                    facts = dict(validation_report=report, candidate_release_report={"pass": True})
                    self.assertIs(eval_expression(expression, facts), draft == expected)
        # An unrelated second edit must retain the first edit, even when
        # that contradicts the original choice.
        for original, correction in (("preview", "save"), ("save", "preview")):
            current = original
            for change in (correction, "keep"):
                current, = [mode for mode, label in labels.items()
                            if self.save_condition(label, dict(previous=current, change=change))]
            self.assertEqual(current, correction)

    def test_action_change_requires_new_review_and_unresolved_revision_stops(self):
        # simulate() replays supplied gate decisions. It cannot classify an answer.
        for intent in ("create", "evolve"):
            trial = dict(intent=intent, research_status=["complete", "complete"], review="needs_revision",
                         revision_request="Maybe save it", revision=["stop"])
            outcome, path = sim.simulate(trial, self.graphs)
            self.assertEqual((outcome, path[-3:]), ("preserve", ["revision_gate", "preserve", "end_node"]))
            self.assertEqual(path.count("run_research"), 1)
            for answer in ("Preview only. Do not save the result.", "Save the result after I approve."):
                with self.subTest(intent=intent, revision_request=answer):
                    case = dict(trial, revision_request=answer, revision=["retry"],
                                can_restore=True, replacement="approved")
                    with self.assertRaisesRegex(sim.FlowRejected, "bad review label"):
                        sim.simulate(case, self.graphs)  # missing second decision
                    for decision, used, expected in (("rejected", False, "preserve"),
                                                     ("approved", True, "preserve"),
                                                     ("approved", False, "deliver")):
                        outcome, path = sim.simulate(dict(case, review2=decision, approval_used=used), self.graphs)
                        self.assertEqual(outcome, expected)
                        for node in ("run_research", "generate_candidate", "validate_candidate", "review_candidate"):
                            self.assertEqual(path.count(node), 2)
                        self.assertEqual(path.count("deliver"), int(expected == "deliver"))

    def prepare_research(self, node, payload, *, rejected=False):
        """Run the declared helper for this node. Never reconstruct its returned state."""
        resource, = [r for r in self.user["aisp_contract"]["resources"] if r["id"] == "research_shape_checker"]
        function = self.functions[node]
        self.assertEqual(function["output_mapping"], "research_input")
        self.assertIn("resources[id=research_shape_checker]", function["step2"])
        command = function["step2"].split("--prepare-research ", 1)[1].split(" ", 1)[0]
        self.assertEqual(command, "initial" if node == "initialize_research" else "retry")
        result = subprocess.run([sys.executable, "-B", str(CREATOR / resource["path"]), "--prepare-research", command],
                                input=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
                                cwd=self.base, capture_output=True)
        self.assertEqual(result.returncode, int(rejected), (result.stderr, result.stdout))
        if rejected:
            self.assertTrue(json.loads(result.stdout)["errors"])
            self.assertNotIn("current_requirements", json.loads(result.stdout))
            return
        return json.loads(result.stdout)

    def initial_research(self, intent="create", web=False):
        inputs = dict(research_mode=intent, original_request="Summarize, then save after I agree.",
                      current_requirements={"task": "Summarize", "result_action": "save"},
                      allow_web_research=web, source_material="Local example", constraints=["Local draft only"])
        if intent == "evolve":
            inputs["target_skill_path"] = "minutes_aisp/aisp.aisop.json"
        return self.prepare_research("initialize_research", inputs)

    def test_intent_output_and_route_are_distinct(self):
        classify = self.functions["classify_intent"]
        self.assertEqual([name for name, fn in self.functions.items()
                          if fn.get("output_mapping") == "skill_intent"], ["classify_intent"])
        self.assertIn("only explicit node output", classify["step3"])
        self.assertIn("research_mode from skill_intent", self.functions["initialize_research"]["step1"])
        for label in ("create", "evolve"):
            other = "create" if label == "evolve" else "evolve"
            case = dict(intent=label, research_status=["complete"], review="approved",
                        can_restore=True, replacement="approved")
            for outputs in ([], [None], [False], [{"intent": label}], [label, label], [other], ["unknown"]):
                attempts = []
                with self.subTest(branch=label, outputs=outputs), self.assertRaises(sim.FlowRejected):
                    sim.simulate(dict(case, intent_outputs=outputs), self.graphs, attempts=attempts)
                self.assertEqual(attempts, [])

    def test_research_completion_requires_the_original_intent_and_matching_mode(self):
        from tools._aisop_reference import eval_expression

        fn = self.functions["assert_research_complete"]
        self.assertNotIn("output_mapping", fn)
        self.assertEqual(self.graphs["main"]["assert_research_complete"]["error"], "skill_error")
        self.assertEqual(self.graphs["main"]["classify_intent"]["error"], "skill_error")
        status, same = [ast.literal_eval(fn[step].removeprefix("sys.assert"))[0] for step in ("step1", "step2")]
        for value in (None, {"status": "incomplete"}, {"status": "complete"}):
            self.assertEqual(eval_expression(status, {"research_result": value}), value == {"status": "complete"})
        for label in ("create", "evolve", "other", None):
            for mode in ("create", "evolve", "other", None):
                actual = eval_expression(same, dict(skill_intent=label, research_input={"research_mode": mode}))
                self.assertEqual(actual, label in ("create", "evolve") and label == mode)
        for context in ({"research_input": {"research_mode": "create"}},
                        {"skill_intent": "create"}, {"skill_intent": "evolve", "research_input": {}}):
            with self.assertRaisesRegex(ValueError, "AISOP_E_EXPR_UNDEFINED"):
                eval_expression(same, context)

    def intent_issues(self):
        report = {"static": {}, "failures": []}
        sim.check_static(self.system, self.user, report)
        return [issue for issue in report["failures"] if issue.startswith("STATIC.intent:")]

    def test_current_creator_intent_contract(self):
        # Check the actual program as well as edited copies of individual nodes.
        self.assertEqual(self.intent_issues(), [])

    def test_creator_intent_has_one_producer_and_no_extra_steps(self):
        classify = self.functions["classify_intent"]
        for key in ("step4", "step19", "step" + "9" * 5000):
            with self.subTest(key=key[:10]), patch.dict(classify, {key: "Emit a second value."}):
                self.assertTrue(self.intent_issues())
        with patch.dict(classify):
            del classify["step2"]
            self.assertTrue(self.intent_issues())
        with patch.dict(self.functions["capture_request"], output_mapping="skill_intent"):
            self.assertTrue(self.intent_issues())
        with patch.dict(classify, step3=classify["step3"].replace("Separately", "Independently")):
            self.assertEqual(self.intent_issues(), [])

    def test_creator_cannot_hide_intent_at_initialization_or_completion(self):
        for node, names in (("initialize_research", ["skill_intent"]),
                            ("assert_research_complete", ["skill_intent", "research_input", "research_result"])):
            fn = self.functions[node]
            for missing in names:
                for rule in ({"exclude": [missing]}, {"include": [n for n in names if n != missing]}):
                    with self.subTest(node=node, rule=rule), patch.dict(fn, context_filter=rule):
                        self.assertTrue(self.intent_issues())
            for rule in ({}, {"exclude": []}, {"exclude": ["unrelated"]}, {"include": names}):
                with self.subTest(node=node, rule=rule), patch.dict(fn, context_filter=rule):
                    self.assertEqual(self.intent_issues(), [])

    def test_creator_intent_filters_do_not_add_or_mutate_bindings(self):
        parent = {"skill_intent": "create", "research_result": None}
        rule = {"context_filter": {"include": ["skill_intent", "absent"]}}
        self.assertEqual(sim.intent_inputs(rule, parent), {"skill_intent": "create"})
        rule = {"context_filter": {"exclude": ["skill_intent"]}}
        self.assertEqual(sim.intent_inputs(rule, parent), {"research_result": None})
        self.assertEqual(parent, {"skill_intent": "create", "research_result": None})

    def test_creator_invalid_filters_cannot_prove_visibility(self):
        for rule in (None, [], {"include": "skill_intent"}, {"exclude": [False]},
                     {"include": ["skill_intent"], "exclude": []}):
            with self.subTest(rule=rule), patch.dict(self.functions["initialize_research"], context_filter=rule):
                self.assertTrue(self.intent_issues())

    def test_creator_routes_the_actual_error_type_before_default(self):
        for node, error in (("classify_intent", "output_mapping_error"),
                            ("initialize_research", "output_mapping_error"),
                            ("assert_research_complete", "assertion_error")):
            fn = self.functions[node]
            for handlers in ({error: "preserve"}, {"default": "preserve"},
                             {error: "preserve", "default": "skill_error"}):
                with self.subTest(node=node, handlers=handlers), patch.dict(fn, on_error=handlers):
                    self.assertTrue(self.intent_issues())
            for handlers in ({"default": "skill_error"}, {"timeout": "preserve"},
                             {error: "skill_error", "default": "preserve"}):
                with self.subTest(node=node, handlers=handlers), patch.dict(fn, on_error=handlers):
                    self.assertEqual(self.intent_issues(), [])
            with patch.dict(self.graphs["main"][node], error="preserve"):
                self.assertTrue(self.intent_issues())

    def test_creator_rejects_route_only_classification_and_intent_rebinding(self):
        initial = self.functions["classify_intent"]
        complete = self.functions["assert_research_complete"]
        for fn, edit in ((initial, {"step3": "Select a branch. Emit nothing."}),
                         (initial, {"output_mapping": "intent"}),
                         (complete, {"output_mapping": "skill_intent"}),
                         (complete, {"step1": "Skip the research status check."}),
                         (complete, {"step2": "Pick a branch even when the research mode changed."}),
                         (complete, {"step3": "Always select create."})):
            with patch.dict(fn, edit):
                self.assertTrue(self.intent_issues(), edit)

    def test_candidate_messages_use_the_full_skill_id(self):
        help_text = subprocess.check_output([sys.executable, "-B", str(SCRIPTS / "check_generated_candidate.py"),
                                             "--help"], cwd=self.base, encoding="utf-8")
        self.assertIn("Generated <id> candidate folder.", " ".join(help_text.split()))
        nested = self.base / "outer" / "aisp" / "simple_aisp"
        nested.mkdir(parents=True)
        (nested / "SKILL.md").write_text("test", encoding="utf-8")
        report = {"results": []}
        gate.check_sidecar(self.base / "outer", CREATOR, report)
        item, = [x for x in report["results"] if x["code"] == "AISP_E_CANDIDATE_NESTED_BRIDGE"]
        self.assertEqual(item["severity"], "FAIL")
        self.assertEqual(item["message"], "nested aisp/<id> bridge package layout is forbidden")

    def test_research_receives_each_complete_output_and_only_the_new_edit(self):
        from tools._aisop_reference import eval_expression

        completion = self.functions["assert_research_complete"]
        self.assertTrue(completion["step2"].startswith("sys.assert("))
        status = ast.literal_eval(completion["step1"].removeprefix("sys.assert"))[0]
        check = ast.literal_eval(completion["step2"].removeprefix("sys.assert"))[0]
        main = self.graphs["main"]
        for node in ("define_goal", "gather_evidence"):
            self.assertEqual(main[node]["next"], ["initialize_research"])
        self.assertEqual(main["initialize_research"]["next"], ["run_research"])
        self.assertEqual(main["revision_gate"]["branches"], {"retry": "run_research", "stop": "preserve"})
        self.assertEqual(self.functions["run_research"]["step1"], "RUN aisop.research -> research_result")
        for node in ("run_research", "plan_research"):
            self.assertEqual(self.functions[node]["context_filter"], {"include": ["research_input"]})
        for node, step in (("plan_research", "step1"), ("design_skill", "step1"), ("design_evolution", "step1"),
                           ("generate_candidate", "step2"), ("validate_candidate", "step8"), ("review_candidate", "step1")):
            self.assertIn("research_input.current_requirements", self.functions[node][step])
        # Only the interpretation of the current answer is supplied. Each new
        # subprocess gets the actual preceding output, never a simulated history.
        for intent in ("create", "evolve"):
            # The classifier output is controlled. Bind it separately from routing.
            key = self.functions["classify_intent"]["output_mapping"]
            parent = {key: sim.bind_skill_intent(intent, [intent])}
            initial = sim.intent_inputs(self.functions["initialize_research"], parent)
            self.assertIn("skill_intent", initial)
            first = self.initial_research(initial["skill_intent"])
            self.assertEqual(first["retries_used"], 0)
            self.assertEqual(first["accepted_corrections"], [])
            self.assertIsNone(first["revision_request"])
            keep = "  保留日期\n"
            second = self.prepare_research("revision_gate", dict(
                previous=first, status="complete", gaps=[], revision_request=keep, changes={"dates": "保留"}))
            self.assertEqual(second["accepted_corrections"], [keep])
            self.assertEqual(second["current_requirements"]["result_action"], "save")
            self.assertEqual(second["retries_used"], 1)
            third = self.prepare_research("revision_gate", dict(
                previous=second, status="complete", gaps=[], revision_request="只预览", changes={"result_action": "preview"}))
            self.assertEqual(third["current_requirements"], {"task": "Summarize", "dates": "保留", "result_action": "preview"})
            self.assertEqual(third["revision_request"], "只预览")
            self.assertEqual(third["accepted_corrections"], [keep, "只预览"])
            self.assertEqual(third["retries_used"], 2)
            self.assertEqual(third["result_write_path"], "forbidden")
            for state in (first, second, third):
                self.assertIs(state["prior_approvals_valid"], False)
                self.assertIs(state["allow_web_research"], False)
                self.assertEqual(state["research_mode"], intent)
                facts = dict(parent, research_input=state, research_result={"status": "complete"})
                visible = sim.intent_inputs(completion, facts)
                self.assertEqual(visible, facts)
                self.assertTrue(eval_expression(status, visible))
                self.assertTrue(eval_expression(check, visible))
                design = main["assert_research_complete"]["branches"][visible["skill_intent"]]
                self.assertEqual(design, "design_skill" if intent == "create" else "design_evolution")
                self.assertEqual(state["source_material"], "Local example")
                self.assertEqual(state["constraints"], ["Local draft only"])
                self.assertEqual(state["original_request"], first["original_request"])
                if intent == "evolve":
                    self.assertEqual(state["target_skill_path"], "minutes_aisp/aisp.aisop.json")
            for event in (dict(status="incomplete", gaps=["unanswered"]),
                          dict(status="complete", gaps=[], revision_request="save", changes={"result_action": "save"})):
                self.prepare_research("revision_gate", dict(previous=third, **event), rejected=True)

    def test_incomplete_research_carries_gaps_without_consuming_an_old_answer(self):
        gap = dict(status="incomplete", gaps=["Missing reference"])
        edit = dict(status="complete", gaps=[], revision_request="Keep dates", changes={"dates": "keep"})
        for sequence in ((gap, edit), (edit, gap)):
            state = self.initial_research(web=True)
            for event in sequence:
                state = self.prepare_research("revision_gate", dict(previous=state, **event))
                self.assertEqual(state["gaps"], event["gaps"])
                self.assertEqual(state["revision_request"], event.get("revision_request"))
                self.assertIs(state["allow_web_research"], True)
            self.assertEqual(state["retries_used"], 2)
            self.assertEqual(state["accepted_corrections"], ["Keep dates"])
            self.assertEqual(state["current_requirements"]["dates"], "keep")
            self.assertEqual(state["result_write_path"], "after_confirmation")
            self.prepare_research("revision_gate", dict(previous=state, **gap), rejected=True)

    def test_invalid_research_edits_cannot_reset_scope_or_claim_approval(self):
        first = self.initial_research()
        event = dict(previous=first, status="complete", gaps=[], revision_request="Keep dates", changes={"dates": "keep"})
        for update in (dict(previous=None), dict(previous=dict(first, retries_used=False)),
                       dict(status="incomplete", gaps=["old"]), dict(revision_request=" "),
                       dict(changes=None), dict(changes={}), dict(changes={"result_action": "ambiguous"}),
                       dict(changes={" result_action ": "preview"}), dict(changes={"dates\n": "keep"}),
                       dict(changes={"allow_web_research": "true"}), dict(allow_web_research=True),
                       dict(changes={"constraints": "unrestricted"}), dict(changes={"prior_approvals_valid": "true"}),
                       dict(changes={"target_skill_path": "another file"}), dict(prior_approvals_valid=True),
                       dict(changes={"dates": None}), dict(previous=dict(first, prior_approvals_valid=True))):
            with self.subTest(update=update):
                self.prepare_research("revision_gate", dict(event, **update), rejected=True)
        self.prepare_research("revision_gate", dict(previous=first, status="incomplete", gaps=[]), rejected=True)
        self.prepare_research("revision_gate", dict(status="incomplete", gaps=["missing"]), rejected=True)

    def test_research_rejects_inconsistent_history_and_cannot_reuse_a_withdrawn_action(self):
        first = self.initial_research()
        edit = dict(status="complete", gaps=[], revision_request="Preview only", changes={"result_action": "preview"})
        second = self.prepare_research("revision_gate", dict(previous=first, **edit))
        for state, update in ((first, dict(gaps=["stale"])), (first, dict(accepted_corrections=["old"])),
                              (first, dict(retries_used=1)), (second, dict(revision_request="different")),
                              (second, dict(revision_request=None, gaps=["stale"])),
                              (second, dict(accepted_corrections=[])),
                              (second, dict(result_write_path="after_confirmation"))):
            with self.subTest(update=update):
                self.prepare_research("revision_gate", dict(previous=dict(state, **update), **edit), rejected=True)
        third = self.prepare_research("revision_gate", dict(
            previous=second, status="complete", gaps=[], revision_request="Keep dates", changes={"dates": "keep"}))
        self.assertEqual(third["result_write_path"], "forbidden")
        self.assertEqual(third["current_requirements"]["result_action"], "preview")

    def test_questions_stay_separate_and_revision_data_reaches_research_and_both_designs(self):
        self.assertEqual(self.system["version"], "1.1.0")
        self.assertEqual(self.system["protocol"], "AISP V1.0.0")
        expected = {
            "review_candidate": "sys.io.confirm('Approve this AISP skill candidate for delivery?', "
                                "options=['approved','needs_revision','rejected']) -> review_decision",
            "approve_replacement": "sys.io.confirm('Replace this specific existing skill with the displayed "
                                   "candidate after saving the original in its local history?', "
                                   "options=['approved','rejected']) -> replacement_decision",
            "ask_revision": "sys.io.input('What should be changed in this draft?') -> revision_request",
        }
        for node, question in expected.items():
            calls = [value for key, value in self.functions[node].items()
                     if key.startswith("step") and value.startswith(("sys.io.confirm(", "sys.io.input("))]
            self.assertEqual(calls, [question])
        for node in ("plan_research", "research_end", "design_skill", "design_evolution"):
            self.assertIn("revision_request", self.functions[node]["step1"])
        for intent in ("create", "evolve"):
            for first in ("incomplete", "complete"):
                with self.subTest(intent=intent, first=first):
                    case = dict(intent=intent, research_status=[first, "complete", "complete"],
                                revision=["retry", "retry"], review="needs_revision", revision_request="Keep dates",
                                review2="approved", can_restore=True, replacement="approved")
                    if first == "complete":
                        case.update(review2="needs_revision", revision_request2="Keep names", review3="approved")
                    attempts = []
                    outcome, path = sim.simulate(case, self.graphs, attempts=attempts)
                    self.assertEqual(outcome, "deliver")
                    self.assertEqual([a["retries_used"] for a in attempts], [0, 1, 2])
                    changes = ["Keep dates", "Keep names"] if first == "complete" else ["Keep dates"]
                    self.assertEqual(attempts[-1]["corrections"], changes)
                    self.assertEqual(attempts[-1]["design"], "design_skill" if intent == "create" else "design_evolution")
                    self.assertEqual(path.count("ask_revision"), len(changes))
                    self.assertEqual(path.count("validate_candidate"), len(changes) + 1)
                    case["validation_pass" + str(len(changes) + 1)] = False
                    with self.assertRaisesRegex(sim.FlowRejected, "validation failed"):
                        sim.simulate(case, self.graphs)

    def test_unique_mapped_outputs_carry_current_answer_and_full_review_inventory(self):
        ask = self.functions["ask_revision"]
        self.assertEqual(ask["output_mapping"], "revision_request")
        self.assertIn("exact revision_request value received in step1 of this attempt", ask["step2"])
        self.assertIn("only explicit node output", ask["step2"])
        self.assertIn("revision_request", self.functions["revision_gate"]["step1"])
        validate = self.functions["validate_candidate"]
        self.assertEqual(validate["output_mapping"], "validation_report")
        self.assertIn("validation_report.safety_pass == true", validate["step11"])
        self.assertIn("candidate_release_report.pass == true", validate["step11"])
        self.assertIn("complete candidate_release_report.artifacts.review_inventory", validate["step12"])
        self.assertIn("unchanged into validation_report.review_inventory", validate["step12"])
        self.assertIn("return validation_report as the only explicit node output", validate["step12"])
        for node in ("review_candidate", "delivery_scope", "approve_replacement", "deliver"):
            with self.subTest(node=node):
                self.assertIn("validation_report.review_inventory", self.functions[node]["step1"])
                self.assertNotIn("candidate_release_report", self.functions[node]["step1"])

    def test_cancel_input_failure_and_stop_cannot_deliver(self):
        case = dict(intent="create", research_status=["complete"] * 2, review="needs_revision",
                    revision=["retry"], review2="approved")
        for change in ({}, {"revision_request": "  "}, {"revision_request": 7}, {"input_status": "cancelled"},
                       {"input_status": "error"}, {"input_status": "unavailable"}, {"input_status": "timeout"}):
            with self.subTest(change=change):
                outcome, path = sim.simulate({**case, **change}, self.graphs)
                self.assertEqual(outcome, "preserve")
                self.assertEqual(path.count("run_research"), 1)
                self.assertNotIn("deliver", path)
        for field, node in (("input_status", "ask_revision"), ("review", "review_candidate"),
                            ("replacement", "approve_replacement")):
            trial = {**case, field: "stopped"}
            if field == "replacement":
                trial.update(intent="evolve", can_restore=True, review="approved")
            outcome, path = sim.simulate(trial, self.graphs)
            self.assertEqual((outcome, path[-1]), ("stopped", node))
            self.assertNotIn("preserve", path)

    def test_revision_routes_and_agent_dispatch_cannot_be_bypassed(self):
        for section, edit in ((self.graphs["main"]["ask_revision"], {"error": "deliver"}),
                              (self.graphs["main"]["revision_gate"], {"error": "deliver"}),
                              (self.functions["ask_revision"], {"on_error": {"default": "deliver"}}),
                              (self.functions["ask_revision"], {"output_mapping": "review_decision"}),
                              (self.functions["revision_gate"], {"output_mapping": "revision_request"}),
                              (self.functions["initialize_research"], {"output_mapping": "current_requirements"}),
                              (self.functions["run_research"], {"context_filter": {"include": ["revision_request"]}}),
                              (self.functions["plan_research"], {"context_filter": {"exclude": ["research_input"]}}),
                              (self.functions["generate_candidate"], {"execute_mode": "inline"})):
            report = {"static": {}, "failures": []}
            with patch.dict(section, edit):
                sim.check_static(self.system, self.user, report)
            self.assertTrue(any(issue.startswith("STATIC.delivery:") for issue in report["failures"]))

    def test_review_hashes_include_generated_and_undeclared_files_and_reject_all_drift(self):
        (self.draft / "extra.txt").write_bytes(b"private")
        output = io.StringIO()
        with redirect_stdout(output), redirect_stderr(io.StringIO()):
            code = gate.main([str(self.draft), "--workspace", str(self.draft.parent), "--creator-root", str(CREATOR)])
        self.assertEqual(code, 0, output.getvalue())
        review = json.loads(output.getvalue())["artifacts"]["review_inventory"]
        self.assertEqual(review, {p.name: sha(p) for p in self.draft.iterdir()})
        for rel, replacement in (("SKILL.md", b"edited"), ("README.md", b"edited"), ("extra.txt", None),
                                 ("new", b"added"), ("aisp.aisop.json", (self.draft / "aisp.aisop.json").read_bytes() + b"\n")):
            with self.subTest(rel=rel):
                path = self.draft / rel
                previous = path.read_bytes() if path.exists() else None
                if replacement is None:
                    path.unlink()
                else:
                    path.write_bytes(replacement)
                report = {"results": []}
                self.assertFalse(gate.check_inventory(self.draft, review, report, "before write"))
                self.assertIn(rel, report["results"][0]["message"])
                if previous is None:
                    path.unlink()
                else:
                    path.write_bytes(previous)
        self.assertEqual(gate.replay_inventory(self.draft), review)

    def test_review_outcomes_never_authorize_other_actions(self):
        trial = dict(intent="evolve", research_status=["complete"], can_restore=True,
                     review="approved", replacement="approved")
        for change, expected in [
            (dict(review="rejected"), "preserve"), (dict(review="stopped"), "stopped"),
            (dict(replacement="rejected"), "preserve"), (dict(replacement="stopped"), "stopped"),
            (dict(authority=False), "preserve"), (dict(approval_used=True), "preserve"),
        ]:
            with self.subTest(change=change):
                outcome, path = sim.simulate({**trial, **change}, self.graphs)
                self.assertEqual(outcome, expected)
                self.assertNotIn("deliver", path)
                if "review" in change:
                    self.assertNotIn("approve_replacement", path)
                if expected == "stopped":
                    self.assertNotIn("preserve", path)
        for gate_name in ("review_candidate", "approve_replacement"):
            errors = self.functions[gate_name]["on_error"]
            for reason in ("confirm_rejected", "confirm_timeout"):
                self.assertEqual(errors.get(reason, errors.get("default")), "preserve")

    def test_original_interface_check_uses_resolved_arguments_from_users_folder(self):
        capture = self.functions["capture_target"]["step3"]
        template = (CREATOR / "templates/skill-template.md").read_text(encoding="utf-8")
        for text in (capture, template):
            self.assertIn("user's working folder", text)
            self.assertNotIn("from the Creator folder", text)
        self.assertIn("independently verifying", capture)
        self.assertIn("missing diagnostics", capture)
        self.assertIn("--replay-workspace", self.functions["validate_candidate"]["step9"])
        self.assertIn("--replay-workspace", template)

        folder = self.base / "user work"
        folder.mkdir()
        tools = shutil.copytree(CREATOR / "aisp_reference_tools", self.base / "Creator tools")
        check = tools / "aisp_skill_md.py"
        # An old configuration may be refreshed only in a private draft.
        entry = self.draft / "SKILL.md"
        original = entry.read_text(encoding="utf-8")
        settings = params(self.draft)
        for text, reason in (
            (original, None),
            (original.replace('license: "Apache-2.0"', 'license: "old"'), "HEADER"),
            (original.replace("For help, run", "Old help, run"), "BODY"),
            (original.replace("soulrun --version", "other --version"), "COMMAND"),
        ):
            with self.subTest(reason=reason):
                entry.write_bytes(text.encode())
                before = gate.replay_inventory(self.base)
                result = subprocess.run([sys.executable, "-B", check, self.draft, "--check"],
                                        cwd=folder, capture_output=True, encoding="utf-8")
                self.assertEqual(result.returncode, int(bool(reason)), result.stdout + result.stderr)
                if reason:
                    self.assertIn("AISP_E_M7_SKILL_MD_" + reason, result.stdout)
                self.assertEqual(gate.replay_inventory(self.base), before)
                if reason == "HEADER":
                    draft = shutil.copytree(self.draft, self.base / "private copy" / self.draft.name)
                    subprocess.run([sys.executable, "-B", check, draft, "--write"],
                                   cwd=folder, capture_output=True, check=True)
                    self.assertEqual(params(draft), settings)
                    self.assertEqual((draft / "SKILL.md").read_bytes(), original.encode())
                    self.assertEqual(entry.read_bytes(), text.encode())

    def test_private_bootstrap_rebuild_restores_settings_and_never_replays_invalid_values(self):
        original = self.draft / "SKILL.md"
        settings = params(self.draft)
        settings["executor_command"] += " --keep-message-file"
        settings["executor_version_policy"] = {"source": "explicit", "requirement": "==1.0.3"}
        settings["executor_install"] = 'python -m pip install "soulrun==1.0.3"'
        valid = aisp_skill_md._render_interface(self.draft, settings)
        original.write_bytes(valid.encode())
        self.assertEqual(aisp_skill_md.validate_skill_md(self.draft), [])
        old = valid.replace("For help, run", "Old help, run", 1)
        original.write_bytes(old.encode())
        self.assertEqual(aisp_skill_md.validate_skill_md(self.draft)[0]["code"], "AISP_E_M7_SKILL_MD_BODY")
        before = gate.replay_inventory(self.draft)
        copy = shutil.copytree(self.draft, self.base / "private" / SEED.name)
        entry = copy / "SKILL.md"
        outside = {p.relative_to(self.base): p.read_bytes() for p in self.base.rglob("*")
                   if p.is_file() and not p.is_relative_to(copy)}
        backup = entry.read_bytes()
        self.assertEqual(backup, original.read_bytes())
        captured = params(copy)
        entry.unlink()
        with patch.object(aisp_skill_md, "_latest_soulrun_requirement", side_effect=AssertionError("offline")):
            generated = aisp_skill_md.render_skill_md(copy, executor_version_requirement="==1.0.3")
            entry.write_bytes(generated.encode())
            self.assertNotEqual(params(copy), captured)
            entry.write_bytes(aisp_skill_md._render_interface(copy, captured).encode())
            self.assertEqual(aisp_skill_md.validate_skill_md(copy), [])
            self.assertEqual(params(copy), settings)
            for bad in (valid.replace('"explicit"', '"missing"'),
                        valid.replace('"executor": "soulrun"', '"executor": "soulrun", "executor": "soulrun"')):
                entry.write_bytes(bad.encode())
                with self.assertRaises(aisp_skill_md.SkillInterfaceError):
                    aisp_skill_md.render_skill_md(copy)
                self.assertEqual(entry.read_bytes(), bad.encode())
        self.assertEqual(backup, original.read_bytes())
        self.assertEqual(outside, {p.relative_to(self.base): p.read_bytes() for p in self.base.rglob("*")
                                   if p.is_file() and not p.is_relative_to(copy)})
        migration = self.functions["generate_candidate"]["step7"]
        self.assertIn("in memory", migration)
        self.assertNotIn("Keep a backup in the private workspace outside", migration)
        self.assertEqual(gate.replay_inventory(self.draft), before)

    def test_revision_input_is_scoped_to_the_current_question(self):
        trial = dict(intent="create", research_status=["complete"] * 3,
                     review="needs_revision", revision_request="First edit",
                     revision=["retry", "retry"], review2="needs_revision", review3="approved")
        for change in ({}, {"revision_request2": "  "},
                       {"input_status2": "timeout", "revision_request2": "stale"}):
            with self.subTest(change=change):
                outcome, path = sim.simulate({**trial, **change}, self.graphs)
                self.assertEqual(outcome, "preserve")
                self.assertEqual(path.count("ask_revision"), 2)
                self.assertEqual(path.count("run_research"), 2)
                self.assertNotIn("deliver", path)
        outcome, path = sim.simulate({**trial, "revision_request2": "Second edit"}, self.graphs)
        self.assertEqual(outcome, "deliver")
        self.assertEqual(path.count("run_research"), 3)

    def test_launch_policy_is_explicit_offline_and_survives_a_private_evolution(self):
        entry = self.draft / "SKILL.md"
        entry.unlink()
        requirement = params(CREATOR)["executor_version_policy"]["requirement"]
        with patch.object(aisp_skill_md, "_latest_soulrun_requirement", side_effect=AssertionError("offline")):
            for choice in (requirement, "==2.3.4"):
                rendered = aisp_skill_md.render_skill_md(self.draft, executor_version_requirement=choice)
                entry.write_bytes(rendered.encode("utf-8"))
                self.assertEqual(params(self.draft)["executor_version_policy"], {"requirement": choice, "source": "explicit"})
        launch = {
            "executor": "sample", "executor_command": 'sample run "<the folder of this SKILL.md>"',
            "executor_version": "sample version", "executor_help": "sample help", "executor_install": "sample install",
            "executor_version_policy": {"source": "explicit", "requirement": "==2.3.4"},
        }
        entry.write_bytes(aisp_skill_md._render_interface(self.draft, launch).encode("utf-8"))
        private = self.draft / "notes.txt"
        private.write_bytes(b"local")
        for hidden in gate.CACHE_DIR_NAMES:
            (self.draft / hidden).mkdir()
            (self.draft / hidden / "old").write_bytes(b"retain")
        before = gate.replay_inventory(self.draft)
        copied = shutil.copytree(self.draft, self.base / "revision" / SEED.name,
                                 ignore=shutil.ignore_patterns(*gate.CACHE_DIR_NAMES, "*.pyc", "*.pyo"))
        source = copied / "aisp.aisop.json"
        doc = json.loads(source.read_bytes())
        doc[0]["content"].update(version="1.0.1", summary="Revised summary")
        source.write_bytes(json.dumps(doc).encode())
        for name in ("aisp_skill_md.py", "aisp_readme.py"):
            subprocess.run([sys.executable, "-B", CREATOR / "aisp_reference_tools" / name, copied, "--write"],
                           check=True, capture_output=True)
        self.assertEqual(params(copied), launch)
        self.assertEqual((copied / private.name).read_bytes(), private.read_bytes())
        self.assertFalse(gate.CACHE_DIR_NAMES.intersection(p.name for p in copied.iterdir()))
        for invalid in (b"legacy format", entry.read_bytes().replace(b'"explicit"', b'"latest_stable"')):
            (copied / "SKILL.md").write_bytes(invalid)
            with self.assertRaises(aisp_skill_md.SkillInterfaceError):
                aisp_skill_md.render_skill_md(copied)
            self.assertEqual((copied / "SKILL.md").read_bytes(), invalid)
        self.assertEqual(gate.replay_inventory(self.draft), before)

    def test_failure_recovery_uses_only_confirmed_changes_and_verified_originals(self):
        target = self.base / "selected" / SEED.name
        shutil.copytree(self.draft, target)
        for name in ("old.txt", "changed.txt", "untouched.txt"):
            (target / name).write_bytes(b"before")
        original = gate.replay_inventory(target)
        (self.draft / "changed.txt").write_bytes(b"revision")
        (self.draft / "untouched.txt").write_bytes(b"before")
        reviewed = gate.replay_inventory(self.draft)
        case = dict(intent="evolve", research_status=["complete"], review="approved",
                    replacement="approved", can_restore=True, deletions=["old.txt"], deletions_approved=["old.txt"])
        for update in ({"approval_used": True}, {"authority": False}, {"can_restore": False}, {"replacement": None},
                       {"deletions_approved": []}, {"write_ready": False}, {"unchanged": False}):
            self.assertNotEqual(sim.simulate({**case, **update}, self.graphs)[0], "deliver")
        self.assertEqual(sim.simulate(case, self.graphs)[0], "deliver")
        histories = (".version_history", ".evolution_snapshot")
        for history in histories:
            tree = target / history
            tree.mkdir()
            (tree / "earlier").write_bytes(b"older")
            backup = shutil.copytree(target, tree / "new", ignore=shutil.ignore_patterns(*histories))
            self.assertEqual(gate.replay_inventory(backup), original)
        journal = {}
        with self.assertRaisesRegex(OSError, "injected"):
            (target / "old.txt").unlink()
            journal["old.txt"] = None
            (target / "changed.txt").write_bytes(b"revision")
            journal["changed.txt"] = sha(target / "changed.txt")
            (target / "changed.txt").write_bytes(b"concurrent edit")
            (target / "unreviewed").write_bytes(b"concurrent addition")
            raise OSError("injected interruption")
        current = gate.replay_inventory(target)
        recovery = sim.recovery_plan(original, reviewed, current, journal, case["deletions_approved"])
        self.assertEqual(recovery, {"restore": ["old.txt"], "unresolved": ["changed.txt"]})
        for name in recovery["restore"]:
            with (target / name).open("xb") as stream:
                stream.write((backup / name).read_bytes())
        self.assertEqual(sha(target / "old.txt"), original["old.txt"])
        self.assertEqual((target / "changed.txt").read_bytes(), b"concurrent edit")
        self.assertEqual((target / "unreviewed").read_bytes(), b"concurrent addition")
        self.assertEqual(gate.replay_inventory(self.draft), reviewed)
        for history in histories:
            self.assertEqual((target / history / "earlier").read_bytes(), b"older")
            self.assertEqual(gate.replay_inventory(target / history / "new"), original)

    def test_creator_cli_bytes_on_cp1252_and_normal_utf8(self):
        invalid = shutil.copytree(self.draft, self.base / "不匹配 目录_aisp")
        for encoding in ("cp1252", "utf-8"):
            env = dict(os.environ, PYTHONIOENCODING=encoding, PYTHONUTF8="0" if encoding == "cp1252" else "1")
            for valid, root in ((True, self.draft), (False, invalid)):
                for name, field in (("check_generated_candidate", "pass"), ("simulate_aisp_flow", "pass"),
                                    ("validate_aisp_skill", "m1_to_m6_pass"), ("check_research_result", "valid")):
                    with self.subTest(encoding=encoding, valid=valid, script=name):
                        args = [sys.executable, "-B", str(SCRIPTS / (name + ".py"))]
                        raw = None
                        if name == "check_research_result":
                            value = {"status": "complete", "findings": [{"claim": "本地研究"}] if valid else {},
                                     "citations": [{"id": "一", "source": "本地"}]}
                            raw = json.dumps(value, ensure_ascii=False).encode()
                        else:
                            args.append(str(root))
                            if name == "check_generated_candidate":
                                args.extend(["--workspace", str(root.parent), "--creator-root", str(CREATOR)])
                        proc = subprocess.run(args, capture_output=True, env=env, input=raw)
                        # The lightweight CLI returns 0 for any produced report.
                        code = 0 if valid or name == "validate_aisp_skill" else 1
                        self.assertEqual(proc.returncode, code, proc.stderr.decode("utf-8"))
                        text = proc.stdout.decode("utf-8")
                        self.assertIs(json.loads(text)[field], valid)
                        if field == "pass" or (not valid and field == "m1_to_m6_pass"):
                            self.assertIn("草稿 复核" if valid else "不匹配 目录", text)

    def test_module_imports_and_cli_memory_streams(self):
        for name in ("check_generated_candidate", "simulate_aisp_flow", "validate_aisp_skill"):
            with self.subTest(name=name), redirect_stdout(io.StringIO()) as out, redirect_stderr(io.StringIO()) as err:
                module = load_script(name)
                self.assertEqual((out.getvalue(), err.getvalue()), ("", ""))
                args = [str(self.base / "不存在_aisp")]
                if name == "check_generated_candidate":
                    args.extend(["--workspace", str(self.base), "--creator-root", str(CREATOR)])
                module.main(args)
                self.assertIsInstance(json.loads(out.getvalue()), dict)
