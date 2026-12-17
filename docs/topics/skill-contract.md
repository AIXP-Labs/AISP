# The Skill Contract

> AISP Protocol — Conceptual Guide
> Classification: Contract Schema

Read `user.content.aisp_contract` to decide when a skill applies, which operations its rules protect and which packaged files it uses. The contract is a JSON object in the user message. The execution graph and functions live alongside it.

---

## Why a Real Object

Earlier drafts experimented with stuffing the contract into `system_prompt` as a JSON-in-string. That forced escaping, a string/object dual form, and a "wire vs display" split — brittle and machine-hostile. AISP discards all of that.

| Property | JSON-in-string (rejected) | **Real object (AISP)** |
|----------|---------------------------|------------------------|
| Escaping | A second layer for the nested JSON string | Ordinary JSON escaping only |
| Parsing | String → parse → object | Direct object access |
| Dual forms | string / object ambiguity | One form only |
| Discovery script | Must parse strings | Reads the object directly |

`aisp_contract` belongs to the AISP package. Use the exact AISP sentence and `aisp.skill.v1` profile. Only the language check substitutes `RUN aisop.main` in a copy (§4.3). Invalid AISP input must never fall back to ordinary AISOP execution.

---

## Why the User Message

The executor must deliver the original entry and complete business contract to every working model context, including sub-agents, before its first step. Verify that any supplied reference has been read. Keep the contract available through the final answer (R3).

The `instruction` field, also in the user message, names the contract for obedience with a strong directive:

```text
"STRICTLY OBEY aisp_contract; its non_negotiable rules are inviolable; then RUN aisop.main"
```

> Delivery and model understanding are distinct. Program identity (`id` / `name` / `version` / `license` / `summary` / `description`) stays in `system.content` and is **not** duplicated in the contract.

---

## Contract Shape

```json
{
  "profile": "aisp.skill.v1",
  "invocation": { "mode": "auto_or_manual", "when_to_use": ["a matching user request"], "when_not_to_use": ["a request outside this skill's scope"] },
  "non_negotiable": [ { "rule": "Follow the declared main flow.", "enforced_by": "aisop.main" } ],
  "discovery": { "category": "reference", "tags": ["example"] },
  "risk_level": "low",
  "resources": [
    { "id": "reference", "path": "data/reference.md", "kind": "reference", "mode": "read_only", "when": "consulting the reference", "scope": "skill" }
  ]
}
```

| Field | Required | Description |
|-------|----------|-------------|
| `profile` | MUST | Exactly `aisp.skill.v1` |
| `invocation` | MUST | Triggering (before execution) |
| `non_negotiable` | MUST | Red lines + `enforced_by` binding |
| `discovery` | SHOULD | `category` / `tags` for registry / routing |
| `risk_level` | SHOULD | Single risk grade |
| `resources` | MAY | Resource inventory |

---

## profile

`profile` identifies the contract schema. Its value must be exactly `aisp.skill.v1`. The field name for the contract is `aisp_contract`.

---

## invocation

Triggering happens **before** execution ("should this skill start at all?"), which an AISOP flow inherently cannot express — hence it lives in the contract.

| Sub-field | Required | Description |
|-----------|----------|-------------|
| `mode` | SHOULD | `manual_only` / `auto_or_manual` / `auto_preferred` / `internal_only` |
| `when_to_use` | MUST | Trigger conditions (structured, routable) |
| `when_not_to_use` | MUST | Disabling boundary; **wins over `when_to_use` on conflict** |

Both condition lists must be non-empty arrays of strings. Check the full lists before starting. A matching exclusion wins even for a named request. Ask the user if the match is uncertain. Selecting a skill does not authorize its business actions.

Omitting `mode` selects `auto_or_manual`. With `auto_preferred`, the host gives the skill a preference among matches and retains the choice. `manual_only` requires a request by name. Keep `internal_only` entries out of external views and automatic discovery. Start them only by name within the author's verified internal context.

---

## non_negotiable

`non_negotiable` must contain at least one entry. A red line pairs a non-empty natural-language declaration (`rule`) with an enforcement reference (`enforced_by`). A step binding requires a reachable, complete `sys.assert` or `sys.io.confirm` call matching the named mechanism. A bound assertion needs a quoted AISOP expression containing a variable reference. Partial graph analysis leaves reachability unverified. A path that exists need not be taken.

```json
{
  "non_negotiable": [
    { "rule": "Do not interpret without a cast hexagram.", "enforced_by": "interpret.step1:sys.assert" }
  ]
}
```

The `enforced_by` grammar and the soft/hard distinction are covered in depth in [enforced_by & sys.*](enforced-by-and-sys.md). The declarative field is named `non_negotiable`, **not** `assert` — because `assert` is already `sys.assert`, a deterministic hard check (the opposite semantics).

---

## discovery

| Sub-field | Description |
|-----------|-------------|
| `category` | String naming a top-level category for routing |
| `tags` | Array of strings for registry search |

Used by `aisp_list.json`, the registry, and routing; MAY be omitted when there is no registry.

---

## risk_level

Choose the grade that describes the skill's actions (§12). A risk label informs routing and review. Use runtime controls to enforce permissions and confirmations.

| Value | Meaning |
|-------|---------|
| `low` | Read-only analysis or generation |
| `medium` | Local writes, local scripts or non-destructive changes |
| `high` | Deletion, deployment, external transmission, credentials or production impact |
| `critical` | Legal, medical, financial or physical-safety matters, or irreversible high-impact actions. Require human review or disable autonomous execution. |

---

## resources

`resources` is the **inventory** ("what exists, where, what kind, read or execute"); the `functions` nodes are the **usage** (`sys.io.read` / `sys.run`).

| Sub-field | Required | Description |
|-----------|----------|-------------|
| `id` | MUST | Resource identifier |
| `path` | MUST | Relative path; `scope:skill` relative to the skill folder, `scope:shared` relative to `_shared/` |
| `kind` | MUST | **Open vocabulary**: data / script / reference / asset / template / … |
| `mode` | MUST | **Controlled enum**: `read_only` / `execute_only` / `read_and_execute` |
| `when` | MAY | When to load |
| `scope` | MAY | `skill` (default) / `shared` |
| `sha256` | MAY | SHA-256 of the original file bytes, as 64 hexadecimal digits |
| `requires_tools` | MAY | Array of tool names a script needs. The declaration grants no authority. |

> Note the asymmetry: `kind` is open, `mode` is a closed enum (the security gate). See [Resources](resources.md).

---

## The Lean-Metadata Principle

The contract holds only triggering, red-line binding, discovery, risk, and the resource inventory. It **MUST NOT** duplicate Tier A content. The following all belong in `functions` / `sys.*` / `tools`, *not* in the contract:

| Belongs in Tier A — NOT the contract |
|--------------------------------------|
| Role / persona / principles / knowledge |
| Failure handling |
| Structured output format |
| Resource *usage* (`sys.io.read` / `sys.run`) |
| Tools |
| Program identity (`summary` / `description`) |

---

## Full Example

This is the contract from `examples/aisp/yijing_aisp/aisp.aisop.json`. Its third trigger shows why a host must read past the first two conditions that fit in the generated description.

```json
{
  "profile": "aisp.skill.v1",
  "invocation": {
    "mode": "auto_or_manual",
    "when_to_use": ["cast an I Ching reading", "interpret a hexagram", "yijing divination for a question"],
    "when_not_to_use": ["medical, legal, or financial decisions needing a professional", "no question provided"]
  },
  "non_negotiable": [
    { "rule": "Follow RUN aisop.main; never interpret before casting.", "enforced_by": "aisop.main" },
    { "rule": "Do not interpret without a cast hexagram.", "enforced_by": "interpret.step1:sys.assert" },
    { "rule": "The reading must state it is for reflection, not deterministic prediction.", "enforced_by": "interpret.step4:sys.assert" }
  ],
  "discovery": { "category": "culture", "tags": ["yijing", "iching", "divination", "hexagram"] },
  "risk_level": "low",
  "resources": [
    { "id": "hexagrams", "path": "data/hexagrams.json", "kind": "data", "mode": "read_only" },
    { "id": "interpretation_guide", "path": "data/interpretation_guide.md", "kind": "reference", "mode": "read_only", "when": "interpreting the hexagram" }
  ]
}
```

Here `aisop.main` guides the model. M4 checks only that the graph exists for this binding. The two step references identify checks for a non-null hexagram and the exact disclaimer. Review the values checked and verify that the executor ran each check when reached.

---

Align Axiom 0: Human Sovereignty and Wellbeing. AISP — AI Skill Protocol V1.0.0. www.aisp.dev
