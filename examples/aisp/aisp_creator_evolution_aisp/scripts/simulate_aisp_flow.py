#!/usr/bin/env python3
"""Static + control-flow simulation regression for AISP skill packages.

Usage:
    python simulate_aisp_flow.py [<path-to-skill-folder>]   (default '.')

Reads <skill>/aisp.aisop.json and runs static checks for any AISP skill. When
the graph is aisp_creator_evolution_aisp's known create/evolve graph, it also
runs the creator-specific normal and anomaly scenarios. Other AISP skills use
a generic graph walk over aisop.main instead of crashing on creator-only nodes.

  (A) STATIC CHECKS
      Use JSON Flow directly and the simulator's bundled AISOP parser for
      Mermaid. Partial parses and conflicting routes cannot establish a path.
      1. every aisop.* graph node next/branches/error edge resolves to an
         existing node key in the SAME graph.
      2. missing functions on working nodes are advisory; terminal nodes
         may be function-less, and iterator functions need no graph node.
      3. every non_negotiable.enforced_by resolves to a real mechanism:
         'aisop.main'            -> the named graph exists
         '<node>.<step>:sys.*'   -> numeric step begins with the exact sys.* call
         'tools'                 -> system.content.tools is present and non-empty
      4. (ProtocolAlign advisory) every functions.<node>.on_error value
         resolves to an existing node in the graph that owns that node
         (main on_error -> main node; research on_error -> research node).
      5. README.md is still the deterministic projection of aisp.aisop.json
         according to the bundled aisp_readme.py --check.
      6. SKILL.md is still the deterministic sidecar projection of
         aisp.aisop.json according to the bundled aisp_skill_md.py --check.
      7. no hidden Python/evolution cache residue is present in the shipped
         package tree.

  (B) PATH SIMULATION
      Generic mode: every non-error aisop.main branch path must terminate.

      Creator mode: normal paths MUST be reachable / valid.
      The graph (decision gates) is derived from the parsed jsonflow; the
      gate labels and the expected paths are encoded as test scenarios and
      replayed against the parsed graph so a future edit that breaks a branch
      label or an edge is caught here.

  (C) CREATOR ANOMALY PATHS (must all be rejected)
      In creator mode only, bad intent / bad research status / validation fail
      / bad review label / bad revision_gate label / retry bound overflow must
      be classified as REJECTED.

Read-only: never writes any file. Stdlib only. No network.
Exit code 0 = all pass, 1 = any failure. Emits a JSON report on stdout.
"""
from __future__ import annotations

import argparse
import json
import os
import re
from runpy import run_path
import subprocess
import sys
from pathlib import Path

# ---- allowed terminals (graph nodes that may be function-less) --------------
CACHE_DIR_NAMES = ("__pycache__", ".evolution_snapshot", ".version_history", ".execution_cache", ".soulrun_cache")
CACHE_FILE_SUFFIXES = (".pyc", ".pyo")

# ---- decision-gate label vocabularies (the control-flow contract) -----------
INTENT_LABELS = ("create", "evolve")
RESEARCH_STATUS = ("complete", "incomplete")
REVIEW_LABELS = ("approved", "needs_revision", "rejected")
REVISION_LABELS = ("retry", "stop")
RETRY_LIMIT = 2  # shared by incomplete research and review revisions


# ============================================================================
# Loading
# ============================================================================
def load_skill(skill_root: Path):
    """Return (system_content, user_content) from <root>/aisp.aisop.json."""
    skill_file = skill_root / "aisp.aisop.json"
    if not skill_file.resolve().is_relative_to(skill_root.resolve()):
        raise ValueError("Skill entry file resolves outside its folder")
    doc = json.loads(skill_file.read_text(encoding="utf-8-sig"))
    if not isinstance(doc, list) or len(doc) != 2:
        raise ValueError(f"{skill_file} must be a two-message AISP JSON array")
    system = doc[0].get("content", {}) if isinstance(doc[0], dict) else {}
    user = doc[1].get("content", {}) if isinstance(doc[1], dict) else {}
    if not isinstance(system, dict) or not isinstance(user, dict):
        raise ValueError("system/user content must be objects")
    return system, user


def _edges(spec):
    """Outgoing control-flow targets of a jsonflow node spec: next+branches+error."""
    out = []
    if not isinstance(spec, dict):
        return out
    nxt = spec.get("next")
    if isinstance(nxt, list):
        out += [(t, "next") for t in nxt if isinstance(t, str)]
    elif isinstance(nxt, str):
        out.append((nxt, "next"))
    branches = spec.get("branches")
    if isinstance(branches, dict):
        out += [(t, f"branches[{k}]") for k, t in branches.items() if isinstance(t, str)]
    err = spec.get("error")
    if isinstance(err, str):
        out.append((err, "error"))
    return out


def _graph_dicts(user):
    """Return every object-valued graph under user.content.aisop."""
    aisop = user.get("aisop", {}) if isinstance(user, dict) else {}
    if not isinstance(aisop, dict):
        return {}
    graphs = {}
    parser = None
    for name, body in aisop.items():
        if isinstance(body, dict):
            graphs[name] = body
        elif isinstance(body, str):
            if parser is None:
                # Resolve relative to the simulator, never to the candidate being checked.
                ref = Path(__file__).resolve().parents[1] / "aisp_reference_tools" / "_aisop_reference.py"
                if not ref.is_file():
                    raise ValueError("missing bundled AISOP parser for Mermaid")
                parser = run_path(str(ref))["_parse_mermaid"]
            conflicts = []
            parsed, _, partial, _ = parser(body, conflicts)
            if partial or conflicts:
                raise ValueError(f"aisop.{name}: incomplete or conflicting Mermaid routes")
            graphs[name] = parsed["nodes"]
    return graphs


# ============================================================================
# (A) Static checks
# ============================================================================
def check_static(system, user, report):
    failures = report["failures"]
    try:
        graphs = _graph_dicts(user)
    except (OSError, ValueError, KeyError) as exc:
        failures.append(f"STATIC.graph: {exc}")
        return {}
    functions = user.get("functions", {}) if isinstance(user.get("functions"), dict) else {}

    if "main" not in graphs:
        failures.append("STATIC: aisop.main graph missing or unsupported")
        return {}

    # A.1 edge resolution within the same graph
    edge_count = 0
    for gname, graph in graphs.items():
        node_keys = set(graph.keys())
        for node, spec in graph.items():
            for target, kind in _edges(spec):
                edge_count += 1
                if target not in node_keys:
                    failures.append(
                        f"STATIC.edge: {gname}.{node}.{kind} -> '{target}' "
                        f"does not resolve to a node in aisop.{gname}"
                    )
    report["static"]["edges_checked"] = edge_count

    # Do not reject legitimate function-less terminals or iterator functions.
    report["static"]["check_function_names"] = [
        f"{gname}.{name}" for gname, graph in graphs.items() for name, spec in graph.items()
        if name not in functions and isinstance(spec, dict)
        and (spec.get("next") or spec.get("branches"))
        and "delegate_to" not in spec and not name.startswith("aisop.")
    ]

    # A.3 non_negotiable.enforced_by resolution
    contract = user.get("aisp_contract", {}) if isinstance(user.get("aisp_contract"), dict) else {}
    nn = contract.get("non_negotiable", [])
    tools = system.get("tools", [])
    nn_checked = 0
    for item in nn if isinstance(nn, list) else []:
        if not isinstance(item, dict):
            continue
        enf = item.get("enforced_by")
        if not isinstance(enf, str) or not enf:
            failures.append(f"STATIC.enforced_by: non_negotiable item has no enforced_by: {item!r}")
            continue
        nn_checked += 1
        if not _resolve_enforced_by(enf, graphs, functions, tools):
            failures.append(
                f"STATIC.enforced_by: '{enf}' does not resolve to a real mechanism "
                f"(graph / <node>.<step>:sys.* / tools)"
            )
    report["static"]["non_negotiable_checked"] = nn_checked

    # A.4 on_error target resolution (ProtocolAlign advisory)
    on_error_checked = 0
    for node, fn in functions.items():
        if not isinstance(fn, dict):
            continue
        oe = fn.get("on_error")
        if "on_error" not in fn:
            continue
        if not isinstance(oe, dict):
            failures.append(f"STATIC.on_error: functions.{node}.on_error must be an object")
            continue
        owners = [(gname, graph) for gname, graph in graphs.items() if node in graph]
        for etype, target in oe.items():
            on_error_checked += 1
            for owner_name, owner in owners:
                if not isinstance(target, str) or target not in owner:
                    failures.append(
                        f"STATIC.on_error: functions.{node}.on_error['{etype}'] -> '{target}' "
                        f"does not resolve to a node in aisop.{owner_name}"
                    )
    report["static"]["on_error_targets_checked"] = on_error_checked

    if system.get("id") == "aisp_creator_evolution_aisp":
        check_delivery_routes(graphs, functions, failures)
    return graphs


def intent_inputs(fn, available):
    """Project existing bindings for a Creator intent check (AISOP §5.2.6)."""
    rule = fn.get("context_filter", {})
    if not isinstance(rule, dict) or len(rule) > 1:
        raise ValueError("expected one include or exclude list")
    if not rule:
        return dict(available)
    mode, names = next(iter(rule.items()))
    if (mode not in ("include", "exclude") or not isinstance(names, list)
            or not all(isinstance(name, str) for name in names)):
        raise ValueError("expected an include or exclude list of binding names")
    selected = set(names)
    return {k: v for k, v in available.items() if (k in selected) == (mode == "include")}


def _check_creator_intent(main, functions, failures):
    """Check this Creator's single intent binding, consumers and failure routes."""
    writers = [name for name, fn in functions.items()
               if isinstance(fn, dict) and fn.get("output_mapping") == "skill_intent"]
    if writers != ["classify_intent"]:
        failures.append("STATIC.intent: only classify_intent must map skill_intent")

    for name, required, error in (
        ("classify_intent", (), "output_mapping_error"),
        ("initialize_research", ("skill_intent",), "output_mapping_error"),
        ("assert_research_complete", ("skill_intent", "research_result", "research_input"), "assertion_error"),
    ):
        fn, spec = functions.get(name), main.get(name)
        if not isinstance(fn, dict) or not isinstance(spec, dict):
            failures.append(f"STATIC.intent: missing Creator node or function {name}")
            continue
        steps = {key for key in fn if re.fullmatch(r"step[1-9][0-9]*", key)}
        if steps != {"step1", "step2", "step3"}:
            failures.append(f"STATIC.intent: {name} must have exactly step1, step2 and step3")
        if required:
            try:
                visible = intent_inputs(fn, dict.fromkeys(required))
            except ValueError as exc:
                failures.append(f"STATIC.intent: {name}.context_filter: {exc}")
            else:
                for key in required:
                    if key not in visible:
                        failures.append(f"STATIC.intent: {name}.context_filter hides {key}")

        # A function handler takes precedence over the graph's fallback (§5.3).
        fallback = spec.get("error")
        handlers = fn.get("on_error", {})
        if fallback != "skill_error":
            failures.append(f"STATIC.intent: {name}.error must lead to skill_error")
        if (not isinstance(handlers, dict)
                or handlers.get(error, handlers.get("default", fallback)) != "skill_error"):
            failures.append(f"STATIC.intent: {name} must route {error} to skill_error")

    classify = functions.get("classify_intent")
    complete = functions.get("assert_research_complete")
    # Keep the reviewed output and routing clauses, including both equivalent phrasings.
    if not isinstance(classify, dict) or not any(
        classify.get("step3") == (
            "After resolving the request, emit the chosen string 'create' or 'evolve' as the only "
            f"explicit node output. {adverb} select the branch with exactly that label. Never "
            "infer the output from routing or reuse an earlier binding."
        ) for adverb in ("Separately", "Independently")
    ):
        failures.append("STATIC.intent: classify_intent must emit a single intent and route separately")
    if (not isinstance(complete, dict) or "output_mapping" in complete
            or complete.get("step1") != (
                    "sys.assert(\"research_result != null && research_result.status == 'complete'\", "
                    "'Mandatory research did not complete')")
            or complete.get("step2") != (
                    "sys.assert(\"skill_intent == 'create' && research_input.research_mode == 'create' || "
                    "skill_intent == 'evolve' && research_input.research_mode == 'evolve'\", 'Original "
                    "intent missing or inconsistent with research mode')")
            or complete.get("step3") != (
                    "Route by the original skill_intent: create to design_skill, evolve to "
                    "design_evolution. Do not emit a new value or change the binding.")):
        failures.append("STATIC.intent: verify completion and matching mode, then route without rebinding")


def check_delivery_routes(graphs, functions, failures):
    """A valid node name alone does not establish a valid refusal path."""
    if not _is_creator_graph(graphs):
        failures.append("STATIC.delivery: missing Creator control flow")
        return
    main = graphs["main"]
    for name in ("design_skill", "design_evolution", "generate_candidate", "validate_candidate", "gather_sources"):
        fn = functions.get(name)
        if not isinstance(fn, dict) or fn.get("execute_mode") != "agent":
            failures.append(f"STATIC.delivery: {name} requires independent agent dispatch")
    _check_creator_intent(main, functions, failures)
    question = functions.get("ask_revision")
    if (not isinstance(question, dict)
            or question.get("step1") != "sys.io.input('What should be changed in this draft?') -> revision_request"
            or question.get("output_mapping") != "revision_request"
            or question.get("execute_mode") != "inline"
            or question.get("on_error") != {"default": "preserve"}
            or main.get("ask_revision") != {"next": ["revision_gate"], "error": "preserve"}):
        failures.append("STATIC.delivery: ask_revision must collect the correction or preserve the draft")
    for name in ("review_candidate", "approve_replacement"):
        fn = functions.get(name)
        handlers = fn.get("on_error") if isinstance(fn, dict) else None
        if not isinstance(handlers, dict):
            failures.append(f"STATIC.delivery: missing {name}.on_error")
            continue
        for reason in ("confirm_rejected", "confirm_timeout", "default"):
            expected = "skill_error" if reason == "default" else "preserve"
            if handlers.get(reason) != expected:
                failures.append(f"STATIC.delivery: {name}.on_error.{reason} must lead to {expected}")
        if any(target != "preserve" for reason, target in handlers.items() if reason != "default"):
            failures.append(f"STATIC.delivery: unexpected {name} confirmation error route")
    gate = main.get("revision_gate")
    if not isinstance(gate, dict) or gate.get("error") != "preserve":
        failures.append("STATIC.delivery: revision_gate.error must lead to preserve")
    for name in ("initialize_research", "revision_gate"):
        fn = functions.get(name)
        if not isinstance(fn, dict) or fn.get("output_mapping") != "research_input":
            failures.append(f"STATIC.delivery: {name} must map the complete research_input")
    for name in ("run_research", "plan_research"):
        fn = functions.get(name)
        if not isinstance(fn, dict) or fn.get("context_filter") != {"include": ["research_input"]}:
            failures.append(f"STATIC.delivery: {name} must accept only research_input")
    for name in ("review_candidate", "delivery_scope", "approve_replacement", "deliver"):
        spec = main.get(name)
        if not isinstance(spec, dict) or spec.get("error") != "skill_error":
            failures.append(f"STATIC.delivery: {name}.error must lead to skill_error")
    for name in ("preserve", "skill_error"):
        if _edges(main.get(name)) != [("end_node", "next")]:
            failures.append(f"STATIC.delivery: {name} must only lead to end_node")
    if _edges(main.get("end_node")):
        failures.append("STATIC.delivery: end_node must have no outgoing edges")


def child_environment() -> dict[str, str]:
    """Pass launcher essentials only. The child still has normal OS access."""
    env = {key: os.environ[key] for key in ("SYSTEMROOT", "WINDIR", "TEMP", "TMP", "TMPDIR")
           if key in os.environ}
    env.update(PYTHONIOENCODING="utf-8", PYTHONUTF8="1", PYTHONDONTWRITEBYTECODE="1",
               PYTHONNOUSERSITE="1", PATH=str(Path(sys.executable).parent) + os.pathsep + os.defpath)
    return env


def check_readme_projection(skill_root, report):
    """Run the bundled README projection check in read-only mode."""
    failures = report["failures"]
    script_candidates = [
        skill_root / "aisp_reference_tools" / "aisp_readme.py",
        Path(__file__).resolve().parents[1] / "aisp_reference_tools" / "aisp_readme.py",
    ]
    script = next((candidate for candidate in script_candidates if candidate.is_file()), script_candidates[0])
    readme = skill_root / "README.md"
    report["static"]["readme_projection_checked"] = False
    if not readme.is_file():
        failures.append("STATIC.readme: README.md is missing")
        return
    if not script.is_file():
        failures.append("STATIC.readme: aisp_readme.py is missing from skill root and simulator root")
        return
    report["static"]["readme_projection_tool"] = str(script).replace("\\", "/")
    try:
        proc = subprocess.run(
            [sys.executable, "-B", str(script), str(skill_root), "--check"],
            cwd=str(script.parent.parent),
            env=child_environment(),
            text=True,
            encoding="utf-8",
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            timeout=30,
            check=False,
        )
    except Exception as exc:  # noqa: BLE001
        failures.append(f"STATIC.readme: README projection check could not run: {exc}")
        return
    report["static"]["readme_projection_checked"] = True
    report["static"]["readme_projection_exit_code"] = proc.returncode
    if proc.returncode != 0:
        detail = (proc.stdout + proc.stderr).strip().replace("\n", " | ")
        failures.append(f"STATIC.readme: README.md drift detected ({detail})")


def check_skill_md_projection(skill_root, report):
    """Run the bundled SKILL.md projection check in read-only mode."""
    failures = report["failures"]
    script_candidates = [
        skill_root / "aisp_reference_tools" / "aisp_skill_md.py",
        Path(__file__).resolve().parents[1] / "aisp_reference_tools" / "aisp_skill_md.py",
    ]
    script = next((candidate for candidate in script_candidates if candidate.is_file()), script_candidates[0])
    sidecar = skill_root / "SKILL.md"
    report["static"]["skill_md_projection_checked"] = False
    if not sidecar.is_file():
        failures.append("STATIC.skill_md: SKILL.md is missing")
        return
    if not script.is_file():
        failures.append("STATIC.skill_md: aisp_skill_md.py is missing from skill root and simulator root")
        return
    report["static"]["skill_md_projection_tool"] = str(script).replace("\\", "/")
    try:
        proc = subprocess.run(
            [sys.executable, "-B", str(script), str(skill_root), "--check"],
            cwd=str(script.parent.parent),
            env=child_environment(),
            text=True,
            encoding="utf-8",
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            timeout=30,
            check=False,
        )
    except Exception as exc:  # noqa: BLE001
        failures.append(f"STATIC.skill_md: SKILL.md projection check could not run: {exc}")
        return
    report["static"]["skill_md_projection_checked"] = True
    report["static"]["skill_md_projection_exit_code"] = proc.returncode
    if proc.returncode != 0:
        detail = (proc.stdout + proc.stderr).strip().replace("\n", " | ")
        failures.append(f"STATIC.skill_md: SKILL.md drift detected ({detail})")


def check_no_cache_residue(skill_root, report):
    """Reject Python bytecode and local evolution/cache residue in the package."""
    bad_dirs = []
    bad_files = []
    for path in skill_root.rglob("*"):
        try:
            rel = path.relative_to(skill_root).as_posix()
        except ValueError:
            continue
        if path.is_dir() and path.name.casefold() in CACHE_DIR_NAMES:
            bad_dirs.append(rel)
        elif path.is_file() and path.suffix.casefold() in CACHE_FILE_SUFFIXES:
            bad_files.append(rel)
    report["static"]["cache_residue_dirs"] = len(bad_dirs)
    report["static"]["cache_residue_files"] = len(bad_files)
    if bad_dirs or bad_files:
        report["failures"].append(
            "STATIC.cache: hidden cache/build residue present: "
            f"dirs={bad_dirs}, files={bad_files}"
        )


def _resolve_enforced_by(enf, graphs, functions, tools):
    """True if an enforced_by token resolves to a real mechanism."""
    # form 1: a graph name (e.g. 'aisop.main')
    if enf == "aisop.main":
        return "main" in graphs
    # form 2: 'tools'
    if enf == "tools":
        return isinstance(tools, list) and len(tools) > 0
    # form 3: '<node>.<step>:sys.*'
    if ":" in enf and "." in enf.split(":", 1)[0]:
        locator, mechanism = enf.split(":", 1)
        node, step = locator.split(".", 1)
        if not re.fullmatch(r"step[1-9]\d*", step):
            return False
        fn = functions.get(node)
        if not isinstance(fn, dict):
            return False
        step_text = fn.get(step)
        if not isinstance(step_text, str):
            return False
        if mechanism not in ("sys.assert", "sys.io.confirm"):
            return False
        return re.match(re.escape(mechanism) + r"\s*\(", step_text.strip()) is not None
    return False


# ============================================================================
# (B)/(C) Control-flow simulation
# ============================================================================
class FlowRejected(Exception):
    """Raised when the simulated flow rejects a scenario (anomaly correctly caught)."""


def bind_skill_intent(branch, outputs):
    """Check one simulated business output independently of the chosen edge."""
    if not isinstance(outputs, list) or len(outputs) != 1:
        raise FlowRejected("expected exactly one intent output")
    intent = outputs[0]
    if intent not in INTENT_LABELS or intent != branch:
        raise FlowRejected("invalid intent or route mismatch")
    return intent


def simulate(scenario, graphs, *, attempts=None):
    """Replay one scenario against the parsed graph.

    The scenario supplies the runtime decisions the gates would make:
      intent, research_status (sequence), review, revision (sequence).
    intent_outputs can override the default single matching output in negative cases.
    A revision needs revision_request (then revision_request2, etc.).
    Optional attempts records the simulated inputs for each research visit.
    A user Stop leaves the trace at the interrupted node, without another hop.
    Returns the terminal node label and visited path.
    Raises FlowRejected if a gate label is invalid (anomaly path).
    """
    main = graphs["main"]
    branch = scenario.get("intent")
    if branch not in INTENT_LABELS:
        raise FlowRejected(f"bad intent label: {branch!r}")
    intent = bind_skill_intent(branch, scenario.get("intent_outputs", [branch]))
    node = main["classify_intent"]["branches"][branch]  # capture_request | capture_target
    path = ["classify_intent", node]

    research_status_seq = list(scenario.get("research_status", []))
    revision_seq = list(scenario.get("revision", []))
    retries_used = reviews = 0
    corrections = []
    path += ["define_goal" if intent == "create" else "gather_evidence", "initialize_research", "run_research"]

    def finish(terminal):
        return terminal, path + [terminal, "end_node"]

    while True:
        if not research_status_seq:
            raise FlowRejected("scenario exhausted research_status before resolving run_research")
        status = research_status_seq.pop(0)
        attempt = {"retries_used": retries_used, "corrections": list(corrections), "research_status": status}
        if attempts is not None:
            attempts.append(attempt)
        if status not in RESEARCH_STATUS:
            raise FlowRejected(f"bad research status: {status!r}")
        if status == "complete":
            design = main["assert_research_complete"]["branches"][intent]
            path += ["assert_research_complete", design, "generate_candidate", "validate_candidate"]
            attempt["design"] = design
            reviews += 1
            suffix = str(reviews) if reviews > 1 else ""
            if scenario.get("validation_pass" + suffix, True) is not True:
                raise FlowRejected("validation failed (validate_candidate.step11 sys.assert)")
            path.append("review_candidate")
            review = scenario.get("review" + suffix)
            if review == "stopped":
                return "stopped", path
            if review not in REVIEW_LABELS:
                raise FlowRejected(f"bad review label: {review!r}")
            if review == "rejected":
                return finish("preserve")
            if review == "approved":
                path.append("delivery_scope")
                if (scenario.get("unchanged", True) is not True
                        or scenario.get("approval_used", False) is not False
                        or scenario.get("authority", True) is not True):
                    return finish("preserve")
                if intent == "create":
                    if scenario.get("occupied", False):
                        return finish("preserve")
                else:
                    if scenario.get("can_restore") is not True:
                        return finish("preserve")
                    path.append("approve_replacement")
                    if scenario.get("replacement") == "stopped":
                        return "stopped", path
                    if scenario.get("replacement") != "approved":
                        return finish("preserve")
                    if scenario.get("deletions") and scenario.get("deletions_approved") != scenario["deletions"]:
                        path.append("deliver")
                        return finish("skill_error")
                if scenario.get("write_ready", True) is not True:
                    path.append("deliver")
                    return finish("skill_error")
                return finish("deliver")

            path.append("ask_revision")
            state = scenario.get("input_status" + suffix, "answered")
            if state == "stopped":
                return "stopped", path
            if state != "answered":
                return finish("preserve")
            request = scenario.get("revision_request" + suffix)
            if not isinstance(request, str) or not request.strip():
                path.append("revision_gate")
                return finish("preserve")
            corrections.append(request)

        # Both incomplete research and needs_revision pass this same gate.
        path.append("revision_gate")
        if not revision_seq:
            raise FlowRejected("scenario exhausted revision decisions at revision_gate")
        decision = revision_seq.pop(0)
        if decision not in REVISION_LABELS:
            raise FlowRejected(f"bad revision_gate label: {decision!r}")
        if decision == "stop":
            return finish("preserve")
        if retries_used >= RETRY_LIMIT:
            raise FlowRejected(f"retry bound exceeded: {retries_used} retries already used")
        retries_used += 1
        path.append("run_research")


def recovery_plan(original, reviewed, current, applied, approved_deletions):
    """Classify a simulated failure from snapshots and a confirmed write log.

    File values are SHA-256 strings. A missing key denotes an absent file,
    and a logged None denotes a completed deletion. Never perform writes.
    """
    restore = []
    unresolved = []
    for key in sorted(applied):
        before, after = original.get(key), applied[key]
        parts = Path(key).parts
        if (not parts or Path(key).is_absolute() or ".." in parts
                or any(part.casefold() in CACHE_DIR_NAMES for part in parts)
                or Path(key).suffix.casefold() in CACHE_FILE_SUFFIXES
                or any(value is not None and (not isinstance(value, str) or not re.fullmatch(r"[0-9a-f]{64}", value))
                       for value in (before, after))
                or before == after or reviewed.get(key) != after
                or (after is None and key not in approved_deletions)
                or current.get(key) != after):
            unresolved.append(key)
        else:
            restore.append(key)
    return {"restore": restore, "unresolved": unresolved}


def _verify_path_edges(path, graphs):
    """Confirm every consecutive pair in a simulated path is a real edge or
    a known terminal landing. Returns a list of broken hops (empty = ok)."""
    main = graphs["main"]
    broken = []
    for a, b in zip(path, path[1:]):
        spec = main.get(a, {})
        targets = {t for t, _ in _normal_targets(spec)}
        if a in {"ask_revision", "deliver"} and isinstance(spec, dict):
            targets.add(spec.get("error"))
        if b not in targets:
            broken.append(f"{a} -> {b}")
    return broken


def _is_creator_graph(graphs):
    main = graphs.get("main", {})
    required = {
        "classify_intent",
        "run_research",
        "assert_research_complete",
        "validate_candidate",
        "review_candidate",
        "ask_revision",
        "revision_gate",
    }
    return required.issubset(set(main)) and "research" in graphs


def _normal_targets(spec):
    return [(target, kind) for target, kind in _edges(spec) if kind != "error"]


def run_generic_graph_walk(graphs, report):
    """Explore non-error aisop.main paths for ordinary AISP skills.

    This is intentionally weaker than creator mode: it proves graph shape and
    branch termination, not semantic correctness of model-generated content.
    """
    failures = report["failures"]
    main = graphs.get("main", {})
    if not main:
        failures.append("SIMULATE: aisop.main missing — cannot run generic graph walk")
        return

    start = next(iter(main))
    max_depth = max(len(main) + 5, 10)
    max_paths = 100
    completed = []

    def walk(node, path):
        if len(completed) >= max_paths:
            failures.append(f"GENERIC: path exploration exceeded {max_paths} paths")
            return
        if node not in main:
            failures.append(f"GENERIC: path reached missing node {node!r}")
            return
        if len(path) > max_depth:
            failures.append(f"GENERIC: path exceeded max depth {max_depth}: {' -> '.join(path)}")
            return
        targets = _normal_targets(main[node])
        if not targets:
            completed.append(list(path))
            return
        for target, kind in targets:
            if target in path:
                failures.append(f"GENERIC: cycle detected via {kind}: {' -> '.join(path + [target])}")
                continue
            walk(target, path + [target])

    walk(start, [start])
    for index, path in enumerate(completed, start=1):
        report["normal_paths"].append(
            {
                "name": f"generic path {index}",
                "ok": True,
                "terminal": path[-1],
                "path": path,
            }
        )
    report["static"]["generic_paths_checked"] = len(completed)
    if not completed:
        failures.append("GENERIC: no terminating aisop.main path found")


def run_simulations(graphs, report):
    failures = report["failures"]
    report["simulation_mode"] = "creator_regression"

    # Checking the target set alone misses an approved/rejected label swap.
    decisions = {
        "classify_intent": {"create": "capture_request", "evolve": "capture_target"},
        "run_research": {"complete": "assert_research_complete", "incomplete": "revision_gate"},
        "assert_research_complete": {"create": "design_skill", "evolve": "design_evolution"},
        "review_candidate": {"approved": "delivery_scope", "needs_revision": "ask_revision", "rejected": "preserve"},
        "delivery_scope": {"create": "deliver", "evolve": "approve_replacement", "blocked": "preserve"},
        "approve_replacement": {"approved": "deliver", "rejected": "preserve"},
        "revision_gate": {"retry": "run_research", "stop": "preserve"},
    }
    before = len(failures)
    for node, expected in decisions.items():
        actual = graphs["main"].get(node)
        if not isinstance(actual, dict) or actual.get("branches") != expected:
            failures.append(f"SIMULATE: unexpected decision labels or destinations for {node}")
    if len(failures) != before:
        return

    # (B) normal paths — MUST reach the expected terminal
    normal = [
        ("create complete approved->deliver",
         {"intent": "create", "research_status": ["complete"], "review": "approved"}, "deliver"),
        ("evolve complete approved->deliver",
         {"intent": "evolve", "research_status": ["complete"], "review": "approved",
          "can_restore": True, "replacement": "approved"}, "deliver"),
        ("missing replacement decision preserves the draft",
         {"intent": "evolve", "research_status": ["complete"], "review": "approved",
          "can_restore": True}, "preserve"),
        ("replacement requires a recoverable original",
         {"intent": "evolve", "research_status": ["complete"], "review": "approved",
          "can_restore": False, "replacement": "approved"}, "preserve"),
        ("changed destination invalidates review",
         {"intent": "evolve", "research_status": ["complete"], "review": "approved",
          "unchanged": False, "can_restore": True, "replacement": "approved"}, "preserve"),
        ("approval alone cannot replace",
         {"intent": "evolve", "research_status": ["complete"], "review": "approved",
          "can_restore": True, "replacement": "rejected"}, "preserve"),
        ("no authority to write",
         {"intent": "create", "research_status": ["complete"], "review": "approved", "authority": False}, "preserve"),
        ("review already consumed",
         {"intent": "create", "research_status": ["complete"], "review": "approved", "approval_used": True}, "preserve"),
        ("deletion list not covered by replacement approval",
         {"intent": "evolve", "research_status": ["complete"], "review": "approved", "replacement": "approved",
          "can_restore": True, "deletions": ["obsolete.txt"], "deletions_approved": []}, "skill_error"),
        ("new folder occupied",
         {"intent": "create", "research_status": ["complete"], "review": "approved", "occupied": True}, "preserve"),
        ("incomplete->retry->complete->deliver",
         {"intent": "create", "research_status": ["incomplete", "complete"],
          "revision": ["retry"], "review": "approved"}, "deliver"),
        ("two research retries permitted",
         {"intent": "create", "research_status": ["incomplete", "incomplete", "complete"],
          "revision": ["retry", "retry"], "review": "approved"}, "deliver"),
        ("third incomplete stops",
         {"intent": "create", "research_status": ["incomplete"] * 3,
          "revision": ["retry", "retry", "stop"]}, "preserve"),
        ("two review revisions permitted",
         {"intent": "create", "research_status": ["complete"] * 3, "revision": ["retry", "retry"],
          "review": "needs_revision", "review2": "needs_revision", "review3": "approved",
          "revision_request": "Keep dates", "revision_request2": "Also include owners"}, "deliver"),
        ("two mixed retries permitted",
         {"intent": "create", "research_status": ["incomplete", "complete", "complete"],
          "revision_request": "Include action items",
          "revision": ["retry", "retry"], "review": "needs_revision", "review2": "approved"}, "deliver"),
        ("incomplete->early-stop->preserve",
         {"intent": "create", "research_status": ["incomplete", "incomplete"],
          "revision": ["retry", "stop"]}, "preserve"),
        ("rejected->preserve",
         {"intent": "create", "research_status": ["complete"], "review": "rejected"}, "preserve"),
        ("needs_revision->retry->approved->deliver",
         {"intent": "evolve", "research_status": ["complete", "complete"],
          "revision": ["retry"], "review": "needs_revision", "review2": "approved",
          "revision_request": "Preserve the original title", "can_restore": True, "replacement": "approved"}, "deliver"),
        ("last check failed after both approvals",
         {"intent": "evolve", "research_status": ["complete"], "review": "approved",
          "can_restore": True, "replacement": "approved", "write_ready": False}, "skill_error"),
    ]
    for status in ("cancelled", "unavailable", "error", "timeout", "stopped", "answered"):
        normal.append((f"revision input {status} with no usable correction",
                       {"intent": "create", "research_status": ["complete"], "review": "needs_revision",
                        "input_status": status, "revision_request": "  "},
                       "stopped" if status == "stopped" else "preserve"))
    for name, scenario, expected in normal:
        attempts = []
        try:
            terminal, path = simulate(scenario, graphs, attempts=attempts)
        except FlowRejected as exc:
            failures.append(f"NORMAL[{name}]: unexpectedly REJECTED: {exc}")
            report["normal_paths"].append({"name": name, "ok": False, "reason": str(exc)})
            continue
        broken = _verify_path_edges(path, graphs)
        if terminal != expected:
            failures.append(f"NORMAL[{name}]: reached '{terminal}', expected '{expected}'")
            report["normal_paths"].append({"name": name, "ok": False, "terminal": terminal})
        elif broken:
            failures.append(f"NORMAL[{name}]: path has broken edges: {broken}")
            report["normal_paths"].append({"name": name, "ok": False, "broken_edges": broken})
        else:
            report["normal_paths"].append({"name": name, "ok": True, "terminal": terminal,
                                           "path": path, "attempts": attempts})

    # Synthetic receipts only. Edited files and pre-existing history stay intact.
    old, new, concurrent = "a" * 64, "b" * 64, "c" * 64
    report["recovery"] = recovery_plan(
        {"edited": old, "removed": old, ".version_history/old": old},
        {"edited": new}, {"edited": concurrent, ".version_history/old": old},
        {"edited": new, "removed": None}, {"removed"},
    )
    if report["recovery"] != {"restore": ["removed"], "unresolved": ["edited"]}:
        failures.append("SIMULATE: recovery must leave concurrent edits unresolved")

    # (C) anomaly paths — MUST be REJECTED
    anomalies = [
        ("bad intent",
         {"intent": "fix", "research_status": ["complete"], "review": "approved"}),
        ("bad research status",
         {"intent": "create", "research_status": ["maybe"], "review": "approved"}),
        ("validation fail",
         {"intent": "create", "research_status": ["complete"], "validation_pass": False,
          "review": "approved"}),
        ("bad review label",
         {"intent": "create", "research_status": ["complete"], "review": "looks_fine"}),
        ("bad revision_gate label",
         {"intent": "create", "research_status": ["incomplete"], "revision": ["loop"]}),
        ("research retry bound overflow",
         {"intent": "create", "research_status": ["incomplete"] * 3, "revision": ["retry"] * 3}),
        ("review retry bound overflow",
         {"intent": "create", "research_status": ["complete"] * 3, "revision": ["retry"] * 3,
          "review": "needs_revision", "review2": "needs_revision", "review3": "needs_revision",
          "revision_request": "Keep dates", "revision_request2": "Name owners",
          "revision_request3": "Group by project"}),
        ("mixed retry bound overflow",
         {"intent": "create", "research_status": ["incomplete", "complete", "incomplete"],
          "revision": ["retry"] * 3, "review": "needs_revision", "revision_request": "Keep dates"}),
    ]
    for name, scenario in anomalies:
        try:
            terminal, _ = simulate(scenario, graphs)
        except FlowRejected as exc:
            report["anomaly_paths"].append({"name": name, "rejected": True, "reason": str(exc)})
            continue
        # not rejected -> the anomaly leaked through; that is a FAILURE
        failures.append(f"ANOMALY[{name}]: NOT rejected (reached '{terminal}') — simulator gap")
        report["anomaly_paths"].append({"name": name, "rejected": False, "terminal": terminal})


# ============================================================================
# main
# ============================================================================
def main(argv=None):
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="backslashreplace")
    parser = argparse.ArgumentParser(
        description="Static + control-flow simulation regression for the AISP skill."
    )
    parser.add_argument("skill_root", nargs="?", default=".",
                        help="Skill root directory containing aisp.aisop.json (default '.').")
    args = parser.parse_args(argv)

    skill_root = Path(args.skill_root).resolve()
    report = {
        "skill_root": str(skill_root),
        "static": {},
        "normal_paths": [],
        "anomaly_paths": [],
        "failures": [],
        "pass": False,
    }

    try:
        system, user = load_skill(skill_root)
    except Exception as exc:  # noqa: BLE001
        report["failures"].append(f"LOAD: {exc}")
        print(json.dumps(report, indent=2, ensure_ascii=False))
        return 1

    graphs = check_static(system, user, report)
    check_readme_projection(skill_root, report)
    check_skill_md_projection(skill_root, report)
    check_no_cache_residue(skill_root, report)

    if graphs.get("main") and _is_creator_graph(graphs):
        run_simulations(graphs, report)
    elif graphs.get("main"):
        report["simulation_mode"] = "generic_graph_walk"
        run_generic_graph_walk(graphs, report)
    elif graphs:
        report["failures"].append("SIMULATE: empty aisop.main — cannot run path simulation")

    report["pass"] = not report["failures"]
    report["summary"] = {
        "static_failures": sum(1 for f in report["failures"] if f.startswith("STATIC")),
        "normal_ok": sum(1 for p in report["normal_paths"] if p.get("ok")),
        "normal_total": len(report["normal_paths"]),
        "anomaly_rejected": sum(1 for p in report["anomaly_paths"] if p.get("rejected")),
        "anomaly_total": len(report["anomaly_paths"]),
        "total_failures": len(report["failures"]),
        "simulation_mode": report.get("simulation_mode"),
    }
    print(json.dumps(report, indent=2, ensure_ascii=False))
    return 0 if report["pass"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
