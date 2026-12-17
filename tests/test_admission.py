"""Cross-check package entry, reachability, private discovery and raw inputs."""
import copy
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from tools import aisp_validate as validator


ROOT = Path(__file__).resolve().parents[1]
SEED = ROOT / "tests/fixtures/valid/simple_aisp"


class AdmissionTests(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory(prefix="aisp review ")
        self.addCleanup(scratch.cleanup)
        self.root = Path(scratch.name).resolve() / "aisp"
        self.skill = self.root / SEED.name
        shutil.copytree(SEED, self.skill)
        self.entry = self.skill / "aisp.aisop.json"
        self.doc = json.loads(self.entry.read_bytes())
        for name in ("aisp_list.py", "README.md"):
            shutil.copyfile(ROOT / "examples/aisp" / name, self.root / name)

    def save(self, doc):
        self.entry.write_bytes(json.dumps(doc, ensure_ascii=False).encode("utf-8"))

    def codes(self):
        return {i["code"] for i in validator.validate_skill(self.skill)["results"]}

    def test_run_targets_are_local_even_in_nested_iterators(self):
        for depth in (0, 1, 2):
            for target in ("sub", "missing", "main"):
                with self.subTest(depth=depth, target=target):
                    doc = copy.deepcopy(self.doc)
                    user = doc[1]["content"]
                    fn = user["functions"]["start"]
                    for level in range(depth):
                        name = f"item{level}"
                        fn["map"] = {"items_path": "rows", "iterator": name}
                        fn = user["functions"][name] = {"step1": "Process item."}
                    fn["step1"] = f"RUN aisop.{target} -> result"
                    if target == "sub":
                        user["aisop"]["sub"] = {"finish": {}}
                    self.save(doc)
                    report = validator.validate_skill(self.skill)
                    self.assertEqual(report["conformant"], target == "sub", report["results"])
                    failures = [i for i in report["results"] if i["severity"] == "FAIL"]
                    if target != "sub":
                        expected = ("AISP_E_M1_SUBGRAPH_TARGET" if depth else
                                    "AISOP_E_SUBGRAPH_CALL_MAIN" if target == "main" else
                                    "AISOP_E_SUBGRAPH_TARGET")
                        self.assertEqual([i["code"] for i in failures], [expected])
                        if depth:
                            self.assertIn(f"item{depth - 1}.step1", failures[0]["message"])
                    if depth == 1:
                        self.assertIn("AISOP_W_SUBGRAPH_PARSE_PARTIAL", self.codes())

    def test_self_calls_through_map_iterators_are_cycles(self):
        for depth in (0, 1, 2, 5):
            with self.subTest(depth=depth):
                doc = copy.deepcopy(self.doc)
                user = doc[1]["content"]
                user["functions"]["start"]["step1"] = "RUN aisop.part"
                user["aisop"]["part"] = {"outer": {"next": ["finish"]}, "finish": {}}
                fn = user["functions"]["outer"] = {"step1": "Prepare rows."}
                for level in range(depth):
                    name = f"item{level}"
                    fn["map"] = {"items_path": "rows", "iterator": name}
                    fn = user["functions"][name] = {"step1": "Process item."}
                fn["step1"] = "RUN aisop.part -> result"
                self.save(doc)
                report = validator.validate_skill(self.skill)
                failures = [i["code"] for i in report["results"] if i["severity"] == "FAIL"]
                self.assertEqual(failures, ["AISP_E_M1_SUBGRAPH_CYCLE" if depth else "AISOP_E_SUBGRAPH_CYCLE"])
                if depth == 1:
                    self.assertIn("AISOP_W_SUBGRAPH_PARSE_PARTIAL", self.codes())

    def test_shared_iterator_calls_belong_to_each_graph(self):
        user = self.doc[1]["content"]
        user["functions"]["start"].update({
            "step1": "RUN aisop.part",
            "map": {"items_path": "rows", "iterator": "shared"},
        })
        user["aisop"]["part"] = {
            "repeat": {"branches": {"again": "repeat", "stop": "done"}},
            "done": {},
        }
        user["functions"]["repeat"] = {"step1": "Loop.", "map": {"items_path": "rows", "iterator": "shared"}}
        user["functions"]["shared"] = {"step1": "Read.", "map": {"items_path": "rows", "iterator": "inner"}}
        user["functions"]["inner"] = {"step1": "RUN aisop.child"}
        user["aisop"]["child"] = {"return_node": {"next": ["finish"]}, "finish": {}}
        self.save(self.doc)
        self.assertTrue(validator.validate_skill(self.skill)["conformant"])
        # The iterator is visited from main first, but also adds part -> child.
        for kind in ("step", "delegate"):
            with self.subTest(kind=kind):
                doc = copy.deepcopy(self.doc)
                content = doc[1]["content"]
                if kind == "step":
                    content["functions"]["return_node"] = {"step1": "RUN aisop.part"}
                else:
                    content["aisop"]["child"]["return_node"]["delegate_to"] = "part"
                self.save(doc)
                self.assertIn("AISP_E_M1_SUBGRAPH_CYCLE", self.codes())

    def test_mermaid_delegate_closes_an_iterator_call_cycle(self):
        self.doc[0]["content"]["flow_format"] = "mermaid"
        user = self.doc[1]["content"]
        user["aisop"] = {
            "main": "graph TD\n  start[aisop.part] --> end_node((End))",
            "part": "graph TD\n  process[Process] --> ready((Done))",
            "child": "graph TD\n  back[aisop.part] --> finish((Done))",
        }
        del user["functions"]["start"]
        user["functions"]["process"] = {"step1": "Prepare.", "map": {"items_path": "rows", "iterator": "item"}}
        user["functions"]["item"] = {"step1": "RUN aisop.child"}
        self.save(self.doc)
        self.assertIn("AISP_E_M1_SUBGRAPH_CYCLE", self.codes())
        self.assertIn("AISOP_W_SUBGRAPH_PARSE_PARTIAL", self.codes())

    def test_resource_when_is_an_optional_string(self):
        resource = {"id": "ref", "kind": "reference", "path": "guide.md", "mode": "read_only"}
        (self.skill / "guide.md").write_text("Guide", encoding="utf-8")
        self.doc[1]["content"]["aisp_contract"]["resources"] = [resource]
        self.save(self.doc)
        self.assertTrue(validator.validate_skill(self.skill)["conformant"])
        for value in ("", "Before planning", False, 0, None, [], {}):
            with self.subTest(value=value):
                resource["when"] = value
                self.save(self.doc)
                report = validator.validate_skill(self.skill)
                self.assertEqual(report["conformant"], isinstance(value, str), report["results"])
                if not isinstance(value, str):
                    self.assertIn("AISP_E_M5_RESOURCE", self.codes())

    def test_system_prompt_must_not_duplicate_the_contract(self):
        contract = self.doc[1]["content"]["aisp_contract"]
        contract["extra"] = True
        for prompt, duplicate in (
            (json.dumps(contract), True),
            (json.dumps(contract, sort_keys=True, indent=4), True),
            (json.dumps({"aisp_contract": contract}), True),
            ("Follow this contract:\n```json\n" + json.dumps(contract, indent=2) + "\n```", True),
            ("Example:\n```json\n{}\n```", False),
            ("Read aisp_contract and obey it.", False),
            ("{reference only}", False),
            (json.dumps({"profile": contract["profile"]}), False),
            (json.dumps({**contract, "extra": 1}), False),
        ):
            with self.subTest(prompt=prompt):
                self.doc[0]["content"]["system_prompt"] = prompt
                self.save(self.doc)
                report = validator.validate_skill(self.skill)
                self.assertEqual(report["conformant"], not duplicate, report["results"])
                self.assertEqual("AISP_E_M3_CONTRACT" in self.codes(), duplicate)

    def test_embedded_contract_is_detected_with_or_without_markdown(self):
        contract = self.doc[1]["content"]["aisp_contract"]
        contract["extra"] = 'Quoted "}" and { braces.'
        block = json.dumps(contract, sort_keys=True, indent=2)
        for prompt in (
            json.dumps({"wrapper": [contract]}),
            "Follow this contract:\n" + block + "\nContinue.",
            "Example: {}\n~~~json\n" + block + "\n~~~",
            "````json\n" + block + "\n````",
            "``` json\n" + block + "\n```",
            'Earlier {bad} fragment. Then: {"aisp_contract": ' + block + "}.",
        ):
            with self.subTest(prefix=prompt[:25]):
                self.doc[0]["content"]["system_prompt"] = prompt
                self.save(self.doc)
                self.assertIn("AISP_E_M3_CONTRACT", self.codes())

    def test_embedded_fragments_and_ambiguous_json_are_not_contracts(self):
        contract = self.doc[1]["content"]["aisp_contract"]
        original = json.dumps(contract)
        for prompt in (
            "Read the contract. " + json.dumps({"profile": contract["profile"]}),
            "Only a fragment: " + original[:-1],
            'Duplicate key: {"profile": "other", ' + original[1:],
            "A different example: " + json.dumps({**contract, "risk_level": "medium"}),
            'Non-object examples: {} {"aisp_contract": false} {reference}',
        ):
            with self.subTest(prefix=prompt[:25]):
                self.doc[0]["content"]["system_prompt"] = prompt
                self.save(self.doc)
                self.assertTrue(validator.validate_skill(self.skill)["conformant"])

    def test_entry_requires_exact_directory_spelling(self):
        self.assertTrue(validator.validate_skill(self.skill)["conformant"])
        # Simulate an insensitive filesystem even when running on Linux.
        wrong = self.skill / "AISP.AISOP.JSON"
        with patch.object(Path, "iterdir", return_value=iter([wrong])):
            self.assertEqual(self.codes(), {"AISP_E_M2_FILENAME"})
        with patch.object(Path, "iterdir", side_effect=PermissionError):
            self.assertEqual(self.codes(), {"AISP_E_M1_READ"})
        self.entry.rename(self.skill / "intermediate")
        self.assertEqual(self.codes(), {"AISP_E_M2_FILENAME"})
        (self.skill / "intermediate").rename(wrong)
        self.assertEqual(self.codes(), {"AISP_E_M2_FILENAME"})

    def test_combined_errors_are_preserved_everywhere(self):
        user = self.doc[1]["content"]
        original = user["instruction"]
        user["functions"]["start"]["step1"] = "RUN aisop.unavailable"
        for text in (original + " ", original.lower(), None, "Do not " + original):
            with self.subTest(text=text):
                if text is None:
                    user.pop("instruction")
                else:
                    user["instruction"] = text
                self.save(self.doc)
                before = self.entry.read_bytes()
                required = {"AISP_E_M1_INSTRUCTION" if text is None else "AISP_E_M1_ENTRY_FORM",
                            "AISOP_E_SUBGRAPH_TARGET"}
                self.assertLessEqual(required, self.codes())
                for path in (self.entry, self.skill, self.root):
                    proc = subprocess.run(
                        [sys.executable, "-B", str(ROOT / "tools/aisp_validate.py"), "--json", str(path)],
                        capture_output=True,
                    )
                    self.assertEqual(proc.returncode, 1, proc.stderr)
                    report = json.loads(proc.stdout)["reports"][0]
                    self.assertLessEqual(required, {i["code"] for i in report["results"]})
                self.assertEqual(self.entry.read_bytes(), before)

    def test_discontinued_opt_in_cannot_change_policy(self):
        with self.assertRaises(TypeError):
            validator.validate_skill(self.skill, strict_entry=False)
        proc = subprocess.run([sys.executable, "-B", str(ROOT / "tools/aisp_validate.py"),
                               "--strict-entry", str(self.skill)], capture_output=True)
        self.assertEqual(proc.returncode, 2)

    def test_raw_file_failures(self):
        self.entry.write_bytes(b"\xef\xbb\xbf" + self.entry.read_bytes())
        self.assertTrue(validator.validate_skill(self.skill)["conformant"])
        for raw in (b"\xef\xbb\xbf\xef\xbb\xbf{}", b"{} {}", br'{"x":1,"\u0078":2}',
                    b"1e999", b"9007199254740992", b"-9007199254740992", br'"\ud800"'):
            with self.subTest(raw=raw):
                self.entry.write_bytes(raw)
                self.assertEqual(self.codes(), {"AISP_E_M1_JSON"})
        self.entry.write_bytes(b"\xff")
        self.assertEqual(self.codes(), {"AISP_E_M1_ENCODING"})
        with patch.object(Path, "read_text", side_effect=PermissionError("Cannot read file")):
            self.assertEqual(self.codes(), {"AISP_E_M1_READ"})

    def test_format_characters_apply_to_keys_and_values(self):
        meta = self.doc[0]["content"]
        for name, value in (("note\u200b", "ok"), ("note", "invalid\u2066format")):
            meta[name] = value
            self.save(self.doc)
            self.assertIn("AISP_E_M1_CHARACTER", self.codes())
            del meta[name]
        meta["note"] = "多语种 \u200c \u200d 😀"
        self.save(self.doc)
        self.assertTrue(validator.validate_skill(self.skill)["conformant"])

    def test_bound_step_must_be_reachable(self):
        for route in ("wait_for", "error", "on_error", "branches", "delegate_to", "call", "map"):
            with self.subTest(route=route):
                user = copy.deepcopy(self.doc[1]["content"])
                graph = user["aisop"]["main"]
                fn = user["functions"]
                user["aisp_contract"]["non_negotiable"][0]["enforced_by"] = "gate.step1:sys.io.confirm"
                graph["gate"] = {"next": ["end_node"]}
                fn["gate"] = {"step1": "sys.io.confirm('Ready?')", "execute_mode": "inline"}
                if route == "wait_for":
                    graph["start"]["wait_for"] = ["gate"]
                elif route == "error":
                    graph["start"]["error"] = "gate"
                elif route == "on_error":
                    fn["start"]["on_error"] = {"default": "gate"}
                elif route == "branches":
                    graph["start"] = {"branches": {"yes": "gate", "no": "end_node"}}
                elif route == "map":
                    del graph["gate"]
                    fn["start"]["map"] = {"iterator": "gate", "items_path": "rows"}
                else:
                    del graph["gate"]
                    user["aisop"]["sub"] = {"gate": {"next": ["finish"]}, "finish": {}}
                    if route == "call":
                        fn["start"]["step1"] = "RUN aisop.sub"
                    else:
                        graph["start"]["delegate_to"] = "sub"
                        del fn["start"]
                self.save([self.doc[0], {"role": "user", "content": user}])
                result = validator.validate_skill(self.skill)
                self.assertEqual(result["conformant"], route != "wait_for", result["results"])
                self.assertEqual("AISP_E_M4_UNREACHABLE" in self.codes(), route == "wait_for")

    def test_coverage_warnings_depend_on_parse_completeness(self):
        self.doc[1]["content"]["aisop"]["main"] = {"start": {"next": ["start"]}, "end_node": {}}
        self.save(self.doc)
        self.assertLessEqual({"AISP_W_M1_TERMINAL", "AISP_W_M1_UNREACHABLE"}, self.codes())
        self.doc[0]["content"]["flow_format"] = "mermaid"
        self.doc[1]["content"]["aisop"]["main"] = "graph TD\n  start[A] --> ghost[B]\n  x[hello] ~~~ y[foo]"
        self.save(self.doc)
        codes = self.codes()
        self.assertIn("AISOP_W_SUBGRAPH_PARSE_PARTIAL", codes)
        self.assertFalse(codes & {"AISP_W_M1_TERMINAL", "AISP_W_M1_UNREACHABLE", "AISP_W_M1_NODE_FUNCTION"})

    def test_internal_skill_stays_in_author_index_only(self):
        inv = self.doc[1]["content"]["aisp_contract"]["invocation"]
        for mode in ("internal_only", "manual_only", "auto_preferred", "auto_or_manual"):
            with self.subTest(mode=mode):
                inv["mode"] = mode
                self.save(self.doc)
                proc = subprocess.run([sys.executable, "-B", str(self.root / "aisp_list.py"), "--json"],
                                      capture_output=True)
                self.assertEqual(proc.returncode, 0, proc.stderr)
                self.assertEqual(b"simple_aisp" in proc.stdout, mode != "internal_only")
                entry, = json.loads((self.root / "aisp_list.json").read_bytes())["skills"]
                for key in ("mode", "when_to_use", "when_not_to_use"):
                    self.assertEqual(entry[key], inv[key])
                result = validator.validate_aisp_dir(self.root)
                self.assertTrue(result["conformant"], result["results"])

    def test_end_and_default_hide_success_and_fallback_routes(self):
        for route in ("end", "end_error", "default"):
            with self.subTest(route=route):
                d = copy.deepcopy(self.doc)
                u = d[1]["content"]
                u["aisp_contract"]["non_negotiable"][0]["enforced_by"] = "gate.step1:sys.io.confirm"
                u["functions"]["gate"] = {"step1": "sys.io.confirm('Ready?')", "execute_mode": "inline"}
                if route == "default":
                    u["aisop"]["main"]["start"]["error"] = "gate"
                    u["aisop"]["main"]["gate"] = {"next": ["end_node"]}
                    u["functions"]["start"]["on_error"] = {"default": "end_node"}
                else:
                    d[0]["content"]["flow_format"] = "mermaid"
                    edge = "-->" if route == "end" else "-.->"
                    u["aisop"]["main"] = f"graph TD\n  start((Done)) {edge} gate[G]\n  gate --> end_node((End))"
                self.save(d)
                self.assertEqual("AISP_E_M4_UNREACHABLE" in self.codes(), route != "end_error")
                self.assertEqual(validator.validate_skill(self.skill)["conformant"], route == "end_error")

    def test_binding_uses_default_language_receiver_policy(self):
        u = self.doc[1]["content"]
        u["aisp_contract"]["non_negotiable"][0]["enforced_by"] = "start.step1:sys.io.confirm"
        for call in ("sys.io.confirm('Continue?') -> reply.choice", "sys.io.confirm(\n'Continue?'\n)"):
            with self.subTest(call=call):
                u["functions"]["start"]["step1"] = call
                self.save(self.doc)
                report = validator.validate_skill(self.skill)
                self.assertTrue(report["conformant"], report["results"])

    def test_resource_call_must_be_the_step_operation(self):
        quoted = """sys.io.print("sys.io.write('data/x', 1)")"""
        self.assertEqual(validator._extract_call_paths(quoted, "sys.io.write"), [])
        self.assertEqual(validator._extract_sys_run_scripts("sys.run.timeout('python x.py', 30)"), ["x.py"])
