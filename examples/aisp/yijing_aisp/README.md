<!-- generated_from_aisp: true -->
<!-- source: aisp.aisop.json -->
<!-- generator: tools/aisp_readme.py -->

# Yijing Divination

This README is a deterministic projection of `aisp.aisop.json`. The contract remains the source of truth.

## Identity

| Field | Value |
| --- | --- |
| Skill ID | `yijing_aisp` |
| Version | `1.0.1` |
| Protocol | `AISP V1.0.0` |
| License | `Apache-2.0` |
| Risk Level | `low` |
| Category | culture |
| Tags | yijing, iching, divination, hexagram |

## Purpose

Cast and interpret an I Ching (Yijing) hexagram for a user's question.

## When To Use

- cast an I Ching reading
- interpret a hexagram
- yijing divination for a question

## When Not To Use

- medical, legal, or financial decisions needing a professional
- no question provided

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
| Follow RUN aisop.main; never interpret before casting. | `aisop.main` |
| Do not interpret without a cast hexagram. | `interpret.step1:sys.assert` |
| The reading must state it is for reflection, not deterministic prediction. | `interpret.step4:sys.assert` |

## Resources

| ID | Path | Kind | Mode | Scope | SHA-256 |
| --- | --- | --- | --- | --- | --- |
| hexagrams | data/hexagrams.json | data | read_only | skill |  |
| interpretation_guide | data/interpretation_guide.md | reference | read_only | skill |  |

## Integrity

| Hash | Value | Meaning |
| --- | --- | --- |
| `program_sha256` | `ddb09d80e2ef0be1da2c0a216ce82a218ba4a93586c919cec4f8ec31b49d27a5` | Canonical JSON hash of the complete two-message business program |
| `contract_sha256` | `d37e8a05a4efc2e7f72928eba3f9f6f9c889a395b123415baebe62511659a24d` | Recomputable hash of `user.content.aisp_contract` |
| `resources_sha256` | `72a1c8b799edc0fb504afd98e975d4b2049887c5d147899d6171438c38e8fa6b` | Recomputable hash of declared resource records |

`package_sha256` belongs in an external registry/provenance artifact. Manifest 1.1 binds the complete program plus contract and declared-resource evidence, not every archive file or the SKILL.md executor configuration. Legacy 1.0 hashes did not bind the program body. Recompute with `tools/aisp_hash.py` at publication time.

These hashes show local integrity only. They do not prove trust, safety, or registry approval.

## Source Of Truth

`aisp.aisop.json` is authoritative. A successful README check proves only that this file matches the contract-derived projection; it does not prove that the skill is safe or trustworthy.
