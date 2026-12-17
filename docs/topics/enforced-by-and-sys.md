# enforced_by & sys.*

> AISP Protocol — Conceptual Guide
> Classification: Enforcement

Each `non_negotiable` entry pairs a rule with an `enforced_by` reference. M4 checks the reference in the package. Runtime evidence shows which operations the executor performed.

---

## Policy-as-Prompt vs Policy-as-Code

A rule bound to `aisop.main` guides the model. M4 checks only that the graph exists for this binding. A graph with no question can pass that check even if the prose says “confirm before saving.”

| Obligation | Evidence to look for |
|---|---|
| R1 | The executor read the contract, ran required nodes and never bypassed confirmation. |
| R2 | The executor evaluated each bound assertion or obtained the required confirmation when reached. On failure it followed AISOP error routing. A model's claim cannot substitute for the check. |
| R3 | Each working context, including each sub-agent, received the original entry and complete contract before its first step. The executor verified any reference was read and kept the contract available through final composition. |
| R4 | The executor recognized the exact AISP identity and explicitly rejected invalid entries or contracts without fallback. |
| R5 | For untrusted inputs, look for a user trust decision and a preference for reading the index before running the script. |
| R6 | The executor enforced the claimed permission limits. An advisory list provides no hard guarantee. |
| R7 | The executor honored each function's `execute_mode`. An `agent` function needs independent dispatch. No inline fallback is allowed. |
| R8 | The run record distinguishes termination from delivery. After Stop, no new step starts and any completed or ongoing effects are accounted for. |

R5 and the R6 declaration are recommendations. R6 forbids treating advisory permissions as a hard guarantee.

For a promise to the user, bind the rule to the specific `sys.io.confirm` or `sys.assert` step that checks the condition. Verify the actual result before claiming the promise was kept.

---

## The enforced_by Grammar

Every `non_negotiable[].enforced_by` MUST point to a mechanism that **actually exists** in the skill.

| Form | Meaning | Verification |
|------|---------|--------------|
| `<node>.stepN:<mechanism>` | A specific assertion or confirmation, such as `interpret.step1:sys.assert` | Verify a reachable numeric step and the complete `sys.assert` or `sys.io.confirm` call. Number steps from 1 without leading zeros. |
| `aisop.main` | Guidance about the main flow | Check only that the graph exists. Review required paths separately. |
| `tools` | A non-empty restricted list | Check coverage for the call groups in §10. Verify actual enforcement under R6. |

---

## The sys.* Mechanisms

The mechanisms behind a hard binding are provided by AISOP and handled deterministically by the runtime — not by LLM reasoning.

| Mechanism | What it does | Typical use |
|-----------|--------------|-------------|
| `sys.assert(cond, msg)` | Evaluates the expression. On failure follow AISOP error routing. | Preconditions / postconditions (e.g. "a hexagram was cast", "a disclaimer is present") |
| `sys.io.confirm(...)` | Forced-blocking human-in-the-loop gate (Axiom 0; SE7) | Dangerous or irreversible actions |
| `tools` allow-list | Limits capabilities if the executor enforces permissions | Check whether broad tools such as a shell can still perform a restricted action. |

Example bindings from `yijing_aisp`:

```text
"Never interpret before casting."                          → aisop.main                    (guidance)
"Do not interpret without a cast hexagram."                → interpret.step1:sys.assert    (precondition)
"Reading must state it is for reflection, not prediction." → interpret.step4:sys.assert    (postcondition)
```

---

## The `tools` Caveat

`enforced_by: tools` is a hard constraint **only when the runtime truly enforces tool permissions**. If a runtime does not enforce tool permissions, `tools` is merely a declarative constraint and **MUST NOT** be counted as a hard guarantee.

A `tools` binding maps `sys.io.read` and `sys.io.write` to `filesystem`, `sys.run`, `sys.run.bg` and `sys.run.timeout` to `shell`, and `sys.code.exec` to `code`. M4 rejects an identifiable call in these groups if the required group is absent. Other system calls need no group name under this rule.

For example, if a skill promises to avoid trades, the absence of a named trading tool cannot establish that promise. Review the actual permissions of every available tool, including general-purpose tools such as a shell.

Use `sys.assert` or `sys.io.confirm` for a step binding. Use `tools` for capability restrictions and verify the executor actually enforces them.

A runtime's top-level `tool_enforcement: "hard"` declaration is only an attestation. Strict checks require event-backed trace or provenance-bearing capability evidence, but accepting those fields does not independently authenticate them. Trace fixtures exercise the checker; actual hardness still requires genuine runtime permission controls and trusted provenance.

---

## non_negotiable, Not assert

The declarative red-line field is named `non_negotiable`, **not** `assert`. The reason is semantic:

```text
non_negotiable.rule   = a natural-language declaration (soft until bound)
sys.assert(...)       = a check the runtime must evaluate and enforce, aborting on failure
```

Naming the declarative field `assert` would falsely imply that the *declaration* is itself a hard check. Hardness comes from `enforced_by → sys.*`, not from the field name.

The runtime must support the actual assertion expression. A model-declared `true`, unsupported expression accepted as unverified, or merely non-null output is not proof that the intended safety property was checked.

---

## Machine Verification (M4)

M4 checks depend on the form of the binding.

- A step binding requires a reachable, complete `sys.assert` or `sys.io.confirm` call matching the named mechanism. A bound assertion needs a quoted AISOP expression containing a variable reference. Partial graph analysis leaves reachability unverified. A path that exists need not be taken.
- For `aisop.main` check graph presence only.
- For `tools`, check the non-empty restricted list and the mapped calls above.

A `wait_for` relationship alone never makes a function reachable. A reachable check may still cover only one branch. Review every path to the protected action, including errors and retries.

A binding that points to a non-existent node, non-existent numeric step, metadata field such as `step_note`, or missing mechanism is a **phantom guarantee** and fails M4.

---

## Correct vs Incorrect

❌ A red line with no enforcement (prose only):

```json
{ "rule": "Always confirm before deleting." }
```

✓ Name the confirmation step. Verify that `delete.step2` contains the full matching call and the executor blocks the action pending approval.

```json
{ "rule": "Always confirm before deleting.", "enforced_by": "delete.step2:sys.io.confirm" }
```

❌ `enforced_by` points to a step that does not exist, or to metadata such as `step_note`:

```json
{ "rule": "Validate input.", "enforced_by": "validate.step1:sys.assert" }
```

The `validate` function is missing, so M4 fails.

✓ Points to a real step:

```json
{ "rule": "Validate input.", "enforced_by": "intake.step1:sys.assert" }
```

The `intake` function must have a reachable `step1` containing the matching complete assertion.

❌ Naming the declarative field `assert`:

```json
{ "assert": "Never exfiltrate data." }
```

✓ Use `non_negotiable` + a real binding:

```json
{ "rule": "Never exfiltrate data.", "enforced_by": "tools" }
```

---

Align Axiom 0: Human Sovereignty and Wellbeing. AISP — AI Skill Protocol V1.0.0. www.aisp.dev
