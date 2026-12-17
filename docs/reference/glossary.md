# Glossary

> Alphabetical listing of AISP terms, abbreviations, and concepts.

---

## Terms

| Term | Definition |
|------|------------|
| **Agent Skills** | The cross-vendor interface standard AISP uses to bridge agent platforms. Every conformant AISP package has a generated same-folder `SKILL.md` compatibility interface (M7); business truth remains in `aisp.aisop.json`. |
| **AIAP** | AI Application Protocol — a sibling protocol in the AIXP family, **not** part of AISP's stack. `aiap.dev`. |
| **AISOP** | AI Standard Operating Protocol — the execution language a skill body is written in (`.aisop.json`, Mermaid/JSON flow, the `sys.*` family); AISP's only base. `aisop.dev`. |
| **AISP** | AI Skill Protocol — this protocol; the independent skill-package layer built on AISOP only. `aisp.dev`. |
| **`aisp.aisop.json`** | The single business program in each skill folder. It uses AISP's exact entry and the AISOP V1.0.0 language (§4.3). |
| **`aisp_contract`** | The skill contract — a real JSON object at `user.content.aisp_contract`: `profile`, `invocation`, `non_negotiable`, `discovery`, `risk_level`, `resources`. Tier S. |
| **`aisp_list.json`** | Cached index derived from folders. Each row contains `id`, `name`, `summary`, `path`, `category`, `tags`, `mode`, `when_to_use`, `when_not_to_use`, `risk_level`. |
| **`aisp_list.py`** | The zero-dependency discovery script: globs `*_aisp/aisp.aisop.json`, reads each `aisp_contract`, prints a list, `--json` regenerates the index. Running it = executing code. |
| **`_aisp` suffix** | The reserved skill-folder suffix. The folder name == `id` and ends with `_aisp` (mirroring the convention the sibling AIAP protocol uses for `_aiap`). Makes a skill folder self-identifying. |
| **Axiom 0** | "Human Sovereignty and Wellbeing." The immutable alignment principle inherited from HSAW; `sys.io.confirm` is forced-blocking. |
| **Discovery** | The runtime-independent process of finding skills: read the index, run the script, or glob the folders. |
| **`enforced_by`** | A reference to an assertion or confirmation step, `aisop.main` or the `tools` allow-list. A main-graph binding guides the model. M4 checks only that the graph exists for that binding. |
| **Agent Skills compatibility interface (bridge interface)** | Required generated same-folder `SKILL.md`; fixed executor-only bootstrap, not copied business logic. M7 checks existence, derived header and fixed body. |
| **Executor** | A program satisfying AISP/AISOP runtime requirements; [SoulRun](https://pypi.org/project/soulrun/1.0.4/) by default. Bundled skills specify `soulrun>=1.0.4`. Other conforming executors can declare their own policy. Static launch-string and version-policy checks do not certify runtime behavior. |
| **Executor version policy** | A frozen package requirement. The default SoulRun resolver records `>=X.Y.Z` with source `latest_stable`. An `explicit` policy can set a minimum (`>=X.Y.Z`) or pin one version (`==X.Y.Z`). If installation is needed, obtain consent and check the installed package again before launch. |
| **`flow_format`** | The skill's flow representation: `"mermaid"` \| `"jsonflow"` \| `"hybrid"`. |
| **Folder-per-skill** | Each skill occupies one folder `<id>/`. The historical [ADR-003](../adrs/adr-003-aisp-suffix-and-folder-per-skill.md) title uses the stem before `_aisp`. Here `<id>` means the full ID, such as `yijing_aisp`. |
| **`functions`** | The per-node execution steps (Tier A). Holds role, principles, knowledge, failure handling, and structured output. |
| **`instruction`** | The user-message directive, fixed as `"STRICTLY OBEY aisp_contract; its non_negotiable rules are inviolable; then RUN aisop.main"`. |
| **`invocation`** | The triggering metadata (`mode`, `when_to_use`, `when_not_to_use`) — decided before execution. |
| **`execute_mode`** | A function dispatch field inherited from AISOP (§5.2.8): `"inline"` (default current context for short/simple nodes) \| `"agent"` (independent sub-agent for isolation, source gathering, complex validation, generation, or high-impact decisions). If omitted, runtime falls back to inline and static validation warns. `>10` numeric `stepN` execution steps is a review heuristic for non-agent nodes, not a restriction on shorter `agent` nodes. Honored by **R7**; a dispatch attribute, not an `enforced_by` mechanism. |
| **`loading_mode`** | The AISP skill loading strategy. AISP skills fix this to `"node"` for progressive disclosure. |
| **`non_negotiable`** | The red lines — an array of `{rule, enforced_by}`. The declaration ↔ enforcement binding that differentiates AISP from prose skills. |
| **Open-world validation** | Tolerate AISP-owned fields in the two message contents. Use the exact AISP sentence and `aisp.skill.v1` profile. Only the language check substitutes `RUN aisop.main` in a copy (§4.3). Invalid AISP input must never fall back to ordinary AISOP execution. |
| **policy-as-code** | A condition the executor actually checks through a bound `sys.assert` or `sys.io.confirm` step, or a permission boundary it enforces. Verify execution under R2 and actual tool restrictions under R6. |
| **policy-as-prompt** | Guidance the model reads, including rules bound to `aisop.main`. R1 independently forbids skipping required nodes and bypassing confirmation. |
| **`profile`** | Exact contract schema identifier `aisp.skill.v1`. |
| **Progressive disclosure** | Loading metadata first (L1 index), then the full skill on a hit (L2), then resources on demand (L3). |
| **`protocol`** | The authorship marker, fixed `"AISP V1.0.0"`; the file is still structurally an AISOP program. |
| **`resources`** | The resource inventory (`id`, `path`, `kind`, `mode`, …) in the contract. Inventory, not usage; nodes use resources via `sys.io.read` / `sys.run`. |
| **`risk_level`** | A single risk grade: `low` \| `medium` \| `high` \| `critical`. |
| **Skill file** | The `aisp.aisop.json` of a skill. |
| **Skill folder** | The directory named after `system.content.id`, including the `_aisp` suffix. A registered skill lives at `aisp/<id>/` in a collection. |
| **Skill package** | The complete `<id>/` folder. Before distributing it on its own, bring any [shared resources](aisp_contract-fields.md#resources) into the folder and update the contract and references. |
| **`sys.*`** | AISOP system-call family (`sys.assert`, `sys.io.confirm`, `sys.io.read`, `sys.run`, `sys.llm.json`, `sys.code.exec`, …). A conforming runtime enforces each operation's semantics; generated/model content is not made deterministic or verified merely by using this namespace. |
| **Tier A** | The execution tier — `aisop.main` + `functions` + `sys.*` + `tools` / `params`. Heavy. |
| **Tier S** | The contract tier — `user.content.aisp_contract`. Lean metadata only. |
| **Trust (not self-declared)** | A skill MUST NOT claim `trusted` / `verified` / `safe`; trust is judged by the runtime / registry / user / scanner (M6 / SE6). |
| **`_shared/`** | A cross-skill shared-resources directory. Not a skill folder; no `_aisp` suffix; reached via `scope:shared`. |

---

## Risk Levels

| Level | Meaning |
|-------|---------|
| `low` | Read-only analysis or generation |
| `medium` | Local writes, local scripts or non-destructive changes |
| `high` | Deletion, deployment, external transmission, credentials or production impact |
| `critical` | Legal, medical, financial or physical-safety matters, or irreversible high-impact actions. Human review is required or autonomous execution is disabled. |

---

## Conformance Series

| Series | Scope | Source |
|--------|-------|--------|
| **M** | Skill conformance (M1–M7) | `AISP_Standard.core` |
| **R** | Runtime conformance (R1–R8) | `AISP_Standard.core` |
| **SE** | Security (SE1–SE8) | `AISP_Standard.security` |
| **ST** | Skill threats (ST1–ST6) | `AISP_Standard.security` |
| **EC** | Ecosystem (EC1–EC8) | `AISP_Standard.ecosystem` |

---

## Abbreviations

| Abbreviation | Expansion |
|--------------|-----------|
| AISP | AI Skill Protocol |
| AISOP | AI Standard Operating Protocol |
| AIAP | AI Application Protocol |
| HSAW | Human Sovereignty and Wellbeing |
| IR | Intermediate Representation |
| NL | Natural Language |
| SemVer | Semantic Versioning |
| SPDX | Software Package Data Exchange (license identifiers) |

---

## Cross-Reference: Where Terms Appear

| Term | Primary Reference Document |
|------|----------------------------|
| `aisp.aisop.json` fields | [aisp-fields.md](aisp-fields.md) |
| `aisp_contract` fields | [aisp_contract-fields.md](aisp_contract-fields.md) |
| `enforced_by` grammar | [enforced_by-grammar.md](enforced_by-grammar.md) |
| Conformance rules (M / R / SE / EC) | [conformance-rules.md](conformance-rules.md) |
| Generated per-skill README | [generated-readme.md](generated-readme.md) |
| Threats (ST1–ST6) | [threat-taxonomy.md](threat-taxonomy.md) |
| Violation codes | [error-codes.md](error-codes.md) |
| Axiom 0 | [../topics/axiom-0.md](../topics/axiom-0.md) |
| Discovery | [../topics/discovery-and-registry.md](../topics/discovery-and-registry.md) |
| Security model | [../topics/security-model.md](../topics/security-model.md) |

---

Align Axiom 0: Human Sovereignty and Wellbeing | Protocol: AISP | Execution: AISOP | Default Executor: SoulRun (replaceable)
