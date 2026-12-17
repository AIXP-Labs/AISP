# Core Concepts

This document provides a detailed walkthrough of the foundational concepts that underpin the AI Skill Protocol (AISP). It covers naming conventions, the skill folder, the two tiers, the skill contract, the file anatomy, and discovery. Readers should be familiar with the high-level overview in [What is AISP?](what-is-aisp.md) before proceeding.

---

## Naming Conventions

AISP reuses AISOP's language format and adds its own packaging identifiers. Each name carries one and only one meaning.

| Name | Analogy | What it is |
|------|---------|------------|
| `.aisop.json` | A source file extension | The AISOP language format — the skill body is fundamentally a `.aisop.json` program |
| `aisp.aisop.json` | `SKILL.md` / `package.json` | The fixed, well-known file name for a skill body |
| `_aisp` | `.app`, `.crate` | The skill-folder type suffix — the folder name == `id` and ends with `_aisp` (mirroring the convention the sibling AIAP protocol uses for `_aiap`) |
| `aisp_contract` | `package.json` manifest fields | The skill contract — a real object in the user message |

---

## The Skill Folder

This collection registers `yijing_aisp` as a single folder. A skill with shared dependencies needs one more step before it can travel on its own. Copy shared resources into the skill, change their scope to `skill` and update paths, references and digests ([Resources](resources.md)).

```text
aisp/
  README.md                    # MUST: contents and how to discover / run / add a skill
  aisp_list.py                 # SHOULD: discovery script (zero-dependency)
  aisp_list.json               # SHOULD: index cache
  yijing_aisp/                 # folder name = id "yijing_aisp" (MUST end with _aisp)
    aisp.aisop.json            # the skill body (an AISOP program)
    SKILL.md                   # MUST: generated executor-only compatibility interface (M7)
    README.md                  # SHOULD: generated bootstrap projection from aisp.aisop.json
    data/
      hexagrams.json
      interpretation_guide.md
  _shared/                     # cross-skill shared resources (no _aisp suffix)
    finance_terms.md
```

Rules:

1. The skill folder `<id>/` **MUST** match `system.content.id` and end with `_aisp`. Registration in a collection also requires placement under `aisp/`.
2. The business body file name is fixed at `aisp.aisop.json`; the same-folder generated `SKILL.md` is required (M7), with only five launch strings plus the frozen version policy variable. The interface is not business truth or trust evidence.
3. Authors SHOULD generate the per-skill `README.md` from the business program and declared resources. Regenerate it when a resource changes, even if the program did not change.
4. Resource layout is **custom** (`data/` / `scripts/` / …), declared in the contract — no fixed subfolders are forced.
5. The optional sibling `aisp/_shared/` holds shared resources (`scope: "shared"`); it is not inside a skill and has no `_aisp` suffix, so discovery skips it automatically.

---

## The Two Tiers

`aisp.aisop.json` contains two tiers. The contract is lean; the execution is heavy.

| Tier | Holds | Where |
|------|-------|-------|
| **Tier A — execution (heavy)** | flow / steps / role / principles / knowledge / constraints / failure / confirmation / validation / structured output / resource **usage** / tools / state | `aisop.main` + `functions` + `sys.*` + `tools` / `params` |
| **Tier S — contract (lean)** | triggering / red-line binding / discovery / risk / resource **inventory** | `user.content.aisp_contract` |

> The contract holds only what the execution tier cannot express, or what a consumer must know in advance. It **MUST NOT** duplicate Tier A content (role, principles, failure handling, output format).

---

## The Skill Contract

The contract is `user.content.aisp_contract` — a **real JSON object**, not a string. Example (from `yijing_aisp`):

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

See [The Skill Contract](skill-contract.md) for the full field reference.

---

## File Anatomy

The two-message array carries program identity in `system` and the contract, entry and flow in `user`. Use the exact AISP sentence and `aisp.skill.v1` profile. Only the language check substitutes `RUN aisop.main` in a copy (§4.3). Invalid AISP input must never fall back to ordinary AISOP execution.

```json
[
  { "role": "system", "content": { "protocol": "AISP V1.0.0", "id": "yijing_aisp" } },
  { "role": "user", "content": { "instruction": "STRICTLY OBEY aisp_contract; its non_negotiable rules are inviolable; then RUN aisop.main", "user_input": "{user_input}", "aisp_contract": {}, "aisop": {}, "functions": {} } }
]
```

This sketch only shows placement. Use the complete program in §22 for validation.

### role

Two messages: `system` and `user`. Program identity (`protocol`, `axiom_0`, `id`, `name`, `version`, `license`, `summary`, `description`, `flow_format`, `loading_mode`, `tools`, `params`, `system_prompt`) lives on `system.content`. The skill's `protocol` is the literal `"AISP V1.0.0"`; `loading_mode` is fixed to `"node"` for AISP skills; `license` defaults to `"Apache-2.0"`.

### user.content.instruction

A strong directive that commands obedience to the contract before running the graph:

```text
"STRICTLY OBEY aisp_contract; its non_negotiable rules are inviolable; then RUN aisop.main"
```

The entry declares the instruction. To check delivery, look for evidence that the executor supplied it and the complete contract to each working context (R3).

### user.content.aisp_contract

The contract is a JSON object alongside `instruction`, `user_input`, `aisop` and `functions`. The executor must deliver the original entry and complete business contract to every working model context, including sub-agents, before its first step. Verify that any supplied reference has been read. Keep the contract available through the final answer (R3).

### aisop.main

The execution graph (Mermaid or JSON flow). All execution starts at `aisop.main`.

```text
graph TD
    clarify[Clarify the question] --> cast[Cast hexagram]
    cast --> interpret[Interpret]
    interpret --> end_node((End))
```

### functions

Per-node logic — natural-language numeric execution steps (`step1`, `step2`, ...) plus optional `constraints`, `output_mapping`, and `sys.*` calls. This is where role, principles, knowledge, failure handling, and resource **usage** live (Tier A). A function key such as `step_note` is invalid.

```json
{
  "interpret": {
    "step1": "sys.assert('hexagram != null', 'No hexagram has been cast')",
    "step2": "sys.io.read('data/interpretation_guide.md') -> guide",
    "step3": "sys.llm.json('Interpret the hexagram for the question using guide. Put the reading and any changing-line notes in a Markdown summary. Set disclaimer exactly to: For reflection only, not deterministic prediction.', schema={summary:'string', disclaimer:'string'}) -> reading",
    "step4": "sys.assert(\"reading.disclaimer == 'For reflection only, not deterministic prediction.'\", 'The required disclaimer must match the declared wording')",
    "constraints": [
      "Ground the interpretation in the cast hexagram and guide; do not fabricate hexagrams.",
      "The sole output is the checked reading object. Present its summary and disclaimer unchanged, separated by one blank line. The disclaimer is the last line. Do not regenerate the text after the check."
    ],
    "execute_mode": "inline",
    "output_mapping": "reading"
  }
}
```

> `system_prompt` MAY be empty. In this example the main-graph binding guides the model. The executor must evaluate both bound assertions when reached (R2). Check the values and execution evidence before relying on the result.

---

## Discovery

A host can read the index as data without running a skill or installing an executor. Check whether the index is current before relying on it. Review the discovery script before running it.

```text
L1  metadata    →  aisp_list.json: summary / invocation conditions / discovery fields
L2  instructions →  on a hit, load the full aisp/<id>/aisp.aisop.json
L3  resources   →  nodes load via sys.io.read / sys.run on demand
```

The skill **folder** is the single source of truth; `aisp_list.py` is the generator; `aisp_list.json` is the cache. See [Discovery & Registry](discovery-and-registry.md).

---

## Putting It All Together

The diagram shows a registered skill. A standalone draft needs only the skill folder and its own files.

```mermaid
graph TD
    A[&lt;id&gt;/ skill folder] --> B[aisp.aisop.json]
    A --> K[SKILL.md]
    K --> L[Conforming executor]
    L --> B
    B --> C[system.content: identity, protocol AISP V1.0.0]
    B --> D[user.content]
    D --> E[instruction: STRICTLY OBEY aisp_contract ... RUN aisop.main]
    D --> F[aisp_contract: invocation / non_negotiable / discovery / risk / resources]
    D --> G[aisop.main + functions + sys.*]
    F -.enforced_by.-> G
    A --> H[data/ scripts/]
    I[aisp/ collection] --> A
    I --> J[optional _shared/]
    F -.resources inventory.-> H
    F -.shared resources.-> J
```

To review a package, compare its `SKILL.md` with the business program (M7), check the resources (M5) and resolve the bindings (M4). A rule can point to the main graph, a tool restriction, an assertion or a confirmation. [Check what each binding establishes](enforced-by-and-sys.md) before relying on it.

---

Align Axiom 0: Human Sovereignty and Wellbeing. AISP — AI Skill Protocol V1.0.0. www.aisp.dev
