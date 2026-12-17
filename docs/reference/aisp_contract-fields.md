# aisp_contract Field Reference

> Complete field reference for the skill contract, `user.content.aisp_contract`.
> The contract is a **real JSON object** located in the user message — never a JSON-in-string, never in `system_prompt`.

The skill contract is the lean metadata tier (Tier S). It holds only what the execution tier cannot express, or what a consumer needs to know **before and during** invocation: when to trigger, the red lines, discovery tags, risk, and the resource inventory. Everything else — role, principles, knowledge, failure handling, structured output — lives in `functions` / `sys.*` (Tier A).

The executor must deliver the original entry and complete business contract to every working model context, including sub-agents, before its first step. Verify that any supplied reference has been read. Keep the contract available through the final answer (R3).

> **Machine-readable schema.** The [contract schema](https://github.com/AIXP-Labs/AISP/blob/main/schemas/aisp-contract-v1.schema.json) (JSON Schema draft 2020-12) checks the contract object, including the shape of bindings and resource declarations. A binding can match its pattern yet name a missing step. Validate the complete skill to check the graph, functions, actual files and declared digests.

---

## Top-Level Fields

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `profile` | string | MUST | Exactly `aisp.skill.v1` |
| `invocation` | object | MUST | Triggering metadata (before-execution) |
| `non_negotiable` | non-empty array of objects | MUST | Rules and the references checked by M4 |
| `discovery` | object | SHOULD | Registry / routing metadata |
| `risk_level` | string | SHOULD | Single risk grade |
| `resources` | array | MAY | Resource inventory (declared, not used here) |

> **Shape rule.** `aisp_contract` is a real object. It MUST NOT appear as an escaped JSON string, and MUST NOT be carried by `system_prompt`. It is an AISP-owned member of `user.content`.

Check the exact protocol, entry sentence and profile on the original. AISOP open-world validation tolerates additional fields. For the standalone language check (§4.3), change only `user.content.instruction` to `RUN aisop.main` in memory and retain the original diagnostics. Never save or execute the copy.

R4 requires the executor to recognize the original AISP identity, accept additional AISP fields in both message contents and reject a bad entry or contract explicitly without fallback.

---

## profile

| Constraint | Value |
|------------|-------|
| Required | MUST |
| Type | string |
| Value | `"aisp.skill.v1"` |
| Detection | Check the declared AISP protocol, entry, and exact profile together. |
| Compatibility | This revision accepts `aisp.skill.v1` only. Review other package rules independently. |

---

## invocation

Triggering is decided **before** execution ("should this skill start at all?"), which an AISOP flow cannot express — so it lives in the contract.

| Sub-field | Type | Required | Description |
|-----------|------|----------|-------------|
| `mode` | string | SHOULD | `manual_only`, `auto_or_manual`, `auto_preferred` or `internal_only` |
| `when_to_use` | non-empty array of strings | MUST | Trigger conditions |
| `when_not_to_use` | non-empty array of strings | MUST | Exclusions take precedence even when a trigger matches. |

Evaluate both arrays in full before execution. Exclusions still apply when a user names the skill. Ask if the request is ambiguous. Invocation alone does not authorize a business action.

Omission means `auto_or_manual`. `auto_preferred` requests priority among matches. `manual_only` requires an explicit request by name. Keep `internal_only` entries in the author's internal index, exclude them from external discovery and allow only explicit requests by name in the verified internal context.

```json
{
  "invocation": {
    "mode": "auto_or_manual",
    "when_to_use": ["cast an I Ching reading", "interpret a hexagram"],
    "when_not_to_use": ["medical, legal, or financial decisions needing a professional", "no question provided"]
  }
}
```

---

## non_negotiable

Each red line pairs a natural-language rule with a reference that M4 can check.

| Sub-field | Type | Required | Description |
|-----------|------|----------|-------------|
| `rule` | non-empty string | MUST | The red line in natural language |
| `enforced_by` | string | MUST | A specific assertion or confirmation step, the main graph or the restricted tool list |

See the [binding grammar](enforced_by-grammar.md). A step binding requires a reachable, complete `sys.assert` or `sys.io.confirm` call matching the named mechanism. A bound assertion needs a quoted AISOP expression containing a variable reference. Partial graph analysis leaves reachability unverified. A path that exists need not be taken.

```json
{
  "non_negotiable": [
    { "rule": "Follow RUN aisop.main; never interpret before casting.", "enforced_by": "aisop.main" },
    { "rule": "Do not interpret without a cast hexagram.", "enforced_by": "interpret.step1:sys.assert" },
    { "rule": "The reading must state it is for reflection, not deterministic prediction.", "enforced_by": "interpret.step4:sys.assert" }
  ]
}
```

> In this example `aisop.main` guides the model. M4 checks only the presence of the graph for that binding. The two `sys.assert` steps check specific values. Verify their actual execution (R2). A tool restriction requires actual permission enforcement (R6).

---

## discovery

| Sub-field | Type | Required | Description |
|-----------|------|----------|-------------|
| `category` | string | SHOULD | Top-level category (registry / routing) |
| `tags` | array of strings | SHOULD | Tag array (registry search) |

Used by `aisp_list.json`, the registry, and routing. May be omitted when there is no registry.

```json
{
  "discovery": { "category": "culture", "tags": ["yijing", "iching", "divination", "hexagram"] }
}
```

---

## risk_level

A single risk grade for trust / registry. Fine-grained governance comes from `sys.*` + `tools`.

| Value | Meaning |
|-------|---------|
| `low` | Read-only analysis or generation |
| `medium` | Local writes, local scripts or non-destructive changes |
| `high` | Deletion, deployment, external transmission, credentials or production impact |
| `critical` | Legal, medical, financial or physical-safety matters, or irreversible high-impact actions. Human review is required or autonomous execution is disabled. |

> `risk_level` is routing/governance metadata, NOT a hard enforcement mechanism — enforcement is via `sys.io.confirm` / `sys.assert` / tools / runtime policy.

---

## resources

**`resources` = inventory; `functions` = usage.** The field declares what exists, where, what kind, and whether it is read or executed; nodes actually use resources via `sys.io.read` / `sys.run`.

| Sub-field | Type | Required | Description |
|-----------|------|----------|-------------|
| `id` | non-empty string | MUST | Resource identifier |
| `path` | string | MUST | Relative path. `scope:skill` is relative to the skill folder; `scope:shared` is relative to `_shared/`. No `../` escape (M5 / SE1). |
| `kind` | string | MUST | Open vocabulary, for example `data`, `script` or `template`. The reference validator rejects the empty string. |
| `mode` | string | MUST | **Controlled enum**: `read_only` / `execute_only` / `read_and_execute` (gates behavior) |
| `when` | string | MAY | When to load |
| `scope` | string | MAY | `skill` (default) / `shared` |
| `sha256` | string | MAY | SHA-256 of the original file bytes, encoded as 64 hexadecimal digits, upper or lower case |
| `requires_tools` | array of strings | MAY | Tools the script needs. This list grants no permissions. |

Use an existing regular file with the exact spelling in the declared scope. Reject remote addresses and parent-directory segments. To compare paths, treat backslashes as slashes, collapse repeated separators and remove single-dot segments. Preserve case and dotfiles. For example, `data/./terms.md` and `data/terms.md` collide even if one is shared and the other is local. Distinct paths to one file must agree on mode (§§13 and 17).

Check supplied digests in every mode. The executor repeats the resource checks before use. To distribute a skill on its own, copy its shared files into the skill folder, switch their scope to `skill` and update paths, references and digests. Regenerate the [skill README](generated-readme.md) after changing declared resources.

> Note the asymmetry: `kind` is an **open vocabulary** (extend freely), while `mode` is a **closed enum** (the security gate). A file present in the folder but **not** declared in `resources` is an unknown surface — a validator SHOULD warn (threat ST2).

> **Resource integrity (`sha256`).** Resource entries SHOULD include `sha256` when distributed through a registry (supply-chain integrity). The field is OPTIONAL. In `stock_analysis_aisp`, the sample prices, indicator script and finance glossary carry digests. The runtime trace has no digest in the contract. A registry records and verifies resource digests at publication time (`resources_sha256`).

```json
{
  "resources": [
    { "id": "hexagrams", "path": "data/hexagrams.json", "kind": "data", "mode": "read_only" },
    { "id": "interpretation_guide", "path": "data/interpretation_guide.md", "kind": "reference", "mode": "read_only", "when": "interpreting the hexagram" },
    { "id": "valuation", "path": "scripts/valuation.py", "kind": "script", "mode": "execute_only", "requires_tools": ["shell"] },
    { "id": "common_terms", "path": "common_terms.md", "kind": "reference", "mode": "read_only", "scope": "shared" }
  ]
}
```

---

Align Axiom 0: Human Sovereignty and Wellbeing | Protocol: AISP | Execution: AISOP | Default Executor: SoulRun (replaceable)
