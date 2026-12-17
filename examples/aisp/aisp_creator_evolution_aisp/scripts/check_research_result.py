#!/usr/bin/env python3
"""Check a research result or prepare one research input from explicit stdin data."""
from __future__ import annotations

import argparse
from collections import Counter
import json
import sys
from typing import Any


def strict_json_loads(text: str) -> Any:
    def unique(pairs):
        value = {}
        for key, item in pairs:
            if key in value:
                raise ValueError(f"duplicate JSON key: {key}")
            value[key] = item
        return value

    def reject(value):
        raise ValueError(f"non-JSON numeric constant: {value}")

    return json.loads(text, object_pairs_hook=unique, parse_constant=reject)


def check_result(value: Any) -> list[str]:
    if not isinstance(value, dict):
        return ["research_result must be an object"]
    errors = []
    if value.get("status") not in ("complete", "incomplete"):
        errors.append("status must be complete or incomplete")
    for field in ("findings", "citations"):
        if not isinstance(value.get(field), list):
            errors.append(f"{field} must be an array")
    for finding in value.get("findings", []) if isinstance(value.get("findings"), list) else []:
        if not isinstance(finding, dict) or not isinstance(finding.get("claim"), str):
            errors.append("each finding must have a string claim")
    for citation in value.get("citations", []) if isinstance(value.get("citations"), list) else []:
        if not isinstance(citation, dict) or any(
            not isinstance(citation.get(key), str) or not citation[key] for key in ("id", "source")
        ):
            errors.append("each citation must have non-empty string id and source")
    return errors


def _citation_issues(refs, path: str, counts: Counter[str]) -> list[dict[str, str]]:
    if not isinstance(refs, list):
        return [{"code": "invalid_citation_ids", "path": path}]
    if not refs:
        return [{"code": "missing_citation_ids", "path": path}]

    issues = []
    for index, ref in enumerate(refs):
        if not isinstance(ref, str) or not ref:
            code = "invalid_citation_id"
        elif not counts[ref]:
            code = "unknown_citation_id"
        elif counts[ref] > 1:
            code = "ambiguous_citation_id"
        else:
            continue
        issues.append({"code": code, "path": f"{path}[{index}]"})
    return issues


def check_citations(value: dict[str, Any]) -> list[dict[str, str]]:
    """After envelope validation, check exact citation identifiers and their references."""
    counts = Counter(citation["id"] for citation in value["citations"])
    seen = set()
    issues = []
    for i, citation in enumerate(value["citations"]):
        if citation["id"] in seen:
            issues.append({"code": "duplicate_citation_id", "path": f"citations[{i}].id"})
        seen.add(citation["id"])

    for i, finding in enumerate(value["findings"]):
        issues.extend(_citation_issues(finding.get("citation_ids", []), f"findings[{i}].citation_ids", counts))

    conflicts = value.get("conflicts", [])
    if not isinstance(conflicts, list):
        return issues + [{"code": "invalid_conflicts", "path": "conflicts"}]
    for i, conflict in enumerate(conflicts):
        path = f"conflicts[{i}].positions"
        positions = conflict.get("positions") if isinstance(conflict, dict) else None
        if not isinstance(positions, list) or len(positions) < 2:
            issues.append({"code": "invalid_conflict_positions", "path": path})
            continue
        for j, position in enumerate(positions):
            if not isinstance(position, dict):
                issues.append({"code": "invalid_conflict_position", "path": f"{path}[{j}]"})
                continue
            issues.extend(_citation_issues(position.get("citation_ids", []), f"{path}[{j}].citation_ids", counts))
    return issues


_INITIAL = {"research_mode", "original_request", "current_requirements", "constraints", "allow_web_research"}
_LOCAL = {"source_material", "target_skill_path"}
_PROGRESS = {"accepted_corrections", "revision_request", "gaps", "retries_used",
             "prior_approvals_valid", "result_write_path"}


def _text(value):
    return isinstance(value, str) and bool(value.strip())


def _requirements(current, changes):
    """Merge named business requirements only. Interpretation belongs to the caller."""
    if not isinstance(changes, dict) or not changes:
        raise ValueError("require explicit, unambiguous requirements")
    result = current.copy()
    for key, value in changes.items():
        if not _text(key) or key != key.strip() or key in _INITIAL | _LOCAL | _PROGRESS:
            raise ValueError("invalid requirement name or attempted control change")
        if value is None and key in result:
            del result[key]
        elif _text(value):
            result[key] = value
        else:
            raise ValueError("invalid requirement or unknown removal")
    if not result or ("result_action" in result and result["result_action"] not in ("preview", "save")):
        raise ValueError("empty requirements or unresolved result action")
    return result


def _write_path(requirements):
    # This describes the candidate's required behavior. It grants no authority.
    return {"preview": "forbidden", "save": "after_confirmation"}.get(requirements.get("result_action"))


def _texts(values):
    return isinstance(values, list) and all(_text(item) for item in values)


def prepare_research(value, *, initial):
    """Start once or replace the complete mapping from its last value and one event."""
    if not isinstance(value, dict):
        raise ValueError("expected an input object")
    state = value if initial else value.get("previous")
    required = _INITIAL if initial else _INITIAL | _PROGRESS
    if not isinstance(state, dict) or not required <= state.keys() <= required | _LOCAL:
        raise ValueError("missing or unexpected research input fields")
    mode = state["research_mode"]
    if (mode not in ("create", "evolve") or not _text(state["original_request"])
            or not _texts(state["constraints"]) or type(state["allow_web_research"]) is not bool
            or (mode == "evolve") != ("target_skill_path" in state)
            or any(not _text(state[key]) for key in _LOCAL & state.keys())):
        raise ValueError("invalid initial request or research scope")
    current = _requirements({}, state["current_requirements"])
    if initial:
        return dict(state, retries_used=0, accepted_corrections=[], revision_request=None, gaps=[],
                    prior_approvals_valid=False, result_write_path=_write_path(current))

    count = state["retries_used"]
    history = state["accepted_corrections"]
    last = state["revision_request"]
    if (type(count) is not int or not 0 <= count < 2 or not _texts(history) or len(history) > count
            or not _texts(state["gaps"]) or (count == 0 and state["gaps"])
            or state["prior_approvals_valid"] is not False
            or state["result_write_path"] != _write_path(current)
            or (last is not None and (not history or history[-1] != last))
            or (last is None and count and (not state["gaps"] or len(history) == count))):
        raise ValueError("inconsistent research input or retry limit reached")
    keys = {"previous", "status", "gaps"}
    gaps = value.get("gaps")
    if not _texts(gaps):
        raise ValueError("expected the current research gaps")
    answer = None
    if value.get("status") == "incomplete":
        if value.keys() != keys or not gaps:
            raise ValueError("need a recoverable gap without a revision")
    elif value.get("status") == "complete":
        answer = value.get("revision_request")
        if value.keys() != keys | {"revision_request", "changes"} or not _text(answer):
            raise ValueError("need the current answer and only its changes")
        current = _requirements(current, value["changes"])
        history = [*history, answer]
    else:
        raise ValueError("unknown research status")
    return dict(state, current_requirements=current, retries_used=count + 1, gaps=gaps,
                revision_request=answer, accepted_corrections=history, prior_approvals_valid=False,
                result_write_path=_write_path(current))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--check-citations", action="store_true",
                      help="include exact reference diagnostics; exit status still reports the envelope")
    mode.add_argument("--prepare-research", choices=("initial", "retry"),
                      help="emit the full next input from the request or previous input and one change")
    args = parser.parse_args(argv)
    try:
        value = strict_json_loads(sys.stdin.buffer.read().decode("utf-8-sig"))
        if args.prepare_research:
            print(json.dumps(prepare_research(value, initial=args.prepare_research == "initial")))
            return 0
        errors = check_result(value)
    except (ValueError, UnicodeError, RecursionError) as exc:
        errors = [f"Invalid research input: {exc}" if args.prepare_research else f"Invalid JSON input: {exc}"]
    result = {"valid": not errors, "errors": errors}
    if args.check_citations:
        result["citation_issues"] = None if errors else check_citations(value)
    print(json.dumps(result))
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
