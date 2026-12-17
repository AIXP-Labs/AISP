"""
AISOP Runtime — AI Standard Operating Protocol V1.0.0

Loads .aisop.json files, validates structure, and provides utilities
for working with AISOP flow definitions.

AISOP uses Mermaid for flow graph definition:
  - name[text]    → process node (rectangle)
  - name{text}    → decision node (diamond)
  - name((text))  → end node (circle)
  - name[aisop.x] → delegate node (calls sub-task x)
  - -->            → normal edge (next)
  - -->|label|     → branch edge (conditional)
  - -.->           → error edge

Zero dependencies beyond Python stdlib.
"""

import json
import math
import re
from pathlib import Path


# ── Mermaid Parser ─────────────────────────────────────────

IDENTIFIER = re.compile(r"[A-Za-z_][A-Za-z0-9_]*\Z")
STEP_KEY = re.compile(r"step[1-9][0-9]*\Z")
CALL = re.compile(r"RUN aisop\.([A-Za-z_][A-Za-z0-9_]*)(?:[ \t]+->[ \t]*([A-Za-z_][A-Za-z0-9_]*))?\Z")
_WS = "\u0009\u000a\u000b\u000c\u000d\u0020\u00a0\u1680\u2000\u2001\u2002\u2003\u2004\u2005\u2006\u2007\u2008\u2009\u200a\u2028\u2029\u202f\u205f\u3000"
_BAD_WS = "\u001c\u001d\u001e\u001f\u0085\ufeff"
_WS_CLASS = "[" + re.escape(_WS) + "]"
RESERVED_KEYS = frozenset((
    "join", "map", "on_error", "retry_policy", "context_filter",
    "output_mapping", "constraints", "execute_mode",
))


def parse_call(step):
    """Recognize one whole RUN step; this does not execute it."""
    if not isinstance(step, str):
        return None
    match = CALL.fullmatch(step.strip(_WS))
    return {"target": match[1], "store": match[2]} if match else None


def _unquote(text):
    if len(text) >= 2 and text[0] == text[-1] and text[0] in ("'", '"'):
        return text[1:-1]
    return text


def _label_end(text, start, closing):
    """Find a delimiter without interpreting ordinary label punctuation."""
    pos = start
    while pos < len(text) and text[pos] in _WS:
        pos += 1
    if pos < len(text) and text[pos] in ("'", '"'):
        quote, escaped = text[pos], False
        pos += 1
        while pos < len(text):
            char = text[pos]
            if escaped:
                escaped = False
            elif char == "\\":
                escaped = True
            elif char == quote:
                pos += 1
                while pos < len(text) and text[pos] in _WS:
                    pos += 1
                if text.startswith(closing, pos):
                    return pos
                raise ValueError("Text after quoted label")
            pos += 1
        raise ValueError("Unclosed quoted label")
    stack, pos = [], start
    while pos < len(text):
        if not stack and text.startswith(closing, pos):
            return pos
        char = text[pos]
        if char in "[{(":
            stack.append(char)
        elif char in "]})":
            if not stack or "[{("["]})".index(char)] != stack.pop():
                raise ValueError("Unbalanced node shape")
        pos += 1
    raise ValueError("Unclosed label")


def _outside(text):
    """Yield connection positions; label protection does not trim its value."""
    pos = 0
    while pos < len(text):
        char = text[pos]
        if char in "[{(":
            left = "((" if text.startswith("((", pos) else char
            closing = {"[": "]", "{": "}", "(": ")", "((": "))"}[left]
            pos = _label_end(text, pos + len(left), closing) + len(closing)
            continue
        if text.startswith("-- ", pos):
            yield from range(pos, pos + 3)
            end = _label_end(text, pos + 3, "-->")
            yield from range(end, end + 3)
            pos = end + 3
            continue
        if text.startswith("-->", pos):
            yield from range(pos, pos + 3)
            pos += 3
            cursor = pos
            while cursor < len(text) and text[cursor] in " \t":
                cursor += 1
            if cursor < len(text) and text[cursor] == "|":
                yield from range(pos, cursor + 1)
                end = _label_end(text, cursor + 1, "|")
                yield end
                pos = end + 1
            continue
        if char in "]})":
            raise ValueError("Unbalanced node shape")
        yield pos
        pos += 1


def _bad_call(step):
    # Candidate recognition only; never use this normalization to execute a step.
    candidate = step.strip(_WS + _BAD_WS)
    gap = "[" + re.escape(_WS + _BAD_WS) + "]"
    if (candidate.startswith("RUN ")
            or re.match(r"^RUN" + gap + r"+aisop\.", candidate)
            or re.match(r"^aisop" + _WS_CLASS + r"*\[", candidate)):
        return True
    pos = 0
    while pos < len(step):
        boundary = pos == 0 or step[pos - 1] not in "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_"
        back = pos - 1
        while back >= 0 and step[back] == "\\":
            back -= 1
        if step[pos] in ("'", '"') and boundary and (pos - back - 1) % 2 == 0:
            quote, end, escaped = step[pos], pos + 1, False
            while end < len(step):
                if escaped:
                    escaped = False
                elif step[end] == "\\":
                    escaped = True
                elif step[end] == quote:
                    break
                end += 1
            if end < len(step):
                pos = end + 1
                continue
        if boundary and step.startswith("RUN aisop.", pos):
            return True
        pos += 1
    return False


def _endpoints(text):
    cuts = [i for i in _outside(text) if text[i] == "&"]
    parts, start = [], 0
    for end in cuts + [len(text)]:
        raw = text[start:end].strip(_WS)
        match = re.fullmatch(r"([^" + re.escape(_WS) + r"\[\]{}()&|]+)(.*)", raw)
        if not match:
            raise ValueError("Unsupported endpoint")
        name, tail = match.groups()
        label, kind, raw_label = None, None, None
        if tail:
            shapes = (("((", "))", "end"), ("[", "]", "process"), ("{", "}", "decision"))
            for left, right, candidate in shapes:
                if tail.startswith(left):
                    closing = _label_end(tail, len(left), right)
                    if closing + len(right) != len(tail):
                        raise ValueError("Unsupported node shape")
                    raw_label = tail[len(left):closing]
                    label, kind = _unquote(raw_label), candidate
                    break
            if label is None:
                raise ValueError("Unsupported node shape")
            if kind == "process" and re.fullmatch(r"aisop\.[A-Za-z_][A-Za-z0-9_]*", label):
                kind = "delegate"
        parts.append((name, label, kind, raw_label))
        start = end + 1
    return parts


def _mermaid_line(line):
    outside = set(_outside(line))
    segments, edges, start, pos = [], [], 0, 0
    while pos < len(line):
        if pos not in outside:
            pos += 1
            continue
        error, label, end = False, None, None
        if line.startswith("-.->", pos):
            error, end = True, pos + 4
        elif line.startswith("-->", pos):
            end = pos + 3
            cursor = end
            while cursor < len(line) and line[cursor] in " \t":
                cursor += 1
            if cursor < len(line) and line[cursor] == "|":
                closing = next((i for i in range(cursor + 1, len(line))
                                if i in outside and line[i] == "|"), None)
                if closing is None:
                    raise ValueError("Unclosed edge label")
                label, end = _unquote(line[cursor + 1:closing].strip(_WS)), closing + 1
        elif line.startswith("-- ", pos):
            closing = next((i for i in range(pos + 3, len(line))
                            if i in outside and line.startswith("-->", i)), None)
            if closing is None:
                raise ValueError("Unclosed long edge")
            label, end = _unquote(line[pos + 3:closing].strip(_WS)), closing + 3
        if end is None:
            pos += 1
            continue
        segments.append(_endpoints(line[start:pos]))
        edges.append((error, label))
        start, pos = end, end
    segments.append(_endpoints(line[start:]))
    return segments, edges


def _parse_mermaid(text, route_conflicts=None):
    nodes, types, labels, label_occurrences, lines, partial = {}, {}, {}, {}, {}, []
    first_targets = {} if route_conflicts is not None else None
    next_targets = {}
    first_statement = True
    for number, raw in enumerate(re.split(r"\r\n|\n|\r", text), 1):
        line = raw.strip(_WS)
        if not line or line.startswith("%%"):
            continue
        bare_header = first_statement and line in ("graph", "flowchart", "graph;", "flowchart;")
        first_statement = False
        if bare_header or re.fullmatch(r"(?:graph|flowchart)" + _WS_CLASS + r"+(?:TD|TB|BT|LR|RL);?", line):
            continue
        try:
            segments, edges = _mermaid_line(line)
        except ValueError:
            partial.append(number)
            continue
        for group in segments:
            for name, label, kind, raw_label in group:
                nodes.setdefault(name, {})
                lines.setdefault(name, number)
                if label is not None:
                    types[name], labels[name] = kind, label
                    label_occurrences.setdefault(name, []).append((number, label, kind, raw_label))
                    if kind == "delegate":
                        nodes[name]["delegate_to"] = label[6:]
        for i, (error, label) in enumerate(edges):
            for source, _, _, _ in segments[i]:
                for target, _, _, _ in segments[i + 1]:
                    node = nodes[source]
                    if first_targets is not None and (error or label is not None):
                        slot = (source, label)
                        first = first_targets.setdefault(slot, target)
                        if first is not None and first != target:
                            route_conflicts.append((number, source, label))
                            # None marks a slot whose first conflict is already recorded.
                            first_targets[slot] = None
                    if error:
                        node["error"] = target
                    elif label is not None:
                        node.setdefault("branches", {})[label] = target
                    else:
                        next_nodes = node.setdefault("next", [])
                        # Keep short lists cheap; index longer lists once per source.
                        if len(next_nodes) < 8:
                            if target in next_nodes:
                                continue
                        else:
                            targets = next_targets.get(source)
                            if targets is None:
                                targets = next_targets[source] = set(next_nodes)
                            if target in targets:
                                continue
                            targets.add(target)
                        next_nodes.append(target)
    return {"nodes": nodes, "node_types": types, "node_labels": labels}, lines, partial, label_occurrences


def parse_mermaid(mermaid_str: str) -> dict:
    """Parse the supported Mermaid subset; check() reports unsupported lines."""
    return _parse_mermaid(mermaid_str)[0]


def infer_node_type(node: dict) -> str:
    """Delegate takes precedence over its return-time conditional branches."""
    if not node:
        return "end"
    if "delegate_to" in node:
        return "delegate"
    if "branches" in node:
        return "decision"
    if "wait_for" in node:
        return "join"
    if "next" in node:
        return "fork" if len(node["next"]) > 1 else "process"
    return "end"


def _pointer(value):
    return _unicode_scalar(str(value), "_AISOP_LOCATION_UNICODE").replace("~", "~0").replace("/", "~1")


def list_graphs(data):
    """List graph declarations in input member order without executing them."""
    graphs = data[1]["content"]["aisop"]
    return [{"name": name, "format": "mermaid" if isinstance(body, str) else "jsonflow"}
            for name, body in graphs.items()]


def check(data, resolver=None, standalone=False, *, strict_sys_calls=False):
    """Check visited structure, optionally requiring strict SYS step admission syntax."""
    try:
        issues = _check_structure(data, resolver, standalone, strict_sys_calls is True)
        return sorted(issues, key=lambda x: (x["location"].encode("utf-8"), x["code"], x["severity"]))
    except ValueError as error:
        if getattr(error, "code", None) != "_AISOP_LOCATION_UNICODE":
            raise
        return [{"severity": "ERROR", "code": "AISOP_E_SUBGRAPH_SHAPE",
                 "location": "/", "message": "Invalid Unicode in diagnostic key"}]


def _check_structure(data, resolver, standalone, strict_sys_calls):
    """Check structure and local calls only; never load or execute a target."""
    issues = []
    node_config_warnings = []

    def issue(suffix, location, message, warning=False):
        severity = "WARNING" if warning else "ERROR"
        prefix = "AISOP_W_SUBGRAPH_" if warning else "AISOP_E_SUBGRAPH_"
        issues.append({"severity": severity, "code": prefix + suffix,
                       "location": location, "message": message})

    def shape(location, message):
        issue("SHAPE", location, message)

    if not isinstance(data, list) or len(data) != 2 or not all(isinstance(x, dict) for x in data):
        shape("/", "Expected exactly two message objects")
        return issues
    for i, role in enumerate(("system", "user")):
        if data[i].get("role") != role or not isinstance(data[i].get("content"), dict):
            shape("/" + role, "Expected role and object content")
    if issues:
        return issues
    meta, user = data[0]["content"], data[1]["content"]
    for key in ("protocol", "axiom_0", "id", "name", "version", "flow_format"):
        if not isinstance(meta.get(key), str):
            shape("/system/content/" + key, "Required string field")
    if meta.get("axiom_0") != "Human_Sovereignty_and_Wellbeing":
        shape("/system/content/axiom_0", "Invalid foundation value")
    if meta.get("flow_format") not in ("mermaid", "jsonflow", "hybrid"):
        issue("FORMAT", "/system/content/flow_format", "Required graph format")
    if issubclass(type(meta), dict):
        for field, value in dict.items(meta):
            if type(field) is str and field == "loading_mode" and not issubclass(type(value), str):
                shape("/system/content/loading_mode", "Expected string field")
    if "params" in meta:
        if not isinstance(meta["params"], dict):
            issue("PARAMS", "/system/content/params", "Expected simple parameter type declarations")
        else:
            for name, value in meta["params"].items():
                if (not isinstance(name, str) or not IDENTIFIER.fullmatch(name)
                        or name in ("null", "true", "false")
                        or not isinstance(value, str)
                        or value not in ("string", "number", "boolean", "array", "object", "null")):
                    issue("PARAMS", "/system/content/params/" + _pointer(name), "Invalid parameter name or type")
    instruction = user.get("instruction")
    if not isinstance(instruction, str):
        shape("/user/content/instruction", "Required string field")
    elif str.strip(instruction, _WS) != "RUN aisop.main":
        shape("/user/content/instruction", "Expected RUN aisop.main as the top-level instruction")
    graphs, functions = user.get("aisop"), user.get("functions")
    if not isinstance(graphs, dict) or "main" not in graphs:
        shape("/user/content/aisop", "Expected graph object containing main")
    if not isinstance(functions, dict):
        shape("/user/content/functions", "Expected function object")
    if not isinstance(graphs, dict) or "main" not in graphs or not isinstance(functions, dict):
        return issues

    # Check lexical validity before collecting potential call references.
    steps, iterators = {}, {}
    for name, function in functions.items():
        loc = "/user/content/functions/" + _pointer(name)
        if not IDENTIFIER.fullmatch(name):
            issue("NAME", loc, "Invalid function name")
        if not isinstance(function, dict):
            shape(loc, "Expected function object")
            continue
        steps[name] = []
        valid_steps = []
        for key, value in function.items():
            if key in RESERVED_KEYS:
                if key in ("join", "map", "on_error") and not isinstance(value, dict):
                    shape(loc + "/" + key, "Expected configuration object")
                elif key in ("retry_policy", "context_filter") and not issubclass(type(value), dict):
                    shape(loc + "/" + key, "Expected configuration object")
                elif key == "output_mapping" and not issubclass(type(value), str):
                    shape(loc + "/" + key, "Expected string key")
                elif key == "constraints" and not issubclass(type(value), (str, list)):
                    shape(loc + "/" + key, "Expected string or array")
                elif key in ("join", "context_filter") and issubclass(type(value), dict):
                    for member, member_value in dict.items(value):
                        if type(member) is not str:
                            continue
                        if key == "join" and member == "merge_strategy":
                            valid = issubclass(type(member_value), str)
                        elif key == "join" and member == "timeout_seconds":
                            value_type = type(member_value)
                            valid = issubclass(value_type, (int, float)) and value_type is not bool
                        elif key == "context_filter" and member in ("include", "exclude"):
                            valid = issubclass(type(member_value), list) and all(
                                issubclass(type(item), str) for item in list.__iter__(member_value)
                            )
                        else:
                            continue
                        if not valid:
                            shape(loc + "/" + key + "/" + member, "Expected listed member type")
                elif key == "map":
                    iterator = value.get("iterator")
                    iterator_location = loc + "/map/iterator"
                    if not isinstance(iterator, str) or not IDENTIFIER.fullmatch(iterator):
                        shape(iterator_location, "Expected iterator function name")
                    else:
                        iterator = str.__str__(iterator)
                        if iterator not in functions:
                            shape(iterator_location, "Iterator function is not declared")
                        else:
                            iterators[name] = iterator
                    items_path = next(
                        (member for member_name, member in dict.items(value)
                         if type(member_name) is str and member_name == "items_path"),
                        None,
                    )
                    if not issubclass(type(items_path), str):
                        shape(loc + "/map/items_path", "Expected items_path string")
                if key in ("map", "retry_policy") and issubclass(type(value), dict):
                    declared = (
                        {"concurrency": (int, float), "max_items": (int, float), "on_item_error": str}
                        if key == "map" else
                        {"max_attempts": (int, float), "backoff_factor": (int, float),
                         "correction_prompt": str, "jitter": bool}
                    )
                    members = {name: item for name, item in dict.items(value)
                               if type(name) is str and name in declared}
                    for member, expected in declared.items():
                        if member in members or member == "max_attempts":
                            value_type = type(members.get(member))
                            if not issubclass(value_type, expected) or (expected == (int, float) and value_type is bool):
                                shape(loc + "/" + key + "/" + member, "Expected listed member type")
                            elif key == "map" and member == "concurrency":
                                compare = int.__gt__ if issubclass(value_type, int) else float.__gt__
                                if compare(members[member], 10):
                                    shape(loc + "/map/concurrency", "Expected concurrency not greater than 10")
                if key == "context_filter" and issubclass(type(value), dict):
                    filter_keys = {member for member in dict.keys(value) if type(member) is str}
                    if {"include", "exclude"} <= filter_keys:
                        shape(loc + "/context_filter", "context_filter cannot contain both include and exclude")
                if key == "execute_mode" and value not in ("inline", "agent"):
                    issue("EXECUTE_MODE", loc + "/" + key, "Expected inline or agent")
                continue
            if not STEP_KEY.fullmatch(key):
                issue("FUNCTION_KEY", loc + "/" + _pointer(key), "Expected stepN or a reserved function key")
                continue
            if not isinstance(value, str) or not value.strip(_WS):
                issue("STEP_VALUE", loc + "/" + key, "Expected a nonempty string step")
                continue
            valid_steps.append((key, value))
        for key, value in sorted(valid_steps, key=lambda item: (len(item[0][4:]), item[0][4:])):
            call = parse_call(value)
            if call:
                steps[name].append((key, call))
                continue
            step_location = loc + "/" + _pointer(key)
            bad_run = _bad_call(value)
            timeout_slots = [] if strict_sys_calls else None
            unknown_name, bad_syntax = _sys_call_errors(value, strict_sys_calls, timeout_slots)
            if bad_run and not bad_syntax:
                issue("CALL_SYNTAX", step_location, "Expected one whole RUN step")
            if unknown_name:
                issues.append({"severity": "ERROR", "code": "AISOP_E_SYS_CALL_UNKNOWN",
                               "location": step_location, "message": "Unknown AISOP system call name"})
            if bad_syntax:
                issue("CALL_SYNTAX", step_location, "Expected one whole sys call with valid syntax")
            elif not bad_run and timeout_slots:
                timeout_error = _confirm_timeout_value_error(timeout_slots)
                if timeout_error:
                    issues.append({"severity": "ERROR", "code": "AISOP_E_SYS_CONFIRM_TIMEOUT_VALUE",
                                   "location": step_location, "message": timeout_error})

    details, partial_any, reuse = {}, False, {}
    for graph, body in graphs.items():
        loc = "/user/content/aisop/" + _pointer(graph)
        if not IDENTIFIER.fullmatch(graph):
            issue("NAME", loc, "Invalid graph name")
        actual = "mermaid" if isinstance(body, str) else "jsonflow"
        if not isinstance(body, (str, dict)):
            shape(loc, "Expected Mermaid string or JSON flow object")
            details[graph] = None
            continue
        if meta.get("flow_format") in ("mermaid", "jsonflow") and actual != meta["flow_format"]:
            issue("FORMAT", loc, "Graph does not match flow_format")
        if isinstance(body, str):
            route_conflicts = []
            parsed, source_lines, partial, label_occurrences = _parse_mermaid(body, route_conflicts)
            nodes, types = parsed["nodes"], parsed["node_types"]
            for line in partial:
                issue("PARSE_PARTIAL", loc + "/line/" + str(line), "Unsupported Mermaid line", True)
            partial_any = partial_any or bool(partial)
            for line, source, label in route_conflicts:
                route = "/error" if label is None else "/branches/" + _pointer(label)
                issue("ROUTE_CONFLICT", loc + "/line/" + str(line) + "/node/" + _pointer(source) + route,
                      "Mermaid route has multiple targets")
        else:
            nodes, types, source_lines, partial, label_occurrences = body, {}, {}, [], {}
        if not nodes:
            shape(loc, "Graph has no supported nodes")
            details[graph] = None
            continue
        details[graph] = (nodes, loc, source_lines, bool(partial))
        entry = next(iter(nodes))
        entry_known = not partial or (source_lines and min(partial) > source_lines[entry])
        incoming = {name: set() for name in nodes}
        for name, node in nodes.items():
            nl = loc + ("/line/" + str(source_lines[name]) + "/node" if isinstance(body, str) else "") + "/" + _pointer(name)
            if not IDENTIFIER.fullmatch(name):
                issue("NAME", nl, "Invalid node name")
            if not isinstance(node, dict):
                shape(nl, "Expected node object")
                continue
            if actual == "jsonflow" and "execute_mode" in node:
                issue("NODE_EXECUTE_MODE", nl + "/execute_mode", "execute_mode belongs in the function definition", True)
            if actual == "jsonflow":
                for key in dict.keys(node):
                    if type(key) is str and key != "execute_mode" and key in RESERVED_KEYS:
                        node_config_warnings.append((nl + "/" + key, key))
            first_role = None
            warned_role = False
            for label_line, label, kind, raw_label in label_occurrences.get(name, ()):
                label_loc = loc + "/line/" + str(label_line) + "/node/" + _pointer(name)
                if label.startswith("RUN "):
                    issue("CALL_SYNTAX", label_loc, "RUN belongs in a function step, not a node label")
                    continue
                if (kind == "process"
                        and _unquote(raw_label.strip(_WS + _BAD_WS)).strip(_WS + _BAD_WS).startswith("aisop.")):
                    issue("CALL_SYNTAX", label_loc, "Delegate label requires exactly aisop.<name>")
                    continue
                role = (kind, label if kind == "delegate" else None)
                if first_role is None:
                    first_role = role
                elif not warned_role and role != first_role:
                    issue("ROLE_CONFLICT", label_loc, "Mermaid node declarations give different roles or delegate targets", True)
                    warned_role = True
            end = types.get(name) == "end" if isinstance(body, str) else not node
            end_known = (name in types or bool(node)) if isinstance(body, str) else (
                not node or any(key in node for key in ("next", "branches", "error", "delegate_to", "wait_for")))
            reuse.setdefault(name, []).append((name == entry if entry_known else None,
                                               end if end_known else None))
            targets = []
            for key in ("next", "wait_for"):
                if key in node:
                    if not isinstance(node[key], list):
                        shape(nl + "/" + key, "Expected target list")
                    else:
                        values = node[key]
                        first_target = len(targets)
                        targets.extend((v, nl + "/" + key + "/" + str(i), key == "next")
                                       for i, v in enumerate(values))
                        if actual == "jsonflow" and key == "next":
                            if first_target == len(targets) and list.__len__(values) == 0:
                                shape(nl + "/next", "Expected a nonempty next list")
                            seen_targets = set()
                            for index in range(first_target, len(targets)):
                                target, target_location, _ = targets[index]
                                if not isinstance(target, str) or not IDENTIFIER.fullmatch(target) or target not in nodes:
                                    continue
                                if target in seen_targets:
                                    shape(target_location, "Repeated next target")
                                    break
                                seen_targets.add(target)
            if "branches" in node:
                if not isinstance(node["branches"], dict):
                    shape(nl + "/branches", "Expected branch object")
                else:
                    targets.extend((v, nl + "/branches/" + _pointer(k), True)
                                   for k, v in node["branches"].items())
            if "error" in node:
                targets.append((node["error"], nl + "/error", False))
            function = functions.get(name, {})
            if isinstance(function, dict) and isinstance(function.get("on_error"), dict):
                targets.extend((v, nl + "/functions/on_error/" + _pointer(k), False)
                               for k, v in function["on_error"].items())
            for target, tl, normal in targets:
                if not isinstance(target, str):
                    shape(tl, "Expected target name")
                elif target not in nodes:
                    if not partial:
                        issue("LOCAL_EDGE", tl, "Target is not in the current graph")
                elif normal:
                    incoming[target].add(name)
        details[graph] += (incoming,)

    graph_nodes = {name for info in details.values() if info is not None for name in info[0]}
    for name, function in functions.items():
        if name in graph_nodes or not issubclass(type(function), dict):
            continue
        on_error = next((value for member, value in dict.items(function)
                         if type(member) is str and member == "on_error"), None)
        if not issubclass(type(on_error), dict):
            continue
        for error_type, target in dict.items(on_error):
            if type(error_type) is str and error_type in _DECLARED_ON_ERROR and not issubclass(type(target), str):
                shape("/user/content/functions/" + _pointer(name) + "/on_error/" + _pointer(error_type),
                      "Expected target name")

    edges = {name: set() for name in graphs}
    inbound = set()
    for graph, info in details.items():
        if info is None:
            continue
        nodes, loc, source_lines, partial, incoming = info
        for name, node in nodes.items():
            if not isinstance(node, dict):
                continue
            nl = loc + ("/line/" + str(source_lines[name]) + "/node" if source_lines else "") + "/" + _pointer(name)
            function = functions.get(name, {})
            if not isinstance(function, dict):
                continue
            delegate = node.get("delegate_to")
            if "delegate_to" in node and (not isinstance(delegate, str) or not IDENTIFIER.fullmatch(delegate)):
                issue("CALL_SYNTAX", nl + "/delegate_to", "Delegate requires a bare graph name")
                delegate = None
            join = "join" in function and len(incoming.get(name, ())) > 1
            mapped = "map" in function
            if delegate and (join or mapped) or join and mapped:
                issue("CONFLICT", nl, "Delegate, active join and map are mutually exclusive")
            if name in iterators and steps.get(iterators[name]):
                issue("PARSE_PARTIAL", nl, "Indirect map calls are not expanded", True)
                partial_any = True
            calls = [(key, call) for key, call in steps.get(name, ())]
            if delegate and not any(call["target"] == delegate for _, call in calls):
                calls.append(("delegate_to", {"target": delegate, "store": None}))
            for key, call in calls:
                cl = nl + ("/delegate_to" if key == "delegate_to" else "/functions/" + _pointer(key))
                target = call["target"]
                if target == "main":
                    issue("CALL_MAIN", cl, "main is only the top-level entry")
                elif target in graphs:
                    if details.get(target) is None:
                        issue("TARGET", cl, "Local target is invalid; no external fallback")
                    else:
                        edges[graph].add(target)
                        inbound.add(target)
                elif standalone:
                    issue("TARGET", cl, "Target missing in standalone program")
                elif resolver is None:
                    issue("RESOLVER", cl, "No consumer resolver; target not verified", True)
                else:
                    try:
                        found = resolver(target)
                        if type(found) is not bool:
                            issue("RESOLVER", cl, "Resolver must return a boolean")
                        elif not found:
                            issue("TARGET", cl, "Consumer reports target missing")
                    except Exception:
                        issue("RESOLVER", cl, "Consumer resolver raised an exception")

    # An edge belongs to a cycle iff its target can reach its source.
    for graph, targets in edges.items():
        for target in sorted(targets):
            pending, seen = [target], set()
            while pending:
                current = pending.pop()
                if current == graph:
                    issue("CYCLE", "/user/content/aisop/" + _pointer(graph) + "/calls/" + _pointer(target),
                          "Local subgraph call cycle")
                    break
                if current not in seen:
                    seen.add(current)
                    pending.extend(edges.get(current, ()))
    if not partial_any:
        for graph in graphs:
            if graph != "main" and graph not in inbound:
                issue("UNUSED", "/user/content/aisop/" + _pointer(graph), "No valid local incoming call", True)
    for name, roles in reuse.items():
        if len(roles) > 1 and not all(x[0] is True for x in roles) and not all(x[1] is True for x in roles):
            if all(x[0] is not None and x[1] is not None for x in roles):
                issue("NODE_REUSE", "/user/content/aisop/node_reuse/" + _pointer(name),
                      "Shared function has non-entry/non-end roles", True)
            else:
                issue("PARSE_PARTIAL", "/user/content/aisop/node_reuse/" + _pointer(name),
                      "Shared node roles cannot be established", True)
    if not issues:
        _warn_proven_bindings(meta, user, issue)
    # New placement warnings must not suppress the optional binding proof.
    for location, key in node_config_warnings:
        issue("NODE_RESERVED_KEY", location, f"{key} belongs in the function definition", True)
    return issues


def _warn_proven_bindings(meta, user, issue):
    """Prove missing bindings only in closed, directly declared JSON flow."""
    # Keep host-defined comparisons out of this optional proof pass.
    def plain_record(value):
        return type(value) is dict and all(type(key) is str for key in value)

    if not plain_record(meta) or not plain_record(user):
        return
    header_fields = {"protocol", "axiom_0", "id", "name", "version", "flow_format", "params"}
    instruction = user.get("instruction")
    if (type(instruction) is not str or instruction != "RUN aisop.main"
            or set(meta) - header_fields or set(user) != {"instruction", "aisop", "functions"}):
        return
    graphs, functions, params = user["aisop"], user["functions"], meta.get("params", {})
    if not all(plain_record(record) for record in (graphs, functions, params)):
        return
    main = graphs["main"]
    if len(graphs) != 1 or not plain_record(main):
        return

    pure_config = {"context_filter", "output_mapping", "execute_mode"}
    reserved_inputs = {"system_prompt", "user_input", "state", "params", "current_item", "null", "true", "false"}
    for name, node in main.items():
        # An end or plain normal route provides no node result by itself.
        if not plain_record(node) or (node and (
                set(node) != {"next"} or type(node["next"]) is not list or not node["next"])):
            continue
        function = functions.get(name, {})
        if not plain_record(function) or set(function) - pure_config:
            continue
        execute_mode = function.get("execute_mode", "inline")
        if type(execute_mode) is not str or execute_mode != "inline":
            continue
        mapping = function.get("output_mapping")
        if "output_mapping" in function and (type(mapping) is not str or not IDENTIFIER.fullmatch(mapping)):
            continue
        context_filter = function.get("context_filter", {})
        if not plain_record(context_filter) or len(context_filter) > 1:
            continue
        mode = next(iter(context_filter), None)
        names = context_filter[mode] if context_filter else []
        if context_filter and (mode not in ("include", "exclude") or type(names) is not list
                               or any(type(field) is not str or not IDENTIFIER.fullmatch(field)
                                      for field in names)):
            continue
        location = "/user/content/functions/" + _pointer(name)
        if mapping is not None:
            issue("OUTPUT_MAPPING", location + "/output_mapping",
                  "Configuration-only inline node has no explicit output to map", True)

        # A single terminal entry has no other invocation, predecessor or producer.
        # This diagnosis only describes the declared inputs of a fresh run.
        if len(main) != 1 or len(functions) != 1 or node:
            continue
        known = params.keys() | reserved_inputs
        for index, field in enumerate(names):
            if field not in known:
                issue("CONTEXT_FILTER", location + "/context_filter/" + mode + "/" + str(index),
                      "Filtered name has no declared input at the fresh main entry", True)


_MAX_NUMBER = 9007199254740991


def _reject(code):
    error = ValueError(code)
    error.code = code
    raise error


def _unicode_scalar(value, code):
    try:
        return value.encode("utf-16-le", "surrogatepass").decode("utf-16-le")
    except UnicodeError:
        _reject(code)


def _number_in_range(value):
    if type(value) is int:
        return abs(value) <= _MAX_NUMBER
    return math.isfinite(value) and abs(value) <= _MAX_NUMBER


def _fresh_json_tree(data):
    # Private entry: only a new standard-decoder tree, never caller objects.
    pending = [data]
    while pending:
        value = pending.pop()
        if isinstance(value, str):
            _unicode_scalar(value, "AISOP_E_JSON_INPUT")
        elif isinstance(value, dict):
            for key, child in value.items():
                _unicode_scalar(key, "AISOP_E_JSON_INPUT")
                pending.append(child)
        elif isinstance(value, list):
            pending.extend(value)
        elif type(value) in (int, float) and not _number_in_range(value):
            _reject("AISOP_E_JSON_INPUT")


def _unique_json_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            _reject("AISOP_E_JSON_INPUT")
        result[key] = value
    return result


def load(path: str, *, strict_sys_calls=False) -> list:
    """Load the original file and validate before returning it to the caller."""
    raw = Path(path).read_bytes()  # Keep native file IO errors outside input mapping.
    try:
        text = raw.decode("utf-8-sig")
        data = json.loads(text, object_pairs_hook=_unique_json_object,
                          parse_constant=lambda _: _reject("AISOP_E_JSON_INPUT"))
    except (UnicodeError, ValueError, OverflowError, RecursionError):
        _reject("AISOP_E_JSON_INPUT")
    _fresh_json_tree(data)
    validate(data, strict_sys_calls=strict_sys_calls)
    return data


def validate(data: list, *, strict_sys_calls=False) -> None:
    """Raise on the first error, including SYS syntax errors in strict mode."""
    diagnostics = check(data, strict_sys_calls=strict_sys_calls)
    errors = [item for item in diagnostics if item["severity"] == "ERROR"]
    if errors:
        raise ValueError(errors[0]["code"] + " at " + errors[0]["location"] + ": " + errors[0]["message"])


# ── Metadata ────────────────────────────────────────────────

def get_metadata(data: list) -> dict:
    """Extract program metadata from AISOP data."""
    return data[0]["content"]


def get_tasks(data: list) -> dict:
    """Extract all tasks (Mermaid flow strings) from AISOP data."""
    return data[1]["content"].get("aisop", {})


def get_functions(data: list) -> dict:
    """Extract all function definitions from AISOP data."""
    return data[1]["content"].get("functions", {})


# ── Flow Analysis ───────────────────────────────────────────

def _infer_json_flow_type(node: dict) -> str:
    """Infer node type from JSON flow structure."""
    if not node:
        return "end"
    if "delegate_to" in node:
        return "delegate"
    if "branches" in node:
        return "decision"
    if "wait_for" in node:
        return "join"
    if "next" in node:
        return "fork" if len(node["next"]) > 1 else "process"
    return "end"


def list_nodes(data: list, task: str = "main") -> list[dict]:
    """List all nodes in a task with their inferred type and connections."""
    tasks = get_tasks(data)
    task_body = tasks.get(task, "")
    if not task_body:
        return []

    # Mermaid format (string)
    if isinstance(task_body, str):
        parsed = parse_mermaid(task_body)
        nodes_dict = parsed["nodes"]
        shape_types = parsed["node_types"]

        result = []
        for name, node in nodes_dict.items():
            ntype = shape_types.get(name, infer_node_type(node))
            if "next" in node and len(node["next"]) > 1 and ntype == "process":
                ntype = "fork"

            info = {"name": name, "type": ntype}
            if "next" in node:
                info["next"] = node["next"]
            if "branches" in node:
                info["branches"] = node["branches"]
            if "delegate_to" in node:
                info["delegate_to"] = node["delegate_to"]
            if "error" in node:
                info["error"] = node["error"]
            result.append(info)
        return result

    # JSON flow format (dict)
    if isinstance(task_body, dict):
        result = []
        for name, node in task_body.items():
            info = {"name": name, "type": _infer_json_flow_type(node)}
            for key in ("next", "branches", "delegate_to", "error", "wait_for"):
                if key in node:
                    info[key] = node[key]
            result.append(info)
        return result

    return []


def render_flow(data: list, task: str = "main") -> str:
    """Return the flow diagram for a task (Mermaid string or JSON flow repr)."""
    tasks = get_tasks(data)
    task_body = tasks.get(task, "(empty)")
    if isinstance(task_body, str):
        return task_body
    if isinstance(task_body, dict):
        import json as _json
        return _json.dumps(task_body, indent=2, ensure_ascii=False)
    return "(empty)"


# ── sys.* System Call Parsing ───────────────────────────────

# Matches sys calls: sys.io.confirm('msg') -> var
# Groups: (1) full_name  (2) args_text  (3) store_var or None
# BEGIN GENERATED SYS NAME UCD
# Unicode 15.0.0. Regenerate with reference/generate_sys_name_unicode.py.
_SYS_NAME_UCD_RANGES = (
    (0x30, 0x39, 1), (0x41, 0x5A, 1), (0x61, 0x7A, 1),
    (0xAA, 0xAA, 1), (0xB5, 0xB5, 1), (0xBA, 0xBA, 1),
    (0xC0, 0xD6, 1), (0xD8, 0xF6, 1), (0xF8, 0x2C1, 1),
    (0x2C6, 0x2D1, 1), (0x2E0, 0x2E4, 1), (0x2EC, 0x2EC, 1),
    (0x2EE, 0x2EE, 1), (0x300, 0x36F, 2), (0x370, 0x374, 1),
    (0x376, 0x377, 1), (0x37A, 0x37D, 1), (0x37F, 0x37F, 1),
    (0x386, 0x386, 1), (0x388, 0x38A, 1), (0x38C, 0x38C, 1),
    (0x38E, 0x3A1, 1), (0x3A3, 0x3F5, 1), (0x3F7, 0x481, 1),
    (0x483, 0x487, 2), (0x48A, 0x52F, 1), (0x531, 0x556, 1),
    (0x559, 0x559, 1), (0x560, 0x588, 1), (0x591, 0x5BD, 2),
    (0x5BF, 0x5BF, 2), (0x5C1, 0x5C2, 2), (0x5C4, 0x5C5, 2),
    (0x5C7, 0x5C7, 2), (0x5D0, 0x5EA, 1), (0x5EF, 0x5F2, 1),
    (0x610, 0x61A, 2), (0x620, 0x64A, 1), (0x64B, 0x65F, 2),
    (0x660, 0x669, 1), (0x66E, 0x66F, 1), (0x670, 0x670, 2),
    (0x671, 0x6D3, 1), (0x6D5, 0x6D5, 1), (0x6D6, 0x6DC, 2),
    (0x6DF, 0x6E4, 2), (0x6E5, 0x6E6, 1), (0x6E7, 0x6E8, 2),
    (0x6EA, 0x6ED, 2), (0x6EE, 0x6FC, 1), (0x6FF, 0x6FF, 1),
    (0x710, 0x710, 1), (0x711, 0x711, 2), (0x712, 0x72F, 1),
    (0x730, 0x74A, 2), (0x74D, 0x7A5, 1), (0x7A6, 0x7B0, 2),
    (0x7B1, 0x7B1, 1), (0x7C0, 0x7EA, 1), (0x7EB, 0x7F3, 2),
    (0x7F4, 0x7F5, 1), (0x7FA, 0x7FA, 1), (0x7FD, 0x7FD, 2),
    (0x800, 0x815, 1), (0x816, 0x819, 2), (0x81A, 0x81A, 1),
    (0x81B, 0x823, 2), (0x824, 0x824, 1), (0x825, 0x827, 2),
    (0x828, 0x828, 1), (0x829, 0x82D, 2), (0x840, 0x858, 1),
    (0x859, 0x85B, 2), (0x860, 0x86A, 1), (0x870, 0x887, 1),
    (0x889, 0x88E, 1), (0x898, 0x89F, 2), (0x8A0, 0x8C9, 1),
    (0x8CA, 0x8E1, 2), (0x8E3, 0x903, 2), (0x904, 0x939, 1),
    (0x93A, 0x93C, 2), (0x93D, 0x93D, 1), (0x93E, 0x94F, 2),
    (0x950, 0x950, 1), (0x951, 0x957, 2), (0x958, 0x961, 1),
    (0x962, 0x963, 2), (0x966, 0x96F, 1), (0x971, 0x980, 1),
    (0x981, 0x983, 2), (0x985, 0x98C, 1), (0x98F, 0x990, 1),
    (0x993, 0x9A8, 1), (0x9AA, 0x9B0, 1), (0x9B2, 0x9B2, 1),
    (0x9B6, 0x9B9, 1), (0x9BC, 0x9BC, 2), (0x9BD, 0x9BD, 1),
    (0x9BE, 0x9C4, 2), (0x9C7, 0x9C8, 2), (0x9CB, 0x9CD, 2),
    (0x9CE, 0x9CE, 1), (0x9D7, 0x9D7, 2), (0x9DC, 0x9DD, 1),
    (0x9DF, 0x9E1, 1), (0x9E2, 0x9E3, 2), (0x9E6, 0x9F1, 1),
    (0x9FC, 0x9FC, 1), (0x9FE, 0x9FE, 2), (0xA01, 0xA03, 2),
    (0xA05, 0xA0A, 1), (0xA0F, 0xA10, 1), (0xA13, 0xA28, 1),
    (0xA2A, 0xA30, 1), (0xA32, 0xA33, 1), (0xA35, 0xA36, 1),
    (0xA38, 0xA39, 1), (0xA3C, 0xA3C, 2), (0xA3E, 0xA42, 2),
    (0xA47, 0xA48, 2), (0xA4B, 0xA4D, 2), (0xA51, 0xA51, 2),
    (0xA59, 0xA5C, 1), (0xA5E, 0xA5E, 1), (0xA66, 0xA6F, 1),
    (0xA70, 0xA71, 2), (0xA72, 0xA74, 1), (0xA75, 0xA75, 2),
    (0xA81, 0xA83, 2), (0xA85, 0xA8D, 1), (0xA8F, 0xA91, 1),
    (0xA93, 0xAA8, 1), (0xAAA, 0xAB0, 1), (0xAB2, 0xAB3, 1),
    (0xAB5, 0xAB9, 1), (0xABC, 0xABC, 2), (0xABD, 0xABD, 1),
    (0xABE, 0xAC5, 2), (0xAC7, 0xAC9, 2), (0xACB, 0xACD, 2),
    (0xAD0, 0xAD0, 1), (0xAE0, 0xAE1, 1), (0xAE2, 0xAE3, 2),
    (0xAE6, 0xAEF, 1), (0xAF9, 0xAF9, 1), (0xAFA, 0xAFF, 2),
    (0xB01, 0xB03, 2), (0xB05, 0xB0C, 1), (0xB0F, 0xB10, 1),
    (0xB13, 0xB28, 1), (0xB2A, 0xB30, 1), (0xB32, 0xB33, 1),
    (0xB35, 0xB39, 1), (0xB3C, 0xB3C, 2), (0xB3D, 0xB3D, 1),
    (0xB3E, 0xB44, 2), (0xB47, 0xB48, 2), (0xB4B, 0xB4D, 2),
    (0xB55, 0xB57, 2), (0xB5C, 0xB5D, 1), (0xB5F, 0xB61, 1),
    (0xB62, 0xB63, 2), (0xB66, 0xB6F, 1), (0xB71, 0xB71, 1),
    (0xB82, 0xB82, 2), (0xB83, 0xB83, 1), (0xB85, 0xB8A, 1),
    (0xB8E, 0xB90, 1), (0xB92, 0xB95, 1), (0xB99, 0xB9A, 1),
    (0xB9C, 0xB9C, 1), (0xB9E, 0xB9F, 1), (0xBA3, 0xBA4, 1),
    (0xBA8, 0xBAA, 1), (0xBAE, 0xBB9, 1), (0xBBE, 0xBC2, 2),
    (0xBC6, 0xBC8, 2), (0xBCA, 0xBCD, 2), (0xBD0, 0xBD0, 1),
    (0xBD7, 0xBD7, 2), (0xBE6, 0xBEF, 1), (0xC00, 0xC04, 2),
    (0xC05, 0xC0C, 1), (0xC0E, 0xC10, 1), (0xC12, 0xC28, 1),
    (0xC2A, 0xC39, 1), (0xC3C, 0xC3C, 2), (0xC3D, 0xC3D, 1),
    (0xC3E, 0xC44, 2), (0xC46, 0xC48, 2), (0xC4A, 0xC4D, 2),
    (0xC55, 0xC56, 2), (0xC58, 0xC5A, 1), (0xC5D, 0xC5D, 1),
    (0xC60, 0xC61, 1), (0xC62, 0xC63, 2), (0xC66, 0xC6F, 1),
    (0xC80, 0xC80, 1), (0xC81, 0xC83, 2), (0xC85, 0xC8C, 1),
    (0xC8E, 0xC90, 1), (0xC92, 0xCA8, 1), (0xCAA, 0xCB3, 1),
    (0xCB5, 0xCB9, 1), (0xCBC, 0xCBC, 2), (0xCBD, 0xCBD, 1),
    (0xCBE, 0xCC4, 2), (0xCC6, 0xCC8, 2), (0xCCA, 0xCCD, 2),
    (0xCD5, 0xCD6, 2), (0xCDD, 0xCDE, 1), (0xCE0, 0xCE1, 1),
    (0xCE2, 0xCE3, 2), (0xCE6, 0xCEF, 1), (0xCF1, 0xCF2, 1),
    (0xCF3, 0xCF3, 2), (0xD00, 0xD03, 2), (0xD04, 0xD0C, 1),
    (0xD0E, 0xD10, 1), (0xD12, 0xD3A, 1), (0xD3B, 0xD3C, 2),
    (0xD3D, 0xD3D, 1), (0xD3E, 0xD44, 2), (0xD46, 0xD48, 2),
    (0xD4A, 0xD4D, 2), (0xD4E, 0xD4E, 1), (0xD54, 0xD56, 1),
    (0xD57, 0xD57, 2), (0xD5F, 0xD61, 1), (0xD62, 0xD63, 2),
    (0xD66, 0xD6F, 1), (0xD7A, 0xD7F, 1), (0xD81, 0xD83, 2),
    (0xD85, 0xD96, 1), (0xD9A, 0xDB1, 1), (0xDB3, 0xDBB, 1),
    (0xDBD, 0xDBD, 1), (0xDC0, 0xDC6, 1), (0xDCA, 0xDCA, 2),
    (0xDCF, 0xDD4, 2), (0xDD6, 0xDD6, 2), (0xDD8, 0xDDF, 2),
    (0xDE6, 0xDEF, 1), (0xDF2, 0xDF3, 2), (0xE01, 0xE30, 1),
    (0xE31, 0xE31, 2), (0xE32, 0xE33, 1), (0xE34, 0xE3A, 2),
    (0xE40, 0xE46, 1), (0xE47, 0xE4E, 2), (0xE50, 0xE59, 1),
    (0xE81, 0xE82, 1), (0xE84, 0xE84, 1), (0xE86, 0xE8A, 1),
    (0xE8C, 0xEA3, 1), (0xEA5, 0xEA5, 1), (0xEA7, 0xEB0, 1),
    (0xEB1, 0xEB1, 2), (0xEB2, 0xEB3, 1), (0xEB4, 0xEBC, 2),
    (0xEBD, 0xEBD, 1), (0xEC0, 0xEC4, 1), (0xEC6, 0xEC6, 1),
    (0xEC8, 0xECE, 2), (0xED0, 0xED9, 1), (0xEDC, 0xEDF, 1),
    (0xF00, 0xF00, 1), (0xF18, 0xF19, 2), (0xF20, 0xF29, 1),
    (0xF35, 0xF35, 2), (0xF37, 0xF37, 2), (0xF39, 0xF39, 2),
    (0xF3E, 0xF3F, 2), (0xF40, 0xF47, 1), (0xF49, 0xF6C, 1),
    (0xF71, 0xF84, 2), (0xF86, 0xF87, 2), (0xF88, 0xF8C, 1),
    (0xF8D, 0xF97, 2), (0xF99, 0xFBC, 2), (0xFC6, 0xFC6, 2),
    (0x1000, 0x102A, 1), (0x102B, 0x103E, 2), (0x103F, 0x1049, 1),
    (0x1050, 0x1055, 1), (0x1056, 0x1059, 2), (0x105A, 0x105D, 1),
    (0x105E, 0x1060, 2), (0x1061, 0x1061, 1), (0x1062, 0x1064, 2),
    (0x1065, 0x1066, 1), (0x1067, 0x106D, 2), (0x106E, 0x1070, 1),
    (0x1071, 0x1074, 2), (0x1075, 0x1081, 1), (0x1082, 0x108D, 2),
    (0x108E, 0x108E, 1), (0x108F, 0x108F, 2), (0x1090, 0x1099, 1),
    (0x109A, 0x109D, 2), (0x10A0, 0x10C5, 1), (0x10C7, 0x10C7, 1),
    (0x10CD, 0x10CD, 1), (0x10D0, 0x10FA, 1), (0x10FC, 0x1248, 1),
    (0x124A, 0x124D, 1), (0x1250, 0x1256, 1), (0x1258, 0x1258, 1),
    (0x125A, 0x125D, 1), (0x1260, 0x1288, 1), (0x128A, 0x128D, 1),
    (0x1290, 0x12B0, 1), (0x12B2, 0x12B5, 1), (0x12B8, 0x12BE, 1),
    (0x12C0, 0x12C0, 1), (0x12C2, 0x12C5, 1), (0x12C8, 0x12D6, 1),
    (0x12D8, 0x1310, 1), (0x1312, 0x1315, 1), (0x1318, 0x135A, 1),
    (0x135D, 0x135F, 2), (0x1380, 0x138F, 1), (0x13A0, 0x13F5, 1),
    (0x13F8, 0x13FD, 1), (0x1401, 0x166C, 1), (0x166F, 0x167F, 1),
    (0x1681, 0x169A, 1), (0x16A0, 0x16EA, 1), (0x16F1, 0x16F8, 1),
    (0x1700, 0x1711, 1), (0x1712, 0x1715, 2), (0x171F, 0x1731, 1),
    (0x1732, 0x1734, 2), (0x1740, 0x1751, 1), (0x1752, 0x1753, 2),
    (0x1760, 0x176C, 1), (0x176E, 0x1770, 1), (0x1772, 0x1773, 2),
    (0x1780, 0x17B3, 1), (0x17B4, 0x17D3, 2), (0x17D7, 0x17D7, 1),
    (0x17DC, 0x17DC, 1), (0x17DD, 0x17DD, 2), (0x17E0, 0x17E9, 1),
    (0x180B, 0x180D, 2), (0x180F, 0x180F, 2), (0x1810, 0x1819, 1),
    (0x1820, 0x1878, 1), (0x1880, 0x1884, 1), (0x1885, 0x1886, 2),
    (0x1887, 0x18A8, 1), (0x18A9, 0x18A9, 2), (0x18AA, 0x18AA, 1),
    (0x18B0, 0x18F5, 1), (0x1900, 0x191E, 1), (0x1920, 0x192B, 2),
    (0x1930, 0x193B, 2), (0x1946, 0x196D, 1), (0x1970, 0x1974, 1),
    (0x1980, 0x19AB, 1), (0x19B0, 0x19C9, 1), (0x19D0, 0x19D9, 1),
    (0x1A00, 0x1A16, 1), (0x1A17, 0x1A1B, 2), (0x1A20, 0x1A54, 1),
    (0x1A55, 0x1A5E, 2), (0x1A60, 0x1A7C, 2), (0x1A7F, 0x1A7F, 2),
    (0x1A80, 0x1A89, 1), (0x1A90, 0x1A99, 1), (0x1AA7, 0x1AA7, 1),
    (0x1AB0, 0x1ABD, 2), (0x1ABF, 0x1ACE, 2), (0x1B00, 0x1B04, 2),
    (0x1B05, 0x1B33, 1), (0x1B34, 0x1B44, 2), (0x1B45, 0x1B4C, 1),
    (0x1B50, 0x1B59, 1), (0x1B6B, 0x1B73, 2), (0x1B80, 0x1B82, 2),
    (0x1B83, 0x1BA0, 1), (0x1BA1, 0x1BAD, 2), (0x1BAE, 0x1BE5, 1),
    (0x1BE6, 0x1BF3, 2), (0x1C00, 0x1C23, 1), (0x1C24, 0x1C37, 2),
    (0x1C40, 0x1C49, 1), (0x1C4D, 0x1C7D, 1), (0x1C80, 0x1C88, 1),
    (0x1C90, 0x1CBA, 1), (0x1CBD, 0x1CBF, 1), (0x1CD0, 0x1CD2, 2),
    (0x1CD4, 0x1CE8, 2), (0x1CE9, 0x1CEC, 1), (0x1CED, 0x1CED, 2),
    (0x1CEE, 0x1CF3, 1), (0x1CF4, 0x1CF4, 2), (0x1CF5, 0x1CF6, 1),
    (0x1CF7, 0x1CF9, 2), (0x1CFA, 0x1CFA, 1), (0x1D00, 0x1DBF, 1),
    (0x1DC0, 0x1DFF, 2), (0x1E00, 0x1F15, 1), (0x1F18, 0x1F1D, 1),
    (0x1F20, 0x1F45, 1), (0x1F48, 0x1F4D, 1), (0x1F50, 0x1F57, 1),
    (0x1F59, 0x1F59, 1), (0x1F5B, 0x1F5B, 1), (0x1F5D, 0x1F5D, 1),
    (0x1F5F, 0x1F7D, 1), (0x1F80, 0x1FB4, 1), (0x1FB6, 0x1FBC, 1),
    (0x1FBE, 0x1FBE, 1), (0x1FC2, 0x1FC4, 1), (0x1FC6, 0x1FCC, 1),
    (0x1FD0, 0x1FD3, 1), (0x1FD6, 0x1FDB, 1), (0x1FE0, 0x1FEC, 1),
    (0x1FF2, 0x1FF4, 1), (0x1FF6, 0x1FFC, 1), (0x2071, 0x2071, 1),
    (0x207F, 0x207F, 1), (0x2090, 0x209C, 1), (0x20D0, 0x20DC, 2),
    (0x20E1, 0x20E1, 2), (0x20E5, 0x20F0, 2), (0x2102, 0x2102, 1),
    (0x2107, 0x2107, 1), (0x210A, 0x2113, 1), (0x2115, 0x2115, 1),
    (0x2119, 0x211D, 1), (0x2124, 0x2124, 1), (0x2126, 0x2126, 1),
    (0x2128, 0x2128, 1), (0x212A, 0x212D, 1), (0x212F, 0x2139, 1),
    (0x213C, 0x213F, 1), (0x2145, 0x2149, 1), (0x214E, 0x214E, 1),
    (0x2183, 0x2184, 1), (0x2C00, 0x2CE4, 1), (0x2CEB, 0x2CEE, 1),
    (0x2CEF, 0x2CF1, 2), (0x2CF2, 0x2CF3, 1), (0x2D00, 0x2D25, 1),
    (0x2D27, 0x2D27, 1), (0x2D2D, 0x2D2D, 1), (0x2D30, 0x2D67, 1),
    (0x2D6F, 0x2D6F, 1), (0x2D7F, 0x2D7F, 2), (0x2D80, 0x2D96, 1),
    (0x2DA0, 0x2DA6, 1), (0x2DA8, 0x2DAE, 1), (0x2DB0, 0x2DB6, 1),
    (0x2DB8, 0x2DBE, 1), (0x2DC0, 0x2DC6, 1), (0x2DC8, 0x2DCE, 1),
    (0x2DD0, 0x2DD6, 1), (0x2DD8, 0x2DDE, 1), (0x2DE0, 0x2DFF, 2),
    (0x2E2F, 0x2E2F, 1), (0x3005, 0x3006, 1), (0x302A, 0x302F, 2),
    (0x3031, 0x3035, 1), (0x303B, 0x303C, 1), (0x3041, 0x3096, 1),
    (0x3099, 0x309A, 2), (0x309D, 0x309F, 1), (0x30A1, 0x30FA, 1),
    (0x30FC, 0x30FF, 1), (0x3105, 0x312F, 1), (0x3131, 0x318E, 1),
    (0x31A0, 0x31BF, 1), (0x31F0, 0x31FF, 1), (0x3400, 0x4DBF, 1),
    (0x4E00, 0xA48C, 1), (0xA4D0, 0xA4FD, 1), (0xA500, 0xA60C, 1),
    (0xA610, 0xA62B, 1), (0xA640, 0xA66E, 1), (0xA66F, 0xA66F, 2),
    (0xA674, 0xA67D, 2), (0xA67F, 0xA69D, 1), (0xA69E, 0xA69F, 2),
    (0xA6A0, 0xA6E5, 1), (0xA6F0, 0xA6F1, 2), (0xA717, 0xA71F, 1),
    (0xA722, 0xA788, 1), (0xA78B, 0xA7CA, 1), (0xA7D0, 0xA7D1, 1),
    (0xA7D3, 0xA7D3, 1), (0xA7D5, 0xA7D9, 1), (0xA7F2, 0xA801, 1),
    (0xA802, 0xA802, 2), (0xA803, 0xA805, 1), (0xA806, 0xA806, 2),
    (0xA807, 0xA80A, 1), (0xA80B, 0xA80B, 2), (0xA80C, 0xA822, 1),
    (0xA823, 0xA827, 2), (0xA82C, 0xA82C, 2), (0xA840, 0xA873, 1),
    (0xA880, 0xA881, 2), (0xA882, 0xA8B3, 1), (0xA8B4, 0xA8C5, 2),
    (0xA8D0, 0xA8D9, 1), (0xA8E0, 0xA8F1, 2), (0xA8F2, 0xA8F7, 1),
    (0xA8FB, 0xA8FB, 1), (0xA8FD, 0xA8FE, 1), (0xA8FF, 0xA8FF, 2),
    (0xA900, 0xA925, 1), (0xA926, 0xA92D, 2), (0xA930, 0xA946, 1),
    (0xA947, 0xA953, 2), (0xA960, 0xA97C, 1), (0xA980, 0xA983, 2),
    (0xA984, 0xA9B2, 1), (0xA9B3, 0xA9C0, 2), (0xA9CF, 0xA9D9, 1),
    (0xA9E0, 0xA9E4, 1), (0xA9E5, 0xA9E5, 2), (0xA9E6, 0xA9FE, 1),
    (0xAA00, 0xAA28, 1), (0xAA29, 0xAA36, 2), (0xAA40, 0xAA42, 1),
    (0xAA43, 0xAA43, 2), (0xAA44, 0xAA4B, 1), (0xAA4C, 0xAA4D, 2),
    (0xAA50, 0xAA59, 1), (0xAA60, 0xAA76, 1), (0xAA7A, 0xAA7A, 1),
    (0xAA7B, 0xAA7D, 2), (0xAA7E, 0xAAAF, 1), (0xAAB0, 0xAAB0, 2),
    (0xAAB1, 0xAAB1, 1), (0xAAB2, 0xAAB4, 2), (0xAAB5, 0xAAB6, 1),
    (0xAAB7, 0xAAB8, 2), (0xAAB9, 0xAABD, 1), (0xAABE, 0xAABF, 2),
    (0xAAC0, 0xAAC0, 1), (0xAAC1, 0xAAC1, 2), (0xAAC2, 0xAAC2, 1),
    (0xAADB, 0xAADD, 1), (0xAAE0, 0xAAEA, 1), (0xAAEB, 0xAAEF, 2),
    (0xAAF2, 0xAAF4, 1), (0xAAF5, 0xAAF6, 2), (0xAB01, 0xAB06, 1),
    (0xAB09, 0xAB0E, 1), (0xAB11, 0xAB16, 1), (0xAB20, 0xAB26, 1),
    (0xAB28, 0xAB2E, 1), (0xAB30, 0xAB5A, 1), (0xAB5C, 0xAB69, 1),
    (0xAB70, 0xABE2, 1), (0xABE3, 0xABEA, 2), (0xABEC, 0xABED, 2),
    (0xABF0, 0xABF9, 1), (0xAC00, 0xD7A3, 1), (0xD7B0, 0xD7C6, 1),
    (0xD7CB, 0xD7FB, 1), (0xF900, 0xFA6D, 1), (0xFA70, 0xFAD9, 1),
    (0xFB00, 0xFB06, 1), (0xFB13, 0xFB17, 1), (0xFB1D, 0xFB1D, 1),
    (0xFB1E, 0xFB1E, 2), (0xFB1F, 0xFB28, 1), (0xFB2A, 0xFB36, 1),
    (0xFB38, 0xFB3C, 1), (0xFB3E, 0xFB3E, 1), (0xFB40, 0xFB41, 1),
    (0xFB43, 0xFB44, 1), (0xFB46, 0xFBB1, 1), (0xFBD3, 0xFD3D, 1),
    (0xFD50, 0xFD8F, 1), (0xFD92, 0xFDC7, 1), (0xFDF0, 0xFDFB, 1),
    (0xFE00, 0xFE0F, 2), (0xFE20, 0xFE2F, 2), (0xFE70, 0xFE74, 1),
    (0xFE76, 0xFEFC, 1), (0xFF10, 0xFF19, 1), (0xFF21, 0xFF3A, 1),
    (0xFF41, 0xFF5A, 1), (0xFF66, 0xFFBE, 1), (0xFFC2, 0xFFC7, 1),
    (0xFFCA, 0xFFCF, 1), (0xFFD2, 0xFFD7, 1), (0xFFDA, 0xFFDC, 1),
    (0x10000, 0x1000B, 1), (0x1000D, 0x10026, 1), (0x10028, 0x1003A, 1),
    (0x1003C, 0x1003D, 1), (0x1003F, 0x1004D, 1), (0x10050, 0x1005D, 1),
    (0x10080, 0x100FA, 1), (0x101FD, 0x101FD, 2), (0x10280, 0x1029C, 1),
    (0x102A0, 0x102D0, 1), (0x102E0, 0x102E0, 2), (0x10300, 0x1031F, 1),
    (0x1032D, 0x10340, 1), (0x10342, 0x10349, 1), (0x10350, 0x10375, 1),
    (0x10376, 0x1037A, 2), (0x10380, 0x1039D, 1), (0x103A0, 0x103C3, 1),
    (0x103C8, 0x103CF, 1), (0x10400, 0x1049D, 1), (0x104A0, 0x104A9, 1),
    (0x104B0, 0x104D3, 1), (0x104D8, 0x104FB, 1), (0x10500, 0x10527, 1),
    (0x10530, 0x10563, 1), (0x10570, 0x1057A, 1), (0x1057C, 0x1058A, 1),
    (0x1058C, 0x10592, 1), (0x10594, 0x10595, 1), (0x10597, 0x105A1, 1),
    (0x105A3, 0x105B1, 1), (0x105B3, 0x105B9, 1), (0x105BB, 0x105BC, 1),
    (0x10600, 0x10736, 1), (0x10740, 0x10755, 1), (0x10760, 0x10767, 1),
    (0x10780, 0x10785, 1), (0x10787, 0x107B0, 1), (0x107B2, 0x107BA, 1),
    (0x10800, 0x10805, 1), (0x10808, 0x10808, 1), (0x1080A, 0x10835, 1),
    (0x10837, 0x10838, 1), (0x1083C, 0x1083C, 1), (0x1083F, 0x10855, 1),
    (0x10860, 0x10876, 1), (0x10880, 0x1089E, 1), (0x108E0, 0x108F2, 1),
    (0x108F4, 0x108F5, 1), (0x10900, 0x10915, 1), (0x10920, 0x10939, 1),
    (0x10980, 0x109B7, 1), (0x109BE, 0x109BF, 1), (0x10A00, 0x10A00, 1),
    (0x10A01, 0x10A03, 2), (0x10A05, 0x10A06, 2), (0x10A0C, 0x10A0F, 2),
    (0x10A10, 0x10A13, 1), (0x10A15, 0x10A17, 1), (0x10A19, 0x10A35, 1),
    (0x10A38, 0x10A3A, 2), (0x10A3F, 0x10A3F, 2), (0x10A60, 0x10A7C, 1),
    (0x10A80, 0x10A9C, 1), (0x10AC0, 0x10AC7, 1), (0x10AC9, 0x10AE4, 1),
    (0x10AE5, 0x10AE6, 2), (0x10B00, 0x10B35, 1), (0x10B40, 0x10B55, 1),
    (0x10B60, 0x10B72, 1), (0x10B80, 0x10B91, 1), (0x10C00, 0x10C48, 1),
    (0x10C80, 0x10CB2, 1), (0x10CC0, 0x10CF2, 1), (0x10D00, 0x10D23, 1),
    (0x10D24, 0x10D27, 2), (0x10D30, 0x10D39, 1), (0x10E80, 0x10EA9, 1),
    (0x10EAB, 0x10EAC, 2), (0x10EB0, 0x10EB1, 1), (0x10EFD, 0x10EFF, 2),
    (0x10F00, 0x10F1C, 1), (0x10F27, 0x10F27, 1), (0x10F30, 0x10F45, 1),
    (0x10F46, 0x10F50, 2), (0x10F70, 0x10F81, 1), (0x10F82, 0x10F85, 2),
    (0x10FB0, 0x10FC4, 1), (0x10FE0, 0x10FF6, 1), (0x11000, 0x11002, 2),
    (0x11003, 0x11037, 1), (0x11038, 0x11046, 2), (0x11066, 0x1106F, 1),
    (0x11070, 0x11070, 2), (0x11071, 0x11072, 1), (0x11073, 0x11074, 2),
    (0x11075, 0x11075, 1), (0x1107F, 0x11082, 2), (0x11083, 0x110AF, 1),
    (0x110B0, 0x110BA, 2), (0x110C2, 0x110C2, 2), (0x110D0, 0x110E8, 1),
    (0x110F0, 0x110F9, 1), (0x11100, 0x11102, 2), (0x11103, 0x11126, 1),
    (0x11127, 0x11134, 2), (0x11136, 0x1113F, 1), (0x11144, 0x11144, 1),
    (0x11145, 0x11146, 2), (0x11147, 0x11147, 1), (0x11150, 0x11172, 1),
    (0x11173, 0x11173, 2), (0x11176, 0x11176, 1), (0x11180, 0x11182, 2),
    (0x11183, 0x111B2, 1), (0x111B3, 0x111C0, 2), (0x111C1, 0x111C4, 1),
    (0x111C9, 0x111CC, 2), (0x111CE, 0x111CF, 2), (0x111D0, 0x111DA, 1),
    (0x111DC, 0x111DC, 1), (0x11200, 0x11211, 1), (0x11213, 0x1122B, 1),
    (0x1122C, 0x11237, 2), (0x1123E, 0x1123E, 2), (0x1123F, 0x11240, 1),
    (0x11241, 0x11241, 2), (0x11280, 0x11286, 1), (0x11288, 0x11288, 1),
    (0x1128A, 0x1128D, 1), (0x1128F, 0x1129D, 1), (0x1129F, 0x112A8, 1),
    (0x112B0, 0x112DE, 1), (0x112DF, 0x112EA, 2), (0x112F0, 0x112F9, 1),
    (0x11300, 0x11303, 2), (0x11305, 0x1130C, 1), (0x1130F, 0x11310, 1),
    (0x11313, 0x11328, 1), (0x1132A, 0x11330, 1), (0x11332, 0x11333, 1),
    (0x11335, 0x11339, 1), (0x1133B, 0x1133C, 2), (0x1133D, 0x1133D, 1),
    (0x1133E, 0x11344, 2), (0x11347, 0x11348, 2), (0x1134B, 0x1134D, 2),
    (0x11350, 0x11350, 1), (0x11357, 0x11357, 2), (0x1135D, 0x11361, 1),
    (0x11362, 0x11363, 2), (0x11366, 0x1136C, 2), (0x11370, 0x11374, 2),
    (0x11400, 0x11434, 1), (0x11435, 0x11446, 2), (0x11447, 0x1144A, 1),
    (0x11450, 0x11459, 1), (0x1145E, 0x1145E, 2), (0x1145F, 0x11461, 1),
    (0x11480, 0x114AF, 1), (0x114B0, 0x114C3, 2), (0x114C4, 0x114C5, 1),
    (0x114C7, 0x114C7, 1), (0x114D0, 0x114D9, 1), (0x11580, 0x115AE, 1),
    (0x115AF, 0x115B5, 2), (0x115B8, 0x115C0, 2), (0x115D8, 0x115DB, 1),
    (0x115DC, 0x115DD, 2), (0x11600, 0x1162F, 1), (0x11630, 0x11640, 2),
    (0x11644, 0x11644, 1), (0x11650, 0x11659, 1), (0x11680, 0x116AA, 1),
    (0x116AB, 0x116B7, 2), (0x116B8, 0x116B8, 1), (0x116C0, 0x116C9, 1),
    (0x11700, 0x1171A, 1), (0x1171D, 0x1172B, 2), (0x11730, 0x11739, 1),
    (0x11740, 0x11746, 1), (0x11800, 0x1182B, 1), (0x1182C, 0x1183A, 2),
    (0x118A0, 0x118E9, 1), (0x118FF, 0x11906, 1), (0x11909, 0x11909, 1),
    (0x1190C, 0x11913, 1), (0x11915, 0x11916, 1), (0x11918, 0x1192F, 1),
    (0x11930, 0x11935, 2), (0x11937, 0x11938, 2), (0x1193B, 0x1193E, 2),
    (0x1193F, 0x1193F, 1), (0x11940, 0x11940, 2), (0x11941, 0x11941, 1),
    (0x11942, 0x11943, 2), (0x11950, 0x11959, 1), (0x119A0, 0x119A7, 1),
    (0x119AA, 0x119D0, 1), (0x119D1, 0x119D7, 2), (0x119DA, 0x119E0, 2),
    (0x119E1, 0x119E1, 1), (0x119E3, 0x119E3, 1), (0x119E4, 0x119E4, 2),
    (0x11A00, 0x11A00, 1), (0x11A01, 0x11A0A, 2), (0x11A0B, 0x11A32, 1),
    (0x11A33, 0x11A39, 2), (0x11A3A, 0x11A3A, 1), (0x11A3B, 0x11A3E, 2),
    (0x11A47, 0x11A47, 2), (0x11A50, 0x11A50, 1), (0x11A51, 0x11A5B, 2),
    (0x11A5C, 0x11A89, 1), (0x11A8A, 0x11A99, 2), (0x11A9D, 0x11A9D, 1),
    (0x11AB0, 0x11AF8, 1), (0x11C00, 0x11C08, 1), (0x11C0A, 0x11C2E, 1),
    (0x11C2F, 0x11C36, 2), (0x11C38, 0x11C3F, 2), (0x11C40, 0x11C40, 1),
    (0x11C50, 0x11C59, 1), (0x11C72, 0x11C8F, 1), (0x11C92, 0x11CA7, 2),
    (0x11CA9, 0x11CB6, 2), (0x11D00, 0x11D06, 1), (0x11D08, 0x11D09, 1),
    (0x11D0B, 0x11D30, 1), (0x11D31, 0x11D36, 2), (0x11D3A, 0x11D3A, 2),
    (0x11D3C, 0x11D3D, 2), (0x11D3F, 0x11D45, 2), (0x11D46, 0x11D46, 1),
    (0x11D47, 0x11D47, 2), (0x11D50, 0x11D59, 1), (0x11D60, 0x11D65, 1),
    (0x11D67, 0x11D68, 1), (0x11D6A, 0x11D89, 1), (0x11D8A, 0x11D8E, 2),
    (0x11D90, 0x11D91, 2), (0x11D93, 0x11D97, 2), (0x11D98, 0x11D98, 1),
    (0x11DA0, 0x11DA9, 1), (0x11EE0, 0x11EF2, 1), (0x11EF3, 0x11EF6, 2),
    (0x11F00, 0x11F01, 2), (0x11F02, 0x11F02, 1), (0x11F03, 0x11F03, 2),
    (0x11F04, 0x11F10, 1), (0x11F12, 0x11F33, 1), (0x11F34, 0x11F3A, 2),
    (0x11F3E, 0x11F42, 2), (0x11F50, 0x11F59, 1), (0x11FB0, 0x11FB0, 1),
    (0x12000, 0x12399, 1), (0x12480, 0x12543, 1), (0x12F90, 0x12FF0, 1),
    (0x13000, 0x1342F, 1), (0x13440, 0x13440, 2), (0x13441, 0x13446, 1),
    (0x13447, 0x13455, 2), (0x14400, 0x14646, 1), (0x16800, 0x16A38, 1),
    (0x16A40, 0x16A5E, 1), (0x16A60, 0x16A69, 1), (0x16A70, 0x16ABE, 1),
    (0x16AC0, 0x16AC9, 1), (0x16AD0, 0x16AED, 1), (0x16AF0, 0x16AF4, 2),
    (0x16B00, 0x16B2F, 1), (0x16B30, 0x16B36, 2), (0x16B40, 0x16B43, 1),
    (0x16B50, 0x16B59, 1), (0x16B63, 0x16B77, 1), (0x16B7D, 0x16B8F, 1),
    (0x16E40, 0x16E7F, 1), (0x16F00, 0x16F4A, 1), (0x16F4F, 0x16F4F, 2),
    (0x16F50, 0x16F50, 1), (0x16F51, 0x16F87, 2), (0x16F8F, 0x16F92, 2),
    (0x16F93, 0x16F9F, 1), (0x16FE0, 0x16FE1, 1), (0x16FE3, 0x16FE3, 1),
    (0x16FE4, 0x16FE4, 2), (0x16FF0, 0x16FF1, 2), (0x17000, 0x187F7, 1),
    (0x18800, 0x18CD5, 1), (0x18D00, 0x18D08, 1), (0x1AFF0, 0x1AFF3, 1),
    (0x1AFF5, 0x1AFFB, 1), (0x1AFFD, 0x1AFFE, 1), (0x1B000, 0x1B122, 1),
    (0x1B132, 0x1B132, 1), (0x1B150, 0x1B152, 1), (0x1B155, 0x1B155, 1),
    (0x1B164, 0x1B167, 1), (0x1B170, 0x1B2FB, 1), (0x1BC00, 0x1BC6A, 1),
    (0x1BC70, 0x1BC7C, 1), (0x1BC80, 0x1BC88, 1), (0x1BC90, 0x1BC99, 1),
    (0x1BC9D, 0x1BC9E, 2), (0x1CF00, 0x1CF2D, 2), (0x1CF30, 0x1CF46, 2),
    (0x1D165, 0x1D169, 2), (0x1D16D, 0x1D172, 2), (0x1D17B, 0x1D182, 2),
    (0x1D185, 0x1D18B, 2), (0x1D1AA, 0x1D1AD, 2), (0x1D242, 0x1D244, 2),
    (0x1D400, 0x1D454, 1), (0x1D456, 0x1D49C, 1), (0x1D49E, 0x1D49F, 1),
    (0x1D4A2, 0x1D4A2, 1), (0x1D4A5, 0x1D4A6, 1), (0x1D4A9, 0x1D4AC, 1),
    (0x1D4AE, 0x1D4B9, 1), (0x1D4BB, 0x1D4BB, 1), (0x1D4BD, 0x1D4C3, 1),
    (0x1D4C5, 0x1D505, 1), (0x1D507, 0x1D50A, 1), (0x1D50D, 0x1D514, 1),
    (0x1D516, 0x1D51C, 1), (0x1D51E, 0x1D539, 1), (0x1D53B, 0x1D53E, 1),
    (0x1D540, 0x1D544, 1), (0x1D546, 0x1D546, 1), (0x1D54A, 0x1D550, 1),
    (0x1D552, 0x1D6A5, 1), (0x1D6A8, 0x1D6C0, 1), (0x1D6C2, 0x1D6DA, 1),
    (0x1D6DC, 0x1D6FA, 1), (0x1D6FC, 0x1D714, 1), (0x1D716, 0x1D734, 1),
    (0x1D736, 0x1D74E, 1), (0x1D750, 0x1D76E, 1), (0x1D770, 0x1D788, 1),
    (0x1D78A, 0x1D7A8, 1), (0x1D7AA, 0x1D7C2, 1), (0x1D7C4, 0x1D7CB, 1),
    (0x1D7CE, 0x1D7FF, 1), (0x1DA00, 0x1DA36, 2), (0x1DA3B, 0x1DA6C, 2),
    (0x1DA75, 0x1DA75, 2), (0x1DA84, 0x1DA84, 2), (0x1DA9B, 0x1DA9F, 2),
    (0x1DAA1, 0x1DAAF, 2), (0x1DF00, 0x1DF1E, 1), (0x1DF25, 0x1DF2A, 1),
    (0x1E000, 0x1E006, 2), (0x1E008, 0x1E018, 2), (0x1E01B, 0x1E021, 2),
    (0x1E023, 0x1E024, 2), (0x1E026, 0x1E02A, 2), (0x1E030, 0x1E06D, 1),
    (0x1E08F, 0x1E08F, 2), (0x1E100, 0x1E12C, 1), (0x1E130, 0x1E136, 2),
    (0x1E137, 0x1E13D, 1), (0x1E140, 0x1E149, 1), (0x1E14E, 0x1E14E, 1),
    (0x1E290, 0x1E2AD, 1), (0x1E2AE, 0x1E2AE, 2), (0x1E2C0, 0x1E2EB, 1),
    (0x1E2EC, 0x1E2EF, 2), (0x1E2F0, 0x1E2F9, 1), (0x1E4D0, 0x1E4EB, 1),
    (0x1E4EC, 0x1E4EF, 2), (0x1E4F0, 0x1E4F9, 1), (0x1E7E0, 0x1E7E6, 1),
    (0x1E7E8, 0x1E7EB, 1), (0x1E7ED, 0x1E7EE, 1), (0x1E7F0, 0x1E7FE, 1),
    (0x1E800, 0x1E8C4, 1), (0x1E8D0, 0x1E8D6, 2), (0x1E900, 0x1E943, 1),
    (0x1E944, 0x1E94A, 2), (0x1E94B, 0x1E94B, 1), (0x1E950, 0x1E959, 1),
    (0x1EE00, 0x1EE03, 1), (0x1EE05, 0x1EE1F, 1), (0x1EE21, 0x1EE22, 1),
    (0x1EE24, 0x1EE24, 1), (0x1EE27, 0x1EE27, 1), (0x1EE29, 0x1EE32, 1),
    (0x1EE34, 0x1EE37, 1), (0x1EE39, 0x1EE39, 1), (0x1EE3B, 0x1EE3B, 1),
    (0x1EE42, 0x1EE42, 1), (0x1EE47, 0x1EE47, 1), (0x1EE49, 0x1EE49, 1),
    (0x1EE4B, 0x1EE4B, 1), (0x1EE4D, 0x1EE4F, 1), (0x1EE51, 0x1EE52, 1),
    (0x1EE54, 0x1EE54, 1), (0x1EE57, 0x1EE57, 1), (0x1EE59, 0x1EE59, 1),
    (0x1EE5B, 0x1EE5B, 1), (0x1EE5D, 0x1EE5D, 1), (0x1EE5F, 0x1EE5F, 1),
    (0x1EE61, 0x1EE62, 1), (0x1EE64, 0x1EE64, 1), (0x1EE67, 0x1EE6A, 1),
    (0x1EE6C, 0x1EE72, 1), (0x1EE74, 0x1EE77, 1), (0x1EE79, 0x1EE7C, 1),
    (0x1EE7E, 0x1EE7E, 1), (0x1EE80, 0x1EE89, 1), (0x1EE8B, 0x1EE9B, 1),
    (0x1EEA1, 0x1EEA3, 1), (0x1EEA5, 0x1EEA9, 1), (0x1EEAB, 0x1EEBB, 1),
    (0x1FBF0, 0x1FBF9, 1), (0x20000, 0x2A6DF, 1), (0x2A700, 0x2B739, 1),
    (0x2B740, 0x2B81D, 1), (0x2B820, 0x2CEA1, 1), (0x2CEB0, 0x2EBE0, 1),
    (0x2F800, 0x2FA1D, 1), (0x30000, 0x3134A, 1), (0x31350, 0x323AF, 1),
    (0xE0100, 0xE01EF, 2),
)
# END GENERATED SYS NAME UCD
_SYS_JOIN_CONTROLS = "\u200c\u200d"
SYS_CALL_RE = re.compile(
    r"^(sys(?:\.\w+){1,3})\((.*)?\)[ \t]*(?:->[ \t]*(\w+))?$"
)

# All valid sys call names (§6)
VALID_SYS_CALLS = frozenset([
    "sys.io.confirm", "sys.io.input", "sys.io.select",
    "sys.io.notify", "sys.io.print", "sys.io.read", "sys.io.write",
    "sys.run", "sys.run.timeout", "sys.run.bg",
    "sys.assert",
    "sys.llm", "sys.llm.json", "sys.llm.classify",
    "sys.code.exec", "sys.code.eval",
    "sys.state.get", "sys.state.set", "sys.state.save", "sys.state.load",
    "sys.event.emit", "sys.event.wait",
    "sys.security.audit", "sys.security.redact",
])

# sys call error types (§6.12)
SYS_ERROR_TYPES = frozenset([
    "confirm_rejected", "confirm_timeout", "assertion_error",
    "command_error", "command_timeout", "io_error", "input_unavailable",
])


_DECLARED_ON_ERROR = SYS_ERROR_TYPES | frozenset((
    "default", "subgraph_not_found", "output_mapping_error", "join_merge_conflict",
))


def _sys_name_kind(char):
    code = ord(char)
    if code < 128:
        return int("A" <= char <= "Z" or "a" <= char <= "z" or "0" <= char <= "9")
    low, high = 0, len(_SYS_NAME_UCD_RANGES)
    while low < high:
        index = (low + high) // 2
        first, last, kind = _SYS_NAME_UCD_RANGES[index]
        if code < first:
            high = index
        elif code > last:
            low = index + 1
        else:
            return kind
    return 0


def _sys_name_end(source):
    """Find a complete candidate name; join controls prove malformed syntax only."""
    if not source.startswith("sys."):
        return None
    pos = 4
    while True:
        has_character = attached = False
        while pos < len(source):
            char = source[pos]
            if char not in _SYS_JOIN_CONTROLS:
                kind = _sys_name_kind(char)
                if char == "_":
                    attached = False
                elif kind == 1:
                    attached = True
                elif kind != 2 or not attached:
                    break
                has_character = True
            pos += 1
        if not has_character:
            return None
        if pos == len(source) or source[pos] != ".":
            return pos
        pos += 1


def _sys_argument_end(source, opening):
    """Locate the real outer ')', checking string literals without evaluating arguments."""
    stack, pos = [")"], opening + 1
    unquoted_separator = False
    closings = {"(": ")", "[": "]", "{": "}"}
    while pos < len(source):
        char = source[pos]
        if char in "'\"":
            try:
                _, pos = _expression_string(source, pos)
            except ValueError:
                return None, True, unquoted_separator
            continue
        if char in closings:
            stack.append(closings[char])
        elif char in ")]}":
            if char != stack.pop():
                return None, False, unquoted_separator
            if not stack:
                return pos, False, unquoted_separator
        elif char in "\u2028\u2029":
            unquoted_separator = True
        pos += 1
    return None, False, unquoted_separator


_SYS_ARG_WORD = re.compile(r"[A-Za-z0-9_.+-]+")
_SYS_ARG_NUMBER = re.compile(r"-?(?:0|[1-9][0-9]*)(?:\.[0-9]+)?(?:[eE][+-]?[0-9]+)?")


def _sys_argument_slot_valid(tokens, slot_name, seen_names):
    if len(tokens) == 3 and tokens[:2] == ["name", "="] and tokens[2] in ("name", "value"):
        if slot_name in seen_names:
            return False
        seen_names.add(slot_name)
        return True
    # Leave forms outside the admitted argument subset to the caller's contract.
    if "other" in tokens:
        return True
    pos = count = 0
    while pos < len(tokens):
        if tokens[pos] == "=":
            return True
        if tokens[pos] == "name" and tokens[pos + 1:pos + 2] == ["="]:
            pos += 2
            if pos == len(tokens):
                return False
            if tokens[pos] == "=":
                return True
        pos += 1
        count += 1
    return count <= 1


def _sys_argument_slots_valid(source, opening, closing, timeout_slots=None):
    # The earlier scan already proved balanced delimiters and valid strings.
    tokens = []
    slot_name = None
    timeout_word = None
    seen_names = set()

    def finish_slot():
        if not _sys_argument_slot_valid(tokens, slot_name, seen_names):
            return False
        if timeout_slots is not None and slot_name == "timeout" and tokens[:2] == ["name", "="]:
            complete = len(tokens) == 3 and tokens[2] in ("name", "value")
            # An empty marker is a known string/container literal. None marks an opaque slot.
            timeout_slots.append((timeout_word or "") if complete else None)
        return True

    depth, pos = 0, opening + 1
    while pos < closing:
        char = source[pos]
        if char in "'\"":
            _, pos = _expression_string(source, pos)
            if depth == 0:
                tokens.append("value")
            continue
        if char in "([{":
            if depth == 0:
                tokens.append("other" if char == "(" else "value")
            depth += 1
        elif char in ")]}":
            depth -= 1
        elif depth == 0 and char not in " \t\r\n":
            if char == ",":
                if not tokens or not finish_slot():
                    return False
                tokens.clear()
                slot_name = None
                timeout_word = None
            elif char == "=":
                tokens.append("=")
            else:
                word = _SYS_ARG_WORD.match(source, pos, closing)
                if word:
                    atom = word.group()
                    if timeout_slots is not None and slot_name == "timeout" and tokens == ["name", "="]:
                        timeout_word = atom
                    if IDENTIFIER.fullmatch(atom):
                        if not tokens:
                            slot_name = atom
                        tokens.append("name")
                    elif _SYS_ARG_NUMBER.fullmatch(atom):
                        tokens.append("value")
                    else:
                        tokens.append("other")
                    pos = word.end()
                    continue
                tokens.append("other")
        pos += 1
    return finish_slot()


def _confirm_timeout_value_error(slots):
    if len(slots) != 1 or slots[0] is None:
        return None
    word = slots[0]
    if word in ("", "true", "false", "null"):
        return "Expected a numeric sys.io.confirm timeout"
    if _SYS_ARG_NUMBER.fullmatch(word) and not 0 < float(word) <= _MAX_NUMBER:
        return "Expected a finite sys.io.confirm timeout in seconds with 0 < timeout <= 9007199254740991"
    return None


def _sys_call_errors(step, strict, timeout_slots=None):
    trimmed = step.strip(_WS)
    source = trimmed.strip(_WS + _BAD_WS)
    name_end = _sys_name_end(source)
    if name_end is None:
        return False, False
    opening = name_end
    while opening < len(source) and source[opening] in _WS + _BAD_WS + _SYS_JOIN_CONTROLS:
        opening += 1
    name = source[:name_end]
    registered = name in VALID_SYS_CALLS
    if opening == len(source) or source[opening] != "(":
        return False, registered

    malformed_name = opening != name_end or any(char in name for char in _SYS_JOIN_CONTROLS)
    leading_bad = not trimmed.startswith("sys.")
    bad_syntax = source != trimmed or malformed_name
    if leading_bad or malformed_name:
        return False, bad_syntax
    if not registered:
        return True, bad_syntax

    closing, _, unquoted_separator = _sys_argument_end(source, opening)
    if closing is None:
        return False, True
    if strict:
        slots = timeout_slots if name == "sys.io.confirm" else None
        if unquoted_separator or not _sys_argument_slots_valid(source, opening, closing, slots):
            return False, True
    tail = source[closing + 1:]
    if tail == ")":
        return False, True
    if not tail:
        return False, bad_syntax
    gap_chars = _WS + _BAD_WS
    arrow = tail.lstrip(gap_chars)
    if not arrow.startswith("->"):
        return False, True
    remaining = arrow[2:]
    receiver = remaining.lstrip(gap_chars)
    gaps = tail[:len(tail) - len(arrow)] + remaining[:len(remaining) - len(receiver)]
    bad_gap = any(char not in " \t" for char in gaps)
    missing_receiver = not receiver or any(char in _WS for char in receiver)
    bad_receiver = strict and (
        not IDENTIFIER.fullmatch(receiver) or receiver in ("null", "true", "false")
    )
    return False, bad_syntax or bad_gap or missing_receiver or bad_receiver


def classify_step(step_text: str) -> str:
    """Classify a step text into one of three modes (§5.3).

    Returns:
      - 'sys_call'          if step starts with 'sys.'
      - 'sub_task'          if step starts with 'RUN aisop.'
      - 'natural_language'  otherwise
    """
    stripped = step_text.strip(_WS)
    if stripped.startswith("sys."):
        return "sys_call"
    if stripped.startswith("RUN aisop."):
        return "sub_task"
    return "natural_language"


def parse_sys_call(step_text: str) -> dict | None:
    """Parse a sys.* call from step text (§6.10).

    Returns a dict with keys:
      - name: str       full call name (e.g. 'sys.io.confirm')
      - args: str       raw argument text
      - store: str|None variable name for -> storage
      - valid: bool     whether name is in VALID_SYS_CALLS

    Returns None if the step is not a sys call syntax.
    """
    source = step_text.strip(_WS)
    m = SYS_CALL_RE.fullmatch(source)
    if not m:
        return None
    name = m.group(1)
    _, invalid_string, _ = _sys_argument_end(source, len(name))
    if invalid_string:
        return None
    args = m.group(2) or ""
    store = m.group(3)
    return {
        "name": name,
        "args": args.strip(_WS),
        "store": store,
        "valid": name in VALID_SYS_CALLS,
    }


def _split_outside_quotes(expr: str, delimiter: str) -> list[str] | None:
    """Split expression on a delimiter, but only outside quoted strings.

    Returns list of parts if delimiter found outside quotes, else None.
    """
    parts = []
    current = []
    in_quote = None  # None, "'", or '"'
    i = 0
    while i < len(expr):
        ch = expr[i]
        # Track quote state
        if ch in ("'", '"') and in_quote is None:
            in_quote = ch
        elif ch == in_quote:
            in_quote = None
        # Check for delimiter only outside quotes
        if in_quote is None and expr[i:i + len(delimiter)] == delimiter:
            parts.append("".join(current))
            current = []
            i += len(delimiter)
            continue
        current.append(ch)
        i += 1
    parts.append("".join(current))
    return parts if len(parts) > 1 else None


def _find_operator_outside_quotes(expr: str, op: str) -> int:
    """Find first occurrence of operator outside quoted strings. Returns -1 if not found."""
    in_quote = None
    for i in range(len(expr)):
        ch = expr[i]
        if ch in ("'", '"') and in_quote is None:
            in_quote = ch
        elif ch == in_quote:
            in_quote = None
        if in_quote is None and expr[i:i + len(op)] == op:
            return i
    return -1


def _expression_string(source, start):
    quote, pos, encoded = source[start], start + 1, ['"']
    while pos < len(source):
        char = source[pos]
        if char == quote:
            encoded.append('"')
            try:
                value = json.loads("".join(encoded))
            except ValueError:
                _reject("AISOP_E_EXPR_SYNTAX")
            return _unicode_scalar(value, "AISOP_E_EXPR_SYNTAX"), pos + 1
        if ord(char) < 32:
            _reject("AISOP_E_EXPR_SYNTAX")
        if char == "\\":
            if pos + 1 >= len(source):
                _reject("AISOP_E_EXPR_SYNTAX")
            escape = source[pos + 1]
            if escape == "'" and quote == "'":
                encoded.append("'")
                pos += 2
                continue
            if escape == "u":
                digits = source[pos + 2:pos + 6]
                if len(digits) != 4 or not re.fullmatch("[0-9A-Fa-f]{4}", digits):
                    _reject("AISOP_E_EXPR_SYNTAX")
                encoded.append(source[pos:pos + 6])
                pos += 6
                continue
            if escape not in '"\\/bfnrt':
                _reject("AISOP_E_EXPR_SYNTAX")
            encoded.append(source[pos:pos + 2])
            pos += 2
            continue
        encoded.append('\\"' if char == '"' else char)
        pos += 1
    _reject("AISOP_E_EXPR_SYNTAX")


def _expression_value(value):
    if value is None:
        return "null", None
    if type(value) is bool:
        return "boolean", value
    if type(value) in (int, float):
        if not _number_in_range(value):
            _reject("AISOP_E_EXPR_RANGE")
        return "number", value
    if type(value) is str:
        return "string", _unicode_scalar(value, "AISOP_E_EXPR_TYPE")
    if type(value) is dict:
        return "object", value
    if type(value) is list:
        return "array", value
    _reject("AISOP_E_EXPR_TYPE")


def _expression_tree(source):
    nodes, values, operators = [], [], []
    precedence = {"||": 1, "&&": 2, "==": 3, "!=": 3,
                  "<": 3, ">": 3, "<=": 3, ">=": 3}

    def reduce_operator():
        if len(values) < 2 or not operators:
            raise RuntimeError("Expression parser invariant")
        right, left = values.pop(), values.pop()
        nodes.append((operators.pop(), left, right))
        values.append(len(nodes) - 1)

    pos, operand, compared = 0, True, False
    while pos < len(source):
        if source[pos] in _WS:
            pos += 1
            continue
        if operand:
            bangs = 0
            while pos < len(source) and (source[pos] == "!" or source[pos] in _WS):
                if source[pos] == "!":
                    bangs += 1
                pos += 1
            if pos >= len(source):
                _reject("AISOP_E_EXPR_SYNTAX")
            char = source[pos]
            if char in ("'", '"'):
                value, pos = _expression_string(source, pos)
                node = ("literal", value)
            elif char in "-0123456789":
                match = re.match(r"-?(?:0|[1-9][0-9]*)(?:\.[0-9]+)?(?:[eE][+-]?[0-9]+)?", source[pos:])
                if not match:
                    _reject("AISOP_E_EXPR_SYNTAX")
                token = match[0]
                value = float(token)
                if not _number_in_range(value):
                    _reject("AISOP_E_EXPR_RANGE")
                node, pos = ("literal", value), pos + len(token)
            else:
                match = re.match(r"[A-Za-z_][A-Za-z0-9_]*", source[pos:])
                if not match:
                    _reject("AISOP_E_EXPR_SYNTAX")
                name, pos = match[0], pos + len(match[0])
                if name in ("null", "true", "false"):
                    node = ("literal", {"null": None, "true": True, "false": False}[name])
                else:
                    path = [name]
                    while pos < len(source) and source[pos] == ".":
                        match = re.match(r"[A-Za-z_][A-Za-z0-9_]*", source[pos + 1:])
                        if not match:
                            _reject("AISOP_E_EXPR_SYNTAX")
                        path.append(match[0])
                        pos += len(match[0]) + 1
                    node = ("path", path)
            nodes.append(node)
            index = len(nodes) - 1
            for _ in range(bangs):
                nodes.append(("!", index))
                index = len(nodes) - 1
            values.append(index)
            operand = False
        else:
            match = re.match(r"!=|==|>=|<=|&&|\|\||[<>]", source[pos:])
            if not match:
                _reject("AISOP_E_EXPR_SYNTAX")
            op = match[0]
            if precedence[op] == 3:
                if compared:
                    _reject("AISOP_E_EXPR_SYNTAX")
                compared = True
            else:
                compared = False
            while operators and precedence[operators[-1]] >= precedence[op]:
                reduce_operator()
            operators.append(op)
            pos += len(op)
            operand = True
    if operand:
        _reject("AISOP_E_EXPR_SYNTAX")
    while operators:
        reduce_operator()
    if len(values) != 1:
        raise RuntimeError("Expression parser invariant")
    return nodes, values[0]


def eval_expression(expr: str, context: dict | None = None) -> bool:
    """Evaluate only the shared boolean grammar, with stable reason codes."""
    if not isinstance(expr, str):
        _reject("AISOP_E_EXPR_TYPE")
    if context is None:
        context = {}
    if type(context) is not dict:
        _reject("AISOP_E_EXPR_TYPE")
    nodes, root = _expression_tree(expr)
    results, pending = {}, [(root, 0)]
    while pending:
        index, phase = pending.pop()
        node, op = nodes[index], nodes[index][0]
        if op == "literal":
            results[index] = _expression_value(node[1])
        elif op == "path":
            value = context
            for name in node[1]:
                if type(value) is not dict:
                    _reject("AISOP_E_EXPR_TYPE")
                if name not in value:
                    _reject("AISOP_E_EXPR_UNDEFINED")
                value = value[name]
            results[index] = _expression_value(value)
        elif phase == 0:
            pending.extend(((index, 1), (node[1], 0)))
        elif phase == 1:
            kind, left = results[node[1]]
            if op == "!":
                if kind != "boolean":
                    _reject("AISOP_E_EXPR_TYPE")
                results[index] = "boolean", not left
            elif op in ("&&", "||") and kind != "boolean":
                _reject("AISOP_E_EXPR_TYPE")
            elif (op == "&&" and not left) or (op == "||" and left):
                results[index] = "boolean", left
            else:
                pending.extend(((index, 2), (node[2], 0)))
        else:
            left_kind, left = results[node[1]]
            right_kind, right = results[node[2]]
            if op in ("&&", "||"):
                if right_kind != "boolean":
                    _reject("AISOP_E_EXPR_TYPE")
                value = right
            elif op in ("==", "!="):
                if left_kind != right_kind:
                    value = False
                elif left_kind in ("array", "object"):
                    _reject("AISOP_E_EXPR_TYPE")
                else:
                    value = left == right
                if op == "!=":
                    value = not value
            else:
                if left_kind != "number" or right_kind != "number":
                    _reject("AISOP_E_EXPR_TYPE")
                value = {"<": lambda: left < right, ">": lambda: left > right,
                         "<=": lambda: left <= right, ">=": lambda: left >= right}[op]()
            results[index] = "boolean", value
    kind, value = results[root]
    if kind != "boolean":
        _reject("AISOP_E_EXPR_TYPE")
    return value


def _is_literal(token: str) -> bool:
    """Check if a token is a literal value."""
    if token == "None" or token == "null":
        return True
    if token in ("true", "false", "True", "False"):
        return True
    try:
        float(token)
        return True
    except ValueError:
        pass
    if (token.startswith("'") and token.endswith("'")) or \
       (token.startswith('"') and token.endswith('"')):
        return True
    return False


def _parse_literal(token: str) -> object:
    """Parse a literal token into a Python value."""
    if token in ("None", "null"):
        return None
    if token in ("true", "True"):
        return True
    if token in ("false", "False"):
        return False
    try:
        if "." in token:
            return float(token)
        return int(token)
    except ValueError:
        pass
    if (token.startswith("'") and token.endswith("'")) or \
       (token.startswith('"') and token.endswith('"')):
        return token[1:-1]
    return token


# ── Prompt Builder ──────────────────────────────────────────

def build_prompt(data: list, user_input: str, system_prompt: str = "") -> str:
    """Build a complete prompt string from AISOP data and user input.

    Replaces {system_prompt} and {user_input} variables.
    Returns the full JSON string ready for use.
    """
    import copy
    result = copy.deepcopy(data)

    if system_prompt:
        result[0]["content"]["system_prompt"] = system_prompt
    result[1]["content"]["user_input"] = user_input

    return json.dumps(result, ensure_ascii=False, indent=2)


# ── CLI ─────────────────────────────────────────────────────

if __name__ == "__main__":
    import sys

    if len(sys.argv) < 2:
        print("Usage: python flow_runtime.py <file.aisop.json> [task]")
        sys.exit(1)

    path = sys.argv[1]
    task = sys.argv[2] if len(sys.argv) > 2 else "main"

    data = load(path)
    meta = get_metadata(data)

    print(f"AISOP: {meta.get('name')} v{meta.get('version')}")
    print(f"Protocol: {meta.get('protocol')}")
    print(f"Summary: {meta.get('summary', '-')}")
    print()
    print(f"Flow ({task}):")
    print(render_flow(data, task))
    print()
    print(f"Functions: {', '.join(get_functions(data).keys())}")
