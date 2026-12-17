#!/usr/bin/env python3
"""Static preflight and executable regression gate for trusted AISP candidates.

This checker includes authoritative static M1-M7 validation and checks exposed
by real candidate generation:

* a fresh draft below an explicitly supplied run workspace, separate from
  the creator package; this gate never approves an installation or replacement
* deterministic README and SKILL.md projections
* no candidate-internal aisp/ wrapper; any parent-level aisp/ registry is fixed
  external infrastructure outside creator scope
* mandatory same-folder SKILL.md executor interface (M7), without opt-out;
  legacy EC7 WARNs also remain release-blocking for generated candidates
* replayable behavior evidence for executable script resources
* reviewable behavior cases for non-script / model-mediated skills
* parseable schema resources and behavior-case input parameter alignment
* neutral candidate id / folder / SKILL.md name for known third-party source identity terms

Replay requires an empty, separately authorized private directory supplied
by the caller. The gate creates a temporary copy there, checks it after each
case and reads the draft back before accepting the result.
Script cases execute code with the caller's permissions: this is NOT a sandbox
or a read-only/no-network guarantee. Review/trust the tools, scripts and argv,
and use an appropriately isolated host. Exit code 0 = pass, 1 = fail.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import re
import shutil
import stat
import subprocess
import sys
import tempfile
from pathlib import Path, PurePosixPath
from typing import Any


RELEASE_BLOCKING_EC7_WARNS = {
    "AISP_W_EC7_PROTOCOL",
    "AISP_W_EC7_BRIDGE_MODE",
    "AISP_W_EC7_RUNTIME_BOUNDARY",
    "AISP_W_EC7_LOGIC_COPY",
}
SCRIPT_MODES = {"execute_only", "read_and_execute"}
SCRIPT_CASE_KINDS = {"positive", "boundary", "failure"}
BEHAVIOR_CASE_KINDS = {"positive", "boundary", "failure"}
CACHE_DIR_NAMES = {"__pycache__", ".evolution_snapshot", ".version_history", ".execution_cache", ".soulrun_cache"}
CACHE_FILE_SUFFIXES = {".pyc", ".pyo"}
RESERVED_SOURCE_NAME_TERMS = {"anthropic", "claude"}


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


def add(report: dict[str, Any], severity: str, code: str, message: str, path: Path | None = None) -> None:
    item: dict[str, Any] = {"severity": severity, "code": code, "message": message}
    if path is not None:
        item["path"] = str(path).replace("\\", "/")
    report["results"].append(item)


def has_failures(report: dict[str, Any]) -> bool:
    return any(item["severity"] == "FAIL" for item in report["results"])


def confined_path(base: Path, relative: str) -> Path:
    if not isinstance(relative, str) or not relative:
        raise ValueError("path must be a non-empty relative string")
    normalized = relative.replace("\\", "/")
    if normalized.startswith("/") or re.match(r"^[A-Za-z][A-Za-z0-9+.-]*:", normalized) or ".." in normalized.split("/"):
        raise ValueError("path must stay inside its declared resource scope")
    resolved = (base / normalized).resolve()
    resolved.relative_to(base.resolve())
    return resolved


def load_skill(candidate_root: Path, report: dict[str, Any]) -> tuple[dict[str, Any], dict[str, Any]]:
    skill_file = candidate_root / "aisp.aisop.json"
    if not skill_file.is_file():
        add(report, "FAIL", "AISP_E_CANDIDATE_MISSING", "candidate root has no aisp.aisop.json", skill_file)
        return {}, {}
    try:
        skill_file = confined_path(candidate_root, "aisp.aisop.json")
        doc = strict_json_loads(skill_file.read_text(encoding="utf-8-sig"))
    except Exception as exc:  # noqa: BLE001
        add(report, "FAIL", "AISP_E_CANDIDATE_JSON", f"cannot parse aisp.aisop.json: {exc}", skill_file)
        return {}, {}
    if not isinstance(doc, list) or len(doc) != 2:
        add(report, "FAIL", "AISP_E_CANDIDATE_SHAPE", "aisp.aisop.json must be a two-message array", skill_file)
        return {}, {}
    system = doc[0].get("content") if isinstance(doc[0], dict) else {}
    user = doc[1].get("content") if isinstance(doc[1], dict) else {}
    return (system if isinstance(system, dict) else {}, user if isinstance(user, dict) else {})


def child_environment() -> dict[str, str]:
    """Pass launcher essentials only. The child still has normal OS access."""
    env = {key: os.environ[key] for key in ("SYSTEMROOT", "WINDIR", "TEMP", "TMP", "TMPDIR")
           if key in os.environ}
    env.update(PYTHONIOENCODING="utf-8", PYTHONUTF8="1", PYTHONDONTWRITEBYTECODE="1",
               PYTHONNOUSERSITE="1", PATH=str(Path(sys.executable).parent) + os.pathsep + os.defpath)
    return env


def run_process(argv: list[str], cwd: Path, stdin: str | None = None, timeout: int = 30,
                *, replay_root: Path | None = None) -> dict[str, Any]:
    if replay_root is not None:
        # script_argv has already bound python -B <absolute script>. Rebase
        # both the script and cwd, leaving the case's own arguments intact.
        script = Path(argv[2]).relative_to(cwd.resolve())
        argv = [*argv[:2], str(replay_root / script), *argv[3:]]
        cwd = replay_root
    proc = subprocess.run(
        argv,
        cwd=str(cwd),
        input=stdin,
        text=True,
        encoding="utf-8",
        env=child_environment(),
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        timeout=timeout,
        check=False,
    )
    return {
        "argv": argv,
        "exit_code": proc.returncode,
        "stdout": proc.stdout,
        "stderr": proc.stderr,
    }


def check_location(candidate_root: Path, creator_root: Path, workspace: Path, report: dict[str, Any]) -> None:
    expected_parent = workspace.resolve()
    actual_parent = candidate_root.parent.resolve()
    if (not workspace.is_absolute() or actual_parent != expected_parent
            or candidate_root.is_relative_to(creator_root)
            or creator_root.is_relative_to(candidate_root)):
        add(
            report,
            "FAIL",
            "AISP_E_CANDIDATE_LOCATION",
            f"draft must be directly in the absolute run workspace {expected_parent} and separate from Creator",
            candidate_root,
        )


def check_reference_tools(candidate_root: Path, creator_root: Path, report: dict[str, Any]) -> None:
    validator = creator_root / "aisp_reference_tools" / "aisp_validate.py"
    readme = creator_root / "aisp_reference_tools" / "aisp_readme.py"
    skill_md = creator_root / "aisp_reference_tools" / "aisp_skill_md.py"
    bridge = creator_root / "aisp_reference_tools" / "aisp_validate_agent_skill_bridge.py"
    for script in (validator, readme, skill_md, bridge):
        if not script.is_file():
            add(report, "FAIL", "AISP_E_CANDIDATE_TOOL_MISSING", f"missing checker {script}", script)
            return

    proc = run_process([sys.executable, "-B", str(validator), "--json", "--strict-readme", str(candidate_root)], creator_root)
    report["artifacts"]["reference_validator"] = {
        "exit_code": proc["exit_code"],
        "stdout": proc["stdout"].strip(),
        "stderr": proc["stderr"].strip(),
    }
    if proc["exit_code"] != 0:
        add(report, "FAIL", "AISP_E_CANDIDATE_REFERENCE_VALIDATION", "reference validator failed", candidate_root)
    else:
        try:
            payload = strict_json_loads(proc["stdout"])
            reports = payload.get("reports") if isinstance(payload, dict) else None
            if not isinstance(reports, list) or not reports or any(
                not isinstance(item, dict) or item.get("conformant") is not True
                or not isinstance(item.get("results"), list) or not item["results"]
                or type(item.get("fail_count")) is not int or item["fail_count"] != 0 for item in reports
            ):
                raise ValueError("reference output is not a conformant JSON report")
            for item in reports:
                for result in item["results"]:
                    # A conformant native report may contain INFO/true and WARN/false only.
                    if (not isinstance(result, dict) or result.get("severity") not in ("INFO", "WARN")
                            or result.get("passed") is not (result["severity"] == "INFO")
                            or not isinstance(result.get("code"), str) or not result["code"].strip()):
                        raise ValueError("reference output contains a failed or malformed result")
                    if result["severity"] == "WARN":
                        add(report, "WARN", result["code"],
                            "Reference validator: " + str(result.get("message", "warning")), candidate_root)
        except (ValueError, RecursionError) as exc:
            add(report, "FAIL", "AISP_E_CANDIDATE_REFERENCE_VALIDATION", str(exc), candidate_root)

    proc = run_process([sys.executable, "-B", str(readme), str(candidate_root), "--check"], creator_root)
    report["artifacts"]["readme_check"] = {
        "exit_code": proc["exit_code"],
        "stdout": proc["stdout"].strip(),
        "stderr": proc["stderr"].strip(),
    }
    if proc["exit_code"] != 0:
        add(report, "FAIL", "AISP_E_CANDIDATE_README_DRIFT", "README.md is not the deterministic AISP projection", candidate_root / "README.md")

    proc = run_process([sys.executable, "-B", str(skill_md), str(candidate_root), "--check"], creator_root)
    report["artifacts"]["skill_md_check"] = {
        "exit_code": proc["exit_code"],
        "stdout": proc["stdout"].strip(),
        "stderr": proc["stderr"].strip(),
    }
    if proc["exit_code"] != 0:
        add(report, "FAIL", "AISP_E_CANDIDATE_SKILL_MD_DRIFT", "SKILL.md is not the deterministic M7 executor interface", candidate_root / "SKILL.md")


def check_no_internal_aisp_wrapper(candidate_root: Path, report: dict[str, Any]) -> None:
    internal = candidate_root / "aisp"
    if internal.exists():
        add(
            report,
            "FAIL",
            "AISP_E_CANDIDATE_INTERNAL_AISP_WRAPPER",
            "candidate packages must not contain an internal aisp/ wrapper; parent-level aisp/ infrastructure is external to this creator",
            internal,
        )


def iter_skill_md(candidate_root: Path) -> list[Path]:
    return sorted(path for path in candidate_root.rglob("SKILL.md") if ".git" not in path.parts)


def _blocked_source_terms(value: str) -> list[str]:
    text = value.lower().replace("_", "-")
    return sorted(term for term in RESERVED_SOURCE_NAME_TERMS if term in text)


def _read_sidecar_name(sidecar: Path) -> str:
    lines = confined_path(sidecar.parent, sidecar.name).read_text(encoding="utf-8-sig").splitlines()
    for line in lines:
        stripped = line.strip()
        if stripped.startswith("name:"):
            return stripped.split(":", 1)[1].strip().strip('"\'')
        if stripped == "---" and line != lines[0]:
            break
    return ""


def check_source_name_neutrality(candidate_root: Path, system: dict[str, Any], report: dict[str, Any]) -> None:
    """Keep source/platform identity out of distributable package identifiers.

    Attribution belongs in resources/references, not in package id, folder name,
    or Agent Skills sidecar trigger name. This prevents converted third-party
    skills from looking like official platform/vendor skills.
    """
    checks = {
        "folder": candidate_root.name,
        "system.id": str(system.get("id", "")),
    }
    sidecar = candidate_root / "SKILL.md"
    if sidecar.is_file():
        checks["SKILL.md name"] = _read_sidecar_name(sidecar)
    for label, value in checks.items():
        blocked = _blocked_source_terms(value)
        if blocked:
            add(
                report,
                "FAIL",
                "AISP_E_CANDIDATE_SOURCE_NAME_LEAK",
                f"{label} contains reserved third-party source identity term(s) {blocked}; use a neutral adapter id/name and keep source attribution in resources/references",
                candidate_root if label != "SKILL.md name" else sidecar,
            )


def check_sidecar(
    candidate_root: Path,
    creator_root: Path,
    report: dict[str, Any],
) -> None:
    sidecars = iter_skill_md(candidate_root)
    for sidecar in sidecars:
        rel_parts = sidecar.relative_to(candidate_root).parts
        rel_text = "/".join(rel_parts)
        if sidecar.parent != candidate_root:
            add(report, "FAIL", "AISP_E_CANDIDATE_SIDECAR_LOCATION", "SKILL.md must be same-folder with aisp.aisop.json", sidecar)
        if "examples" in rel_parts and "agent_skills_examples" in rel_parts:
            add(report, "FAIL", "AISP_E_CANDIDATE_EXTERNAL_BRIDGE", "old examples/agent_skills_examples bridge layout is forbidden", sidecar)
        if "/aisp/" in f"/{rel_text}/":
            add(report, "FAIL", "AISP_E_CANDIDATE_NESTED_BRIDGE", "nested aisp/<id> bridge package layout is forbidden", sidecar)
    if not (candidate_root / "SKILL.md").is_file():
        add(
            report,
            "FAIL",
            "AISP_E_CANDIDATE_SIDECAR_MISSING_DEFAULT",
            "M7 requires a same-folder SKILL.md executor interface; no opt-out is permitted",
            candidate_root / "SKILL.md",
        )
        return

    bridge_validator = creator_root / "aisp_reference_tools" / "aisp_validate_agent_skill_bridge.py"
    proc = run_process([sys.executable, "-B", str(bridge_validator), "--json", str(candidate_root)], creator_root)
    try:
        payload = strict_json_loads(proc["stdout"])
        report["artifacts"]["bridge_validator"] = payload
        if proc["exit_code"] != 0 or not isinstance(payload, dict) or payload.get("conformant") is not True:
            raise ValueError("Agent Skills sidecar validation failed")
        summary = payload.get("summary")
        if not isinstance(summary, dict) or type(summary.get("fail")) is not int or summary["fail"] != 0:
            raise ValueError("Bridge success claim has a missing/invalid/nonzero failure count")
        reports = payload.get("reports")
        if not isinstance(reports, list) or not reports:
            raise ValueError("Bridge success claim has no validation reports")
        results = []
        for item in reports:
            if not isinstance(item, dict) or item.get("conformant") is not True:
                raise ValueError("Bridge success claim contains a failed or malformed report")
            counts = item.get("summary")
            if not isinstance(counts, dict) or type(counts.get("fail")) is not int or counts["fail"] != 0:
                raise ValueError("Bridge report has a missing/invalid/nonzero failure count")
            entries = item.get("results")
            if not isinstance(entries, list) or not entries:
                raise ValueError("Bridge report has no result entries")
            if any(not isinstance(entry, dict) or entry.get("severity") not in {"FAIL", "WARN", "INFO"}
                   or not isinstance(entry.get("passed"), bool) or not isinstance(entry.get("code"), str)
                   or entry["severity"] == "FAIL" for entry in entries):
                raise ValueError("Bridge success claim contains failed or malformed results")
            results.extend(entries)
    except (ValueError, TypeError, RecursionError) as exc:
        add(report, "FAIL", "AISP_E_CANDIDATE_BRIDGE_VALIDATION", str(exc), candidate_root / "SKILL.md")
        return
    for result in results:
        if result.get("code") in RELEASE_BLOCKING_EC7_WARNS:
            add(
                report,
                "FAIL",
                "AISP_E_CANDIDATE_BRIDGE_WARN_RELEASE_BLOCK",
                f"release-blocking EC7 warning: {result.get('code')}",
                candidate_root / "SKILL.md",
            )
        elif result["severity"] == "WARN":
            add(report, "WARN", result["code"], "Bridge validator: " + str(result.get("message", "warning")), candidate_root / "SKILL.md")


def resource_key(path: str) -> str:
    """Use the §13 comparison spelling, retaining case, dotfiles and any forbidden '..'."""
    return PurePosixPath(path.replace("\\", "/")).as_posix()


def script_resources(user: dict[str, Any]) -> list[dict[str, Any]]:
    # §13 leaves kind open. Only mode identifies the executable inventory.
    return [
        resource
        for resource in contract_resources(user)
        if isinstance(resource.get("mode"), str)
        and resource.get("mode") in SCRIPT_MODES
        and isinstance(resource.get("path"), str)
    ]


def evidence_paths(user: dict[str, Any]) -> set[str]:
    """Creator requires the evidence file itself to be a read-only eval resource."""
    return {
        resource_key(resource["path"])
        for resource in contract_resources(user)
        if isinstance(resource.get("path"), str)
        and resource.get("kind") == "eval"
        and resource.get("mode") == "read_only"
    }


def contract_resources(user: dict[str, Any]) -> list[dict[str, Any]]:
    contract = user.get("aisp_contract") if isinstance(user.get("aisp_contract"), dict) else {}
    resources = contract.get("resources") if isinstance(contract.get("resources"), list) else []
    return [resource for resource in resources if isinstance(resource, dict)]


def schema_resources(user: dict[str, Any]) -> list[dict[str, Any]]:
    return [
        resource
        for resource in contract_resources(user)
        if resource.get("kind") == "schema" and isinstance(resource.get("path"), str)
    ]


def check_schema_resources(candidate_root: Path, user: dict[str, Any], report: dict[str, Any]) -> None:
    schemas = schema_resources(user)
    report["artifacts"]["schema_resources"] = [schema.get("path") for schema in schemas]
    for resource in schemas:
        rel = resource["path"].replace("\\", "/")
        scope = resource.get("scope", "skill")
        if scope not in ("skill", "shared"):
            add(report, "FAIL", "AISP_E_CANDIDATE_SCHEMA_SHAPE", "schema resource scope is invalid", candidate_root)
            continue
        try:
            base = candidate_root.parent / "_shared" if scope == "shared" else candidate_root
            if scope == "shared":
                base.resolve().relative_to(candidate_root.parent.resolve())
            path = confined_path(base, rel)
        except (ValueError, OSError, RuntimeError):
            add(report, "FAIL", "AISP_E_CANDIDATE_SCHEMA_SHAPE", "schema path escapes its declared scope", candidate_root)
            continue
        if not path.is_file():
            add(report, "FAIL", "AISP_E_CANDIDATE_SCHEMA_MISSING", f"schema resource does not exist: {rel}", path)
            continue
        try:
            doc = strict_json_loads(path.read_text(encoding="utf-8-sig"))
        except Exception as exc:  # noqa: BLE001
            add(report, "FAIL", "AISP_E_CANDIDATE_SCHEMA_JSON", f"schema resource is not valid JSON: {exc}", path)
            continue
        if not isinstance(doc, dict):
            add(report, "FAIL", "AISP_E_CANDIDATE_SCHEMA_SHAPE", "schema resource must be a JSON object", path)
            continue
        if "$schema" not in doc:
            add(report, "FAIL", "AISP_E_CANDIDATE_SCHEMA_DIALECT", "schema resource must declare $schema", path)
        if not any(key in doc for key in ("type", "properties", "oneOf", "anyOf", "allOf", "$ref")):
            add(report, "FAIL", "AISP_E_CANDIDATE_SCHEMA_SHAPE", "schema resource lacks recognizable JSON Schema constraint keywords", path)


def load_script_evidence(candidate_root: Path, report: dict[str, Any]) -> dict[str, Any] | None:
    try:
        path = confined_path(candidate_root, "evals/script-behavior.json")
    except (ValueError, OSError, RuntimeError):
        add(report, "FAIL", "AISP_E_CANDIDATE_SCRIPT_EVIDENCE_SHAPE", "script evidence escapes the candidate", candidate_root)
        return None
    if not path.is_file():
        add(report, "FAIL", "AISP_E_CANDIDATE_SCRIPT_EVIDENCE_MISSING", "script resources require evals/script-behavior.json", path)
        return None
    try:
        doc = strict_json_loads(path.read_text(encoding="utf-8-sig"))
    except Exception as exc:  # noqa: BLE001
        add(report, "FAIL", "AISP_E_CANDIDATE_SCRIPT_EVIDENCE_JSON", f"script behavior evidence is not valid JSON: {exc}", path)
        return None
    if not isinstance(doc, dict):
        add(report, "FAIL", "AISP_E_CANDIDATE_SCRIPT_EVIDENCE_JSON", "script behavior evidence must be an object", path)
        return None
    return doc


def script_argv(root: Path, rel: str, argv: list[Any]) -> list[str] | None:
    """Bind this Creator's Python replay to the declared file, never just a data argument."""
    if not argv or argv[0] not in ("python", "python3", "py"):
        return None
    index = 2 if argv[1:2] == ["-B"] else 1
    if len(argv) <= index or argv[index].startswith("-") or resource_key(argv[index]) != resource_key(rel):
        return None
    try:
        script = confined_path(root, rel)
    except (ValueError, OSError, RuntimeError):
        return None
    return [sys.executable, "-B", str(script), *argv[index + 1:]]


def case_matches(proc: dict[str, Any], case: dict[str, Any]) -> list[str]:
    failures: list[str] = []
    expected_exit = case.get("expected_exit", 0)
    if proc["exit_code"] != expected_exit:
        failures.append(f"exit {proc['exit_code']} != expected {expected_exit}")
    stdout = proc["stdout"]
    for needle in case.get("expect_stdout_contains", []) or []:
        if isinstance(needle, str) and needle not in stdout:
            failures.append("stdout missing a required value")
    for needle in case.get("forbid_stdout_contains", []) or []:
        if isinstance(needle, str) and needle in stdout:
            failures.append("stdout contains a forbidden value")
    return failures


def script_case_errors(case: Any) -> list[str]:
    if not isinstance(case, dict):
        return ["case must be an object"]
    errors = []
    if not isinstance(case.get("name"), str) or not case["name"].strip():
        errors.append("case name must be a non-empty string")
    if not isinstance(case.get("kind"), str) or case["kind"] not in SCRIPT_CASE_KINDS:
        errors.append("case kind must be positive, boundary or failure")
    argv = case.get("argv")
    if not isinstance(argv, list) or not argv or not all(isinstance(arg, str) for arg in argv):
        errors.append("argv must be a non-empty string array")
    if not isinstance(case.get("stdin", ""), str):
        errors.append("stdin must be a string")
    expected_exit = case.get("expected_exit", 0)
    if not isinstance(expected_exit, int) or isinstance(expected_exit, bool):
        errors.append("expected_exit must be an integer")
    timeout = case.get("timeout_seconds", 10)
    if not isinstance(timeout, (int, float)) or isinstance(timeout, bool) or timeout <= 0 or (
        isinstance(timeout, float) and not math.isfinite(timeout)
    ):
        errors.append("timeout_seconds must be a finite positive number")
    for field in ("expect_stdout_contains", "forbid_stdout_contains"):
        if field in case and (not isinstance(case[field], list) or any(not isinstance(item, str) for item in case[field])):
            errors.append(f"{field} must be an array of strings")
    return errors


def replay_inventory(root: Path) -> dict[str, str]:
    """Include generated files and extra files, which the protocol manifest may omit."""
    root = root.resolve(strict=True)
    inventory = {}
    pending = [root]
    while pending:
        for path in pending.pop().iterdir():
            key = path.relative_to(root).as_posix()
            info = path.lstat()
            if stat.S_ISLNK(info.st_mode):
                # A preserved link must resolve inside this particular copy.
                path.resolve(strict=True).relative_to(root)
                inventory[key] = "link:" + os.readlink(path)
            elif getattr(info, "st_reparse_tag", 0):
                raise ValueError(f"Cannot copy reparse point for replay: {key}")
            elif stat.S_ISDIR(info.st_mode):
                inventory[key] = "directory"
                pending.append(path)
            elif stat.S_ISREG(info.st_mode):
                with path.open("rb") as stream:
                    inventory[key] = hashlib.file_digest(stream, "sha256").hexdigest()
            else:
                raise ValueError(f"Cannot copy special file for replay: {key}")
    return inventory


def check_inventory(root: Path, expected: dict[str, str], report: dict[str, Any], stage: str) -> bool:
    try:
        actual = replay_inventory(root)
    except (OSError, RuntimeError, ValueError) as exc:
        add(report, "FAIL", "AISP_E_CANDIDATE_INPUT", f"{stage}: cannot verify package content: {exc}", root)
        return False
    if actual == expected:
        return True
    changed = sorted(key for key in expected.keys() | actual.keys() if expected.get(key) != actual.get(key))
    add(report, "FAIL", "AISP_E_CANDIDATE_REPLAY_DRIFT", f"{stage}: package content changed: {changed}", root)
    return False


def private_replay_dir(workspace: Path | None, draft_parent: Path, creator: Path) -> Path | None:
    """Check placement only. The host must grant access and keep this directory private."""
    if workspace is None or not workspace.is_absolute():
        return None
    try:
        root = workspace.resolve(strict=True)
        if (not root.is_dir() or workspace.is_symlink()
                or getattr(workspace.lstat(), "st_reparse_tag", 0)):
            return None
        for reserved in (draft_parent.resolve(), creator.resolve()):
            if root.is_relative_to(reserved) or reserved.is_relative_to(root):
                return None
        return None if any(root.iterdir()) else root
    except (OSError, RuntimeError):
        return None


def check_script_behavior(candidate_root: Path, user: dict[str, Any], report: dict[str, Any],
                          *, original: dict[str, str] | None = None,
                          replay_workspace: Path | None = None,
                          creator_root: Path = Path(__file__).resolve().parents[1]) -> None:
    if has_failures(report):
        report["artifacts"]["script_cases_skipped"] = "static preflight failed"
        return
    # A directory may resolve shared files. This gate delivers the skill alone.
    for resource in contract_resources(user):
        if resource.get("scope", "skill") == "shared":
            add(report, "FAIL", "AISP_E_CANDIDATE_SHARED_RESOURCE",
                "Copy the shared resource into this draft, update scope, references and digest, then recheck.",
                candidate_root)
            report["artifacts"]["script_cases_skipped"] = "standalone package required"
            return
    scripts = script_resources(user)
    report["artifacts"]["script_resources"] = [script.get("path") for script in scripts]
    if not scripts:
        return
    if "evals/script-behavior.json" not in evidence_paths(user):
        add(
            report,
            "FAIL",
            "AISP_E_CANDIDATE_SCRIPT_EVIDENCE_UNDECLARED",
            "evals/script-behavior.json must be declared in aisp_contract.resources with kind=eval and mode=read_only",
            candidate_root / "evals" / "script-behavior.json",
        )
    evidence = load_script_evidence(candidate_root, report)
    if evidence is None:
        return
    entries = evidence.get("scripts")
    if not isinstance(entries, list):
        add(report, "FAIL", "AISP_E_CANDIDATE_SCRIPT_EVIDENCE_SHAPE", "script behavior evidence must have scripts[]", candidate_root / "evals" / "script-behavior.json")
        return
    declared = {resource_key(resource["path"]) for resource in scripts}
    by_path = {}
    for entry in entries:
        if not isinstance(entry, dict) or not isinstance(entry.get("path"), str) or not entry["path"]:
            add(report, "FAIL", "AISP_E_CANDIDATE_SCRIPT_EVIDENCE_SHAPE", "each scripts[] entry must have a string path", candidate_root)
            continue
        key = resource_key(entry["path"])
        if key not in declared:
            add(report, "FAIL", "AISP_E_CANDIDATE_SCRIPT_EVIDENCE_SHAPE",
                f"script evidence path {key!r} has no declared executable resource", candidate_root)
            continue
        if key in by_path:
            add(report, "FAIL", "AISP_E_CANDIDATE_SCRIPT_EVIDENCE_SHAPE", "duplicate script evidence path", candidate_root)
        by_path[key] = entry
    prepared = []
    for resource in scripts:
        rel = resource_key(resource["path"])
        entry = by_path.get(rel)
        if not isinstance(entry, dict):
            add(report, "FAIL", "AISP_E_CANDIDATE_SCRIPT_EVIDENCE_MISSING", f"missing behavior evidence for script {rel}", candidate_root / rel)
            continue
        cases = entry.get("cases")
        if not isinstance(cases, list):
            add(report, "FAIL", "AISP_E_CANDIDATE_SCRIPT_EVIDENCE_SHAPE", f"script {rel} evidence must have cases[]", candidate_root / rel)
            continue
        kinds = {case["kind"] for case in cases if isinstance(case, dict) and isinstance(case.get("kind"), str)}
        missing = SCRIPT_CASE_KINDS - kinds
        if missing:
            add(report, "FAIL", "AISP_E_CANDIDATE_SCRIPT_CASE_COVERAGE", f"script {rel} lacks case kinds {sorted(missing)}", candidate_root / rel)
        for case in cases:
            errors = script_case_errors(case)
            if errors:
                add(report, "FAIL", "AISP_E_CANDIDATE_SCRIPT_CASE_SHAPE", "; ".join(errors), candidate_root / rel)
                continue
            argv = script_argv(candidate_root, rel, case["argv"])
            if argv is None:
                add(report, "FAIL", "AISP_E_CANDIDATE_SCRIPT_CASE_ARGV", f"case for {rel} must use python [-B] followed by the declared script path", candidate_root / rel)
                continue
            prepared.append((rel, case, argv))
    if has_failures(report):
        report["artifacts"]["script_cases_skipped"] = "script evidence preflight failed"
        return
    private = private_replay_dir(replay_workspace, candidate_root.parent, creator_root)
    if private is None:
        add(report, "FAIL", "AISP_E_CANDIDATE_LOCATION",
            "Script replay requires --replay-workspace with an existing, empty, absolute private directory "
            "separate from the draft workspace and Creator.", candidate_root)
        report["artifacts"]["script_cases_skipped"] = "no separate replay workspace"
        return
    if original is None:
        original = replay_inventory(candidate_root)
    with tempfile.TemporaryDirectory(dir=private, prefix=".replay-") as tmp:
        replica = Path(tmp) / candidate_root.name
        shutil.copytree(candidate_root, replica, symlinks=True)
        if not check_inventory(replica, original, report, "Before replay"):
            return
        for rel, case, argv in prepared:
            try:
                proc = run_process(argv, candidate_root, stdin=case.get("stdin", ""),
                                   timeout=case.get("timeout_seconds", 10), replay_root=replica)
            except Exception as exc:  # noqa: BLE001
                # TimeoutExpired includes the complete command. Do not log its arguments.
                reason = "timed out" if isinstance(exc, subprocess.TimeoutExpired) else "launch failed"
                add(report, "FAIL", "AISP_E_CANDIDATE_SCRIPT_CASE_RUN", f"Script case {reason}", candidate_root / rel)
            else:
                report["artifacts"].setdefault("script_cases", []).append(
                    {"script": rel, "name": case["name"], "kind": case["kind"], "exit_code": proc["exit_code"]}
                )
                failures = case_matches(proc, case)
                if failures:
                    add(report, "FAIL", "AISP_E_CANDIDATE_SCRIPT_CASE_FAIL",
                        f"case {case['name']} failed: {'; '.join(failures)}", candidate_root / rel)
            finally:
                # A failed or timed-out run may have changed either tree before it stopped.
                stage = f"After {rel} case {case['name']}"
                check_inventory(replica, original, report, stage)
                check_inventory(candidate_root, original, report, f"{stage} (original draft)")
            if has_failures(report):
                return


def check_behavior_cases(candidate_root: Path, system: dict[str, Any], user: dict[str, Any], report: dict[str, Any]) -> None:
    """Validate optional non-executable behavior evidence.

    These cases are review/runtime guidance only. Passing this shape check does
    not prove that a model or runtime will produce correct semantic output.
    """
    rel = "evals/behavior-cases.json"
    try:
        path = confined_path(candidate_root, rel)
    except (ValueError, OSError, RuntimeError):
        add(report, "FAIL", "AISP_E_CANDIDATE_BEHAVIOR_EVIDENCE_SHAPE", "behavior evidence escapes the candidate", candidate_root)
        return
    scripts = script_resources(user)
    if not path.is_file():
        if not scripts:
            add(
                report,
                "WARN",
                "AISP_W_CANDIDATE_BEHAVIOR_EVIDENCE_MISSING",
                "non-script candidates should include evals/behavior-cases.json with positive, boundary, and failure review cases",
                path,
            )
        return

    if rel not in evidence_paths(user):
        add(
            report,
            "FAIL",
            "AISP_E_CANDIDATE_BEHAVIOR_EVIDENCE_UNDECLARED",
            "evals/behavior-cases.json must be declared in aisp_contract.resources with kind=eval and mode=read_only",
            path,
        )
    try:
        doc = strict_json_loads(path.read_text(encoding="utf-8-sig"))
    except Exception as exc:  # noqa: BLE001
        add(report, "FAIL", "AISP_E_CANDIDATE_BEHAVIOR_EVIDENCE_JSON", f"behavior cases are not valid JSON: {exc}", path)
        return
    if not isinstance(doc, dict):
        add(report, "FAIL", "AISP_E_CANDIDATE_BEHAVIOR_EVIDENCE_JSON", "behavior cases must be an object", path)
        return
    cases = doc.get("cases")
    if not isinstance(cases, list):
        add(report, "FAIL", "AISP_E_CANDIDATE_BEHAVIOR_EVIDENCE_SHAPE", "behavior cases must have cases[]", path)
        return
    kinds = {case["kind"] for case in cases if isinstance(case, dict) and isinstance(case.get("kind"), str)}
    missing = BEHAVIOR_CASE_KINDS - kinds
    if not scripts and missing:
        add(report, "FAIL", "AISP_E_CANDIDATE_BEHAVIOR_CASE_COVERAGE", f"non-script behavior evidence lacks case kinds {sorted(missing)}", path)
    checked = 0
    declared_params = set(system.get("params", {})) if isinstance(system.get("params"), dict) else set()
    for index, case in enumerate(cases):
        if not isinstance(case, dict):
            add(report, "FAIL", "AISP_E_CANDIDATE_BEHAVIOR_CASE_SHAPE", f"cases[{index}] must be an object", path)
            continue
        checked += 1
        if not isinstance(case.get("kind"), str) or case["kind"] not in BEHAVIOR_CASE_KINDS:
            add(report, "FAIL", "AISP_E_CANDIDATE_BEHAVIOR_CASE_KIND", f"cases[{index}] has unsupported kind {case.get('kind')!r}", path)
        if not isinstance(case.get("name"), str) or not case["name"].strip():
            add(report, "FAIL", "AISP_E_CANDIDATE_BEHAVIOR_CASE_NAME", f"cases[{index}] must have a non-empty name", path)
        input_params = case.get("input_params")
        if not isinstance(input_params, dict):
            add(report, "FAIL", "AISP_E_CANDIDATE_BEHAVIOR_CASE_INPUT", f"cases[{index}] must have input_params object", path)
        else:
            unknown = sorted(set(input_params) - declared_params)
            if unknown:
                add(report, "FAIL", "AISP_E_CANDIDATE_BEHAVIOR_CASE_PARAM", f"cases[{index}] references undeclared params {unknown}", path)
        expected = case.get("expected_behavior")
        if not isinstance(expected, list) or not expected or not all(isinstance(item, str) and item.strip() for item in expected):
            add(report, "FAIL", "AISP_E_CANDIDATE_BEHAVIOR_CASE_EXPECTED", f"cases[{index}] must have non-empty expected_behavior[] strings", path)
        forbidden = case.get("forbidden_behavior", [])
        if (
            not isinstance(forbidden, list)
            or not all(isinstance(item, str) and item.strip() for item in forbidden)
        ):
            add(report, "FAIL", "AISP_E_CANDIDATE_BEHAVIOR_CASE_FORBIDDEN", f"cases[{index}] forbidden_behavior must be a string array when present", path)
    report["artifacts"]["behavior_cases"] = {"path": rel, "cases_checked": checked}


def reject_private_inputs(root: Path) -> None:
    """Stop before inventory, validation or replay. Never silently drop user files."""
    private = {
        ".git", ".env", ".envrc", ".pypirc", ".npmrc", ".netrc", "_netrc", ".git-credentials",
        ".credentials.json", "credentials.json", "credentials.yaml", "credentials.yml",
        "secrets.json", "secrets.yaml", "secrets.yml", "secrets.toml", "settings.local.json",
        ".pgpass", ".my.cnf", "pip.conf", "pip.ini", ".claude.json", "private.pem",
        "id_rsa", "id_dsa", "id_ecdsa", "id_ecdsa_sk", "id_ed25519", "id_ed25519_sk",
    }
    directories = {".env.example", ".secrets", ".ssh", ".aws", ".gnupg", ".kube", ".docker",
                   ".venv", "venv", "env", ".idea", ".vscode", "aisp-demo-run"}
    suffixes = (".env", ".key", ".ppk", ".p12", ".pfx", ".private.pem", ".bak", ".orig",
                ".swp", ".swo", "~", ".log", ".har", ".jks", ".keystore", ".kdbx")

    def unreadable(_error):
        raise ValueError("Cannot inspect draft for private files.")

    for folder, dirs, files in os.walk(root, onerror=unreadable):
        parent = Path(folder).name.casefold()
        for leaf in (*dirs, *files):
            name = leaf.casefold()
            if (name in private or (name.startswith(".env.") and leaf != ".env.example")
                    or name.endswith(suffixes) or ".log." in name
                    or (leaf in dirs and name in directories)
                    or (parent == ".codex" and name in {"auth.json", "history.jsonl", "sessions"})
                    or (parent == ".codex" and name == "archived_sessions" and leaf in dirs)
                    or (parent == ".claude" and name == "history.jsonl")
                    or (parent == ".claude" and name == "projects" and leaf in dirs)):
                raise ValueError("Private file or directory in draft. Review locally before delivery.")


def check_cache(candidate_root: Path, report: dict[str, Any]) -> None:
    bad: list[str] = []
    for path in candidate_root.rglob("*"):
        rel = path.relative_to(candidate_root).as_posix()
        if path.is_dir() and path.name.casefold() in CACHE_DIR_NAMES:
            bad.append(rel)
        elif path.is_file() and path.suffix.casefold() in CACHE_FILE_SUFFIXES:
            bad.append(rel)
    if bad:
        add(report, "FAIL", "AISP_E_CANDIDATE_CACHE_RESIDUE", f"cache/build residue present: {bad}", candidate_root)


def main(argv: list[str] | None = None) -> int:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="backslashreplace")
    parser = argparse.ArgumentParser(description="Static preflight and executable regression gate for trusted AISP candidates; not a sandbox.")
    parser.add_argument("candidate_root", help="Generated <id> candidate folder.")
    parser.add_argument("--creator-root", default=".", help="Creator skill root containing aisp_reference_tools/.")
    parser.add_argument("--workspace", type=Path, required=True, help="Absolute current run workspace containing the draft.")
    parser.add_argument("--replay-workspace", type=Path,
                        help="For executable cases only, supply an authorized, empty, absolute private "
                             "directory separate from Creator and the draft workspace.")
    args = parser.parse_args(argv)

    candidate_root = Path(args.candidate_root).resolve()
    creator_root = Path(args.creator_root).resolve()
    report: dict[str, Any] = {
        "candidate_root": str(candidate_root).replace("\\", "/"),
        "creator_root": str(creator_root).replace("\\", "/"),
        "results": [],
        "artifacts": {"sidecar_policy": {"required": True, "rule": "M7"}},
        "pass": False,
    }

    try:
        system, user = load_skill(candidate_root, report)
        if system:
            check_location(candidate_root, creator_root, args.workspace, report)
            if candidate_root.name != system.get("id"):
                add(report, "FAIL", "AISP_E_CANDIDATE_ID_MISMATCH", "candidate folder name must equal system.content.id", candidate_root)
            check_source_name_neutrality(candidate_root, system, report)
        if system and not has_failures(report):
            reject_private_inputs(candidate_root)
        original = replay_inventory(candidate_root) if system and not has_failures(report) else None
        check_reference_tools(candidate_root, creator_root, report)
        if system:
            check_no_internal_aisp_wrapper(candidate_root, report)
            check_sidecar(candidate_root, creator_root, report)
        if user:
            check_schema_resources(candidate_root, user, report)
            check_behavior_cases(candidate_root, system, user, report)
        check_cache(candidate_root, report)
        if user and not has_failures(report):
            check_script_behavior(candidate_root, user, report, original=original,
                                  replay_workspace=args.replay_workspace, creator_root=creator_root)
            check_cache(candidate_root, report)
            if original is not None and not has_failures(report):
                # The protocol hash omits generated files. Bind the review to
                # every file even for drafts with no executable resources.
                if check_inventory(candidate_root, original, report, "After validation"):
                    report["artifacts"]["review_inventory"] = dict(sorted(original.items()))
        elif user:
            report["artifacts"]["script_cases_skipped"] = "static preflight failed"
    except Exception as exc:  # noqa: BLE001
        add(report, "FAIL", "AISP_E_CANDIDATE_INPUT", f"candidate check stopped: {exc}", candidate_root)

    report["pass"] = not has_failures(report)
    report["summary"] = {
        "fail": sum(1 for item in report["results"] if item["severity"] == "FAIL"),
        "warn": sum(1 for item in report["results"] if item["severity"] == "WARN"),
        "info": sum(1 for item in report["results"] if item["severity"] == "INFO"),
    }
    print(json.dumps(report, indent=2, ensure_ascii=False))
    return 0 if report["pass"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
