# AISP Skills

This folder is an example `aisp/` collection. Each skill occupies a folder
`<id>/` containing `aisp.aisop.json`, the required generated `SKILL.md` (M7) and
its own resources (e.g. `data/` and `scripts/`). The folder name equals the
full `system.content.id`, including the `_aisp` suffix.

## Discover skills

Run the commands on this page from `examples/aisp/` in a trusted checkout. To work from the repository root, use the [example guide](../README.md).

1. Open [`aisp_list.json`](aisp_list.json) as data. Each `path` starts with `aisp/` and is relative to its parent collection root, `examples/` here. For example, `aisp/yijing_aisp/aisp.aisop.json` points to [this program](yijing_aisp/aisp.aisop.json).
2. Read the program's full `user.content.aisp_contract`, including both invocation lists. If the index is absent or looks stale, inspect the `*_aisp/aisp.aisop.json` files directly.
3. Review [`aisp_list.py`](aisp_list.py) before running it. Use `python -B aisp_list.py` to print visible skills or `python -B aisp_list.py --check` to check the cache without changing it.

The local JSON cache retains `internal_only` entries even though the printed list omits them. Keep those entries out of external discovery.

## Run a skill

Use the same-folder generated SKILL.md to hand execution to a conforming AISP/AISOP executor, SoulRun by default. The executor loads `<id>/aisp.aisop.json` and runs `aisop.main`. Without an executor, stop. Do not execute or continue the program yourself. Executor-mediated reads and user-requested code review remain allowed.
The contract is `user.content.aisp_contract` (a real object the model reads directly).
Resources are loaded only when a node reads or runs them. Required nodes are never
skipped, and `sys.io.confirm` is never bypassed (Axiom 0).

The interface has one version decision: a matching installed package version runs
directly; proven absence or mismatch prompts for a matching installation. Consent
is followed by installation and the same version recheck; refusal, failure or an
unusable/unknown probe stops. All three interfaces specify `soulrun>=1.0.4`. Check the
package version, not the engine number. Explicit `>=` or `==` requirements
take precedence. See [setup and first run](../../docs/guides/run-your-first-skill.md)
or [首次运行](../../docs/guides/run-your-first-skill_CN.md).

## Add a skill

1. Create `<id>/aisp.aisop.json` with the complete ID as the folder name. Declare resources in `aisp_contract.resources` and bind each rule through `non_negotiable[].enforced_by`.
2. Generate the required `SKILL.md` (M7) and the recommended skill README. The strict README check requires both files. Follow the [authoring guide](../../docs/guides/first-aisp-skill.md) from the working directory it specifies.
3. Validate the package. Back in `examples/aisp/`, run `python -B aisp_list.py --json` to **write** the updated cache. Review the diff and run `python -B aisp_list.py --check`.

M7 checks the derived header and fixed bootstrap. Only five valid launch strings and a frozen version policy may vary. Inspect the actual executor and commands before use. The program remains authoritative.

## What's here

| Skill | Risk | Demonstrates |
|-------|:----:|-------------|
| `yijing_aisp/` | low | Single-skill, read-only; `sys.code.exec` random cast; `enforced_by → sys.assert`; required same-folder Agent Skills `SKILL.md` compatibility interface |
| `stock_analysis_aisp/` | medium | local `data/sample_prices.csv`, `data/finance_terms.md` and `scripts/`; `enforced_by: tools` ("never place trades"); not-advice disclaimer via `report.step2:sys.assert`; example-local runtime trace evidence; required same-folder Agent Skills `SKILL.md` compatibility interface |
| `aisp_creator_evolution_aisp/` | high | Creator/evolution meta-skill; creates, evolves, researches, validates, and reviews native AISP skills with embedded specification snapshots, reference tools, schemas, templates, replayable eval evidence, and required same-folder Agent Skills `SKILL.md` compatibility interface |

## Runtime evidence

Static validation keeps `enforced_by: tools` conditional. For release-style checks, example-local trace fixtures describe contract visibility, tool enforcement and R7 `agent` dispatch. They exercise validation rules, not independent certification of those events:

```bash
python -B ../../tools/aisp_validate.py --strict-tools --runtime-trace stock_analysis_aisp/evals/runtime-traces/hard-pass.json stock_analysis_aisp
python -B ../../tools/aisp_validate.py --strict-tools --runtime-trace aisp_creator_evolution_aisp/evals/runtime-traces/hard-pass.json aisp_creator_evolution_aisp
python -B ../../tools/aisp_check_runtime_trace.py stock_analysis_aisp stock_analysis_aisp/evals/runtime-traces/hard-pass.json
```

For the repository-level publication checklist, warning policy, and trust
boundaries, see [`docs/reference/release-evidence-matrix.md`](../../docs/reference/release-evidence-matrix.md).

---

Align Axiom 0: Human Sovereignty and Wellbeing. AISP — AI Skill Protocol V1.0.0. www.aisp.dev
