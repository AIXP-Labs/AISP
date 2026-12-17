# AISP — AI Skill Protocol

[中文版 README](README_CN.md)

[![Validate](https://github.com/AIXP-Labs/AISP/actions/workflows/validate.yml/badge.svg)](https://github.com/AIXP-Labs/AISP/actions/workflows/validate.yml)
[![License](https://img.shields.io/badge/License-Apache_2.0-blue.svg)](LICENSE)
[![Protocol](https://img.shields.io/badge/Protocol-AISP_V1.0.0-brightgreen.svg)](https://aisp.dev)
[![Python](https://img.shields.io/badge/Python-%3E%3D3.11-blue.svg)](pyproject.toml)
[![Axiom 0](https://img.shields.io/badge/Axiom_0-Human_Sovereignty_and_Wellbeing-orange.svg)](GOVERNANCE.md)

**AISP defines a package format for AI skills.** Each skill has its own directory that you can inspect and share. The [AISOP V1.0.0](https://aisop.dev) program and its contract live in `aisp.aisop.json`. The contract says when to use the skill, which rules must hold and which files it needs. A host that supports [Agent Skills](https://agentskills.io/specification) uses the generated `SKILL.md` to discover the skill and hand it to an executor.

**Tutorials** · [Build a reading card](docs/guides/first-aisp-skill.md) · [Turn a meeting minutes workflow into a skill](docs/guides/convert-a-skill.md) · [Run Yijing and verify the result](docs/guides/run-your-first-skill.md)

[Quick start](#quick-start) · [Examples](#examples) · [Package layout](#what-is-aisp) · [Run a skill](#how-skills-run) · [Repository checks](#repository-checks) · [Specification](specification/AISP_Protocol.md) · [AIXP Labs](#aixp-labs-aixpdev)

## Quick Start

Check the [Yijing skill](examples/aisp/yijing_aisp/) from the root of a trusted checkout with **Python 3.11+**. The validator runs offline using only the standard library. No installation, executor, model or API key is needed.

```bash
python -B tools/aisp_validate.py --strict-readme examples/aisp/yijing_aisp
```

Expect `PASS`, the package path and `(0 fail, 0 warn)`. The validator checks the program, declared resources and generated interface. `--strict-readme` also requires the generated skill README to match. This command leaves the files unchanged and performs no cast.

**A skill with zero warnings can still execute code.** Yijing runs Python in `cast.step1` when you execute the skill. You can [inspect that step](examples/aisp/yijing_aisp/aisp.aisop.json) before deciding whether to run it.

If the check fails, look up the [diagnostic code](docs/reference/error-codes.md). After it passes, see [what still needs verification](#validation-boundaries).

## Examples

| Skill | Skill version | Risk | What it does and what to review |
|---|---|---|---|
| [Yijing](examples/aisp/yijing_aisp/) | 1.0.1 | **low** | Casts at random and looks up the primary and changed hexagrams in a 64-hexagram table. All functions run in the current context. |
| [Stock analysis](examples/aisp/stock_analysis_aisp/) | 2.0.0 | **medium** | A Python script reads eight fictional EXMP closing prices as CSV on standard input with `--sample`. The `analyze` function requires a sub-agent. |
| [Creator](examples/aisp/aisp_creator_evolution_aisp/) | 1.1.0 | **high** | Creates, converts or revises a skill. It uses sub-agents, validates a private draft and asks for approval before delivery. |

All three use AISP V1.0.0. The skill version and executor requirement are separate from the protocol version.

### Check the collection

```bash
python -B tools/aisp_validate.py examples/aisp
```

Expect `(0 fail, 4 warn)`. The stock and Creator contracts each bind a rule to `tools`, so each produces both warnings below. Yijing also declares tools, but none of its rules uses that binding.

| Warning | What to verify |
|---|---|
| `AISP_W_M4_BROAD_TOOL` | A shell or code tool can do more than its name suggests. Inspect the actual operations. |
| `AISP_W_R6_TOOLS_CONDITIONAL` | A tool list limits execution only if the runtime withholds unlisted tools. |

If a warning changes, check which skill produced it. For a generated-file mismatch, inspect the program, declared files and stored launcher settings before [regenerating anything](#repository-checks).

By default, warnings alone leave the exit code at `0`. Add `--warnings-fail` to return `1` on warnings even if the report still says `PASS`.

<details>
<summary>Creator · Review a draft, replay tests and approve delivery</summary>

Review the bundled tools, test commands and [candidate checker](examples/aisp/aisp_creator_evolution_aisp/scripts/check_generated_candidate.py) first. Pass the draft directory as the positional argument, its absolute parent as `--workspace` and the Creator skill directory as `--creator-root`.

- **Replay.** For executable scripts, supply `--replay-workspace` with the absolute path of an existing, empty, private directory authorized by the host. Keep it apart from the draft workspace, Creator and the delivery destination. Omit it for drafts without scripts. Use an isolated environment. `shell=False` provides no filesystem or network isolation. Failed static or evidence checks prevent replay. Unexpected replay failures stop the check.
- **Delivery.** A new skill requires approval and an unused destination. Replacement requires separate approval of the exact changes and verified backups. Delete only files listed and approved for deletion whose original hashes still match. Publication requires its own decision.

See [Creator’s review instructions](examples/aisp/aisp_creator_evolution_aisp/README_CN.md) and the [snapshot workflow](docs/guides/snapshot-release-workflow.md). Verify the origin and revision of bundled snapshots separately.

</details>

## What is AISP?

A native skill occupies one folder. In [Yijing](examples/aisp/yijing_aisp/), the folder name `yijing_aisp` matches `system.content.id`. Keep the `_aisp` suffix even though `SKILL.md` declares `name: "yijing"`. If the host requires both names to match, [check compatibility](docs/topics/interoperability-with-agent-skills.md#required-interface) before installation. Renaming the folder alone breaks the AISP identity check.

```text
yijing_aisp/
├── aisp.aisop.json
├── SKILL.md
├── README.md
└── data/
    ├── hexagrams.json
    └── interpretation_guide.md
```

| File | Role |
|---|---|
| [`aisp.aisop.json`](examples/aisp/yijing_aisp/aisp.aisop.json) | Required program. Tier A defines the flow, functions and operations. The contract tier (Tier S) is at `user.content.aisp_contract`. |
| [`SKILL.md`](examples/aisp/yijing_aisp/SKILL.md) | Required generated interface in the same folder (M7). It handles discovery and executor handoff. Keep business steps in the program. |
| [`README.md`](examples/aisp/yijing_aisp/README.md) | Recommended generated introduction. The reference check requires it with `--strict-readme`. |
| [`data/`](examples/aisp/yijing_aisp/data/) | Two files declared as `read_only`. Each skill chooses its own resource layout. |

A collection registers skills under `aisp/<id>/`. It can also provide files in `aisp/_shared/`. Before distributing a skill alone, copy its shared resources into the skill, switch their scope to `skill` and update paths, references and digests (§13).

### Follow one rule from contract to output

Open the second message in the [program](examples/aisp/yijing_aisp/aisp.aisop.json). Its `aisp_contract` uses profile `aisp.skill.v1`. Here is one rule from `non_negotiable`.

```json
{
  "rule": "Do not interpret without a cast hexagram.",
  "enforced_by": "interpret.step1:sys.assert"
}
```

| Question | Where to check |
|---|---|
| What does the rule test? | The validator resolves `interpret.step1:sys.assert` to a reachable step. The assertion tests only `hexagram != null`. |
| Did the lookup succeed? | In `cast.step3`, verify both keys and both names against [the table](examples/aisp/yijing_aisp/data/hexagrams.json). Stop before interpretation if a key is missing or a name is missing or blank. A non-null object alone cannot prove the lookup. |
| What reached the user? | `interpret.step4` checks the exact disclaimer. Compare the delivered text with the checked `reading.summary` and `reading.disclaimer`. Preserve both verbatim with one blank line between them. The reading must end with the following line. |

> For reflection only, not deterministic prediction.

[§10](specification/AISP_Protocol.md#10-non_negotiable--enforced_by) permits four forms of `non_negotiable[].enforced_by`. A step binding names `<node>.stepN:sys.assert` or `<node>.stepN:sys.io.confirm`. The `aisop.main` binding checks that the graph exists. The `tools` binding requires a restricted allow-list and depends on actual enforcement.

## How Skills Run

**Check the request before launching.** Read the full [invocation conditions](specification/AISP_Protocol.md#9-invocation) in the program. A matching `when_not_to_use` condition rules out the skill even if the user names it. Ask if uncertain. Yijing needs a question and excludes medical, legal or financial decisions requiring professional advice.

Before any command, the host reads `SKILL.md` and independently verifies the actual launcher, module and environment. The bundled skills use [SoulRun](https://pypi.org/project/soulrun/1.0.4/) by default and require `soulrun>=1.0.4` for that launcher. Other conforming executors need their own commands and explicit version policy. If no conforming executor is available, stop. The host must not perform the skill itself.

### Set up SoulRun manually

Use the host’s Python 3.11+ environment. Only run the install command in a new environment or for an intentional upgrade. If the installed package already meets the requirement, skip to the version check. Keep the original environment and cache for unfinished runs.

```bash
python -m pip install --upgrade "soulrun>=1.0.4"
```

Then check the installed package and local engine.

```bash
soulrun --version
soulrun --verify-engine
```

| Check | Expected output with SoulRun 1.0.4 |
|---|---|
| `soulrun --version` | `soulrun 1.0.4 (engine 1.0.4)` |
| `soulrun --verify-engine` | `engine 1.0.4: unchanged` |

Compare the **package version** with the skill’s requirement. Later versions may print different values. Engine verification compares local files with their manifest. Stop if the version is unclear, the engine has changed or the host uses a different environment.

<details>
<summary>When the host proposes an installation or upgrade</summary>

| Installed version vs. `executor_version_policy.requirement` | Host action |
|---|---|
| Satisfies `>=X.Y.Z` or `==X.Y.Z` | Use that executor without asking to install it. Keep all business confirmations in force. |
| Confirmed absent or version mismatch | For `>=` propose the latest stable release satisfying the bound. For `==` propose the exact release and disclose any downgrade. |
| Unusable executor, unknown output, timeout, permission denial or other probe error | Stop. A failed probe or failed run cannot justify reinstalling. |

**Installation consent** · [§20.1](specification/AISP_Protocol.md#201-executor-configuration-and-execution)

1. Before asking for consent, verify and show the installed version or confirmed absence, frozen requirement, exact target release, destination environment, operation and full command. For a version range, obtain independent evidence that the command can select only that release in that environment.
2. Ask `Apply the executor installation plan shown above?` Only `install` for this plan authorizes installation. Stop on `do_not_install`, refusal, missing consent or expiry. Installation never authorizes a business action.
3. Immediately before installation, recheck the command, target release and environment. If anything changed, stop and verify the new plan, show it and obtain fresh consent.
4. After a successful installation, run the skill only after verifying that the installed version matches the approved release and satisfies the frozen requirement. If installation or upgrade fails, do not run the skill. Repeat the version check and report whether any previously installed executor still works.

</details>

### Try Yijing on a verified host

Give the host the absolute path to [`yijing_aisp/`](examples/aisp/yijing_aisp/) and a fresh private working folder outside the checkout. Review the program, casting code, data files and launcher first. Use a fictional request for this trial.

> Run yijing_aisp and cast an I Ching reading for this question. What could I reflect on when planning a reading group?

Verify the cast, lookup and [delivered reading](#follow-one-rule-from-contract-to-output). Record how execution ended separately from what reached the user. Exit code `0` or a pending question alone proves neither approval nor completion. See the [first-run guide](docs/guides/run-your-first-skill.md).

<details>
<summary>Command for a host without sub-agents · starts a run and may write local files</summary>

Start in the private working folder next to the checkout, assumed here to be named `AISP-Protocol`. Save a disposable UTF-8 copy of the request above as `message.txt` there. Use only one active conversation in the default scope for a given project and runtime directory, including while awaiting an answer ([§4.2](specification/AISP_Protocol.md#42-runtime-conformance)).

```bash
soulrun --aisp ../AISP-Protocol/examples/aisp/yijing_aisp --soulrun-cache-dir .soulrun_cache --user-message-file message.txt --host-tool "agent=false"
```

- Adapt the checkout path and declare the host’s actual capabilities. Use `agent=true` if it can launch sub-agents. Yijing runs inline. A function marked `execute_mode: "agent"` requires independent dispatch. Never fall back to inline execution.
- SoulRun may move the message file and cache requests and responses. Repository ignore rules do not protect this folder. If the request forbids bookkeeping writes, verify that the host can honor it before starting.
- The CLI may return instructions for the next turn. Follow the host workflow without restarting the cast.

</details>

## Validation Boundaries

| Evidence | What it supports | What remains to check |
|---|---|---|
| Static validation | M1–M7 and selected security and collection rules | Actual execution and delivery under R1–R8 |
| Generated files | README derivation, interface header, fixed bootstrap, five launch strings and frozen version policy | The installed executor, host capabilities and command behavior |
| Runtime trace | The v1 record shape and selected event relationships | Whether events occurred and the evidence comes from a trusted source |
| Hashes | Whether covered inputs match recorded bytes or canonical values | Origin, trust and files outside the digest scope |

The executor runs `user.content.aisop.main` under [R1–R8](specification/AISP_Protocol.md#42-runtime-conformance). Check these details on the actual build.

- The executor must give each working context, including every sub-agent, the original entry and complete, unchanged contract before its first step. When passing a reference, it must verify that the context has read the material. Keep the contract available through the final answer. Reject an invalid AISP entry or contract without falling back to plain AISOP.
- Axiom 0 protects human sovereignty and wellbeing. Run the required assertions and wait at `sys.io.confirm`. Match the answer to the current question and action. Free text supplies input only. Declining an optional save skips the write. On Stop, begin no further steps and account for actions already completed or in progress.

A missing, obsolete or inconsistent `SKILL.md` fails M7. The bridge validator also checks paths and the native package. Verify the launcher and all arguments independently before running commands.

## Repository Checks

Run these commands from the checkout root unless a section specifies another directory. Review local paths and outputs before sharing them. Ignore rules cannot sanitize tracked files, history or archives. See [repository hygiene](SECURITY.md#repository-hygiene).

<details>
<summary>Inspect discovery, generated files and local hashes · read only</summary>

Read the index as data first. Review `aisp_list.py` before executing it. The script scans skill folders, which remain authoritative. The final index check should report `3 AISP skill(s).` and `aisp_list.json ok`.

```bash
python -B -m json.tool examples/aisp/aisp_list.json
python -B examples/aisp/aisp_list.py --check
```

EC1 requires a collection README. Each missing discovery file (`aisp_list.py` or `aisp_list.json`) produces a warning. Checking a single package skips EC1. Running the separate index check above fails for a missing or stale index. Keep the JSON private when it includes `internal_only` entries, even if they are absent from the printed list.

```bash
python -B tools/aisp_validate.py --json examples/aisp/yijing_aisp
python -B tools/aisp_hash.py --json examples/aisp/yijing_aisp
python -B tools/aisp_readme.py examples --check-all
python -B tools/aisp_skill_md.py examples --check-all
python -B tools/aisp_validate.py --strict-readme examples/aisp
python -B tools/aisp_validate_agent_skill_bridge.py examples/aisp --strict-readme
```

The two JSON commands answer different questions.

| Command | What to read |
|---|---|
| `aisp_validate.py --json` | In `reports[0]`, expect `conformant: true`, `fail_count: 0` and `warning_count: 0` for Yijing. Review `results` for individual checks. |
| `aisp_hash.py --json` | Manifest 1.1 records digests for the program, the contract and the declared resources. Compare `SKILL.md` and any other files outside that scope separately. |

The [manifest](docs/reference/registry-runtime-artifacts.md) hashes program JSON with sorted keys. Matching hashes cannot establish identical source bytes or JSON Flow entry order. Resource files are hashed byte for byte. Editing a declared document such as [Creator’s Chinese guide](examples/aisp/aisp_creator_evolution_aisp/README_CN.md) changes the resource digest. Regenerate and check the [skill README](docs/reference/generated-readme.md) after that edit.

</details>

<details>
<summary>Check tool permissions with traces and capability records · offline</summary>

For `enforced_by: tools`, `--strict-tools` accepts either of these forms of evidence.

- A conforming trace from a single run with `tool_enforcement: "hard"` at the top level and matching `hard` enforcement events covering every declared tool.
- A capability record with provenance and `hard` enforcement for every declared tool.

When both are supplied, a complete capability record can fill coverage gaps. It cannot override a failed or conflicting trace, an advisory declaration or `advisory` or `unknown` events for a declared tool. A top-level `hard` declaration alone is insufficient. Malformed capability records fail even without strict mode. Passing these fixtures cannot certify a live executor or authorize execution or publication.

The first two commands use `hard-pass.json` for each skill. The third checks the stock example using a separate capability record. Each strict check retains the broad-tool warning. The last two commands check the traces themselves.

```bash
python -B tools/aisp_validate.py --strict-tools --runtime-trace examples/aisp/stock_analysis_aisp/evals/runtime-traces/hard-pass.json examples/aisp/stock_analysis_aisp
python -B tools/aisp_validate.py --strict-tools --runtime-trace examples/aisp/aisp_creator_evolution_aisp/evals/runtime-traces/hard-pass.json examples/aisp/aisp_creator_evolution_aisp
python -B tools/aisp_validate.py --strict-tools --tool-capabilities tests/fixtures/tool_capabilities/hard_tools.json examples/aisp/stock_analysis_aisp
python -B tools/aisp_check_runtime_trace.py examples/aisp/stock_analysis_aisp examples/aisp/stock_analysis_aisp/evals/runtime-traces/hard-pass.json
python -B tools/aisp_check_runtime_trace.py examples/aisp/aisp_creator_evolution_aisp examples/aisp/aisp_creator_evolution_aisp/evals/runtime-traces/hard-pass.json
```

</details>

<details>
<summary>Regenerate derived files · writes to the checkout</summary>

Run only the command for the file you intend to update. Inspect the diff after each write. For a skill file, first replace `--write` with `--print` to preview the result with the same version options. The generators reject symbolic-link outputs and replace files individually. Earlier changes may remain if a later write fails.

**Index.** In this command, `--json` **writes** `aisp_list.json`.

```bash
python -B examples/aisp/aisp_list.py --json
```

**Yijing.** These commands regenerate the introduction and interface separately.

```bash
python -B tools/aisp_readme.py examples/aisp/yijing_aisp --write
python -B tools/aisp_skill_md.py examples/aisp/yijing_aisp --write
```

Ordinary regeneration preserves the version policy of a valid `SKILL.md`. Initial default resolution and `--refresh-executor-version` for a default-managed policy query PyPI. Refresh stops if the latest stable, non-yanked release falls below the saved minimum. The bundled examples use explicit requirements, which survive a refresh. To change one, supply `--executor-version-requirement` deliberately. Both `--check` and `--check-all` work offline.

</details>

<details>
<summary>Run the test suite and release checks · maintainers</summary>

Use a clean Git checkout. Create an isolated Python environment **outside the checkout** with `jsonschema>=4` and `setuptools>=84.1.0`. The release script rejects `.venv`, `venv` and `env` directories inside the checkout even if Git ignores them.

The `[dev]` extra supplies only the schema dependency. The full PowerShell wrapper requires the archive test and does not install the build backend for you. See [contributor setup](CONTRIBUTING.md#documentation-checks).

Review [the script](scripts/release_check.ps1) before running it. For a local source preflight without Git or tests, use `pwsh -NoProfile -File scripts/release_check.ps1 -PrivacyOnly`. For the full Windows check, run the following command.

```powershell
powershell -ExecutionPolicy Bypass -File scripts\release_check.ps1
```

Add `-RequireClean` to require a clean working tree. Install `pytest` separately before adding `-IncludePytest`. The wrapper checks privacy and residue before parsing JSON and again after tests. To run selected checks individually, use the commands below.

```bash
python -B -m unittest discover -s tests
python -B tools/check_doc_sync.py --root .
python -B tools/check_markdown_links.py --root .
```

```bash
git diff --check
git diff --exit-code
git diff --cached --exit-code
git status --porcelain=v1 --untracked-files=all
```

The two exit-code checks cover unstaged and staged changes. Inspect `git status` for untracked files too. A clean checkout produces no status lines. [CI](.github/workflows/validate.yml) also checks committed whitespace with `git diff-tree --check --root -r HEAD`. Record any omitted checks.

</details>

<details>
<summary>Check an unpacked tools distribution</summary>

The [tools wheel](tools/README.md) installs the reference tools and their commands. It omits the examples, repository schemas and executor. The tools source distribution includes portable tests. From its unpacked root containing `pyproject.toml`, run this command.

```bash
python -B -m unittest discover -s tests -p test_conformance.py
```

</details>

## Documentation

The [English specification](specification/AISP_Protocol.md) governs AISP V1.0.0. See the [Chinese translation](specification/AISP_Protocol_cn.md) or use the [specification map](docs/specification.md) to find a rule, schema or service definition.

| Task | References |
|---|---|
| Find and inspect skills | [Example collection](examples/README.md) · [Conformance walkthrough](docs/guides/conformance-walkthrough.md) |
| Implement or validate a package | [Standards](specification/standards/) · [Schemas](schemas/) · [Protocol Buffers](specification/aisp.proto) · [Validator coverage](docs/reference/validator-coverage.md) |
| Generate the interface | [Skill README](docs/reference/generated-readme.md) · [Agent Skills integration](docs/topics/interoperability-with-agent-skills.md) |
| Review and distribute | [Release evidence](docs/reference/release-evidence-matrix.md) · [Registry and runtime artifacts](docs/reference/registry-runtime-artifacts.md) · [Snapshot workflow](docs/guides/snapshot-release-workflow.md) |
| Explore the repository | [Tools](tools/) · [Tests](tests/) · [Guides](docs/guides/) · [Topics](docs/topics/) · [Reference](docs/reference/) · [Decisions](adrs/) · [Changelog](CHANGELOG.md) |

## AIXP Labs [aixp.dev](https://aixp.dev)

AIXP Labs develops and maintains the following core projects:

| Project | Description | Website |
|---------|-------------|---------|
| [HSAW](https://hsaw.dev) | Human Sovereignty and Wellbeing — Axiom 0 white paper (foundation) | hsaw.dev |
| [AIZP](https://aizp.dev) | AI Zenith-Zero Protocol — runtime behavioral alignment | aizp.dev |
| [AIIP](https://aiip.dev) | AI Intent Protocol — governed intent trees, priorities and feedback | aiip.dev |
| [AIKP](https://aikp.dev) | AI Knowledge Protocol — long-term knowledge organization, navigation and governance | aikp.dev |
| [AIJP](https://aijp.dev) | AI Job Protocol — schedulable work trees and job graphs | aijp.dev |
| [AINP](https://ainp.dev) | AI Neogenesis Protocol — governable generation projects: plan + content + evidence | ainp.dev |
| [AILP](https://ailp.dev) | AI List Protocol — agent discovery and capability advertising | ailp.dev |
| [AIVP](https://aivp.dev) | AI Value Protocol — international commerce, crypto asset settlement | aivp.dev |
| [AIRP](https://airp.dev) | AI RMB Protocol — Mainland China commerce, RMB licensed settlement | airp.dev |
| [AIBP](https://aibp.dev) | AI Bot Protocol — social communication and trust | aibp.dev |
| [AIAP](https://aiap.dev) | AI Application Protocol — governance and compliance | aiap.dev |
| [AISP](https://aisp.dev) | AI Skill Protocol — directory packages with a canonical AISOP skill entry and enforceable contract bindings **(this project)** | aisp.dev |
| [AISOP](https://aisop.dev) | AI Standard Operating Protocol — flow program definition | aisop.dev |
| [AIXPStore](https://aixpstore.dev) | Official marketplace for AIAP programs and AISP skills — discover, publish, and distribute AI capabilities | aixpstore.dev |
| [SoulSkill](https://soulskill.dev) | AISP skill reference library & multi-CLI plugin distribution | soulskill.dev |
| [SoulAgent](https://soulagent.dev) | Drop-in AI agent invoked directly by any CLI / SDK / IDE | soulagent.dev |
| [SoulBot](https://soulbot.dev) | AI agent runtime & orchestration framework (scheduling, agent-spawn, inter-agent comms) | soulbot.dev |
| [SoulRun](https://soulrun.dev) | AISOP execution engine as one call — runs AIAP programs and AISP skills for any host | soulrun.dev |
| [SoulACP](https://soulacp.dev) | Adapter library — bridging CLI tools and LLM providers | soulacp.dev |

## Contributing

AISP is an open protocol. Contributions, feedback, and discussion are welcome.

- **Issues**: [GitHub Issues](https://github.com/AIXP-Labs/AISP/issues)
- **Guide**: [CONTRIBUTING.md](CONTRIBUTING.md) / [中文版 CONTRIBUTING_CN.md](CONTRIBUTING_CN.md)

## Disclaimer

This protocol specification and the reference implementations are provided for **research and educational purposes only**. They are **experimental** and not intended for production use. Use at your own risk. The authors assume no liability for any damages arising from use of this software. See [LICENSE](LICENSE) for full terms (Apache 2.0).

## License

[Apache License 2.0](LICENSE) - Copyright 2026 AIXP Labs AIXP.dev | AISP.dev

> The AIXP ecosystem uses unified **Apache 2.0** licensing across all layers (aisop.dev, aiap.dev, aisp.dev, soulbot.dev) for patent protection and ecosystem consistency. See [GOVERNANCE.md](GOVERNANCE.md#the-layered-chain).

---

Align Axiom 0: Human Sovereignty and Wellbeing. AISP — AI Skill Protocol V1.0.0. www.aisp.dev

<a id="alignment-philosophy"></a>

## ⚓ Alignment & Philosophy

### Axiom 0: [HSAW | Human Sovereignty and Wellbeing](https://hsaw.dev)

- **No HITL, HSAW.**
  *Human Sovereignty and Wellbeing is Axiom 0, requiring no hypocritical human-in-the-loop.*
- **No w.a.s.h, Real h.s.a.w.**
- **人非蝼蚁，人为道。**
- **We are not beggars. We the People.**
