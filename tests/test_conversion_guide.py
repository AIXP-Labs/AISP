"""Cross-check the published comparison against both tutorials without running prose."""
import codecs
from itertools import product
import json
from pathlib import Path
import re
import shlex
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
GUIDES = ROOT / "docs/guides"


def program(text):
    return json.loads(text.split("```json\n", 1)[1].split("\n```", 1)[0])[1]["content"]


def evaluate(step, **facts):
    """Evaluate the published assertion on supplied facts, without any I/O dispatch."""
    from tools import _aisop_reference as language

    call = language.parse_sys_call(step)
    if not call or call["name"] != "sys.assert":
        raise AssertionError(step)
    expression = call["args"].split(",", 1)[0]
    return language.eval_expression(expression[1:-1], facts)


def save_facts(text, mode="create"):
    """Independent synthetic records for evaluating the published guards without dispatch."""
    state = "absent" if mode == "create" else "present"
    path = "/work/minutes.md"
    plan = dict(intent="save", text=text, state=state, mode=mode, allowed=True, clear=True,
                requirements_met=True, overwrite_checked=True, overwrite_forbidden=False,
                exclusive=False, target=path)
    before = dict(intent="save", state=state, mode=mode, request_matches=True, text_matches=True,
                  target_matches=True, original_matches=True, context_matches=True,
                  allowed=True, requirements_met=True, target=path, shown=text, shown_current=True,
                  shown_complete=True, native_pair=True, terms_shown=True)
    review = dict(mode=mode, current=True, unused=True, unrevoked=True, text_matches=True,
                  target_matches=True, context_matches=True, allowed=True, requirements_met=True,
                  explicit=True, approval_bound=True, consume_ready=True, target=path)
    if mode == "create":
        review.update(absent=True)
    else:
        review.update(present=True, contents_match=True, replacement_checked=True, replaced=False)
    return dict(minutes=text, plan=plan, before_ask=before, review=review)


def verdict_facts(approved, saved):
    """Change either operand later without changing its independent observation."""
    return dict(minutes=approved, before_ask=dict(shown=approved), write_status="confirmed",
                evidence=dict(text=saved, trusted=True, target_matches=True,
                              single_write_matches=True, complete=True, consistent=True),
                retained=dict(read_original=saved, review_original=approved, native_strings=True,
                              review_bound=True, read_bound=True, dispatch_bound=True))


@unittest.skipIf((ROOT / "PKG-INFO").is_file() and not GUIDES.exists(),
                 "The tools source distribution omits the documentation site.")
class ConversionGuideTests(unittest.TestCase):
    def test_readme_introductions_link_to_local_guides_in_the_same_language(self):
        for suffix in ("", "_CN"):
            intro = (ROOT / f"README{suffix}.md").read_text(encoding="utf-8").split("\n## ", 1)[0]
            for topic in ("convert-a-skill", "first-aisp-skill", "run-your-first-skill"):
                with self.subTest(suffix=suffix, topic=topic):
                    path = f"docs/guides/{topic}{suffix}.md"
                    self.assertIn(f"]({path})", intro)
                    self.assertTrue((ROOT / path).is_file())

    def setUp(self):
        self.guides = [(GUIDES / f"convert-a-skill{suffix}.md").read_text(encoding="utf-8")
                       for suffix in ("", "_CN")]

    def test_five_source_examples_keep_matching_technical_terms(self):
        examples = []
        for guide in self.guides:
            source = guide.split("## ", 2)[1]
            self.assertIn("Apache-2.0", source)
            cases = [line for line in source.splitlines() if line.startswith("| “")]
            self.assertEqual(len(cases), 5)
            terms = [sorted(re.findall(r"`([^`]+)`", case)) for case in cases]
            self.assertTrue({"read_only", "execute_only", "requires_tools", "sys.io.confirm"} <= set(terms[2]))
            examples.append(terms)
        self.assertEqual(*examples)

    def test_reading_card_conversion_names_the_change_in_invocation(self):
        for text, suffix in zip(self.guides, ("", "_CN")):
            with self.subTest(language=suffix):
                lesson = f"first-aisp-skill{suffix}.md"
                card = program((GUIDES / lesson).read_text(encoding="utf-8"))
                contract = card["aisp_contract"]
                before = text.split("## ", 2)[1]
                self.assertIn(f"]({lesson})", before)
                self.assertEqual(contract["invocation"]["mode"], "manual_only")
                self.assertIn("`manual_only`", before)
                self.assertIn("`reading_note_aisp`", before)
                self.assertIn(contract["resources"][0]["path"], before)

    def test_text_only_assertion_example_and_diagnostics(self):
        from tools import _aisop_reference as language
        from tools import aisp_validate

        expression = "mark == 'P-01' || mark == 'A-02'"
        for guide in self.guides:
            self.assertIn(f'sys.assert("{expression}",', guide)
        for mark, expected in (("P-01", True), ("A-02", True), ("X", False)):
            self.assertIs(language.eval_expression(expression, {"mark": mark}), expected)
        with tempfile.TemporaryDirectory() as tmp:
            seed = ROOT / "tests/fixtures/valid/simple_aisp/aisp.aisop.json"
            skill = Path(tmp) / "simple_aisp"
            skill.mkdir()
            data = json.loads(seed.read_bytes())
            body = data[1]["content"]
            body["aisp_contract"]["non_negotiable"][0] = {
                "rule": "Only supported shelf codes", "enforced_by": "start.step1:sys.assert",
            }
            for expr in (expression, expression.replace("||", "or"), f"({expression})"):
                with self.subTest(expr=expr):
                    body["functions"]["start"]["step1"] = f"""sys.assert("{expr}", 'Unknown shelf code')"""
                    (skill / seed.name).write_bytes(json.dumps(data).encode())
                    issues = [item for item in aisp_validate.validate_skill(skill)["results"]
                              if item["code"] == "AISP_E_M4_ASSERTION"]
                    self.assertEqual(len(issues), int(expr != expression))
                    for issue in issues:
                        for hint in ("start.step1", "&&", "||", "parentheses"):
                            self.assertIn(hint, issue["message"])

    def test_meeting_minutes_contract_and_save_decision(self):
        fixture = (ROOT / "tests/fixtures/meeting_minutes.aisop.json").read_bytes()
        for text in self.guides:
            source = text.split("```json\n", 1)[1].split("```", 1)[0]
            self.assertEqual(source.encode("utf-8"), fixture)
            body = program(text)
            contract = body["aisp_contract"]
            self.assertEqual(contract["resources"], [])
            self.assertEqual(contract["invocation"]["mode"], "auto_or_manual")
            self.assertIn("save decision", contract["invocation"]["when_to_use"][0])
            exclusions = " ".join(contract["invocation"]["when_not_to_use"])
            for term in ("no meeting notes", "preview only", "forbids saving"):
                self.assertIn(term, exclusions)
            self.assertEqual([item["enforced_by"] for item in contract["non_negotiable"]], [
                "preflight.step1:sys.assert", "preflight.step2:sys.assert", "preflight.step3:sys.assert",
                "approve.step1:sys.assert", "approve.step2:sys.io.confirm",
                "save.step1:sys.assert", "save.step2:sys.assert",
                "readback.step1:sys.assert", "verify.step1:sys.assert", "difference.step1:sys.assert",
            ])
            functions = body["functions"]
            for node, binding in (("draft", "plan"), ("preflight", "minutes"), ("refresh", "before_ask"),
                                  ("approve", "review"), ("save", "write_status"), ("readback", "evidence")):
                self.assertEqual(functions[node]["output_mapping"], binding)
            self.assertIn("no meeting notes", functions["draft"]["step1"])
            review = " ".join(value for name in ("draft", "present")
                              for key, value in functions[name].items() if key.startswith("step"))
            for term in ("Show the complete minutes", "absolute path", "without a backup", "original file state",
                         "no advance proof", "file identity or no overwrite", "guaranteed exclusive creation",
                         "replacement sentence does not apply", "newly occupied path stops the save"):
                self.assertIn(term, review)
            self.assertIn("plan.text", functions["preflight"]["step4"])
            refresh = functions["refresh"]
            self.assertIn("latest user request", refresh["step1"])
            self.assertIn("fresh trusted host evidence", refresh["step2"])
            self.assertIn("Never copy its values as current facts", " ".join(refresh["constraints"]))
            approval, save = functions["approve"], functions["save"]
            conditions = " ".join([approval["step3"], *approval["constraints"], *save["constraints"]])
            for term in ("Before asking", "current request", "Before dispatch", "arguments",
                         "execution context", "permissions", "do not dispatch",
                         "even at the same length", "appeared, disappeared or changed", "at most one write",
                         "cancellation", "negative choice", "On Stop start no further steps",
                         "Consume approval once at dispatch, even on failure", "Never retry automatically",
                         "without normalizing line endings", "withdrawal independently of host permissions"):
                self.assertIn(term, conditions)
            self.assertIn("exact saved bytes", functions["verify"]["step2"])
            handoff = text.split("```json", 1)[0]
            self.assertEqual(set(re.findall(r"`save\.(step\d+)`", handoff)),
                             {key for key in save if key.startswith("step")})
            self.assertEqual(approval["step2"], "sys.io.confirm('Save the minutes shown above as minutes.md "
                             "in your working folder? An existing file of that name will be replaced.')")
            self.assertEqual(save["step3"], "sys.io.write('<working folder>/minutes.md', minutes)")
            self.assertEqual(functions["readback"]["step2"], "sys.io.read('<working folder>/minutes.md') -> saved")
            self.assertEqual(approval["on_error"], {"assertion_error": "not_saved", "confirm_rejected": "not_saved",
                                                    "confirm_timeout": "not_saved"})
            calls = json.dumps(functions)
            for name in ("confirm", "write", "read"):
                self.assertEqual(calls.count(f"sys.io.{name}("), 1)
            self.assertNotIn("sys.io.input(", calls)

    def test_preflight_requires_a_clear_requested_save(self):
        body = program(self.guides[0])
        graph = body["aisop"]["main"]
        check = body["functions"]["preflight"]
        self.assertEqual(graph["draft"]["next"], ["present"])
        self.assertEqual(graph["present"]["next"], ["preflight"])
        self.assertEqual(graph["preflight"]["next"], ["refresh"])
        self.assertEqual(check["on_error"], {"assertion_error": "not_saved"})
        self.assertEqual(graph["not_saved"]["next"], ["done"])
        self.assertEqual(graph["done"], {})

        plan = dict(intent="save", allowed=True, clear=True, requirements_met=True, overwrite_checked=True)
        self.assertTrue(evaluate(check["step1"], plan=plan))
        for intent in ("preview", "forbidden", "unclear"):
            self.assertFalse(evaluate(check["step1"], plan={"intent": intent}))
            self.assertFalse(evaluate(check["step1"], plan={**plan, "intent": intent}))
        for key in plan:
            with self.subTest(field=key):
                for invalid in (False, "true", "unknown", None):
                    self.assertFalse(evaluate(check["step1"], plan={**plan, key: invalid}))
                with self.assertRaisesRegex(ValueError, "AISOP_E_EXPR_UNDEFINED"):
                    evaluate(check["step1"], plan={k: v for k, v in plan.items() if k != key})

    def test_preflight_binds_the_displayed_mode_to_file_state_and_overwrite_limits(self):
        check = program(self.guides[0])["functions"]["preflight"]
        flags = (True, False, None, "unknown")
        for state, mode, overwrite_forbidden, exclusive in product(
                ("absent", "present", None), ("create", "replace", None), flags, flags):
            plan = dict(state=state, mode=mode, overwrite_forbidden=overwrite_forbidden, exclusive=exclusive)
            with self.subTest(plan=plan):
                if state == "absent" and mode == "create":
                    expected = overwrite_forbidden is False or (overwrite_forbidden is True and exclusive is True)
                else:
                    expected = state == "present" and mode == "replace" and overwrite_forbidden is False
                self.assertIs(evaluate(check["step2"], plan=plan) and evaluate(check["step3"], plan=plan),
                              expected)
        for plan in (dict(state="absent", mode="create", overwrite_forbidden=True, exclusive=True),
                     dict(state="present", mode="replace", overwrite_forbidden=False)):
            for key in plan:
                incomplete = {k: v for k, v in plan.items() if k != key}
                with self.subTest(missing=key), self.assertRaisesRegex(ValueError, "AISOP_E_EXPR_UNDEFINED"):
                    evaluate(check["step2"], plan=incomplete)
                    evaluate(check["step3"], plan=incomplete)

    def test_fresh_facts_gate_the_question_after_a_successful_preflight(self):
        """Follow the published assertions up to the first I/O. No host or human response is simulated."""
        from tools import _aisop_reference as language

        body = program(self.guides[0])
        graph, functions = body["aisop"]["main"], body["functions"]
        self.assertEqual(functions["refresh"]["on_error"], {"default": "not_saved"})

        def first_io(plan, current):
            facts = {functions["draft"]["output_mapping"]: plan}
            node, = graph["draft"]["next"]
            path = []
            while node != "done":
                self.assertNotIn(node, path)
                path.append(node)
                function = functions[node]
                steps = [k for k in function if k.startswith("step")]
                for key in sorted(steps, key=lambda k: int(k[4:])):
                    step = function[key]
                    call = language.parse_sys_call(step)
                    if not call:
                        continue
                    if call["name"] != "sys.assert":
                        return path, call["name"]
                    try:
                        passed = evaluate(step, **facts)
                    except ValueError as exc:
                        self.assertIn(str(exc), ("AISOP_E_EXPR_UNDEFINED", "AISOP_E_EXPR_TYPE"))
                        passed = False
                    if not passed:
                        handlers = function["on_error"]
                        node = handlers.get("assertion_error") or handlers["default"]
                        break
                else:
                    if node == "preflight":
                        facts[function["output_mapping"]] = plan["text"]
                    if node == "refresh":
                        facts[function["output_mapping"]] = current
                    node, = graph[node]["next"]
            return path, None

        before_question = ["present", "preflight", "refresh", "approve"]
        stopped = (before_question + ["not_saved"], None)
        for mode in ("create", "replace"):
            observations = save_facts("Minutes", mode)
            plan, current = observations["plan"], observations["before_ask"]
            state = plan["state"]
            self.assertEqual(first_io(plan, current), (before_question, "sys.io.confirm"))
            restricted = {**plan, "overwrite_forbidden": True}
            self.assertEqual(first_io(restricted, current), (["present", "preflight", "not_saved"], None))
            exclusive = {**restricted, "exclusive": True}
            expected = ((before_question, "sys.io.confirm") if mode == "create"
                        else (["present", "preflight", "not_saved"], None))
            self.assertEqual(first_io(exclusive, current), expected)
            self.assertEqual(first_io(plan, None), stopped)
            changes = {"intent": ("preview", "forbidden", "unclear"),
                       "state": ("present" if state == "absent" else "absent",),
                       "mode": ("replace" if mode == "create" else "create",)}
            for intent in changes["intent"]:
                self.assertEqual(first_io(plan, {"intent": intent}), stopped)
            for key in current:
                for invalid in (*changes.get(key, (False, "true")), None):
                    with self.subTest(mode=mode, key=key, value=invalid):
                        self.assertEqual(first_io(plan, {**current, key: invalid}), stopped)
                with self.subTest(mode=mode, missing=key):
                    self.assertEqual(first_io(plan, {k: v for k, v in current.items() if k != key}), stopped)

    def test_save_records_are_flat_and_not_wrapped_in_the_mapping_name(self):
        functions = program(self.guides[0])["functions"]
        draft = functions["draft"]["step5"]
        self.assertIn("Do not wrap it in plan or group fields under checks", draft)
        self.assertIn("Do not wrap the string", functions["preflight"]["step4"])
        for node in ("refresh", "approve"):
            mapping = functions[node]["output_mapping"]
            step = functions[node]["step3"]
            self.assertIn(f"Do not wrap it in {mapping}", step)
            self.assertIn("top level", step)

        # Preserve the record as emitted. A later assertion cannot silently lift
        # nested checks or unwrap an extra copy of the output mapping.
        checks = dict(allowed=True, clear=True, requirements_met=True, overwrite_checked=True)
        plan = dict(intent="save", **checks)
        first = functions["preflight"]["step1"]
        self.assertTrue(evaluate(first, plan=plan))
        for record in ({"plan": plan}, {"intent": "save", "checks": checks}):
            with self.subTest(record=record), self.assertRaisesRegex(ValueError, "AISOP_E_EXPR_UNDEFINED"):
                evaluate(first, plan=record)

    def test_review_keys_match_the_write_guards(self):
        functions = program(self.guides[0])["functions"]
        approve, save = functions["approve"], functions["save"]
        self.assertEqual(approve["output_mapping"], "review")
        fields = set(re.findall(r"review\.([a-z_]+)", save["step1"] + save["step2"]))
        self.assertIn("mode", fields)
        self.assertIn("mode (create or replace)", approve["step3"])
        names = set(re.findall(r"\(([a-z_]+)\)", approve["step3"]))
        self.assertEqual(names, fields - {"mode"})

        # State strings and an approval summary cannot replace the individual facts.
        for step, bad in (("step1", {"mode": "create", "state": "absent"}),
                          ("step2", {"approval_current": True})):
            with self.subTest(step=step), self.assertRaisesRegex(ValueError, "AISOP_E_EXPR_UNDEFINED"):
                evaluate(save[step], plan={"mode": "create"}, review=bad)

    def test_save_status_and_readback_are_direct_outputs(self):
        functions = program(self.guides[0])["functions"]
        self.assertIn("Return one status string only", functions["save"]["step4"])
        self.assertIn("Do not wrap it in evidence or record", functions["readback"]["step3"])
        # A receipt containing a status is not the status string itself.
        wrapped = {"write_status": "confirmed", "write_calls": 1}
        self.assertFalse(evaluate(functions["readback"]["step1"], write_status=wrapped))
        self.assertTrue(evaluate(functions["readback"]["step1"], write_status="confirmed"))

        # A local read result and a nested record cannot supply top-level facts.
        facts = verdict_facts("Minutes", "Minutes")
        for node in ("verify", "difference"):
            step = functions[node]["step1"]
            for bad in ({"saved": "Minutes", "record": facts["evidence"]},
                        {"evidence": facts["evidence"]}):
                with self.subTest(node=node, bad=bad), self.assertRaisesRegex(
                        ValueError, "AISOP_E_EXPR_UNDEFINED"):
                    evaluate(step, **{**facts, "evidence": bad})
            self.assertEqual(evaluate(step, **facts), node == "verify")

    def test_save_requires_original_state_and_current_approval(self):
        save = program(self.guides[0])["functions"]["save"]
        original = {"absent", "present", "contents_match", "replaced", "replacement_checked"}
        for action in ("create", "replace"):
            facts = save_facts("Minutes", action)
            review = facts["review"]
            self.assertTrue(evaluate(save["step1"], **facts))
            self.assertTrue(evaluate(save["step2"], **facts))
            # Even a valid replacement cannot take over an approved creation, or vice versa.
            for mode in ("create", "replace", "unknown", None):
                if mode != action:
                    self.assertFalse(evaluate(save["step1"], plan={"mode": mode}, review=review))
            with self.assertRaisesRegex(ValueError, "AISOP_E_EXPR_UNDEFINED"):
                evaluate(save["step1"], plan={}, review=review)
            for key in review.keys() - {"mode"}:
                with self.subTest(mode=action, changed=key):
                    step = save["step1" if key in original else "step2"]
                    other = "/other/minutes.md" if key == "target" else not review[key]
                    for invalid in (other, None, "true"):
                        self.assertFalse(evaluate(step, **{**facts, "review": {**review, key: invalid}}))
                    incomplete = {k: v for k, v in review.items() if k != key}
                    with self.assertRaisesRegex(ValueError, "AISOP_E_EXPR_UNDEFINED"):
                        evaluate(step, **{**facts, "review": incomplete})

    def test_only_confirmed_writes_reach_the_read(self):
        readback = program(self.guides[0])["functions"]["readback"]
        self.assertEqual(readback["on_error"]["assertion_error"], "write_problem")
        self.assertEqual(readback["on_error"]["default"], "unverified")
        self.assertTrue(evaluate(readback["step1"], write_status="confirmed"))
        for status in ("failed", "unknown", "not_dispatched", "", True, None):
            with self.subTest(status=status):
                self.assertFalse(evaluate(readback["step1"], write_status=status))
        with self.assertRaisesRegex(ValueError, "AISOP_E_EXPR_UNDEFINED"):
            evaluate(readback["step1"])

    def test_matching_path_time_and_text_together_cannot_establish_write_identity(self):
        functions = program(self.guides[0])["functions"]
        rule = functions["readback"]["step3"]
        self.assertIn("Without that link, set single_write_matches false", rule)
        self.assertIn("Those facts together still do not prove attribution", rule)
        self.assertIn("Do not claim a match or mismatch", functions["unverified"]["step1"])
        for read in ("Minutes", "Changed"):
            facts = verdict_facts("Minutes", read)
            facts["evidence"]["single_write_matches"] = False
            node = "verify"
            for expected in ("difference", "unverified"):
                step = functions[node]
                self.assertFalse(evaluate(step["step1"], **facts))
                node = step["on_error"]["assertion_error"]
                self.assertEqual(node, expected)

    def test_both_verdicts_require_the_same_complete_attributed_readback(self):
        functions = program(self.guides[0])["functions"]
        approved = "Minutes"
        for saved in (approved, "Changed"):
            facts = verdict_facts(approved, saved)
            for node in ("verify", "difference"):
                step = functions[node]["step1"]
                expected = (saved == approved) if node == "verify" else (saved != approved)
                self.assertIs(evaluate(step, **facts), expected)
                for status in ("failed", "unknown", None):
                    self.assertFalse(evaluate(step, **{**facts, "write_status": status}))
                for record in ("evidence", "retained"):
                    for key, value in facts[record].items():
                        with self.subTest(saved=saved, node=node, record=record, missing=key):
                            incomplete = facts[record].copy()
                            del incomplete[key]
                            with self.assertRaisesRegex(ValueError, "AISOP_E_EXPR_UNDEFINED"):
                                evaluate(step, **{**facts, record: incomplete})
                        for invalid in ((None, "altered") if isinstance(value, str) else (False, None, "true")):
                            with self.subTest(saved=saved, node=node, record=record, changed=key, invalid=invalid):
                                changed = {**facts[record], key: invalid}
                                self.assertFalse(evaluate(step, **{**facts, record: changed}))

    def test_presentation_and_retained_checks_have_independent_producers(self):
        body = program(self.guides[0])
        graph, functions = body["aisop"]["main"], body["functions"]
        present, refresh = functions["present"], functions["refresh"]
        self.assertNotIn("output_mapping", present)
        self.assertIn("standalone message", present["step1"])
        self.assertIn("executor's actual first message", refresh["step2"])
        self.assertIn("Never substitute plan.text", refresh["step2"])
        self.assertEqual(graph["readback"]["next"], ["inspect_retained"])
        self.assertEqual(graph["inspect_retained"]["next"], ["verify"])
        inspect = functions["inspect_retained"]
        self.assertEqual(inspect["output_mapping"], "retained")
        self.assertEqual(inspect["on_error"], {"default": "unverified"})
        self.assertIn("Never read again or copy evidence.text", inspect["step1"])
        self.assertIn("presentation event covered by this approval", inspect["step2"])
        self.assertIn("Never expand", inspect["step3"])
        self.assertEqual(functions["save"]["on_error"]["default"], "write_problem")

    def test_both_text_guards_reject_substitution_even_with_true_flags(self):
        functions = program(self.guides[0])["functions"]
        question = functions["approve"]["step1"]
        dispatch = functions["save"]["step2"]
        # No executor transport threshold is assumed. These are accepted string or address values.
        for size, mode in product((8, 115, 299, 300, 360, 500), ("create", "replace")):
            text = "A" * (size - 2) + "\r\n"
            facts = save_facts(text, mode)
            self.assertTrue(evaluate(question, **facts))
            self.assertTrue(evaluate(dispatch, **facts))
            for change in ({"ref": "current-preview"}, "B" + text[1:], text[:-1], text.rstrip(), None):
                for field in ("minutes", "shown", "text"):
                    changed = save_facts(text, mode)
                    if field == "minutes":
                        changed["minutes"] = change
                    else:
                        changed["before_ask" if field == "shown" else "plan"][field] = change
                    with self.subTest(size=size, mode=mode, field=field, change=change):
                        self.assertFalse(evaluate(question, **changed))
                        # A change after a successful question must also stop dispatch.
                        self.assertFalse(evaluate(dispatch, **changed))
            for key in ("shown_current", "shown_complete", "native_pair", "terms_shown"):
                before = {**facts["before_ask"], key: False}
                with self.subTest(mode=mode, size=size, same_text=True, missing=key):
                    for step in (question, dispatch):
                        self.assertFalse(evaluate(step, **{**facts, "before_ask": before}))

    def test_retained_operands_cannot_use_stale_verdict_or_source_flags(self):
        functions = program(self.guides[0])["functions"]
        steps = [functions[node]["step1"] for node in ("verify", "difference")]
        for size in (8, 115, 299, 300, 360, 500):
            approved = "A" * (size - 1) + "\n"
            for read in (approved, "B" + approved[1:]):
                facts = verdict_facts(approved, read)
                self.assertEqual([evaluate(step, **facts) for step in steps],
                                 [read == approved, read != approved])
                for field in ("minutes", "shown", "text", "read_original", "review_original"):
                    for value in ({"ref": "same-text"}, "C" + approved[1:], None):
                        changed = verdict_facts(approved, read)
                        if field == "minutes":
                            changed[field] = value
                        elif field == "shown":
                            changed["before_ask"][field] = value
                        elif field == "text":
                            changed["evidence"][field] = value
                        else:
                            changed["retained"][field] = value
                        with self.subTest(size=size, same=approved == read, field=field, value=value):
                            self.assertEqual([evaluate(step, **changed) for step in steps], [False, False])

    def test_unknown_negative_findings_do_not_permit_overwrite(self):
        functions = program(self.guides[0])["functions"]
        facts = save_facts("Minutes", "replace")
        self.assertFalse(facts["plan"]["overwrite_forbidden"])
        self.assertFalse(facts["review"]["replaced"])
        # Retain a negative finding while removing evidence that the check actually completed.
        for observation in (False, None):
            facts["plan"]["overwrite_checked"] = observation
            self.assertFalse(evaluate(functions["preflight"]["step1"], **facts))
            facts["review"]["replacement_checked"] = observation
            self.assertFalse(evaluate(functions["save"]["step1"], **facts))

    def test_post_approval_changes_require_separate_no_write_checks(self):
        """Check the published test instructions. Only the executor can demonstrate enforcement."""
        for text, language, prefix, expected in (
            (self.guides[0], "en", "After approval, ", (
                ("destination", "both paths"),
                ("withdraw only the user's approval", "Host permissions stay unchanged"),
                ("revoke write permission", "recheck permissions before calling the tool"),
                ("keeping the UTF-8 length unchanged", "approved text"),
                ("replace `old-1`", "Preserve `old-2`"),
                ("remove the existing file", "stays absent"),
                ("create a previously absent file", "Preserve the new file"),
                ("execution context", "Invalidate the approval"),
            )),
            (self.guides[1], "zh", "批准后，", (
                ("目标路径", "两个路径"),
                ("用户仅撤回本次批准", "宿主权限保持不变"),
                ("撤销写权限", "调用工具前复查权限"),
                ("保持 UTF-8 长度不变", "获批正文"),
                ("原文件中的 `old-1`", "保留 `old-2`"),
                ("删除已有文件", "仍不存在"),
                ("新建文件", "保留新文件"),
                ("执行上下文", "原批准失效"),
            )),
        ):
            evidence = (("after approval and before `save.step3`", "subsequent change", "unverified")
                        if language == "en" else ("批准后、`save.step3` 派发前", "随后的变化", "未验证"))
            for term in evidence:
                self.assertIn(term, text)
            rows = [line.split("|")[1:3] for line in text.splitlines()
                    if line.startswith("| " + prefix)]
            self.assertEqual(len(rows), len(expected))
            for condition, observation in expected:
                with self.subTest(language=language, change=condition):
                    matches = [(change, result) for change, result in rows if condition in change]
                    self.assertEqual(len(matches), 1)
                    change, result = matches[0]
                    self.assertEqual(sum(term in change for term, _ in expected), 1)
                    self.assertIn(observation, result)
                    self.assertIn("`save.step3`", result)
                    self.assertIn("zero dispatches and zero writes" if language == "en"
                                  else "零派发、零写入", result)

    def test_original_file_examples_distinguish_absence_and_equal_length_edits(self):
        """Exercise the published file observations, independently of any executor."""
        for guide in self.guides:
            row = next(line for line in guide.splitlines() if line.startswith("| ") and "`old-1`" in line)
            before, after = re.findall(r"`(old-[12])`", row.split("|")[1])
            with tempfile.TemporaryDirectory() as tmp:
                target = Path(tmp) / "minutes.md"
                self.assertFalse(target.exists())
                target.write_bytes(before.encode())
                original = target.read_bytes()
                target.write_bytes(after.encode())
                self.assertEqual(target.stat().st_size, len(original))
                self.assertNotEqual(target.read_bytes(), original)
                target.unlink()
                self.assertFalse(target.exists())
                target.touch()
                self.assertTrue(target.is_file())
                self.assertEqual(target.read_bytes(), b"")

    def test_content_change_has_a_reproducible_single_byte_precondition(self):
        for guide in self.guides:
            sentences = re.findall(
                r"`(Lin will send draft [12] on Monday\.)`", guide
            )
            self.assertEqual(len(sentences), 2)
            before, after = (s.encode("utf-8") for s in sentences)
            self.assertEqual(before.count(b"1"), 1)
            self.assertEqual(after, before.replace(b"1", b"2"))
            self.assertEqual(len(before), len(after))
            self.assertIn("exactly one ASCII" if "After approval," in guide else "恰有一个 ASCII", guide)

    def test_minutes_assertion_compares_text_even_when_raw_bytes_differ(self):
        match = program(self.guides[0])["functions"]["verify"]["step1"]
        approved = "Actions\nLin will send draft 1 on Monday.\n"
        expected = approved.encode()
        for payload, equal_text, equal_bytes in (
            (expected, True, True),
            (codecs.BOM_UTF8 + expected, True, False),
            (expected.replace(b"\n", b"\r\n"), True, False),
            (expected.replace(b"1", b"2"), False, False),
        ):
            with self.subTest(payload=payload), tempfile.TemporaryDirectory() as tmp:
                target = Path(tmp) / "minutes.md"
                target.write_bytes(payload)
                # A decoding host may hide a BOM and normalize line endings.
                saved = target.read_text(encoding="utf-8-sig")
                self.assertIs(evaluate(match, **verdict_facts(approved, saved)), equal_text)
                self.assertIs(target.read_bytes() == expected, equal_bytes)

    def test_failed_write_is_distinct_from_missing_result_and_failed_readback(self):
        for guide, labels in zip(self.guides, (
            ("left the target unchanged", "outcome as unknown", "Report the write and verification",
             "Report the write and the mismatch"),
            ("本次操作未改变目标", "报告结果未知", "报告已写入及核验结果", "报告已写入且内容不符"),
        )):
            functions = program(guide)["functions"]
            draft = functions["draft"]
            self.assertIn("internally", draft["step3"])
            self.assertIn("alongside the unchanged question", draft["step4"])
            self.assertIn("Do not run shell commands", " ".join(draft["constraints"]))
            self.assertIn("Never rename the target", " ".join(draft["constraints"]))
            self.assertIn("once", functions["present"]["step1"])
            rules = functions["write_problem"]["step1"]
            self.assertIn("Identify the failed step", rules)
            self.assertIn("io_error from save.step3", rules)
            self.assertIn("even without a reason", rules)
            self.assertIn("the effect is unknown", rules)
            self.assertIn("Never read back or retry", rules)
            self.assertIn("does not undo the write", functions["unverified"]["step1"])
            rows = [line for line in guide.splitlines() if line.startswith("| ")]
            matched = [next(row for row in rows if label in row) for label in labels]
            self.assertEqual(len(set(matched)), len(labels))
            self.assertIn("`io_error`", matched[0])
            for row in matched[:2]:
                self.assertIn("No readback" if guide == self.guides[0] else "不读回", row)

    def test_run_guide_matches_the_bundled_skill(self):
        skill = ROOT / "examples/aisp/yijing_aisp/aisp.aisop.json"
        for filename in ("specification/AISP_Protocol.md", "specification/AISP_Protocol_cn.md",
                         "docs/reference/aisp-fields.md"):
            with self.subTest(page=filename):
                self.assertEqual((ROOT / filename).read_bytes().count(skill.read_bytes()), 1)
        functions = json.loads(skill.read_bytes())[1]["content"]["functions"]
        interpret = functions["interpret"]
        for condition in ("key is missing", "nonblank string in name", "stop before interpretation"):
            self.assertIn(condition, functions["cast"]["step3"])
        for suffix in ("", "_CN"):
            page = (GUIDES / f"run-your-first-skill{suffix}.md").read_text(encoding="utf-8")
            self.assertIn("--strict-readme examples/aisp/yijing_aisp", page)
            self.assertNotIn("aisp/reading_note_aisp", page)
            self.assertIn("Stop", page)
            self.assertIn("`name`", page)
            self.assertIn("仍未验证" if suffix else "remains unverified", page)
            notice = "For reflection only, not deterministic prediction."
            self.assertIn(notice, interpret["step4"])
            self.assertIn("> " + notice, page)

    def test_build_commands_match_and_use_the_offline_version_requirement(self):
        blocks = [re.findall(r"`{3}bash\n(.*?)\n`{3}", text, re.DOTALL) for text in self.guides]
        self.assertEqual(*blocks)
        self.assertEqual(len(blocks[0]), 2)
        commands = [shlex.split(line) for line in blocks[0][1].splitlines()]
        package = "aisp/meeting_minutes_aisp"
        self.assertEqual(commands, [
            ["python", "-B", f"../AISP/tools/aisp_{tool}.py", *args]
            for tool, args in (
                ("skill_md", [package, "--write", "--executor-version-requirement", ">=1.0.4"]),
                ("readme", [package, "--write"]),
                ("skill_md", [package, "--check"]),
                ("readme", [package, "--check"]),
                ("validate", ["--strict-readme", package]),
            )
        ])

        # Replay only the five commands checked above, using the current checkout and a fresh package.
        with tempfile.TemporaryDirectory() as tmp:
            skill = Path(tmp) / package
            skill.mkdir(parents=True)
            fixture = (ROOT / "tests/fixtures/meeting_minutes.aisop.json").read_bytes()
            (skill / "aisp.aisop.json").write_bytes(fixture)
            for command in commands:
                tool = ROOT / "tools" / Path(command[2]).name
                result = subprocess.run([sys.executable, "-B", str(tool), *command[3:]],
                                        cwd=tmp, capture_output=True, timeout=30)
                self.assertEqual(result.returncode, 0, (command, result.stdout, result.stderr))
                self.assertTrue(result.stdout.startswith(b"Wrote " if "--write" in command else b"PASS "),
                                (command, result.stdout))
            self.assertIn(b"(0 fail, 0 warn)", result.stdout)
            entry = (skill / "SKILL.md").read_text(encoding="utf-8")
            description = next(line for line in entry.splitlines() if line.startswith("description: "))
            exclusions = description.partition("Do not use when ")[2]
            for term in ("no meeting notes", "preview only", "forbids saving"):
                self.assertIn(term, exclusions)
            self.assertFalse((skill / "minutes.md").exists())
