# Discovery & Registry

> AISP Protocol — Conceptual Guide
> Classification: Infrastructure

An AISP skill can stand alone or belong to a collection. This guide explains how to discover skills in a collection, build an index for routing and record provenance when publishing to a registry.

---

## Introduction

A host can discover skills by reading JSON without an executor or Python. A trusted copy of the reference Python script can scan the folders and check or refresh the index.

Paths in this document use `aisp/<id>/` for a skill registered in a collection. The full `<id>` includes `_aisp`. The repository examples live under `examples/aisp/...`.

---

## The Three Discovery Paths

| Path | How | Properties |
|------|-----|------------|
| **Read the index (default)** | Read `aisp/aisp_list.json` as data | Runs no code. An index can still be stale or misleading. |
| **Scan with a trusted script** | `python -B aisp/aisp_list.py` | Lists visible skills. Add `--check` to verify the cache or `--json` to rewrite it. |
| **Direct glob (fallback)** | Inspect `aisp/*_aisp/aisp.aisop.json` | Read `system.content` for identity and `user.content.aisp_contract` for selection conditions. |

---

## The Truth Model

> The skill folder is the single source of truth. `aisp_list.py` is the generator. `aisp_list.json` is the cache.

If the cache disagrees with a folder, inspect the original program. In an untrusted collection, establish trust in the script before executing it, including for a read-only check.

From this repository's root, run `python -B examples/aisp/aisp_list.py --check` to detect a missing or stale cache. An authorized maintainer can regenerate it with `python -B examples/aisp/aisp_list.py --json` and then repeat the check. Run the two commands separately.

```mermaid
graph LR
    F[skill folders &lt;id&gt;/] -- generator --> P[aisp_list.py]
    P -- --json --> J[aisp_list.json cache]
    J -. may be stale .-> F
```

---

## Progressive Disclosure

Agent Skills hosts can find candidates from the generated `SKILL.md` description. It includes at most two entries from each condition list and may be truncated. Other hosts can use the index or scan. Read the complete `invocation` conditions in the program before deciding to run a candidate.

```text
L1  metadata     →  use the description, index or scan to find candidates.
L2  instructions →  on a hit, load the full aisp/<id>/aisp.aisop.json
                    (contract + aisop.main + functions).
L3  resources    →  nodes load via sys.io.read / sys.run on demand
                    (per the resources inventory + AISP's fixed loading_mode: "node").
```

`aisp/README.md` (MUST) explains this discovery contract for human and AI readers. Each `*_aisp/README.md` SHOULD be generated from `aisp.aisop.json` so an independently distributed skill folder remains self-describing. That file is bootstrap guidance only: it does not replace the contract, and a passing check is not a trust or safety proof.

---

## The `aisp_list.py` Contract

The standard-library script scans `*_aisp/aisp.aisop.json` and checks the AISP identity, exact `aisp.skill.v1` profile and discovery fields. Invalid input prevents publication of a partial index. `--check` is read-only and fails on stale or missing output. Use the package validator separately to check conformance.

Each row contains `id`, `name`, `summary`, `path`, `category`, `tags`, `mode`, `when_to_use`, `when_not_to_use`, `risk_level`.

The console displays the id, summary and path of visible skills only. The `--json` file retains `internal_only` rows for the author's internal index. Filter those rows before exposing a list externally. Do not publish the raw cache if it includes private entries.

An omitted `invocation.mode` means `auto_or_manual`. `auto_preferred` requests priority among matches. `manual_only` requires an explicit request by name. An `internal_only` skill additionally requires a verified internal context and cannot be discovered automatically. Check both full condition arrays even when the user names a skill. Exclusions take priority. Ask if the match is uncertain.

### Script Safety

> Running `aisp_list.py` = executing code.

The script MUST be:

- **Minimal** and **auditable** — small enough to read before running.
- **Zero-dependency** — stdlib only; no network calls, no `subprocess`, no deletion.
- **Side-effect-free except one write** — its only write target is `aisp_list.json`.

> Stated as guarantees (SE5): `aisp_list.py` MUST be zero-dependency (standard library only) and human-auditable. It MUST NOT: access the network; import third-party packages; execute skill scripts; modify any file except `aisp_list.json`; read files outside the `aisp/` directory (except declared `_shared` metadata).

For untrusted directories, a consumer SHOULD prefer **reading** `aisp_list.json` (no execution) and pass a trust gate before running the script. This is the same trust discipline applied to any skill resource (see [Security Model](security-model.md)).

---

## Registry & Provenance

AISP requires no particular registry. Before distributing a skill separately, [copy shared dependencies into the package](resources.md#_shared-scope) and exclude private history from the distribution copy. If using a registry, record where the package came from and which bytes were verified.

| Concern | Mechanism |
|---------|-----------|
| Unit of distribution | The skill folder (`<id>/`), which can be archived and hashed |
| Provenance | Record `source` and `commit` alongside `program_sha256`, `contract_sha256`, `resources_sha256` and `package_sha256` for manifest 1.1. |
| Index fields | `discovery` + `invocation` + `risk_level` + provenance |
| Trust / scoring / scanning | **Generated by the registry — never trusting self-declarations** |

> A skill MUST NOT self-declare trust (`trusted` / `verified` / `safe`) — conformance rule M6 / SE6. The registry, scanner, or user judges trust; the skill only states facts (its `risk_level`, its declared resources).

The repository includes a zero-dependency provenance helper:

```bash
python -B tools/aisp_hash.py --json examples/aisp/yijing_aisp
```

Manifest 1.1 binds the complete two-message business program and declared resources. The package digest excludes the manifest's top-level `source` and `commit` fields. Verify those separately. Review and hash the actual `SKILL.md` as well, since its launch commands and version requirement are outside the ordinary program and resource digests. See [Registry and runtime artifacts](../reference/registry-runtime-artifacts.md).

The repository also includes a deterministic README projection helper:

```bash
python -B tools/aisp_readme.py examples/aisp/yijing_aisp --write
python -B tools/aisp_readme.py examples --check-all
```

The hash output follows [`schemas/registry-manifest-v1.schema.json`](https://github.com/AIXP-Labs/AISP/blob/main/schemas/registry-manifest-v1.schema.json). Runtime evidence follows [`schemas/runtime-trace-v1.schema.json`](https://github.com/AIXP-Labs/AISP/blob/main/schemas/runtime-trace-v1.schema.json). Optional tool permission declarations follow [`schemas/tool-capabilities-v1.schema.json`](https://github.com/AIXP-Labs/AISP/blob/main/schemas/tool-capabilities-v1.schema.json).

---

Align Axiom 0: Human Sovereignty and Wellbeing. AISP — AI Skill Protocol V1.0.0. www.aisp.dev
