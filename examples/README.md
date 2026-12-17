# AISP Examples

Start with [Yijing](aisp/yijing_aisp/) for a read-only example, [Stock Analysis](aisp/stock_analysis_aisp/) for a fixed local dataset or [Creator](aisp/aisp_creator_evolution_aisp/) for a reviewed delivery. The checks below use Python 3.11+ from the repository root and run no skill. Actual execution requires a conforming executor. The host must stop if none is available.

## Directory Layout

This abbreviated tree highlights the files used below. Each skill also has its own resource inventory in the contract.

```text
examples/
└── aisp/                                # NATIVE AISP skills (discovered via aisp_list)
    ├── README.md                        # the aisp/ usage contract (human/AI readable)
    ├── aisp_list.py                     # zero-dependency discovery script
    ├── aisp_list.json                   # generated index (cache)
    ├── _shared/finance_terms.md         # optional collection glossary
    ├── yijing_aisp/                      # folder name == id, ends with _aisp
    │   ├── aisp.aisop.json              # the skill body (AISOP V1.0.0 program)
    │   ├── README.md                     # generated bootstrap projection; not a trust proof
    │   ├── SKILL.md                      # required Agent Skills compatibility interface; not the truth source
    │   └── data/
    │       ├── hexagrams.json            # read_only data resource
    │       └── interpretation_guide.md   # read_only reference resource
    ├── stock_analysis_aisp/
    │   ├── aisp.aisop.json
    │   ├── README.md                     # generated bootstrap projection; not a trust proof
    │   ├── SKILL.md                      # required Agent Skills compatibility interface; not the truth source
    │   ├── data/finance_terms.md         # skill-local definitions
    │   ├── data/sample_prices.csv        # read_only data resource
    │   ├── evals/runtime-traces/hard-pass.json
    │   └── scripts/indicators.py         # execute_only script resource (requires_tools: shell)
    └── aisp_creator_evolution_aisp/      # creator/evolution meta-skill example
        ├── aisp.aisop.json
        ├── README.md                     # generated bootstrap projection; not a trust proof
        ├── README_CN.md                  # hand-maintained Chinese operator notes
        ├── SKILL.md                      # required Agent Skills compatibility interface; not the truth source
        ├── templates/                    # guidance for drafting a skill
        ├── scripts/                      # validation/simulation helpers
        └── evals/                        # replayable behavior evidence
```

## Skill Directory

| # | Skill | Risk | What it demonstrates |
|---|-------|:----:|----------------------|
| 1 | [`aisp/yijing_aisp/`](aisp/yijing_aisp/) | **low** | A single read-only skill; a random `sys.code.exec` cast and explicit flow; three `non_negotiable` bindings via `aisop.main` and `interpret.step1/step4:sys.assert`; required same-folder `SKILL.md` compatibility interface for Agent Skills discovery. |
| 2 | [`aisp/stock_analysis_aisp/`](aisp/stock_analysis_aisp/) | **medium** | A domain skill spanning local `data/sample_prices.csv`, `data/finance_terms.md` and `scripts/`; `enforced_by: tools` ("never place trades"); a not-advice disclaimer enforced by `report.step2:sys.assert`; an `execute_only` script with least-authority `requires_tools`; required same-folder `SKILL.md` compatibility interface; example-local runtime trace evidence for strict tool/R7 checks; the `analyze` node uses `execute_mode: "agent"` (sub-agent dispatch, R7) while simpler nodes explicitly declare `execute_mode: "inline"` |
| 3 | [`aisp/aisp_creator_evolution_aisp/`](aisp/aisp_creator_evolution_aisp/) | **high** | A creator/evolution meta-skill for native AISP packages; demonstrates embedded spec snapshots, reference tools, schemas, templates, replayable eval evidence, required same-folder `SKILL.md` compatibility interface generation, and strict boundaries that avoid AIAP structures. |

## How to Read an Example

1. **Open `aisp.aisop.json`.** It is a 2-message array. The `system` message holds identity metadata (`protocol: AISP V1.0.0`, `id`, `name`, `version`, `license`, …). The `user` message holds the strong `instruction`, the real-object `aisp_contract`, the `aisop.main` graph, and the `functions`.
2. **Read `aisp_contract`** (Tier S): `invocation` (when to trigger), `non_negotiable` (red lines + `enforced_by`), `discovery`, `risk_level`, `resources` (the inventory).
3. **Trace `aisop.main` and `functions`** (Tier A): the execution graph and each node's steps. Confirm that every `enforced_by` points to a node/step/mechanism that actually exists (conformance rule M4).

## Running the Discovery

Read [the index](aisp/aisp_list.json) as data first. Review [the discovery script](aisp/aisp_list.py) before running it. The following commands list visible skills and compare the saved index against the skill folders without writing files.

```bash
python -B examples/aisp/aisp_list.py
python -B examples/aisp/aisp_list.py --check
```

The check should end with `3 AISP skill(s).` and `aisp_list.json ok`. If it fails, inspect the reported package or index difference first. The index includes invocation conditions and risk levels, but the program contains the full contract. The printed list hides `internal_only` skills. The local index retains them, so review it before sharing.

**Update the index only after an intentional change.** The first command below writes `examples/aisp/aisp_list.json`. Review the changes and check the new index.

```bash
python -B examples/aisp/aisp_list.py --json
python -B examples/aisp/aisp_list.py --check
```

## Run an example

All three interfaces specify `soulrun>=1.0.4`. Follow [the Yijing walkthrough](../docs/guides/run-your-first-skill.md) or [中文首次运行](../docs/guides/run-your-first-skill_CN.md) to check the host environment and use a private working folder. Keep personal requests and runtime caches outside the checkout.

The stock skill runs `scripts/indicators.py --sample`. Supply the bundled
fictional EXMP CSV on standard input, with its original columns and all eight
dates in order. The standalone utility also accepts a single `close` column
when run without `--sample`. It reads UTF-8 CSV with an optional BOM and LF,
CRLF or CR line endings. Prices must be finite. Empty or invalid input
returns a JSON error with a nonzero exit code. Its `volatility`
is the population standard deviation of sampled closing prices, rounded only
after calculation, not annualized return volatility or investment advice.

## Conformance at a Glance

The listed packages demonstrate M1–M7: legal AISOP program, correct folder/id, real-object contract, existing red-line bindings, confined resources, no self-declared trust, and the required generated interface. Static success does not certify runtime behavior, assertion evaluation or real sub-agent dispatch. All three use the same version-gated bootstrap: matching versions run directly; proven absence/mismatch requires installation consent and a matching recheck. See [`docs/guides/conformance-walkthrough.md`](../docs/guides/conformance-walkthrough.md).

Static validation intentionally keeps `enforced_by: tools` conditional. Stock Analysis and Creator include trace fixtures under `evals/runtime-traces/` to exercise the checker's evidence rules. Accepting those fixtures does not authenticate their event claims or prove live runtime enforcement:

```bash
python -B tools/aisp_validate.py --strict-tools --runtime-trace examples/aisp/stock_analysis_aisp/evals/runtime-traces/hard-pass.json examples/aisp/stock_analysis_aisp
python -B tools/aisp_validate.py --strict-tools --runtime-trace examples/aisp/aisp_creator_evolution_aisp/evals/runtime-traces/hard-pass.json examples/aisp/aisp_creator_evolution_aisp
python -B tools/aisp_check_runtime_trace.py examples/aisp/stock_analysis_aisp examples/aisp/stock_analysis_aisp/evals/runtime-traces/hard-pass.json
```

For the full publication checklist and the meaning of expected warnings, see [`docs/reference/release-evidence-matrix.md`](../docs/reference/release-evidence-matrix.md).

## Contributing a New Example

Start with the [offline authoring guide](../docs/guides/first-aisp-skill.md) or [中文教程](../docs/guides/first-aisp-skill_CN.md). Create `examples/aisp/<id>/aisp.aisop.json` using the full `system.content.id` as the folder name, including the `_aisp` suffix. Declare resources and real red-line bindings. Generate the required same-folder `SKILL.md` with `tools/aisp_skill_md.py` and the skill README with `tools/aisp_readme.py`. Validate the package, then update discovery with `python -B examples/aisp/aisp_list.py --json`. Keep the business logic in the AISP program.

---

Align Axiom 0: Human Sovereignty and Wellbeing. AISP — AI Skill Protocol V1.0.0. www.aisp.dev
