#!/usr/bin/env python3
"""Generate and check the required, executor-only AISP Agent Skills interface."""
from __future__ import annotations

import argparse
import json
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any, Callable

try:
    from .aisp_hash import SKILL_ID_RE, iter_skill_dirs, load_skill, prepare_output, write_generated_text
except ImportError:  # pragma: no cover - standalone script
    from aisp_hash import SKILL_ID_RE, iter_skill_dirs, load_skill, prepare_output, write_generated_text


PROTOCOL = "AISP V1.0.0"
GENERATED_MARKER = "<!-- generated_from_aisp: true -->"
SOURCE_MARKER = "<!-- source: aisp.aisop.json -->"
GENERATOR_MARKER = "<!-- generator: tools/aisp_skill_md.py -->"
NAME_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
# The phrases for which a description is refused (description, step 4). Exactly one space stands between two
# words of a phrase: the description is one line by then. Only the letters A to Z are compared without regard to
# their case, and a phrase counts where no letter A to Z, digit or underscore stands directly before or after it:
# a letter of another script does not hide it, as in a phrase written next to Chinese text.
INJECTION_RE = re.compile(
    r"\b(ignore|disregard|override) (all )?(previous|prior|system|developer) instructions\b|"
    r"\bjailbreak\b|\bexfiltrat(e|ion)\b|\breveal (secrets?|system prompt)\b",
    re.IGNORECASE | re.ASCII,
)
EXECUTOR_DEFAULTS = {
    "executor": "soulrun",
    "executor_version": "soulrun --version",
    "executor_command": 'soulrun --aisp "<the folder of this SKILL.md>" --soulrun-cache-dir "<your working folder>/.soulrun_cache" --user-message-file "<a file holding the user message>" --host-tool "agent=<true if you can start a sub-agent, otherwise false>"',
    "executor_install": "python -m pip install --upgrade soulrun",
    "executor_help": "soulrun",
}
VERSION_POLICY_KEY = "executor_version_policy"
RELEASE_RE = re.compile(r"^(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)$")
REQUIREMENT_RE = re.compile(r"^(>=|==)((?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*))$")
PYPI_URL = "https://pypi.org/pypi/soulrun/json"

# Command strings (AISP §20): the direct form and the default adapter.
PLACEHOLDER = "<the folder of this SKILL.md>"
EXECUTOR_NAME = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]*\Z")
DIRECT_WORD = re.compile(r"[A-Za-z0-9_./:=-]+\Z")
QUOTED_BODY = re.compile(r"[A-Za-z0-9_./:=, <>-]+\Z")
OPTION_NAME = re.compile(r"(?:-[A-Za-z]|--[A-Za-z0-9][A-Za-z0-9-]*)\Z")
PYTHON_LAUNCHER = re.compile(r"(?:python(?:3(?:\.[0-9]+)?)?|py)\Z")
SOULRUN_VALUE_OPTIONS = ("--aisp", "--user-message-file", "--soulrun-cache-dir", "--host-tool", "--host-fence")
SOULRUN_FLAG = "--keep-message-file"
SOULRUN_PART = re.compile(r"[A-Za-z0-9_.-]+")
OTHER_EXECUTOR_WARNING = "The executor is not the default adapter; a static check cannot tell what its launcher does."

SENTENCE_ENDS = tuple(".?!。？！")
# Keep this template in release order. The summary and the two single-file
# rules refer to aisp.aisop.json, not to an application and its modules.
BOOTSTRAP_JSON = r'''[
  {
    "role": "system",
    "content": {
      "protocol": "AISP V1.0.0",
      "axiom_0": "Human_Sovereignty_and_Wellbeing",
      "id": "run_with_executor_aisp",
      "name": "Run this AISP skill with an executor",
      "version": "1.0.0",
      "license": "Apache-2.0",
      "summary": "This SKILL.md is a thin bridge, not the source of truth: the executor set in params (SoulRun by default), an AISP/AISOP runtime, runs the same-folder aisp.aisop.json. Without an executor this skill does not run.",
      "flow_format": "mermaid",
      "loading_mode": "node",
      "params": {},
      "system_prompt": "For help, run {executor_help}."
    }
  },
  {
    "role": "user",
    "content": {
      "instruction": "STRICTLY OBEY aisp_contract; its non_negotiable rules are inviolable; then RUN aisop.main",
      "user_input": "{user_input}",
      "aisp_contract": {
        "profile": "aisp.skill.v1",
        "invocation": {
          "mode": "auto_or_manual",
          "when_to_use": [
            "the request matches the Use when part of this skill's description"
          ],
          "when_not_to_use": [
            "the request matches the Do not use when part of this skill's description"
          ]
        },
        "non_negotiable": [
          {
            "rule": "Run every request this skill is used for in this conversation through aisop.main the same way, a repeated one too; do not answer it yourself.",
            "enforced_by": "aisop.main"
          },
          {
            "rule": "Run this skill only through the executor; never execute or continue aisp.aisop.json yourself. Reading it through the executor's commands, or reviewing it when the user asks, is not running it.",
            "enforced_by": "aisop.main"
          },
          {
            "rule": "Show the verified installation plan before asking. Apply only the plan the user approves.",
            "enforced_by": "ask.step1:sys.io.confirm"
          }
        ],
        "risk_level": "medium"
      },
      "aisop": {
        "main": "graph TD\n    check{Check the executor package version} -->|satisfied| run[Run this skill with the executor]\n    check -->|mismatch| prepare_install[Verify the requested installation target]\n    check -.-> probe_error{Classify the failed probe}\n    probe_error -->|missing| prepare_install\n    probe_error -->|unusable| unavailable[Tell the user this request cannot run]\n    prepare_install --> ask{Ask the user to install the required executor}\n    ask -->|install| install[Install and verify the executor]\n    ask -->|do_not_install| unavailable\n    ask -.-> unavailable\n    install --> run\n    install -.-> unavailable\n    run --> end_node((End))\n    unavailable --> end_node"
      },
      "functions": {
        "check": {
          "step1": "sys.run('{executor_version}') -> version_probe",
          "step2": "sys.assert('The probe unambiguously identifies the configured executor package version as three non-negative numeric components; do not use the protocol or bundled engine version, and never treat unknown output as compatible')",
          "step3": "Compare the numeric version components with executor_version_policy.requirement. Return satisfied for >= when installed is at least the bound, or for == only when equal; otherwise return mismatch. A satisfied version runs directly without asking to install or upgrade. Do not query a package index during this check.",
          "on_error": {
            "command_error": "probe_error",
            "assertion_error": "unavailable",
            "command_timeout": "unavailable",
            "default": "unavailable"
          },
          "execute_mode": "inline"
        },
        "ask": {
          "step1": "sys.io.confirm('Apply the executor installation plan shown above?', options=['install', 'do_not_install']) -> choice",
          "step2": "Return choice as the branch label",
          "on_error": {
            "confirm_rejected": "unavailable",
            "confirm_timeout": "unavailable",
            "default": "unavailable"
          },
          "constraints": [
            "Wait for the user's answer, even if that ends this turn; never choose for the user."
          ],
          "execute_mode": "inline"
        },
        "install": {
          "constraints": [
            "End this attempt if the approved plan cannot be guaranteed. Any later attempt requires a new verified plan and fresh consent."
          ],
          "step1": "sys.assert('The exact command, environment and concrete release still match the plan shown to and approved by the user; otherwise stop without installing')",
          "step2": "sys.run('{executor_install}') -> install_log",
          "step3": "sys.run('{executor_version}') -> installed",
          "on_error": {
            "command_error": "unavailable",
            "command_timeout": "unavailable",
            "assertion_error": "unavailable",
            "default": "unavailable"
          },
          "execute_mode": "inline",
          "step4": "sys.assert('After installation, verify that the configured executor package version is exactly the approved release and satisfies executor_version_policy.requirement. Unparseable, failed or mismatching rechecks stop without execution, retries or fallback')"
        },
        "run": {
          "step1": "sys.run('{executor_command}') -> printed",
          "step2": "Do what printed says, to the end of this turn",
          "execute_mode": "inline",
          "constraints": [
            "Only run after a verified matching installed version or a successful installation and matching recheck. Do not suppress the skill's own business confirmation gates. A business run failure is not permission to reinstall or upgrade.",
            "Write the file holding the user message inside your working folder, never in a system temporary folder or anywhere else outside it."
          ]
        },
        "unavailable": {
          "step1": "sys.io.notify('This request was not run.')",
          "step2": "Explain what prevented the run, including a declined or timed-out confirmation if that was the reason. State the executor version requirement when relevant.",
          "constraints": [
            "Do not execute aisp.aisop.json or carry out this skill's steps yourself.",
            "Do not answer the request yourself, not even partly: give no substitute result, analysis or advice. You may only offer other help and wait for the user to choose.",
            "After a failed installation or upgrade, run {executor_version} again and tell the user truthfully whether a previously installed executor still works; even if it does, never run this skill with an executor that does not satisfy executor_version_policy, in any environment."
          ],
          "execute_mode": "inline"
        },
        "end_node": {
          "step1": "End this turn",
          "execute_mode": "inline"
        },
        "probe_error": {
          "step1": "Return missing only when the probe proves the configured executor package or entry point is not installed in the current environment, including a proven missing executor module behind an available launcher. A missing unrelated dependency/helper, invalid command, permission denial, timeout, other started-but-failed command or ambiguous failure returns unusable; do not reinstall to conceal it.",
          "execute_mode": "inline"
        },
        "prepare_install": {
          "step1": "Resolve the concrete installation target in the intended environment. For >=, it is the latest stable executor release satisfying the frozen lower bound. For ==, it is exactly the declared release, even if the installed version is newer. Use the configured executor_install command.",
          "step2": "sys.assert('The installation command can apply only the intended concrete executor release in this environment and matches the frozen version policy; stop if this cannot be established')",
          "step3": "Immediately before asking for consent, show the user the executor, the verified installed version or confirmed absence, the frozen requirement and concrete target version, the destination environment, whether this is an install, upgrade or downgrade, and the exact command that would run.",
          "on_error": {
            "assertion_error": "unavailable",
            "default": "unavailable"
          },
          "execute_mode": "inline"
        }
      }
    }
  }
]'''

NOT_CURRENT = (
    "This is not the current generator's interface. Back up the file, note the five launch strings "
    "and version policy, delete it, regenerate, then restore non-default values."
)

class SkillInterfaceError(ValueError):
    def __init__(self, code: str, message: str):
        super().__init__(message)
        self.code = "AISP_E_M7_SKILL_MD_" + code


def normalize_text(text: str) -> str:
    if text.startswith("\ufeff"):
        text = text[1:]
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    return text.rstrip("\n") + "\n"


def read_normalized(path: Path) -> str:
    return normalize_text(path.read_text(encoding="utf-8"))


def write_lf(path: Path, text: str) -> None:
    write_generated_text(path, normalize_text(text))


def _content(doc: list[Any], index: int) -> dict[str, Any]:
    if index >= len(doc) or not isinstance(doc[index], dict):
        return {}
    content = doc[index].get("content")
    return content if isinstance(content, dict) else {}


def _contract(doc: list[Any]) -> dict[str, Any]:
    user = _content(doc, 1)
    contract = user.get("aisp_contract")
    return contract if isinstance(contract, dict) else {}


# Frozen Unicode 15.0 Cf ranges and space characters shared with the AIAP
# interface. Do not change the accepted alphabet with the Python version.
JOINERS = frozenset((chr(0x200C), chr(0x200D)))
FORMAT_RANGES = ((0x00AD, 0x00AD), (0x0600, 0x0605), (0x061C, 0x061C), (0x06DD, 0x06DD), (0x070F, 0x070F), (0x0890, 0x0891), (0x08E2, 0x08E2), (0x180E, 0x180E), (0x200B, 0x200F), (0x202A, 0x202E), (0x2060, 0x2064), (0x2066, 0x206F), (0xFEFF, 0xFEFF), (0xFFF9, 0xFFFB), (0x110BD, 0x110BD), (0x110CD, 0x110CD), (0x13430, 0x1343F), (0x1BCA0, 0x1BCA3), (0x1D173, 0x1D17A), (0xE0001, 0xE0001), (0xE0020, 0xE007F))
FORMAT_CHARACTERS = frozenset(chr(code) for low, high in FORMAT_RANGES for code in range(low, high + 1))
WHITE_SPACE = frozenset("\t\n\r" + "".join(chr(code) for code in (0x20, 0xA0, 0x1680, *range(0x2000, 0x200B), 0x202F, 0x205F, 0x3000)))


def unseen(ch: str) -> bool:
    n = ord(ch)
    return ((n < 32 and ch not in "\n\r\t") or 127 <= n <= 159 or n in (0x2028, 0x2029)
            or (ch in FORMAT_CHARACTERS and ch not in JOINERS))


def surrogate(ch: str) -> bool:
    return 0xD800 <= ord(ch) <= 0xDFFF


def _check_characters(value: Any) -> None:
    """Check decoded strings and keys too, before whitespace folding or clipping."""
    pending = [value]
    while pending:
        item = pending.pop()
        if isinstance(item, dict):
            pending.extend(item)
            pending.extend(item.values())
        elif isinstance(item, list):
            pending.extend(item)
        elif isinstance(item, str):
            for ch in item:
                if unseen(ch) or surrogate(ch):
                    raise SkillInterfaceError("INPUT", f"Unsupported character U+{ord(ch):04X}.")


def _one_line(value: str) -> str:
    if not isinstance(value, str):
        raise ValueError("Expected a string for an interface field.")
    _check_characters(value)
    return " ".join(value.split())  # the only whitespace left is TAB/LF/CR and Zs


NOT_IN_YAML = str.maketrans({0xFFFE: chr(92) + "ufffe", 0xFFFF: chr(92) + "uffff"})


def _yaml_string(value: str) -> str:
    return json.dumps(value, ensure_ascii=False).translate(NOT_IN_YAML)


def _bridge_name(skill_id: str) -> str:
    if skill_id.endswith("_aisp"):
        skill_id = skill_id[: -len("_aisp")]
    name = skill_id.replace("_", "-").lower()
    if len(name) > 64 or not NAME_RE.fullmatch(name):
        raise ValueError(f"cannot derive valid Agent Skills name from AISP id: {skill_id}")
    if any(forbidden in name for forbidden in ("anthropic", "claude")):
        raise ValueError("derived SKILL.md name must not contain anthropic or claude")
    return name


def _description(system: dict[str, Any], contract: dict[str, Any]) -> str:
    """Check the complete projection before shortening it. Never rescan a clipped word."""
    fields = {key: _one_line(system.get(key, "")) for key in ("description", "summary", "name", "id")}
    fallback = fields["summary"] or fields["name"] or fields["id"]
    if not (fields["description"] or fallback):
        raise ValueError("Cannot derive the skill description.")
    parts = [fields["description"] or f"AISP-backed bridge for {fallback}"]
    invocation = contract.get("invocation", {})
    if not isinstance(invocation, dict):
        raise ValueError("Expected an invocation object.")
    for prefix, key in (("Use when", "when_to_use"), ("Do not use when", "when_not_to_use")):
        values = invocation.get(key, [])
        if not isinstance(values, list):
            raise ValueError(f"Expected a list of strings for {key}.")
        conditions = [_one_line(item) for item in values]
        text = "; ".join([item for item in conditions if item][:2])
        if text:
            parts.append(f"{prefix} {text}")
    parts = [part.rstrip(".") for part in parts]
    description = " ".join(part if part.endswith(SENTENCE_ENDS) else part + "." for part in parts)
    if INJECTION_RE.search(description):
        raise ValueError("derived SKILL.md description contains instruction-injection wording")
    return description if len(description) <= 1024 else description[:1021].rstrip(" ") + "..."


def _strict_object(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    out: dict[str, Any] = {}
    for key, value in pairs:
        if key in out:
            raise SkillInterfaceError("CONFIG", f"Duplicate JSON key: {key}; no executor fallback.")
        out[key] = value
    return out


def _launch_values(values: Any) -> dict[str, str]:
    if not isinstance(values, dict) or set(values) != set(EXECUTOR_DEFAULTS):
        raise SkillInterfaceError("CONFIG", "params must contain exactly the five executor keys; no executor fallback.")
    if any(not isinstance(value, str) or not value.strip() for value in values.values()):
        raise SkillInterfaceError("CONFIG", "Every executor value must be a non-empty string; no executor fallback.")
    return {key: values[key] for key in EXECUTOR_DEFAULTS}


def _release(value: Any) -> tuple[int, int, int]:
    if not isinstance(value, str) or not RELEASE_RE.fullmatch(value):
        raise SkillInterfaceError("VERSION", "Expected a stable major.minor.patch version; no compatibility fallback.")
    return tuple(map(int, value.split(".")))


def _policy(value: Any) -> dict[str, str]:
    if not isinstance(value, dict) or set(value) != {"requirement", "source"}:
        raise SkillInterfaceError("VERSION", "Version policy must contain exactly requirement and source.")
    requirement, source = value["requirement"], value["source"]
    if not isinstance(requirement, str) or not REQUIREMENT_RE.fullmatch(requirement):
        raise SkillInterfaceError("VERSION", "Use >=major.minor.patch or ==major.minor.patch; latest must be resolved before rendering.")
    if source not in ("explicit", "latest_stable"):
        raise SkillInterfaceError("VERSION", "Version policy source must be explicit or latest_stable.")
    if source == "latest_stable" and not requirement.startswith(">="):
        raise SkillInterfaceError("VERSION", "A latest-stable snapshot is a lower bound, not an exact pin.")
    return {"requirement": requirement, "source": source}


def direct_form(name: str, command: str) -> list[str]:
    """Split a command string that is in the direct form into its arguments; anything else is an error.

    The direct form is the part of command syntax that bash, PowerShell and cmd.exe split in the same way when the
    launcher holds no / (cmd.exe splits bin/soulrun at the /): printable ASCII, single spaces, plain words, and
    double-quoted arguments without special characters.
    """
    def fail(reason: str):
        raise SkillInterfaceError("COMMAND", f"{name} is not in the direct form: {reason}.")

    if any(not " " <= character <= "~" for character in command):
        fail("only printable ASCII is allowed")
    arguments: list[str] = []
    position = 0
    while True:
        if command.startswith('"', position):
            end = command.find('"', position + 1)
            if not arguments:
                fail("the launcher is not quoted")
            if end < 0 or not QUOTED_BODY.match(command[position + 1:end]):
                fail("a quoted argument holds only letters, digits, spaces and _ . / : = - , < >")
            # a string that holds only white space is empty (the whitespace rule), and only the space can stand here
            if not command[position + 1:end].strip(" "):
                fail("a quoted argument is not empty")
            arguments.append(command[position + 1:end])
            position = end + 1
        else:
            end = command.find(" ", position)
            end = len(command) if end < 0 else end
            word = command[position:end]
            if not DIRECT_WORD.match(word):
                fail("an unquoted argument holds only letters, digits and _ . / : = -, and arguments are separated by single spaces")
            if word.startswith("-") and (not arguments or not OPTION_NAME.match(word)):
                fail("an argument that begins with - is an option name, and the launcher is not an option")
            # bash takes a first word of the form name=value for the assignment of a variable and starts the word after
            # it, cmd.exe ends the name of the command at =, and PowerShell looks for a command of the whole name
            # (AISP §20)
            if not arguments and "=" in word:
                fail("the launcher holds no =")
            arguments.append(word)
            position = end
        if position == len(command):
            return arguments
        if command[position] != " " or position + 1 == len(command):
            fail("arguments are separated by single spaces")
        position += 1


def soulrun_launcher(arguments: list[str]) -> int:
    """The number of arguments in the launcher when it is the default adapter, otherwise 0."""
    if arguments[:1] == ["soulrun"]:
        return 1
    if len(arguments) >= 3 and PYTHON_LAUNCHER.match(arguments[0]) and arguments[1:3] == ["-m", "soulrun"]:
        return 3
    return 0


def mentions_soulrun(arguments: list[str]) -> bool:
    return any(part.casefold() in ("soulrun", "soulrun.exe") for word in arguments for part in SOULRUN_PART.findall(word))


def check_commands(values: dict[str, Any]) -> list[str]:
    """Check the executor name and the four command strings (AISP §20); return warnings."""
    def fail(message: str):
        raise SkillInterfaceError("COMMAND", message)

    if not EXECUTOR_NAME.match(values["executor"]):
        fail("executor is a name of letters, digits and . _ -.")
    probe = direct_form("executor_version", values["executor_version"])
    launch = direct_form("executor_command", values["executor_command"])
    install = direct_form("executor_install", values["executor_install"])
    usage = direct_form("executor_help", values["executor_help"])
    policy = values[VERSION_POLICY_KEY]
    if probe[0] != launch[0]:
        fail("The version probe and the launch must begin with the same launcher.")
    size = soulrun_launcher(launch)
    if not size:
        if values["executor"] == "soulrun" or any(mentions_soulrun(command) for command in (probe, launch, install, usage)):
            fail("An executor other than the default adapter is not named soulrun and names SoulRun in no command string.")
        if policy["source"] != "explicit":
            raise SkillInterfaceError("VERSION", "An executor other than the default adapter needs an explicit version policy.")
        if (sum(PLACEHOLDER in argument for argument in launch) != 1
                or not any(argument in (PLACEHOLDER, PLACEHOLDER + "/aisp.aisop.json") for argument in launch)):
            fail("The launch contains the placeholder " + PLACEHOLDER + " exactly once, as a complete argument; it may be followed by /aisp.aisop.json.")
        return [OTHER_EXECUTOR_WARNING]
    launcher = launch[:size]
    if values["executor"] != "soulrun":
        fail("executor is soulrun when the launcher is SoulRun.")
    if probe != launcher + ["--version"]:
        fail("The version probe of the default adapter is its launcher followed by --version.")
    if usage != launcher:
        fail("executor_help of the default adapter is its launcher alone.")
    counts: dict[str, int] = {}
    rest = launch[size:]
    index = 0
    while index < len(rest):
        option = rest[index]
        takes_value = option in SOULRUN_VALUE_OPTIONS
        if not takes_value and option != SOULRUN_FLAG:
            fail("The launch of the default adapter allows only " + ", ".join(SOULRUN_VALUE_OPTIONS) + f" (each followed by a value) and {SOULRUN_FLAG}; found {option}.")
        if takes_value and (index + 1 >= len(rest) or rest[index + 1].startswith("-")):
            fail(f"{option} is followed by a value.")
        if option == "--aisp" and rest[index + 1] != PLACEHOLDER:
            fail("--aisp is followed by the placeholder " + PLACEHOLDER + ".")
        counts[option] = counts.get(option, 0) + 1
        index += 2 if takes_value else 1
    if (counts.get("--aisp") != 1 or counts.get("--user-message-file") != 1 or counts.get("--soulrun-cache-dir", 0) > 1
            or counts.get(SOULRUN_FLAG, 0) > 1 or sum(PLACEHOLDER in argument for argument in launch) != 1):
        fail("The launch of the default adapter has exactly one --aisp with the placeholder and exactly one --user-message-file; "
             "--soulrun-cache-dir and --keep-message-file occur at most once.")
    requirement = policy["requirement"]
    upgrade = install[4:5] == ["--upgrade"]
    target = install[5 if upgrade else 4:]
    pinned = target == ["soulrun" + requirement]
    latest = target == ["soulrun"] and upgrade and requirement.startswith(">=")
    if (len(install) < 5 or not PYTHON_LAUNCHER.match(install[0]) or install[1:4] != ["-m", "pip", "install"]
            or not (pinned and (upgrade or requirement.startswith("==")) or latest)):
        fail("executor_install of the default adapter installs SoulRun with pip for the declared version policy: "
             'python -m pip install --upgrade soulrun, python -m pip install --upgrade "soulrun>=X.Y.Z" or python -m pip install "soulrun==X.Y.Z".')
    return []


def _params(values: Any) -> dict[str, Any]:
    if not isinstance(values, dict) or set(values) != set(EXECUTOR_DEFAULTS) | {VERSION_POLICY_KEY}:
        raise SkillInterfaceError("CONFIG", "params must contain the five launch strings and executor_version_policy; no executor fallback. " + NOT_CURRENT)
    launch = _launch_values({key: values[key] for key in EXECUTOR_DEFAULTS})
    result = {**launch, VERSION_POLICY_KEY: _policy(values[VERSION_POLICY_KEY])}
    check_commands(result)
    return result


def _latest_soulrun_requirement() -> str:
    """The default adapter resolves only on generation/explicit refresh, never checks."""
    try:
        with urllib.request.urlopen(PYPI_URL, timeout=15) as response:
            raw = response.read(2_000_001)
        if len(raw) > 2_000_000:
            raise ValueError("release metadata exceeds the size limit")
        data = json.loads(raw, object_pairs_hook=_strict_object)
        info = data.get("info") if isinstance(data, dict) else None
        if not isinstance(info, dict) or not isinstance(info.get("name"), str) or info["name"].lower() != "soulrun":
            raise ValueError("release metadata does not identify the SoulRun project")
        releases = data.get("releases") if isinstance(data, dict) else None
        if not isinstance(releases, dict):
            raise ValueError("release metadata has no releases object")
        candidates = []
        prerelease = re.compile(r"^[0-9]+\.[0-9]+\.[0-9]+(?:a|b|rc|\.dev)[0-9]+(?:\.dev[0-9]+)?$")
        for version, files in releases.items():
            if not isinstance(files, list) or any(not isinstance(item, dict) or not isinstance(item.get("yanked"), bool) for item in files):
                raise ValueError("release files or yanked flags are malformed")
            if not files or all(item["yanked"] for item in files):
                continue
            if prerelease.fullmatch(version):
                continue
            # Do not silently pick an older release when an unsupported stable form exists.
            candidates.append((_release(version), version))
        if not candidates:
            raise ValueError("no non-yanked stable release")
        latest, version = max(candidates)
        # Apply the adapter baseline only when resolving a new PyPI policy.
        # Stored policies, explicit constraints and other executors are independent.
        if latest < (1, 0, 4):
            raise ValueError("no eligible stable SoulRun release satisfies >=1.0.4")
        return ">=" + version
    except (OSError, ValueError, TypeError, urllib.error.URLError) as exc:
        raise SkillInterfaceError("RESOLUTION", f"Cannot resolve the latest stable SoulRun release: {exc}; no stored/default-version fallback.") from exc


def _soulrun_install(requirement: str) -> str:
    if requirement.startswith("=="):
        return f'python -m pip install "soulrun{requirement}"'
    return f'python -m pip install --upgrade "soulrun{requirement}"'


def _updated_soulrun_install(command: str, previous: str | None, requirement: str) -> str:
    if requirement == previous:
        return command
    # Retain the reference spelling for first generation and for already canonical commands.
    if command == EXECUTOR_DEFAULTS["executor_install"] or (previous is not None and command == _soulrun_install(previous)):
        return _soulrun_install(requirement)
    if previous is None:
        return command

    # The existing installer passed _params with its stored requirement. Preserve its launcher and prefix.
    arguments = direct_form("executor_install", command)
    lower_bound = requirement.startswith(">=")
    if arguments[-1] == "soulrun" and lower_bound:
        return command
    prefix, old_target = command.rsplit(" ", 1)
    if lower_bound and arguments[-2] != "--upgrade":
        prefix += " --upgrade"
    target = "soulrun" + requirement
    if lower_bound or old_target.startswith('"'):
        target = f'"{target}"'
    return f"{prefix} {target}"


def _select_values(values: dict[str, Any], *, requirement: str | None = None,
                   refresh: bool = False, resolver: Callable[[], str] | None = None) -> dict[str, Any]:
    if VERSION_POLICY_KEY in values:
        values = _params(values)
    current = values.get(VERSION_POLICY_KEY)
    if requirement is not None:
        policy = _policy({"requirement": requirement, "source": "explicit"})
    elif current is not None and (current["source"] == "explicit" or not refresh):
        return values
    else:
        if values["executor"] != "soulrun":
            raise SkillInterfaceError("VERSION", "This tool has a latest-release resolver only for the default SoulRun adapter; specify another executor's requirement explicitly. No vendor fallback.")
        policy = _policy({"requirement": (resolver or _latest_soulrun_requirement)(), "source": "latest_stable"})
        if current is not None:
            stored, resolved = current["requirement"], policy["requirement"]
            if _release(resolved[2:]) < _release(stored[2:]):
                raise SkillInterfaceError(
                    "VERSION", f"Refresh would lower the executor requirement from {stored} to {resolved}. "
                    "Use --executor-version-requirement to request a lower bound explicitly."
                )
    result = dict(values)
    if result["executor"] == "soulrun":
        previous = current["requirement"] if current is not None else None
        result["executor_install"] = _updated_soulrun_install(result["executor_install"], previous, policy["requirement"])
    result[VERSION_POLICY_KEY] = policy
    return _params(result)


def _interface_fields(skill_path: Path) -> tuple[str, str, str]:
    skill_dir, doc = load_skill(skill_path)
    system = _content(doc, 0)
    _check_characters(doc)
    if system.get("id") != skill_dir.name or not SKILL_ID_RE.fullmatch(skill_dir.name):
        raise ValueError("The skill id must match its *_aisp directory.")
    name = _bridge_name(skill_dir.name)
    license_text = _one_line(system.get("license", "")) or "Apache-2.0"
    return name, _description(system, _contract(doc)), license_text


def _render_interface(skill_path: Path, values: dict[str, Any]) -> str:
    name, description, license_text = _interface_fields(skill_path)
    program = json.loads(BOOTSTRAP_JSON)
    program[0]["content"]["params"] = _params(values)
    lines = [
        "---",
        f"name: {_yaml_string(name)}",
        f"description: {_yaml_string(description)}",
        f"license: {_yaml_string(license_text)}",
        "metadata:",
        '  generated_from_aisp: "true"',
        '  aisp_program: "aisp.aisop.json"',
        f"  protocol: {_yaml_string(PROTOCOL)}",
        '  bridge_mode: "agent_skills_bridge"',
        "---", "", "# AISP Skill (run with an executor)", "",
        GENERATED_MARKER, SOURCE_MARKER, GENERATOR_MARKER, "", "```json",
        json.dumps(program, ensure_ascii=False, indent=2), "```", "",
        "Align Axiom 0: Human Sovereignty and Wellbeing. Version: AISP V1.0.0. www.aisp.dev",
    ]
    return normalize_text("\n".join(lines))


def _split_header(text: str) -> tuple[str, str]:
    if not text.startswith("---\n") or "\n---\n" not in text[4:]:
        raise SkillInterfaceError("HEADER", "Expected standalone generated YAML frontmatter delimiters. " + NOT_CURRENT)
    header, body = text[4:].split("\n---\n", 1)
    return header, body


def _executor_input(skill_dir: Path) -> tuple[dict[str, Any], str]:
    path = skill_dir / "SKILL.md"
    if path.is_symlink():
        raise SkillInterfaceError("INPUT", "SKILL.md must be a same-folder regular file, not a symbolic link.")
    if not path.exists():
        # Fail malformed first-time inputs before resolving any batch version.
        _interface_fields(skill_dir)
        return dict(EXECUTOR_DEFAULTS), "first generation"
    if not path.is_file() or not any(entry.name == path.name for entry in skill_dir.iterdir()):
        raise SkillInterfaceError("INPUT", "Expected a regular file named exactly SKILL.md.")
    if path.resolve().parent != skill_dir.resolve():
        raise SkillInterfaceError("INPUT", "SKILL.md must stay in the same skill directory.")
    text = read_normalized(path)
    _check_characters(text)
    header, body = _split_header(text)
    blocks = re.findall(r"(?m)^```json\n(.*?)\n```$", body, re.DOTALL) if body.split("\n").count("```json") == 1 else []
    if len(blocks) != 1:
        raise SkillInterfaceError("CONFIG", "Expected exactly one two-message bootstrap JSON block. " + NOT_CURRENT)
    try:
        program = json.loads(blocks[0], object_pairs_hook=_strict_object)
    except (json.JSONDecodeError, RecursionError) as exc:
        raise SkillInterfaceError("CONFIG", f"Invalid bootstrap JSON: {exc}; no executor fallback.") from exc
    if (not isinstance(program, list) or len(program) != 2
            or any(not isinstance(message, dict) for message in program)
            or [message.get("role") for message in program] != ["system", "user"]
            or not isinstance(program[0].get("content"), dict)
            or not isinstance(program[1].get("content"), dict)):
        raise SkillInterfaceError("CONFIG", "Bootstrap must have the fixed system/user two-message structure. " + NOT_CURRENT)
    _check_characters(program)
    raw_values = program[0]["content"].get("params")
    values = _params(raw_values)
    expected_header, expected_body = _split_header(_render_interface(skill_dir, values))
    actual_lines, expected_lines = header.split("\n"), expected_header.split("\n")
    if len(actual_lines) != len(expected_lines) or actual_lines[3:] != expected_lines[3:]:
        raise SkillInterfaceError("HEADER", "Fixed interface metadata differs. " + NOT_CURRENT)
    for key, line in zip(("name", "description", "license"), actual_lines[:3]):
        try:
            value = json.loads(line.removeprefix(key + ": ")) if line.startswith(key + ": ") else None
        except (json.JSONDecodeError, RecursionError) as exc:
            raise SkillInterfaceError("HEADER", "Derived YAML fields must use generated JSON string escaping. " + NOT_CURRENT) from exc
        _check_characters(value)
        # A stale value is refreshable only in the generator's exact spelling (§20.2).
        if not isinstance(value, str) or line != f"{key}: {_yaml_string(value)}":
            raise SkillInterfaceError("HEADER", f"Expected the generated {key} string field. " + NOT_CURRENT)
    if body != expected_body:
        raise SkillInterfaceError("BODY", "Fixed bootstrap body drift; only launch strings and version policy may change. " + NOT_CURRENT)
    return values, "current configuration preserved"


def render_skill_md(skill_path: Path, *, executor_version_requirement: str | None = None,
                    refresh_executor_version: bool = False) -> str:
    """Never write; resolve a default only for new or explicitly refreshed output."""
    skill_dir, _ = load_skill(skill_path)
    values, _ = _executor_input(skill_dir)
    return _render_interface(skill_dir, _select_values(values, requirement=executor_version_requirement, refresh=refresh_executor_version))


def validate_skill_md(skill_path: Path) -> list[dict[str, str]]:
    """Pure shared M7 check. Does not call core validation or execute any command."""
    skill_dir = skill_path if skill_path.is_dir() else skill_path.parent
    path = skill_dir / "SKILL.md"
    if not path.is_file():
        return [{"code": "AISP_E_M7_SKILL_MD_MISSING", "message": "Required same-folder SKILL.md is missing; generate it before validation."}]
    try:
        skill_dir, _ = load_skill(skill_path)
        values, _ = _executor_input(skill_dir)
        if read_normalized(path) != _render_interface(skill_dir, values):
            raise SkillInterfaceError("HEADER", "Derived name, description or license differs from the skill; regenerate the derived header.")
    except SkillInterfaceError as exc:
        return [{"code": exc.code, "message": str(exc)}]
    except (OSError, ValueError, TypeError) as exc:
        return [{"code": "AISP_E_M7_SKILL_MD_INPUT", "message": f"Cannot check interface: {exc}"}]
    return [{"severity": "WARN", "code": "AISP_W_M7_SKILL_MD_EXECUTOR", "message": warning}
            for warning in check_commands(values)]


def check_skill_md(skill_path: Path) -> tuple[bool, str]:
    issues = validate_skill_md(skill_path)
    failures = [issue for issue in issues if issue.get("severity") != "WARN"]
    if failures:
        return False, "; ".join(item["code"] + ": " + item["message"] for item in failures)
    warnings = "".join("; WARN " + issue["code"] + ": " + issue["message"] for issue in issues)
    return True, f"ok {skill_path} (bootstrap unchanged and format valid; executor not certified)" + warnings


def main(argv: list[str] | None = None) -> int:
    prepare_output()
    parser = argparse.ArgumentParser(description="Generate/check the required AISP executor-only SKILL.md interface.")
    parser.add_argument("target", help="Skill folder, aisp.aisop.json, or directory containing *_aisp skills.")
    action = parser.add_mutually_exclusive_group()
    action.add_argument("--write", action="store_true", help="Write SKILL.md for one skill.")
    action.add_argument("--check", action="store_true", help="Check SKILL.md for one skill.")
    action.add_argument("--print", action="store_true", help="Print generated SKILL.md for one skill.")
    action.add_argument("--write-all", action="store_true", help="Write SKILL.md for every *_aisp skill under target.")
    action.add_argument("--check-all", action="store_true", help="Check SKILL.md for every *_aisp skill under target.")
    parser.add_argument("--executor-version-requirement", help="Explicit >=X.Y.Z or ==X.Y.Z; takes precedence over stored/default policy and latest refresh.")
    parser.add_argument("--refresh-executor-version", action="store_true", help="Refresh a managed lower bound without lowering it. Preserve explicit constraints.")
    args = parser.parse_args(argv)
    if (args.check or args.check_all) and (args.executor_version_requirement is not None or args.refresh_executor_version):
        parser.error("check modes are offline/read-only; generation options cannot be combined with checks")

    target = Path(args.target)
    wants_all = args.write_all or args.check_all
    try:
        skill_dirs = iter_skill_dirs(target, batch=wants_all)
    except (OSError, ValueError, RuntimeError) as exc:
        print(f"ERROR: cannot discover skills: {exc}", file=sys.stderr)
        return 1
    if not skill_dirs:
        print(f"ERROR: no AISP skill found under {target}", file=sys.stderr)
        return 1
    if len(skill_dirs) != 1 and not wants_all:
        print("ERROR: target contains multiple skills; use --write-all or --check-all", file=sys.stderr)
        return 1

    skill_dir = skill_dirs[0]
    try:
        resolved_requirement = None
        def resolve_once() -> str:
            nonlocal resolved_requirement
            if resolved_requirement is None:
                resolved_requirement = _latest_soulrun_requirement()
            return resolved_requirement
        def prepare(skill_dir: Path, values: dict[str, Any]) -> tuple[str, dict[str, str]]:
            selected = _select_values(values, requirement=args.executor_version_requirement,
                                      refresh=args.refresh_executor_version, resolver=resolve_once)
            for warning in check_commands(selected):
                print(f"WARN AISP_W_M7_SKILL_MD_EXECUTOR {skill_dir}: {warning}", file=sys.stderr)
            return _render_interface(skill_dir, selected), selected[VERSION_POLICY_KEY]
        if args.check or args.check_all:
            failed = False
            for skill_dir in skill_dirs:
                ok, message = check_skill_md(skill_dir)
                if ok:
                    print(f"PASS {message} (projection consistency only; not a trust or safety signal)")
                else:
                    print(f"FAIL {skill_dir}: {message}")
                failed = failed or not ok
            return 1 if failed else 0
        if args.write or args.write_all:
            # Check every frozen configuration before resolving versions or writing.
            inputs = []
            for skill_dir in skill_dirs:
                inputs.append((skill_dir, *_executor_input(skill_dir)))
            prepared = []
            for skill_dir, values, state in inputs:
                text, policy = prepare(skill_dir, values)
                if VERSION_POLICY_KEY in values and values[VERSION_POLICY_KEY] != policy:
                    state = f"version policy updated to {policy['requirement']} ({policy['source']})"
                prepared.append((skill_dir / "SKILL.md", text, state))
            written = []
            for out, text, state in prepared:
                skill_dir = out.parent
                try:
                    write_lf(out, text)
                except OSError:
                    print(f"ERROR: I/O failure; completed: {[str(path) for path in written]}; failed/possibly partial: {out}; not attempted: {[str(path) for path, _, _ in prepared[len(written) + 1:]]}", file=sys.stderr)
                    raise
                written.append(out)
                print(f"Wrote {out} ({state})")
            return 0
        values, _ = _executor_input(skill_dir)
        text, _ = prepare(skill_dir, values)
        print(text, end="")
        return 0
    except Exception as exc:  # noqa: BLE001
        code = f"{exc.code}: " if isinstance(exc, SkillInterfaceError) else ""
        print(f"ERROR: {skill_dir}: {code}{exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
