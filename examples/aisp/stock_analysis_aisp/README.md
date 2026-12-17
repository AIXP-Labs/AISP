<!-- generated_from_aisp: true -->
<!-- source: aisp.aisop.json -->
<!-- generator: tools/aisp_readme.py -->

# Stock Analysis

This README is a deterministic projection of `aisp.aisop.json`. The contract remains the source of truth.

## Identity

| Field | Value |
| --- | --- |
| Skill ID | `stock_analysis_aisp` |
| Version | `2.0.0` |
| Protocol | `AISP V1.0.0` |
| License | `Apache-2.0` |
| Risk Level | `medium` |
| Category | finance |
| Tags | stocks, analysis, sample-data, report |

## Purpose

Explain the eight fictional EXMP closing prices in the bundled CSV.

## When To Use

- analyze the EXMP sample ticker
- explain sample moving averages and volatility
- demonstrate a stock analysis report with fictional prices

## When Not To Use

- executing trades or recommending investments
- real quotes, forecasts or company fundamentals
- no ticker provided

## How To Run

This skill MUST run through a conforming AISP/AISOP executor (SoulRun by default; other conforming executors are allowed). Without an available executor, stop rather than executing or continuing the skill yourself.

Through the executor's regular interface:

1. Load `aisp.aisop.json`.
2. Read `user.content.aisp_contract` before execution.
3. Run `user.content.aisop.main` exactly as declared.
4. Enforce every `non_negotiable` rule and every referenced `sys.*` mechanism.
5. Treat `sys.io.confirm` and other human-confirmation gates as blocking controls.

With an Agent Skills host:

- Treat this README as bootstrap guidance only.
- Verify external provenance or obtain explicit human approval before executing an untrusted package.
- Use the same-folder `SKILL.md` compatibility interface to hand execution to the executor; do not treat this README as authoritative.
- Ask the user before installing an executor. Before installation, that confirmation depends on the host's controls, not an absent executor.
- Do not bypass the executor to execute or continue `aisp.aisop.json`. Reading through its regular interface or user-requested code review is allowed.
- Static interface checks prove only unchanged bootstrap text and valid format, not executor certification, safety or a completed run.
- Hard guarantees such as `sys.assert`, tool gating, and `sys.io.confirm` require a conforming executor; command exit 0 alone does not mean execution completed.

## Non-Negotiable Rules

| Rule | Enforced By |
| --- | --- |
| Follow RUN aisop.main; analyze only after loading data. | `aisop.main` |
| Use only the bundled EXMP data and indicator script. Never place, execute or recommend trades. | `tools` |
| Do not analyze without loaded market data. | `analyze.step1:sys.assert` |
| The report must state it is informational only and not financial advice. | `report.step2:sys.assert` |

## Resources

| ID | Path | Kind | Mode | Scope | SHA-256 |
| --- | --- | --- | --- | --- | --- |
| market_data | data/sample_prices.csv | data | read_only | skill | d47794159ca969a55b2a427ff01045d215bf20d591ad026bed792911f43c10ac |
| indicators | scripts/indicators.py | script | execute_only | skill | fc59838ce60634f9538839cc00e79879a3a028e53f4b043a2bc70de24a684f89 |
| finance_terms | data/finance_terms.md | reference | read_only | skill | 2dc804d342b112ed83096d7a741811e1691c6cff61603925bae1a004a6b69fea |
| hard_runtime_trace | evals/runtime-traces/hard-pass.json | eval | read_only | skill |  |

## Integrity

| Hash | Value | Meaning |
| --- | --- | --- |
| `program_sha256` | `6941c77143bc98dd80e4f3d61b488a87706b5331756369f6f8b50f0a9878a8cf` | Canonical JSON hash of the complete two-message business program |
| `contract_sha256` | `eb70e432537827ebdee90c7c5cf0c27026ce1a5672629cc000f8a733e1f00b8a` | Recomputable hash of `user.content.aisp_contract` |
| `resources_sha256` | `5cab924fdc573e7d15f25bf870d1e8a528d328b632e667d9ff0e443ad67b8ad1` | Recomputable hash of declared resource records |

`package_sha256` belongs in an external registry/provenance artifact. Manifest 1.1 binds the complete program plus contract and declared-resource evidence, not every archive file or the SKILL.md executor configuration. Legacy 1.0 hashes did not bind the program body. Recompute with `tools/aisp_hash.py` at publication time.

These hashes show local integrity only. They do not prove trust, safety, or registry approval.

## Source Of Truth

`aisp.aisop.json` is authoritative. A successful README check proves only that this file matches the contract-derived projection; it does not prove that the skill is safe or trustworthy.
