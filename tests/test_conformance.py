"""Portable package cases have checked-in inputs and outcomes. No skill runs here."""
from copy import deepcopy
import hashlib
import json
from pathlib import Path, PurePosixPath
import tempfile
import unittest

from tools.aisp_check_runtime_trace import check_trace
from tools.aisp_validate import _load_tool_evidence, validate_skill


class ConformanceCases(unittest.TestCase):
    def test_portable_runtime_evidence(self):
        data = json.loads((Path(__file__).parent / "conformance/runtime.json").read_bytes())
        self.assertEqual(data["version"], "1.0.0")
        self.assertEqual(data["skill_id"], "trace_example_aisp")
        self.assertEqual(set(data["files"]), {"aisp.aisop.json", "README.md", "SKILL.md"})
        self.assertEqual(set(data["files"]), set(data["sha256"]))
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            package = root / data["skill_id"]
            package.mkdir()
            for name, text in data["files"].items():
                raw = text.encode("utf-8")
                self.assertEqual(hashlib.sha256(raw).hexdigest(), data["sha256"][name])
                (package / name).write_bytes(raw)
            self.assertTrue(validate_skill(package, strict_readme=True)["conformant"])
            seen = set()
            for case in data["cases"]:
                with self.subTest(case=case["id"]):
                    self.assertNotIn(case["id"], seen)
                    seen.add(case["id"])
                    trace = root / "trace.json"
                    trace.write_bytes(json.dumps(case["trace"]).encode("utf-8"))
                    capabilities = None
                    if "capabilities" in case:
                        capabilities = root / "capabilities.json"
                        capabilities.write_bytes(json.dumps(case["capabilities"]).encode("utf-8"))
                    report = check_trace(package, trace)
                    self.assertEqual([x["code"] for x in report["results"]], case["trace_codes"])
                    expected = not any(code.startswith("AISP_E_") for code in case["trace_codes"])
                    self.assertEqual(report["runtime_conformant"], expected)
                    evidence = _load_tool_evidence(trace, capabilities)
                    full = validate_skill(package, tool_evidence=evidence, strict_tools=True, strict_readme=True)
                    self.assertEqual([x["code"] for x in full["results"] if x["rule_id"] == "R6"],
                                     [case["strict_code"]])
                    self.assertEqual(full["conformant"], case["strict_code"] == "AISP_I_R6_TOOLS_HARD")
            self.assertEqual(len(seen), 23)

    def test_tool_coverage_pairs_isolate_one_change(self):
        data = json.loads((Path(__file__).parent / "conformance/runtime.json").read_bytes())
        cases = {case["id"]: case for case in data["cases"]}
        distinct = cases["two_events"]
        repeated = cases["duplicate_scope"]
        supplemented = cases["separate_complete"]
        trace = deepcopy(distinct["trace"])
        claims = [event for event in trace["events"] if event["type"] == "tool_enforcement"]
        self.assertEqual([event["tools"] for event in claims], [["text_formatter"], ["table_reader"]])
        claims[0]["tools"] = claims[1]["tools"]
        self.assertEqual(repeated["trace"], trace)
        self.assertNotIn("capabilities", distinct)
        self.assertEqual(distinct["strict_code"], "AISP_I_R6_TOOLS_HARD")
        self.assertNotIn("capabilities", repeated)
        self.assertEqual(supplemented["trace"], repeated["trace"])
        self.assertEqual(supplemented["trace_codes"], repeated["trace_codes"])
        self.assertEqual(repeated["trace_codes"], ["AISP_W_R6_TOOLS_ATTESTED_NOT_VERIFIED"])
        self.assertEqual(repeated["strict_code"], "AISP_E_R6_TOOLS_NOT_HARD")
        self.assertIn("capabilities", supplemented)
        self.assertEqual(supplemented["strict_code"], "AISP_I_R6_TOOLS_HARD")

    def test_published_packages(self):
        data = json.loads((Path(__file__).parent / "conformance/cases.json").read_bytes())
        self.assertEqual(data["version"], "1.0.0")
        seen, used = set(), set()
        for digest, text in data["texts"].items():
            self.assertEqual(hashlib.sha256(text.encode("utf-8")).hexdigest(), digest)
        for case in data["cases"]:
            with self.subTest(case=case["id"]), tempfile.TemporaryDirectory() as tmp:
                self.assertNotIn(case["id"], seen)
                seen.add(case["id"])
                root = Path(tmp).resolve()
                for name, key in case["files"].items():
                    parts = PurePosixPath(name).parts
                    self.assertIn(parts[0], ("simple_aisp", "_shared"))
                    self.assertFalse(".." in parts or ":" in name or "\\" in name)
                    path = root.joinpath(*parts)
                    path.parent.mkdir(parents=True, exist_ok=True)
                    with path.open("xb") as stream:
                        stream.write(data["texts"][key].encode("utf-8"))
                    used.add(key)
                report = validate_skill(root / "simple_aisp")
                actual = [
                    dict(rule=item["rule_id"], severity=item["severity"], code=item["code"],
                         location=item["path"].removeprefix(root.as_posix() + "/"))
                    for item in report["results"] if item["severity"] != "INFO"
                ]
                result = "fail" if not report["conformant"] else ("warn" if actual else "pass")
                self.assertEqual(result, case["expect"])
                self.assertEqual(report["conformant"], case["conformant"])
                self.assertEqual(actual, case["diagnostics"])
                primary = next((d for d in actual if d["severity"] == "FAIL"), actual[0] if actual else {})
                self.assertEqual(case["code"], primary.get("code"))
                self.assertEqual(case["rule"], primary.get("rule", "M1-M7"))
        self.assertEqual(used, set(data["texts"]))
        self.assertEqual(len(seen), 84)

    def test_executor_variants_share_the_same_business_inputs(self):
        data = json.loads((Path(__file__).parent / "conformance/cases.json").read_bytes())
        by_id = {case["id"]: case for case in data["cases"]}
        base = by_id["valid_package"]["files"]
        interface = "simple_aisp/SKILL.md"
        explicit = data["texts"][by_id["adapter_explicit"]["files"][interface]]
        # A pin would fail the generic latest_stable rule before the adapter check.
        self.assertIn('"requirement": ">=1.2.3"', explicit)
        policy = data["texts"][by_id["adapter_policy"]["files"][interface]]
        self.assertEqual(policy, explicit.replace('"source": "explicit"', '"source": "latest_stable"'))
        for name in ("adapter_explicit", "adapter_mixed", "adapter_policy", "adapter_header", "adapter_body"):
            with self.subTest(case=name):
                entry = by_id[name]
                self.assertEqual(set(entry["files"]), set(base))
                self.assertEqual([k for k in base if entry["files"][k] != base[k]], [interface])
                self.assertEqual(entry["expect"], "warn" if name == "adapter_explicit" else "fail")
