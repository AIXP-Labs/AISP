# Lifecycle

AISP skills follow a defined lifecycle from creation to distribution. AISP does not rebuild the execution engine, and its lifecycle is **AISP-native and tool-agnostic**: generation, evolution, and distribution are handled by external tooling of the author's choice. This document explains how a skill is created, how it changes safely, how it is versioned, and the documentation completeness levels.

---

## Introduction

A skill is a packaged, governed AISOP program. The package layer (AISP) sits on top of the execution layer (AISOP), AISP's only base. AISP defines the *conformance* a skill must satisfy at each lifecycle stage (M1–M7) and what any conforming tool MUST do — not a specific pipeline or toolchain.

---

## Division of Labor

> **AISP defines the package. AISOP defines the execution language. A conforming executor runs the program.**

| Concern | AISOP | AISP |
|---------|-------|------|
| Execution graph | Defines | Uses |
| `functions` | Defines | Uses |
| `sys.*` | Defines | Uses |
| Skill-package structure | — | Defines |
| `invocation` | — | Defines |
| `discovery` | — | Defines |
| `resources` | — | Defines |
| Generation | — | Defines conformance |
| Evolution | — | Defines conformance |
| Registry / distribution | — | Defines unit + conformance (registry-agnostic) |
| `provenance` | — | Provides hash source |
| Compliance audit | Partial log | Provides contract info |
| Axiom 0 | Execution inherits | Skill inherits |

---

## Creation (Generation)

A generator creates `<id>/aisp.aisop.json` and its resources. It MUST verify that:

- `id` equals the folder name **and** ends with `_aisp`;
- every `non_negotiable.enforced_by` points to a mechanism that actually exists;
- every `resources[].path` is legal (relative, confined, non-escaping);
- every resource referenced by a `functions` node is declared in `resources`.

Finalize resources, snapshots and manifests before producing the required same-folder `SKILL.md` (M7) and the recommended generated README (EC8). Check both documents read-only. For example, editing a declared documentation resource changes `resources_sha256` in the generated README even when the program and contract are unchanged. The skill MUST pass M1–M7. A standalone draft gives the generator no authority to change its parent.

When registering a skill, the authorized collection maintainer or tool MUST check `aisp/<id>/aisp.aisop.json` and the parent README. The collection SHOULD maintain `aisp_list.json`. If it uses an index, refresh and check it before distribution. Runtime execution MUST use a conforming executor (SoulRun by default).

When updating the default adapter, distinguish a new run from a resumed one.
The bundled interfaces use `soulrun>=1.0.4`. Preserve existing skills’ explicit
settings unless an upgrade was requested. Keep the original executor build
and cache root for unfinished runs. Verify a new installation in a separate
environment using the [first run guide](../guides/run-your-first-skill.md).

---

## Evolution

An evolution governs change through a deliberate evolution/edit step. A change MAY edit contract fields (`invocation` / `non_negotiable` / `discovery` / `risk_level` / `resources`) or the body (`functions` / `aisop.main`). Changing resources MUST enter the evolution step with a changelog entry and a security scan.

An evolution MUST NOT, without explicit justification:

- remove a safety constraint;
- lower `risk_level`;
- expand `tools`.

These guardrails ensure a skill cannot silently become less safe across versions.

---

## Distribution (Registry)

Distribute a copy of the skill folder. [Copy shared dependencies into the skill](resources.md#_shared-scope), refresh the declarations, references and digests, and exclude private history. Check the actual distribution copy. Keep `internal_only` skills out of public views.

AISP requires no particular registry. A registry may index `discovery`, `invocation`, `risk_level` and provenance digests. The registry judges trust independently (M6). A generated README check establishes consistency with the package. See [Discovery & Registry](discovery-and-registry.md).

---

## Versioning

Three independent version markers apply to a skill, each with a distinct meaning.

- **Protocol version** — `AISP V1.0.0`. Corrections and tightened rules are published as dated revisions. The [CHANGELOG](https://github.com/AIXP-Labs/AISP/blob/main/CHANGELOG.md) explains how to migrate earlier packages.
- **Contract profile** — `aisp.skill.v1` exactly. Only an incompatible contract format gets a new profile. A matching profile alone cannot establish compatibility with a dated revision.
- **Skill version** — a published skill change SHOULD update its own `system.content.version`.

The Axiom 0 immutability constraint supersedes all versioning rules: no version may weaken Axiom 0.

**Creator review and replacement.** Follow the [snapshot workflow](../guides/snapshot-release-workflow.md) for source verification. For a Creator delivery (§21), keep these decisions separate.

1. Check the draft in its own run workspace with `--workspace`. Script replay also requires `--replay-workspace`, an absolute path to an empty private directory authorized separately by the host. Keep it outside the staging, Creator and delivery directories, with no overlap. The gate removes its temporary copy after replay.
2. Obtain human approval for the reviewed draft. A new skill needs a free destination. Evolution also requires separate replacement approval after showing the original and candidate versions, digests, target, changes and recovery plan. Neither approval permits publication.
3. Recheck the approved facts immediately before acting. If anything changed or recovery is unavailable for a replacement, leave the target untouched. Before replacement, preserve and verify the prior version in `.version_history/` and a recovery snapshot in `.evolution_snapshot/` inside the target skill. Preserve earlier entries without nesting histories.
4. Replace once and verify the installed result. On failure, restore only this operation's changes and report any unresolved state. After Stop, start no new step, even for preservation. Report the actual outcome and any effects already under way.

---

## Documentation Completeness Levels

A skill SHOULD document itself proportionally to its risk and reach.

- **Level 1 — Minimum.** A conformant business `aisp.aisop.json` and required generated same-folder `SKILL.md` (M1–M7), with a complete contract. A collection MUST also have an `aisp/README.md`. Without the interface the package is not conformant, even if a runtime can read the JSON alone.
- **Level 2 — Recommended.** Level 1 plus a generated per-skill `README.md` and a clear `description`. For collections, describe discovery in the parent README and maintain a populated `aisp_list.json`.
- **Level 3 — Complete.** Level 2 plus declared provenance for publication and a changelog reflecting its evolution history. Provenance remains external; a generated interface is not trust evidence.

---

Align Axiom 0: Human Sovereignty and Wellbeing. AISP — AI Skill Protocol V1.0.0. www.aisp.dev
