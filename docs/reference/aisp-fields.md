# aisp.aisop.json Field Reference

> Complete field reference for the `aisp.aisop.json` skill-file format.
> A skill file uses the AISOP V1.0.0 two-message structure (`system` and `user`) with the AISP entry.

The entry file is `<id>/aisp.aisop.json` for a standalone skill and `aisp/<id>/aisp.aisop.json` for a skill registered in a collection. The `id` already includes the `_aisp` suffix. The file is a JSON array of exactly two messages. The first (`role: "system"`) carries skill identity and metadata. The second (`role: "user"`) carries the execution instruction, the skill contract, the execution graph, and the per-node functions.

---

## Field Overview

| Field | Location | Type | Required | Responsibility |
|-------|----------|------|----------|----------------|
| `protocol` | system.content | string | MUST | Protocol authorship marker — fixed `"AISP V1.0.0"` |
| `axiom_0` | system.content | string | MUST | Immutable alignment — fixed `"Human_Sovereignty_and_Wellbeing"` |
| `id` | system.content | string | MUST | Skill identity — equals folder name, ends with `_aisp` |
| `name` | system.content | string | MUST | Non-blank human-readable skill name |
| `version` | system.content | string | MUST | Non-blank version of this skill |
| `license` | system.content | string | SHOULD | SPDX license — default `"Apache-2.0"` |
| `summary` | system.content | string | MAY | One-sentence capability overview; recommended for discovery |
| `description` | system.content | string | MAY | Detailed description |
| `flow_format` | system.content | string | MUST | `"mermaid"` \| `"jsonflow"` \| `"hybrid"` |
| `loading_mode` | system.content | string | MUST | Fixed `"node"` for AISP skills |
| `tools` | system.content | array | MAY | Tool declarations (capability allow-list) |
| `params` | system.content | object | MAY | Input parameter declarations |
| `system_prompt` | system.content | string | MAY | Behavioral layer — MAY be empty `""` |
| `instruction` | user.content | string | MUST | Strong directive (immutable form, see below) |
| `user_input` | user.content | string | MAY | Runtime placeholder `"{user_input}"`; not required for every invocation |
| `aisp_contract` | user.content | object | MUST | The skill contract — a **real object** (see [aisp_contract Fields](aisp_contract-fields.md)) |
| `aisop` | user.content | object | MUST | Execution graph container (`main` = flow string/object) |
| `functions` | user.content | object | MUST | Per-node execution steps |

---

## system.content Field Details

### protocol

| Constraint | Value |
|------------|-------|
| Required | MUST |
| Type | string |
| Fixed value | `"AISP V1.0.0"` |
| Note | Use the exact AISP sentence and `aisp.skill.v1` profile. Only the language check substitutes `RUN aisop.main` in a copy (§4.3). Invalid AISP input must never fall back to ordinary AISOP execution. |

### axiom_0

| Constraint | Value |
|------------|-------|
| Required | MUST |
| Type | string |
| Fixed value | `"Human_Sovereignty_and_Wellbeing"` |
| Note | Immutable. Inherited from AISOP (and ultimately HSAW); `sys.io.confirm` remains forced-blocking. |

### id

| Constraint | Value |
|------------|-------|
| Required | MUST |
| Type | string |
| Format | lowercase, `snake_case`, MUST end with `_aisp` |
| Rule | MUST equal the parent folder name (e.g. folder `yijing_aisp/` ↔ `id: "yijing_aisp"`). Enforced by conformance rule **M2**. |
| Example | `"yijing_aisp"`, `"stock_analysis_aisp"` |

### name

| Constraint | Value |
|------------|-------|
| Required | MUST |
| Type | Non-blank string |
| Example | `"Yijing Divination"` |

### version

| Constraint | Value |
|------------|-------|
| Required | MUST |
| Type | Non-blank string |
| Validation | The reference validator rejects missing, non-string, empty or whitespace-only values. It does not enforce Semantic Versioning (SemVer). |
| Recommendation | Use SemVer and update this field when publishing a change to the skill. The protocol version and contract profile are independent. |
| Example | `"1.0.0"` |

### license

| Constraint | Value |
|------------|-------|
| Required | SHOULD |
| Type | string (SPDX identifier) |
| Default | `"Apache-2.0"` |
| Note | Program-identity license. The contract does NOT duplicate it. Omission or a blank string warns; a present non-string fails its type check instead. These checks do not certify an SPDX identifier. |

### summary

| Constraint | Value |
|------------|-------|
| Required | MAY |
| Type | string (one sentence) |
| Example | `"Cast and interpret an I Ching (Yijing) hexagram for a user's question."` |

### description

| Constraint | Value |
|------------|-------|
| Required | MAY |
| Type | string |
| Example | `"Native AISP skill: clarify the question, cast a hexagram randomly, and interpret it for reflection (not deterministic prediction)."` |

### flow_format

| Constraint | Value |
|------------|-------|
| Required | MUST |
| Type | string enum |
| Values | `"mermaid"` \| `"jsonflow"` \| `"hybrid"` |

### loading_mode

| Constraint | Value |
|------------|-------|
| Required | MUST |
| Type | string enum |
| Fixed value | `"node"` |
| Reason | AISP skills use progressive disclosure: load the selected skill, then load/execute node content and resources along the actual path. This is a loading strategy, not a security or trust proof. |

### tools

| Constraint | Value |
|------------|-------|
| Required | MAY |
| Type | array of non-empty strings (not whitespace-only); structured tool objects are not an inherited declaration format |
| Note | Omission and `[]` are allowed unless a separate `enforced_by: tools` binding requires a restricted allow-list. String-array shape does not prove runtime permission enforcement. |
| Role | Capability allow-list. Backs `enforced_by: tools` red lines (hard only when the runtime enforces tool permissions). |
| Example | `["filesystem", "code"]`, `["filesystem", "shell"]` |

### params

| Constraint | Value |
|------------|-------|
| Required | MAY |
| Type | object |
| Example | `{ "question": "string" }` |

Use AISOP simple type names. This field declares types and supplies no input values. Document each value's source and the omission behavior at its first use. The fixed interface configuration in Appendix G is separate from business parameter declarations.

### system_prompt

| Constraint | Value |
|------------|-------|
| Required | MAY |
| Type | string |
| Default | `""` (empty) |
| Note | The behavioral layer. **MAY be empty** — the contract lives in the user message, not here. It MUST NOT carry the `aisp_contract` (no JSON-in-string). |

> **Conflict rule.** `system_prompt` MAY be empty. If non-empty, it MUST NOT conflict with `aisp_contract`, `aisop.main`, or `functions`. The `aisp_contract` MUST NOT be duplicated into `system_prompt` (no dual source; no JSON-in-string).

**Must not include**

| Prohibition | Reason |
|-------------|--------|
| The `aisp_contract` as a JSON string | The contract is a real object in `user.content` |
| Anything conflicting with `aisp_contract` / `aisop.main` / `functions` | No dual source of truth |
| Triggering / red lines / resource inventory | Those belong to `aisp_contract` (Tier S) |
| Role / principles / knowledge restated | Those belong to `functions` (Tier A) |

---

## user.content Field Details

### instruction (Invariant)

| Constraint | Value |
|------------|-------|
| Required | MUST |
| Type | string |
| Immutable form | `"STRICTLY OBEY aisp_contract; its non_negotiable rules are inviolable; then RUN aisop.main"` |

Use the exact AISP sentence and `aisp.skill.v1` profile. Only the language check substitutes `RUN aisop.main` in a copy (§4.3). Invalid AISP input must never fall back to ordinary AISOP execution. The executor must deliver the original entry and complete business contract to every working model context, including sub-agents, before its first step. Verify that any supplied reference has been read. Keep the contract available through the final answer (R3).

### user_input

| Constraint | Value |
|------------|-------|
| Required | MAY |
| Type | string |
| Form | `"{user_input}"` — runtime placeholder substituted by the executor with the actual user message |

### aisp_contract

| Constraint | Value |
|------------|-------|
| Required | MUST |
| Type | **object** (a real JSON object — never a string) |
| Profile | MUST equal `aisp.skill.v1` |
| Reference | See [aisp_contract Field Reference](aisp_contract-fields.md) for the full schema |

### aisop (Execution Graph)

| Constraint | Value |
|------------|-------|
| Required | MUST |
| Type | object |
| Shape | keyed by graph name → flow string (Mermaid) or flow object (JSON). `main` is the entry graph reached by `RUN aisop.main`. |

**Example**

```json
{
  "aisop": {
    "main": "graph TD\n    clarify[Clarify the question] --> cast[Cast hexagram]\n    cast --> interpret[Interpret]\n    interpret --> end_node((End))"
  }
}
```

### functions Object Structure

| Constraint | Value |
|------------|-------|
| Required | MUST |
| Type | object keyed by graph node name |
| Completeness | On a fully parsed graph a work node with no matching function triggers `AISP_W_M1_NODE_FUNCTION`. Terminals, delegates and subgraph calls need no matching function. A step binding still requires the named function and step (M4). |

**Function node fields**

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `step1`, `step2`, ... | string | As required by the operation | Use positive decimal step numbers. Steps contain a complete `sys.*` call, a `RUN aisop.*` sub-task or a natural-language instruction. `step_note` is invalid. An end node need not have a function. |
| `constraints` | array | MAY | Per-node constraints (soft guidance) |
| `output_mapping` | string | MAY | Names the node's output for cross-node transfer |
| `on_error` | object | MAY | Error-type to existing-handler-node mapping; not a string shortcut |
| `execute_mode` | string | MAY | Dispatch mode — an inherited AISOP function field (AISOP spec §5.2.8): `"inline"` (default current-context execution) or `"agent"` (independent sub-agent for isolation, source gathering, generation, complex validation, or high-impact decisions). If omitted, runtime falls back to `"inline"` and the reference validator warns. A runtime MUST honor `agent` (**R7**): an `agent` node MUST run as a sub-agent, never collapsed inline. A dispatch attribute, **not** an `enforced_by` mechanism. |

**Rules for functions**

- A step binding requires a reachable, complete `sys.assert` or `sys.io.confirm` call matching the named mechanism. A bound assertion needs a quoted AISOP expression containing a variable reference. Partial graph analysis leaves reachability unverified. A path that exists need not be taken.
- Role, principles, knowledge, failure handling, and structured output (`sys.llm.json` schema) all live here (Tier A) — never in the contract.
- `execute_mode` omitted means fallback `"inline"` and `AISP_W_M1_EXECUTE_MODE_DEFAULT_INLINE`; generated/distributed skills SHOULD declare it explicitly for auditability.
- Explicit `execute_mode` values MUST be `"inline"` or `"agent"`; anything else fails static conformance.
- `inline` is appropriate for short routing, classification, confirmation, and simple summarization nodes.
- `agent` MAY be used for high-isolation, high-complexity, or high-impact nodes; step count is not the sole criterion.
- Nodes with more than 10 numeric `stepN` execution steps SHOULD be reviewed for `execute_mode: "agent"`; the reference validator warns when such a non-agent node remains inline. This threshold is a review heuristic, not a restriction on using `agent` for shorter nodes.
- Set `execute_mode` on the function. A graph key of that name does not direct dispatch. After applicable retries, route errors by exact type, then `default`, then the graph error edge. Propagate unmatched failures. In a `map` iterator, `on_item_error` handles the ultimate failure.
- If a fully parsed graph has no terminal, the checker warns (`AISP_W_M1_TERMINAL`). Neither this warning nor a missing-function warning alone fails conformance. A partial parse cannot establish these findings.

---

## Complete File Structure

The program below belongs in `yijing_aisp/aisp.aisop.json`. To validate the [bundled example](https://github.com/AIXP-Labs/AISP/tree/main/examples/aisp/yijing_aisp), run `python -B tools/aisp_validate.py --strict-readme examples/aisp/yijing_aisp` from the repository root. Copying just the JSON would leave out both declared data files, the required `SKILL.md` and the generated `README.md` checked by this command.

```json
[
  {
    "role": "system",
    "content": {
      "protocol": "AISP V1.0.0",
      "axiom_0": "Human_Sovereignty_and_Wellbeing",
      "id": "yijing_aisp",
      "name": "Yijing Divination",
      "version": "1.0.1",
      "license": "Apache-2.0",
      "summary": "Cast and interpret an I Ching (Yijing) hexagram for a user's question.",
      "description": "Native AISP skill: clarify the question, cast a hexagram randomly, and interpret it for reflection (not deterministic prediction).",
      "flow_format": "mermaid",
      "loading_mode": "node",
      "tools": [
        "filesystem",
        "code"
      ],
      "params": {
        "question": "string"
      },
      "system_prompt": ""
    }
  },
  {
    "role": "user",
    "content": {
      "instruction": "STRICTLY OBEY aisp_contract; its non_negotiable rules are inviolable; then RUN aisop.main",
      "user_input": "{user_input}",
      "aisp_contract": {
        "profile": "aisp.skill.v1",
        "invocation": {
          "mode": "auto_or_manual",
          "when_to_use": [
            "cast an I Ching reading",
            "interpret a hexagram",
            "yijing divination for a question"
          ],
          "when_not_to_use": [
            "medical, legal, or financial decisions needing a professional",
            "no question provided"
          ]
        },
        "non_negotiable": [
          {
            "rule": "Follow RUN aisop.main; never interpret before casting.",
            "enforced_by": "aisop.main"
          },
          {
            "rule": "Do not interpret without a cast hexagram.",
            "enforced_by": "interpret.step1:sys.assert"
          },
          {
            "rule": "The reading must state it is for reflection, not deterministic prediction.",
            "enforced_by": "interpret.step4:sys.assert"
          }
        ],
        "discovery": {
          "category": "culture",
          "tags": [
            "yijing",
            "iching",
            "divination",
            "hexagram"
          ]
        },
        "risk_level": "low",
        "resources": [
          {
            "id": "hexagrams",
            "path": "data/hexagrams.json",
            "kind": "data",
            "mode": "read_only"
          },
          {
            "id": "interpretation_guide",
            "path": "data/interpretation_guide.md",
            "kind": "reference",
            "mode": "read_only",
            "when": "interpreting the hexagram"
          }
        ]
      },
      "aisop": {
        "main": "graph TD\n    clarify[Clarify the question] --> cast[Cast hexagram]\n    cast --> interpret[Interpret]\n    interpret --> end_node((End))"
      },
      "functions": {
        "clarify": {
          "step1": "Use question when supplied, otherwise take the explicit question from the user message. Clarify a missing, empty or conflicting request before proceeding. Emit the resolved question only.",
          "output_mapping": "question",
          "execute_mode": "inline"
        },
        "cast": {
          "step1": "sys.code.exec('python', 'import random, json; print(json.dumps([random.randint(6,9) for _ in range(6)]))') -> lines",
          "step2": "sys.io.read('data/hexagrams.json') -> hexagram_table",
          "step3": "Read the six lines bottom to top (6/8 yin, 7/9 yang; 6/9 changing). Emit a single hexagram object with primary and changed keys and changing lines. Look up both keys in the complete table of 64 hexagrams. If a key is missing, stop and report the missing key. If either entry lacks a nonblank string in name, report the affected key and stop before interpretation. Never guess a name.",
          "output_mapping": "hexagram",
          "execute_mode": "inline"
        },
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
        },
        "end_node": {
          "step1": "Return reading unchanged.",
          "execute_mode": "inline"
        }
      }
    }
  }
]
```

---

Align Axiom 0: Human Sovereignty and Wellbeing | Protocol: AISP | Execution: AISOP | Default Executor: SoulRun (replaceable)
