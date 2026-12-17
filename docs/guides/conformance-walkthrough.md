# Conformance walkthrough

[简体中文](conformance-walkthrough_CN.md)

Start at the root of a reviewed AISP checkout with Python 3.11 or later. For a new skill, [generate its interface and README](first-aisp-skill.md) first. The reference validator checks package rules M1–M7 and selected security and ecosystem rules. Runtime requirements R1–R8 need separate evidence.

## Read one result

```bash
python -B tools/aisp_validate.py --json examples/aisp/yijing_aisp
```

For this skill, expect `reports[0].id` to be `yijing_aisp`, `conformant` to be `true` and both `fail_count` and `warning_count` to be zero in that same report. The `results` array still contains informational entries. A `FAIL` blocks conformance. A `WARN` calls for review. With `--warnings-fail`, an otherwise conformant package with warnings exits 1 and retains its original report. `--strict-readme` makes missing or drifted generated skill documentation an error.

Use the same validator on the JSON file, one package directory or its parent `aisp/`. A parent check also examines its README, discovery script and cached index. It never runs the script for you.

## Follow a diagnosis to its source

| Rule | Inspect | Repair |
|---|---|---|
| M1 | Original bytes, identity, exact entry, graph and steps | Use `AISP V1.0.0`, `Human_Sovereignty_and_Wellbeing`, `loading_mode: "node"` and the [exact sentence](first-aisp-skill.md). Even an extra space matters. Correct all language diagnostics too. |
| M2 | Folder and file | Match the lowercase `id` ending in `_aisp` and use `aisp.aisop.json`. |
| M3 | `user.content.aisp_contract` | Supply an object with `profile` exactly `aisp.skill.v1`, nonempty trigger and exclusion arrays, and real red lines. An exclusion wins even when invoked by name. |
| M4 | Each `enforced_by` | Check mechanism, reachability and the expression or confirmation itself. Review every path to the effect. |
| M5 | Every declared resource | Match spelling, file type, scope, mode and any declared SHA-256 of the original bytes. Shared paths are relative to `_shared/`. Keep remote addresses outside resource declarations. |
| M6 | Trust claims | Remove self-asserted `trusted`, `verified` or `safe` flags. Obtain provenance independently. |
| M7 | Required `SKILL.md` | Check the derived header, ordered fixed body, five command strings and frozen version policy. Preserve and review old or altered files before rebuilding. |

The validator checks AISP identity by default. It validates the AISOP language using an in-memory copy with only the entry replaced by `RUN aisop.main`. It keeps the original AISP errors and the language checker's codes, severity and locations. Never save or run that adapted copy. All graph targets must resolve within this file.

### Example — a real binding

In `yijing_aisp`, `interpret.step4:sys.assert` points to the complete call checking `reading.disclaimer` against the required text. A step binding must name a reachable function and an existing numeric step such as `step4`. Only a whole `sys.assert` or `sys.io.confirm` call can be bound this way. A bound assertion takes a quoted, parseable expression containing a variable reference. A literal alone fails. Reachability does not prove the step ran on every path. Compare the end of the reading the user actually sees. If the host appends run records, check them separately from the reading. For the default executor, verify SoulRun `>=1.0.4` using the [first run guide](run-your-first-skill.md).

An `aisop.main` binding establishes that the main graph exists. Review whether the graph implements the rule. A `tools` binding requires a nonempty restricted list. For example, `filesystem` covers file reads and writes. Check the executor's effective permissions independently. Static runs can report `AISP_W_R6_TOOLS_CONDITIONAL`. When `--strict-tools` relies on a trace alone, the trace needs both a top-level `tool_enforcement: "hard"` declaration and matching hard enforcement events for every declared tool in the same run. The example traces below are fixtures for evidence checks. Their origin is not authenticated by the validator.

## Change executors with the same skill

Compare `valid_package` and `adapter_explicit` in `tests/conformance/cases.json`. Each case maps file paths to SHA-256 keys in `files`. Look up each key in the top-level `texts` object to get the file contents. The programs and READMEs match byte for byte. Only `SKILL.md` differs. The second bootstrap uses the following `system.content.params`. These names and commands are offline fixtures. Do not install or run them.

```json
{
  "executor": "local-adapter",
  "executor_version": "adapter --version",
  "executor_command": "adapter --program \"<the folder of this SKILL.md>/aisp.aisop.json\"",
  "executor_install": "adapter-install --local",
  "executor_help": "adapter --help",
  "executor_version_policy": {
    "requirement": ">=1.2.3",
    "source": "explicit"
  }
}
```

On a copy, edit only the five strings and the explicit version policy. Preserve key order, placeholders, fixed text and the business contract. Review the commands and their origin before using an actual adapter. Run `aisp_skill_md.py --check` on the copy, then rebuild with `--write` and compare the files. Expect `AISP_W_M7_SKILL_MD_EXECUTOR` for a valid third-party configuration.

Keep the third-party source set to `explicit`. With that policy, `--write --refresh-executor-version` preserves the requirement without querying the default provider. In `adapter_policy`, only the source changes to `latest_stable`. The same lower bound now fails with `AISP_E_M7_SKILL_MD_VERSION` because a third-party executor requires an explicit policy. Mixing in a default help command, using a noncanonical header escape or editing fixed text must also fail. Keep the original on failure. Never fall back to the default executor.

The offline comparison below checks files and diagnostics. For actual execution, compare final delivery and write counts for the same request, including no answer, refusal, Stop, missing capability and unavailable installation.

## Check folder names after installation

An installer may use the `name` in `SKILL.md` as the folder name. AISP requires the folder to match `system.content.id` exactly, including the `_aisp` suffix. Discovery by suffix can miss renamed packages. When validating a parent, the reference validator flags a visible direct child with an AISP entry but no suffix (excluding the shared directory and symbolic links). It does not index that child. Check each installed directory directly to compare the declared ID and its folder.

In an offline test in a temporary Windows project, the Gemini CLI 0.51.0 workspace installer preserved all 64 files and discovery found all three skills. The installer renamed each folder. All three failed M2 because the folder no longer matched the program ID. They also failed M7 because the validator could not derive the expected interface from that folder and ID (`AISP_E_M7_SKILL_MD_INPUT`). The `SKILL.md` files were unchanged.

| Package folder and program ID | Installed folder | Byte-identical files |
|---|---|---:|
| `yijing_aisp` | `yijing` | 5 |
| `stock_analysis_aisp` | `stock-analysis` | 7 |
| `aisp_creator_evolution_aisp` | `aisp-creator-evolution` | 52 |

If a folder was renamed, copy the complete package into a fresh directory named after its original ID. Stop if the destination exists. Keep the ID and `SKILL.md` unchanged. Compare relative paths and file digests, then run `python -B tools/aisp_validate.py --strict-readme <skill-directory>` for each copy. All three copies passed in this test. Model execution, other installation modes and other versions remain unverified.

## Compare two validators offline

From the root of the repository or the unpacked tools source distribution, run the reference suite. The installed wheel omits the test cases.

```shell
python -B -m unittest discover -s tests -p test_conformance.py
```

Expect `Ran 4 tests` and `OK`. The four tests cover 84 package inputs and 23 trace cases. Use `tests/conformance/README.md` to repeat the comparisons in another implementation. In `duplicate_scope` the trace warns because one tool is mentioned twice and the other is missing. Strict tool checking fails. In `separate_complete` the same trace still warns, but a separate capabilities document covers both tools and strict checking passes. No skill runs during these checks.

## Verify a run separately

| Runtime rule | Evidence to collect |
|---|---|
| R1–R2 | Required nodes, actual assertion and approval results, plus failures following declared error routes. |
| R3–R4 | Exact entry and complete unchanged contract delivered to every working model context before its first step and available at final composition. A malformed AISP entry must fail explicitly. |
| R5–R6 | Trust decision for unfamiliar material and actual limits on tools. Prefer the index before executing discovery code. |
| R7 | Dispatch follows the function's `execute_mode`. Omission means `inline` with a warning. `agent` needs an independent sub-agent. A graph-node field cannot change the mode. |
| R8 | Record the terminal state and delivery separately. Stop begins no further steps. Distinguish an unhandled rejection, timeout, error and exhausted limit. Account for effects already started. |

## Repository checks

Use a reviewed checkout. For the full test suite, prepare `jsonschema>=4` for schema checks and `setuptools>=84.1.0` for archive checks. Inspect skipped tests. The static commands do not install dependencies or execute the skills. Review the discovery script before running it.

The parent catalog should report `0 fail, 4 warn`. Stock analysis and Creator each have a broad-tool warning and a conditional enforcement warning. With the supplied strict trace fixtures, only the broad-tool warning remains for each. See the [release evidence matrix](../reference/release-evidence-matrix.md) for the scope of each check.

```bash
python -B tools/aisp_validate.py examples/aisp
python -B tools/aisp_validate.py --json examples/aisp/yijing_aisp
python -B tools/aisp_validate.py --strict-tools --runtime-trace examples/aisp/stock_analysis_aisp/evals/runtime-traces/hard-pass.json examples/aisp/stock_analysis_aisp
python -B tools/aisp_validate.py --strict-tools --runtime-trace examples/aisp/aisp_creator_evolution_aisp/evals/runtime-traces/hard-pass.json examples/aisp/aisp_creator_evolution_aisp
python -B tools/aisp_check_runtime_trace.py examples/aisp/stock_analysis_aisp examples/aisp/stock_analysis_aisp/evals/runtime-traces/hard-pass.json
python -B tools/aisp_check_runtime_trace.py examples/aisp/aisp_creator_evolution_aisp examples/aisp/aisp_creator_evolution_aisp/evals/runtime-traces/hard-pass.json
python -B tools/aisp_hash.py --json examples/aisp/yijing_aisp
python -B examples/aisp/aisp_list.py --check
python -B tools/aisp_readme.py examples --check-all
python -B tools/aisp_skill_md.py examples --check-all
python -B tools/aisp_validate.py --strict-readme examples/aisp
python -B tools/aisp_validate_agent_skill_bridge.py examples/aisp --strict-readme
python -B tools/check_doc_sync.py --root .
python -B tools/check_markdown_links.py --root .
git diff --check
git diff --exit-code
git status --porcelain=v1 --untracked-files=all
python -B -m unittest discover -s tests
```

After the tests, recheck repository status. `git diff --exit-code` detects unstaged tracked changes. A clean checkout also needs empty output from `git status --porcelain=v1 --untracked-files=all`.

The commands below **write files**. Use them only for an intentional source revision after reviewing the Yijing source and its frozen settings. Inspect the changes and repeat the checks.

```bash
python -B examples/aisp/aisp_list.py --json
python -B tools/aisp_readme.py examples/aisp/yijing_aisp --write
python -B tools/aisp_skill_md.py examples/aisp/yijing_aisp --write
```

A hash records content. A trace can describe an event. Verify provenance, actual enforcement and the delivered result before relying on either.

> Align Axiom 0: Human Sovereignty and Wellbeing. AISP — AI Skill Protocol V1.0.0. www.aisp.dev
