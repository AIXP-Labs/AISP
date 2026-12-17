"""Bounded v1 trace validation, including differential schema checks."""
import copy
import json
import tempfile
import unittest
from pathlib import Path

from tools.aisp_check_runtime_trace import check_trace, main as trace_main, trace_shape_errors
from tools.aisp_validate import main as validate_main
from contextlib import redirect_stdout
from io import StringIO


ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "examples/aisp/stock_analysis_aisp"
CREATOR = ROOT / "examples/aisp/aisp_creator_evolution_aisp"
TRACE = SKILL / "evals/runtime-traces/hard-pass.json"


def mutated_traces():
    good = json.loads(TRACE.read_text(encoding="utf-8-sig"))
    yield "valid", good, True
    for field, value in (("runtime", 1), ("runtime", ""), ("skill_id", "wrong"),
                         ("contract_read", "false"), ("contract_visible_to_model", 1),
                         ("tool_enforcement", []), ("events", {}), ("events", [None])):
        bad = copy.deepcopy(good)
        bad[field] = value
        yield field + repr(value), bad, False
    for field in ("runtime", "skill_id", "events"):
        bad = copy.deepcopy(good)
        del bad[field]
        yield "missing " + field, bad, False
    for event in ({}, {"type": 1}, {"type": "sys_call", "bypassed": 1},
                  {"type": "tool_enforcement", "tools": [1]},
                  {"type": "tool_enforcement", "enforcement": {}},
                  {"type": "execute_mode_dispatch", "node": "analyze", "mode": "invalid", "dispatched_as": "agent"},
                  {"type": "execute_mode_dispatch", "node": [], "mode": "agent", "dispatched_as": "agent"},
                  {"type": "execute_mode_dispatch", "node": "analyze", "mode": "agent"}):
        bad = copy.deepcopy(good)
        bad["events"].append(event)
        yield repr(event), bad, False
    extra = copy.deepcopy(good)
    extra["vendor_metadata"] = {"anything": [1, True, None]}
    extra["events"].append({"type": "vendor_event", "extension": "allowed"})
    yield "open extensions", extra, True


class TraceValidationTests(unittest.TestCase):
    def test_strict_tools_uses_one_trace_snapshot(self):
        from tools.aisp_validate import _load_tool_evidence, validate_skill

        valid = json.loads(TRACE.read_bytes())
        invalid = copy.deepcopy(valid)
        invalid["events"].append({"type": "sys_call", "call": "sys.io.confirm", "bypassed": True})
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "trace.json"
            for original, later, accepted in ((invalid, valid, False), (valid, invalid, True), (valid, None, True)):
                with self.subTest(accepted=accepted, removed=later is None):
                    path.write_text(json.dumps(original), encoding="utf-8")
                    evidence = _load_tool_evidence(runtime_trace=path)
                    if later is None:
                        path.unlink()
                    else:
                        path.write_text(json.dumps(later), encoding="utf-8")
                    report = validate_skill(SKILL, tool_evidence=evidence, strict_tools=True)
                    self.assertEqual(report["conformant"], accepted)
                    codes = {item["code"] for item in report["results"]}
                    if not accepted:
                        self.assertIn("AISP_E_R6_TRACE_NOT_CONFORMANT", codes)
                    self.assertEqual(check_trace(SKILL, path)["runtime_conformant"], later is valid)

    def test_file_evidence_does_not_borrow_different_inline_claims(self):
        from tools.aisp_validate import ToolEvidence, validate_skill

        complete = json.loads(TRACE.read_bytes())
        partial = copy.deepcopy(complete)
        for event in partial["events"]:
            if event.get("type") == "tool_enforcement":
                event["tools"] = ["filesystem"]
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "trace.json"
            supplied = ToolEvidence(runtime_path=path, runtime_mode="hard", runtime_events=complete["events"])
            for value, accepted in ((partial, False), (complete, True), (None, False)):
                with self.subTest(value=value):
                    path.write_text(json.dumps(value), encoding="utf-8")
                    result = validate_skill(SKILL, tool_evidence=supplied, strict_tools=True)
                    self.assertEqual(result["conformant"], accepted)
            path.unlink()
            self.assertFalse(validate_skill(SKILL, tool_evidence=supplied, strict_tools=True)["conformant"])

    def test_in_memory_trace_uses_the_same_document_as_a_file(self):
        from dataclasses import replace
        from tools.aisp_validate import _load_tool_evidence, ToolEvidence, validate_skill

        base = json.loads(TRACE.read_bytes())
        caps = _load_tool_evidence(tool_capabilities=ROOT / "tests/fixtures/tool_capabilities/hard_tools.json")
        conflict = copy.deepcopy(base)
        next(e for e in conflict["events"] if e["type"] == "tool_enforcement")["mode"] = "advisory"
        for doc, expected in (
            (base, "AISP_I_R6_TOOLS_HARD"),
            (conflict, "AISP_E_R6_TRACE_NOT_CONFORMANT"),
            (dict(base, contract_read=False), "AISP_E_R6_TRACE_NOT_CONFORMANT"),
            (dict(base, events=[None]), "AISP_E_R6_TRACE_NOT_CONFORMANT"),
            ({}, "AISP_E_R6_TRACE_NOT_CONFORMANT"),
            (dict(base, skill_id="other_aisp"), "AISP_E_R6_TRACE_SKILL_MISMATCH"),
        ):
            for evidence in (ToolEvidence(), caps):
                with self.subTest(doc=doc, capabilities=bool(evidence.capability_modes)):
                    # A complete document wins over conflicting cached fields.
                    inline = replace(evidence, runtime_document=doc, runtime_mode="hard", runtime_events=base["events"])
                    report = validate_skill(SKILL, tool_evidence=inline, strict_tools=True)
                    self.assertEqual([r["code"] for r in report["results"] if r["rule_id"] == "R6"], [expected])
                    self.assertEqual(report, validate_skill(
                        SKILL, tool_evidence=evidence.with_trace(TRACE, doc), strict_tools=True))

    def test_inline_event_conflicts_cannot_be_overridden_by_capabilities(self):
        from dataclasses import replace
        from tools.aisp_validate import _load_tool_evidence, ToolEvidence, validate_skill

        caps = _load_tool_evidence(tool_capabilities=ROOT / "tests/fixtures/tool_capabilities/hard_tools.json")
        hard = {"type": "tool_enforcement", "enforcement": "hard"}
        weak = {"type": "tool_enforcement", "mode": "unknown", "tools": ["shell"]}
        for mode, rows in (
            ("hard", [dict(hard, mode="advisory")]), ("hard", [dict(hard, mode="unknown"), hard]),
            (None, [hard, weak]), ("unknown", [weak, hard]), ("hard", [weak]),
            ("hard", [dict(hard, tools=None)]), ("hard", [None]),
        ):
            for evidence in (ToolEvidence(), caps):
                for strict in (True, False):
                    with self.subTest(mode=mode, rows=rows, capabilities=bool(evidence.capability_modes), strict=strict):
                        inline = replace(evidence, runtime_mode=mode, runtime_events=rows)
                        report = validate_skill(SKILL, tool_evidence=inline, strict_tools=strict)
                        self.assertEqual(report["conformant"], not strict)
                        self.assertEqual([r["code"] for r in report["results"] if r["rule_id"] == "R6"],
                                         ["AISP_E_R6_TRACE_NOT_CONFORMANT" if strict else "AISP_W_R6_TRACE_NOT_CONFORMANT"])

    def test_inline_evidence_preserves_declared_tool_scope_and_coverage(self):
        from dataclasses import replace
        from tools.aisp_validate import _load_tool_evidence, ToolEvidence, validate_skill

        caps = _load_tool_evidence(tool_capabilities=ROOT / "tests/fixtures/tool_capabilities/hard_tools.json")
        hard = {"type": "tool_enforcement", "mode": "hard"}
        weak = {"type": "tool_enforcement", "enforcement": "advisory"}
        shell = dict(hard, tools=["shell"])
        for evidence, mode, rows, accepted in (
            (ToolEvidence(), "hard", [hard], True),
            (ToolEvidence(), "hard", [shell, dict(hard, tools=["filesystem"])], True),
            (ToolEvidence(), "hard", [shell], False),
            (caps, None, [shell], True),
            (caps, None, [hard, dict(weak, tools=[])], True),
            (caps, None, [hard, dict(weak, tools=["unrelated"])], True),
            (caps, None, [shell, dict(weak, tools=["filesystem"])], False),
        ):
            with self.subTest(mode=mode, rows=rows, capabilities=bool(evidence.capability_modes)):
                inline = replace(evidence, runtime_mode=mode, runtime_events=rows)
                report = validate_skill(SKILL, tool_evidence=inline, strict_tools=True)
                self.assertEqual(report["conformant"], accepted)
                self.assertEqual([r["code"] for r in report["results"] if r["rule_id"] == "R6"],
                                 ["AISP_I_R6_TOOLS_HARD" if accepted else "AISP_E_R6_TOOLS_NOT_HARD"])

        for rows in ([], [hard]):
            report = validate_skill(SKILL, tool_evidence=ToolEvidence(runtime_events=rows))
            self.assertEqual([r["code"] for r in report["results"] if r["rule_id"] == "R6"],
                             ["AISP_W_R6_NO_DECLARATION"])

    def test_explicit_empty_path_is_not_absent_evidence(self):
        caps = ROOT / "tests/fixtures/tool_capabilities/hard_tools.json"
        for args in (["--runtime-trace=", "--tool-capabilities", str(caps)],
                     ["--runtime-trace", str(TRACE), "--tool-capabilities="]):
            with self.subTest(args=args), redirect_stdout(StringIO()) as out:
                code = validate_main([str(SKILL), "--strict-tools", "--json", *args])
                self.assertEqual(code, 1)
                self.assertIn("AISP_E_INPUT", out.getvalue())

    def test_cli_reads_supplied_trace_once_for_multiple_targets(self):
        from unittest.mock import patch

        original = Path.read_text
        calls = []

        def counted(path, *args, **kwargs):
            if path == TRACE:
                calls.append(path)
            return original(path, *args, **kwargs)

        with patch.object(Path, "read_text", counted), redirect_stdout(StringIO()):
            code = validate_main(["--strict-tools", "--runtime-trace", str(TRACE), str(SKILL),
                                  str(SKILL / "aisp.aisop.json")])
        self.assertEqual(code, 0)
        self.assertEqual(calls, [TRACE])

    def check(self, doc):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "trace.json"
            path.write_text(json.dumps(doc), encoding="utf-8")
            return check_trace(SKILL, path)

    def test_invalid_shapes_fail_without_exceptions(self):
        for label, doc, valid in mutated_traces():
            with self.subTest(label=label):
                self.assertEqual(not trace_shape_errors(doc), valid)
                if not valid:
                    report = self.check(doc)
                    self.assertFalse(report["runtime_conformant"])
                    self.assertIn("AISP_E_TRACE_SHAPE", {x["code"] for x in report["results"]})

    def test_shape_validation_agrees_with_published_schema(self):
        try:
            import jsonschema
        except ImportError:
            self.skipTest("jsonschema is a development dependency")
        schema = json.loads((ROOT / "schemas/runtime-trace-v1.schema.json").read_text(encoding="utf-8-sig"))
        validator = jsonschema.Draft202012Validator(schema)
        for label, doc, valid in mutated_traces():
            with self.subTest(label=label):
                self.assertEqual(validator.is_valid(doc), valid)
                self.assertEqual(not trace_shape_errors(doc), valid)

    def tool_check(self, events, *, declare=True, capabilities=False, strict=True):
        doc = json.loads(TRACE.read_bytes())
        if not declare:
            del doc["tool_enforcement"]
        doc["events"] = [e for e in doc["events"] if e["type"] != "tool_enforcement"] + events
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "events.json"
            path.write_text(json.dumps(doc), encoding="utf-8")
            trace_report = check_trace(SKILL, path)
            args = [str(SKILL), "--json", "--runtime-trace", str(path)]
            if strict:
                args.append("--strict-tools")
            if capabilities:
                args.extend(["--tool-capabilities", str(ROOT / "tests/fixtures/tool_capabilities/hard_tools.json")])
            out = StringIO()
            with redirect_stdout(out):
                code = validate_main(args)
        return trace_report, code, json.loads(out.getvalue())["reports"][0]["results"]

    def test_hard_events_can_cover_tools_individually(self):
        rows = [{"type": "tool_enforcement", "enforcement": "hard", "tools": ["shell"]},
                {"type": "tool_enforcement", "mode": "hard", "tools": ["filesystem"]}]
        for items in (rows, rows[::-1], rows + rows[:1], [{"type": "tool_enforcement", "enforcement": "hard"}]):
            with self.subTest(items=items):
                report, code, results = self.tool_check(items)
                self.assertEqual(report["warning_count"], 0)
                self.assertEqual(code, 0, results)
                self.assertIn("AISP_I_R6_TOOLS_HARD", {r["code"] for r in results})

    def test_partial_hard_coverage_identifies_missing_tools(self):
        row = {"type": "tool_enforcement", "enforcement": "hard", "tools": ["shell"]}
        for items in ([row], [row, row], [dict(row, tools=[])], [dict(row, tools=["unrelated"])]):
            with self.subTest(items=items):
                report, code, results = self.tool_check(items)
                self.assertTrue(report["runtime_conformant"])
                self.assertTrue(any("filesystem" in r["message"] for r in report["results"]))
                self.assertEqual(code, 1)
                self.assertTrue(any(r["code"] == "AISP_E_R6_TOOLS_NOT_HARD"
                                    and "filesystem" in r["message"] for r in results))

    def test_contradictory_tool_fields_are_not_hidden(self):
        good = {"type": "tool_enforcement", "enforcement": "hard"}
        for alias in ("advisory", "unknown"):
            with self.subTest(alias=alias):
                report, code, results = self.tool_check([dict(good, mode=alias), good])
                self.assertIn("AISP_E_R6_CONFLICT", {r["code"] for r in report["results"]})
                self.assertEqual(code, 1)
                self.assertNotIn("AISP_I_R6_TOOLS_HARD", {r["code"] for r in results})
        self.assertEqual(self.tool_check([dict(good, mode="hard")])[1], 0)

    def test_overlapping_tool_events_conflict_without_declaration(self):
        hard = {"type": "tool_enforcement", "mode": "hard", "tools": ["shell"]}
        for weak in ({"enforcement": "advisory"}, {"mode": "unknown", "tools": ["shell", "filesystem"]}):
            event = dict(weak, type="tool_enforcement")
            for rows in ([hard, event], [event, hard]):
                for capabilities in (False, True):
                    with self.subTest(rows=rows, capabilities=capabilities):
                        report, code, results = self.tool_check(rows, declare=False, capabilities=capabilities)
                        self.assertFalse(report["runtime_conformant"])
                        self.assertIn("AISP_E_R6_CONFLICT", {r["code"] for r in report["results"]})
                        self.assertEqual(code, 1)
                        self.assertEqual([r["code"] for r in results if r["rule_id"] == "R6"],
                                         ["AISP_E_R6_TRACE_NOT_CONFORMANT"])

    def test_capabilities_cannot_override_non_hard_events(self):
        hard = {"type": "tool_enforcement", "enforcement": "hard", "tools": ["shell"]}
        weak = {"type": "tool_enforcement", "mode": "advisory", "tools": ["filesystem"]}
        for rows in ([weak], [hard, weak], [{"type": "tool_enforcement", "enforcement": "unknown"}]):
            for strict in (False, True):
                with self.subTest(rows=rows, strict=strict):
                    report, code, results = self.tool_check(rows, declare=False, capabilities=True, strict=strict)
                    self.assertTrue(report["runtime_conformant"])
                    self.assertEqual(code, int(strict))
                    r6, = [r for r in results if r["rule_id"] == "R6"]
                    self.assertEqual(r6["severity"], "FAIL" if strict else "WARN")
                    self.assertIn("filesystem", r6["message"])

    def test_complete_capabilities_can_supplement_non_conflicting_trace(self):
        hard = {"type": "tool_enforcement", "enforcement": "hard"}
        weak = {"type": "tool_enforcement", "enforcement": "advisory"}
        for rows in ([], [hard], [dict(hard, tools=["shell"])], [hard, dict(weak, tools=[])],
                     [hard, dict(weak, tools=["unrelated"])]):
            with self.subTest(rows=rows):
                report, code, results = self.tool_check(rows, declare=False, capabilities=True)
                self.assertTrue(report["runtime_conformant"])
                self.assertEqual(code, 0)
                self.assertIn("AISP_I_R6_TOOLS_HARD", {r["code"] for r in results})

    def test_invalid_function_mode_cannot_skip_dispatch_checks(self):
        skill = json.loads((SKILL / "aisp.aisop.json").read_bytes())
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "aisp.aisop.json"
            for invalid in ("typo", None, []):
                skill[1]["content"]["functions"]["analyze"]["execute_mode"] = invalid
                path.write_text(json.dumps(skill), encoding="utf-8")
                report = check_trace(path, TRACE)
                self.assertFalse(report["runtime_conformant"])
                self.assertIn("AISP_E_INPUT", {r["code"] for r in report["results"]})

    def dispatch_checks(self, skill, doc, failures):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "trace.json"
            path.write_text(json.dumps(doc), encoding="utf-8")
            with redirect_stdout(StringIO()) as out:
                trace_exit = trace_main([str(skill), str(path), "--json"])
            trace = json.loads(out.getvalue())
            with redirect_stdout(StringIO()) as out:
                strict_exit = validate_main([str(skill), "--strict-tools", "--runtime-trace", str(path), "--json"])
            strict = json.loads(out.getvalue())["reports"][0]
        expected = int(bool(failures))
        self.assertEqual((trace_exit, strict_exit), (expected, expected))
        self.assertEqual((trace["fail_count"], strict["fail_count"]), (failures, expected))
        self.assertEqual([r["code"] for r in trace["results"]], ["AISP_E_R7_COLLAPSED_INLINE"] * failures)
        r6 = [r for r in strict["results"] if r["rule_id"] == "R6"]
        self.assertEqual([r["code"] for r in r6],
                         ["AISP_E_R6_TRACE_NOT_CONFORMANT" if failures else "AISP_I_R6_TOOLS_HARD"])
        messages = [r["message"] for r in trace["results"]]
        for message in messages:
            self.assertIn(message, r6[0]["message"])
        return messages

    def test_creator_evidence_names_every_tool_and_rejects_omissions(self):
        doc = json.loads((CREATOR / "evals/runtime-traces/hard-pass.json").read_bytes())
        tools = json.loads((CREATOR / "aisp.aisop.json").read_bytes())[0]["content"]["tools"]
        event, = [item for item in doc["events"] if item["type"] == "tool_enforcement"]
        self.assertCountEqual(tools, ["filesystem", "shell", "web_search"])
        self.assertCountEqual(event.get("tools", []), tools)
        for omitted in [[tool] for tool in tools] + [tools]:
            with self.subTest(omitted=omitted), tempfile.TemporaryDirectory() as tmp:
                event["tools"] = [tool for tool in tools if tool not in omitted]
                path = Path(tmp) / "partial.json"
                path.write_text(json.dumps(doc), encoding="utf-8")
                trace = check_trace(CREATOR / "aisp.aisop.json", path)
                self.assertTrue(trace["runtime_conformant"])
                self.assertEqual(trace["warning_count"], 1)
                with redirect_stdout(StringIO()) as out:
                    code = validate_main([str(CREATOR), "--strict-tools", "--runtime-trace", str(path), "--json"])
                report = json.loads(out.getvalue())["reports"][0]
                self.assertEqual((code, report["fail_count"]), (1, 1))
                failure, = [item for item in report["results"] if item["code"] == "AISP_E_R6_TOOLS_NOT_HARD"]
                for tool in omitted:
                    self.assertIn(tool, failure["message"])

    def test_tools_policy_and_trace_check_have_different_scopes(self):
        # A skill without a tools binding still needs its own trace check.
        skill = ROOT / "examples/aisp/yijing_aisp"
        doc = json.loads(TRACE.read_bytes())
        doc["skill_id"] = skill.name
        doc["events"] = [{"type": "execute_mode_dispatch", "node": "clarify",
                          "mode": "agent", "dispatched_as": "agent"}]
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "conflict.json"
            path.write_text(json.dumps(doc), encoding="utf-8")
            trace = check_trace(skill / "aisp.aisop.json", path)
            self.assertFalse(trace["runtime_conformant"])
            self.assertIn("AISP_E_R7_MODE_MISMATCH", {i["code"] for i in trace["results"]})
            with redirect_stdout(StringIO()) as out:
                code = validate_main([str(skill), "--strict-tools", "--runtime-trace", str(path), "--json"])
            self.assertEqual(code, 0, out.getvalue())
            self.assertFalse(any(i["rule_id"] == "R6" for i in json.loads(out.getvalue())["reports"][0]["results"]))

    def test_creator_fixture_covers_both_design_branches(self):
        doc = json.loads((CREATOR / "evals/runtime-traces/hard-pass.json").read_bytes())
        self.assertCountEqual([e["node"] for e in doc["events"] if e["type"] == "execute_mode_dispatch"],
                              ["gather_sources", "design_skill", "design_evolution",
                               "generate_candidate", "validate_candidate"])
        self.dispatch_checks(CREATOR, doc, 0)

    def test_branch_and_short_circuit_traces_have_insufficient_coverage(self):
        cases = [
            ("create", CREATOR, ["design_evolution"]),
            ("evolve", CREATOR, ["design_skill"]),
            ("create without validation", CREATOR, ["design_evolution", "validate_candidate"]),
            ("outside EXMP", SKILL, ["analyze"]),
            ("claimed skip", CREATOR, ["validate_candidate"]),
        ]
        for label, skill, missing in cases:
            with self.subTest(label=label):
                doc = json.loads((skill / "evals/runtime-traces/hard-pass.json").read_bytes())
                doc["events"] = [e for e in doc["events"] if e.get("node") not in missing]
                if label == "claimed skip":
                    doc["events"].append({"type": "skipped", "node": "validate_candidate"})
                messages = self.dispatch_checks(skill, doc, len(missing))
                for node in missing:
                    self.assertTrue(any(repr(node) in m and "no dispatch evidence" in m for m in messages))
                for message in messages:
                    self.assertIn("cannot establish inline execution", message)
                    self.assertNotIn("conflicting dispatch", message)

    def test_explicit_inline_dispatch_conflicts_with_agent_declaration(self):
        doc = json.loads((CREATOR / "evals/runtime-traces/hard-pass.json").read_bytes())
        design = next(e for e in doc["events"] if e.get("node") == "design_skill")
        design["dispatched_as"] = "inline"
        message, = self.dispatch_checks(CREATOR, doc, 1)
        self.assertIn("design_skill", message)
        self.assertIn("dispatched_as='inline'", message)
        self.assertNotIn("no dispatch evidence", message)

    def test_later_dispatch_cannot_hide_an_inline_claim(self):
        for mode, dispatched in (("agent", "inline"), ("inline", "agent"), ("inline", "inline")):
            doc = json.loads(TRACE.read_text(encoding="utf-8-sig"))
            doc["events"].insert(0, {"type": "execute_mode_dispatch", "node": "analyze", "mode": mode, "dispatched_as": dispatched})
            message, = self.dispatch_checks(SKILL, doc, 1)
            self.assertIn("conflicting dispatch", message)
            self.assertIn(f"mode={mode!r}, dispatched_as={dispatched!r}", message)

    def test_conflicting_tool_events_fail(self):
        doc = json.loads(TRACE.read_text(encoding="utf-8-sig"))
        doc["events"].append({"type": "tool_enforcement", "enforcement": "advisory"})
        report = self.check(doc)
        self.assertIn("AISP_E_R6_CONFLICT", {x["code"] for x in report["results"]})

    def test_duplicate_and_non_json_input_fail(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "trace.json"
            for raw in ('{"runtime":"first","runtime":"second"}', '{"extra":NaN}'):
                path.write_text(raw, encoding="utf-8")
                report = check_trace(SKILL, path)
                self.assertIn("AISP_E_INPUT", {x["code"] for x in report["results"]})

    def test_static_validator_rejects_truthy_non_boolean_claims(self):
        doc = json.loads(TRACE.read_text(encoding="utf-8-sig"))
        doc["contract_read"] = "false"
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "trace.json"
            path.write_text(json.dumps(doc), encoding="utf-8")
            out = StringIO()
            with redirect_stdout(out):
                code = validate_main([str(SKILL), "--json", "--strict-tools", "--runtime-trace", str(path)])
            self.assertEqual(code, 1)
            self.assertIn("AISP_E_INPUT", out.getvalue())
