# Interoperability with Agent Skills

AISP is an executable, governable skill package built on AISOP and bridged to agent platforms through the Agent Skills standard.

Every conformant AISP package MUST include the generated same-folder `SKILL.md` compatibility interface (M7). The business source of truth is only `aisp.aisop.json`. The fixed interface bootstrap delegates execution to an available conforming executor, SoulRun by default; without one, stop rather than executing or continuing the skill yourself.

## Each Layer in the Stack

| Layer | Role | Domain |
|---|---|---|
| Agent Skills | Standard discovery and compatibility interface | agentskills.io |
| AISOP | Execution language: graph, functions and real `sys.*` mechanisms | aisop.dev |
| AISP | Package, contract, resources and conformance | aisp.dev |
| Executor | Runs under AISP/AISOP runtime requirements; replaceable | SoulRun by default, soulrun.dev |

AIAP and other AIXP protocols remain sibling projects, not dependencies in AISP's stack. AISP does not replace Agent Skills or turn it into the business program.

## Required Interface

M7 checks all three conditions:

1. Same-folder `SKILL.md` exists.
2. `name`, `description` and outer `license` equal the skill-derived values.
3. Metadata and fixed bootstrap match the generator; only valid launch strings and the frozen version policy may differ.

**Directory names.** The [Agent Skills specification](https://agentskills.io/specification) requires the parent directory to match the header name. AISP keeps the full skill id as its directory name and derives a shorter header name. For example, `stock_analysis_aisp/` contains a header named `stock-analysis`. A platform that enforces directory equality can reject this layout even when M7 passes. Keep the original AISP folder intact and verify support on the target platform before installation.

Remove the final `_aisp` from the id, hyphenate underscores and require lowercase alphanumeric segments with single hyphens. Limit the result to 64 characters and exclude `anthropic` and `claude` even inside a longer name. Start the description with `description` or use `AISP-backed bridge for` and the first available summary, name or id. Include up to two non-empty conditions from each list. Check the complete description before truncating to 1024 code points. Follow the exact spacing, punctuation and character rules in §17, §20 and Appendix G. The outer license comes from the skill and defaults to Apache-2.0.

The description helps a host find candidates. Check `invocation.mode` in the business contract before starting. Omission means `auto_or_manual`. `auto_preferred` requests priority among matches. `manual_only` requires an explicit request by name. Keep `internal_only` entries in the author's internal index, exclude them from external discovery and allow only explicit requests by name in the verified internal context. Review both full condition arrays, including entries beyond the generated description. An exclusion wins even for a named request.

The canonical header contains `name`, `description`, `license`, `metadata`, with JSON-quoted YAML strings. Metadata fixes `generated_from_aisp: "true"`, `aisp_program: "aisp.aisop.json"`, `protocol: "AISP V1.0.0"`, and `bridge_mode: "agent_skills_bridge"`. No absolute/remote/subdirectory/traversal target or custom top-level key is allowed.

The body is titled `# AISP Skill (run with an executor)` and retains the generated/source/generator markers. Its internal `run_with_executor_aisp` program is a fixed bootstrap, not a separately distributed second skill or a copy of business functions/resources/red lines. The bootstrap's Apache-2.0 license does not override the business package license.

## Launch Configuration and Version Policy

There is one bootstrap flow and one core decision: whether the configured executor package version satisfies the frozen requirement. The five launch strings are configuration values, not five bootstrap types; different acceptance scenarios exercise this same flow.

Only `system.content.params` in the bootstrap may supply:

- `executor`: default `soulrun`.
- `executor_version`: default `soulrun --version`.
- `executor_command`: SoulRun invocation passing the skill folder, project `.soulrun_cache`, user message file and actual `--host-tool "agent=<capability>"`.
- `executor_install`: default-adapter command targeting the declared policy, such as `python -m pip install --upgrade "soulrun>=1.0.4"` or `python -m pip install "soulrun==1.0.4"`.
- `executor_help`: default `soulrun`.
- `executor_version_policy`: exactly `{"requirement": ">=X.Y.Z", "source": "latest_stable"}` or an explicit `>=X.Y.Z` / `==X.Y.Z` constraint with `source: explicit`.

Keep all five launch strings nonempty and both policy fields present. Reject unknown or duplicate keys. SoulRun is the default adapter. On first generation or explicit refresh of a default-managed policy, the reference tool checks the PyPI project and freezes the latest non-yanked stable version. It stops if that version is below `1.0.4`. Ordinary regeneration and compatibility checks leave a stored policy intact and work offline. Refresh preserves explicit requirements. A different executor needs its own commands and explicit policy. Verify it independently.

The bundled skills use `>=1.0.4`. A matching installed package can run directly. If it is missing or older, show the exact installation plan and ask for consent. A skill that deliberately pins `==1.0.4` accepts only that version. Disclose any downgrade before asking. Stop on an unusable probe or refusal. Verify the approved package and the policy after installation. A failed or mismatched installation cannot start the skill or trigger an automatic retry. Business actions still need their own approval. See [§20](https://github.com/AIXP-Labs/AISP/blob/main/specification/AISP_Protocol.md#20-interoperability) and the [setup and verification steps](../guides/run-your-first-skill.md).

## Generate and Check

**Regenerate an existing interface.** Run these commands from the repository root. Review the `--print` output before using `--write`. For a valid `SKILL.md`, omitting version options in both commands preserves the stored executor settings and works offline.

```bash
python -B tools/aisp_skill_md.py examples/aisp/yijing_aisp --print
python -B tools/aisp_skill_md.py examples/aisp/yijing_aisp --write
python -B tools/aisp_skill_md.py examples --check-all
python -B tools/aisp_validate_agent_skill_bridge.py examples/aisp --strict-readme
```

**Change the SoulRun requirement.** Back up `SKILL.md` first. Add the same option to both the preview and write commands. Use `--executor-version-requirement ">=1.0.4"` for a minimum version or `--executor-version-requirement "==1.0.4"` to pin that exact version. Review the installation command and version policy together before writing. Then run the two checks above without version options.

`--refresh-executor-version` updates only a default-managed requirement and preserves explicit constraints. If resolution fails, generation stops without falling back to a cached version. Check modes reject version selection and refresh options and stay offline.

Generation uses the business program, the five launch strings, the frozen version policy and the generator revision. Record the tool's content digest for reproducibility. A missing interface uses defaults on first generation unless an explicit requirement is supplied. With a valid current bootstrap, the generator can update derived header values while preserving configuration. Verify each command against the frozen policy. Static validation cannot verify a third-party launcher's behavior.

If JSON or configuration is damaged, or the fixed bootstrap differs, generation stops without overwriting the file. Inspect the cause first. For a confirmed legacy interface, back it up, record the five launch strings and policy, then remove the old interface and regenerate it. Restore reviewed non-default settings and check again. Never delete an interface just to refresh its version.

Preview and check modes never write. Batch generation checks all inputs before writing. A later I/O failure reports which files were completed, which failed or may be partial and which were never attempted.

Writing is UTF-8 without BOM, LF, one trailing newline. Comparison normalizes a leading BOM, CRLF/CR and trailing newlines; other fixed bytes remain canonical. Core and bridge checks share one read-only M7 function that never calls back into core validation. EC7 is the legacy interoperability mapping, not permission to omit the interface.

## Host and Runtime Boundaries

The host must not bypass the executor to execute or continue `aisp.aisop.json`. Executor-mediated reads, such as its normal program interface, and user-requested code review are permitted.

Before installation, the consent gate and version-report interpretation rely on host controls, not a nonexistent executor. Distinguish missing, unusable, incompatible/unverified version and runtime failure. The fixed bootstrap requires the configured executor package version to satisfy the frozen policy; command exit 0 alone is insufficient, and runtime failure must not trigger an automatic reinstall/upgrade. Static checks prove policy format, not true compatibility.

Before any command, including a probe or help request, the host must verify the actual executable, module and destination environment. Before asking `Apply the executor installation plan shown above?`, display the installed version or proven absence, frozen requirement, concrete target release, environment, operation and exact command. For a range, establish that the command can select only the approved release.

Only `install` authorizes this exact plan. At or after a deadline, a response grants no authority. Immediately before installation, recheck the command, release and environment. A changed plan requires fresh verification, display and consent. After installation, recheck the exact approved version and the policy.

A proven missing executor package/module behind an available launcher is still missing; the executable need not be absent. Missing unrelated dependencies/helpers, invalid commands, permission denial, timeout and ambiguous failures remain unusable and must not be concealed by reinstalling.

Command exit 0 may indicate turn preparation or a waiting gate. Waiting is not consent; completion needs the run record's terminal status and corresponding output within the verified scope. Executors must preserve blocking human gates, red lines and independent dispatch for `execute_mode: "agent"`.

No `--session-id` is added. The same default project/runtime scope supports one active session, including waits. Alternating windows does not isolate conversations; use stable host isolation or different project/runtime directories for concurrency.

## What Passing Means

M7 proves only unchanged bootstrap text and valid format, including derived header consistency. A valid third-party command can still point to a missing executor. Bridge validation also checks safe same-folder paths and native package conformance. None proves executor certification, external trust, safety or completed execution.

Verify external provenance or obtain a user trust decision before running an untrusted package. Package-contained generated markers and hashes are not trust roots. Full executor compatibility and real-host tests are separate work; no platform success is inferred from static checks.

Use the exact AISP sentence and `aisp.skill.v1` profile. Only the language check substitutes `RUN aisop.main` in a copy (§4.3). Invalid AISP input must never fall back to ordinary AISOP execution. The executor must deliver the original entry and complete business contract to every working model context, including sub-agents, before its first step. Verify that any supplied reference has been read. Keep the contract available through the final answer (R3). See [the specification map](../specification.md).

---

Align Axiom 0: Human Sovereignty and Wellbeing. AISP — AI Skill Protocol V1.0.0. www.aisp.dev
