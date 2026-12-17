# enforced_by Grammar Reference

> Complete reference for the `non_negotiable[].enforced_by` binding grammar.
> M4 validates the reference. Verify the actual condition and enforcement separately.

Each `non_negotiable` entry pairs a natural-language `rule` with an `enforced_by` reference. For rules that protect the user, name the specific `sys.io.confirm` or `sys.assert` step that checks the condition.

---

## The Three Forms

| Form | Meaning | Verification (conformance rule M4) |
|------|---------|------------------------------------|
| `<node>.stepN:<mechanism>` | An assertion or confirmation at a reachable numeric step | Require the complete `sys.assert` or `sys.io.confirm` call. |
| `aisop.main` | Guidance to the model | Check only that the main graph exists. |
| `tools` | A capability restriction | Check a non-empty restricted list and coverage of recognized calls. Verify actual enforcement under R6. |

> **`tools` caveat.** `enforced_by: tools` is a hard constraint **only when the runtime truly enforces tool permissions**. On a runtime that does not enforce tool permissions, `tools` is merely a declarative constraint and MUST NOT be counted as a hard guarantee. A top-level runtime declaration is an attestation, not independent proof; strict validation requires event-backed trace evidence or provenance-bearing tool capability evidence.

Runtimes and registries MAY publish a tool capability declaration using [`schemas/tool-capabilities-v1.schema.json`](https://github.com/AIXP-Labs/AISP/blob/main/schemas/tool-capabilities-v1.schema.json). This lets consumers distinguish hard permission enforcement from advisory tool metadata when the declaration carries usable provenance.

---

## policy-as-prompt vs policy-as-code

| Layer | Carrier | Hardness | Enforced by |
|-------|---------|----------|-------------|
| policy-as-prompt | Rule text, `constraints` and `aisop.main` bindings | Guidance | The model reads the rule |
| policy-as-code | Bound assertions, confirmations and enforced tool permissions | Hard only for the condition the executor actually enforces | The executor |

R1 requires the executor to follow required nodes and never bypass confirmation. R2 requires it to perform each bound assertion or confirmation when reached and follow AISOP error routing on failure. A model report cannot substitute for the check. Under R3, each working context needs the original entry and complete contract before its first step.

---

## Worked Examples

### Form 1 — `<node>.stepN:<mechanism>` (precise sys.* binding)

From `yijing_aisp`:

```json
{ "rule": "Do not interpret without a cast hexagram.", "enforced_by": "interpret.step1:sys.assert" }
```

Verification: `functions.interpret.step1` exists and is
`"sys.assert('hexagram != null', 'No hexagram has been cast')"`. The complete call checks a variable before interpretation.

```json
{ "rule": "The reading must state it is for reflection, not deterministic prediction.", "enforced_by": "interpret.step4:sys.assert" }
```

Verification: `functions.interpret.step4` exists and is
`sys.assert("reading.disclaimer == 'For reflection only, not deterministic prediction.'", 'The required disclaimer must match the declared wording')`. ✓

From `stock_analysis_aisp`:

```json
{ "rule": "The report must state it is informational only and not financial advice.", "enforced_by": "report.step2:sys.assert" }
```

`functions.report.step2` checks the fictional sample scope and the exact disclaimer `Informational only; not financial advice.` before returning the checked fields.

### Form 2 — `aisop.main` (guidance)

From `yijing_aisp`:

```json
{ "rule": "Follow RUN aisop.main; never interpret before casting.", "enforced_by": "aisop.main" }
```

The graph shows `clarify → cast → interpret`. For this binding M4 verifies only that the graph exists. Even a graph without a confirmation could pass a rule saying “ask before saving” if it named only `aisop.main`. Bind that rule to the actual confirmation step and check that the user approved the action before dispatch.

### Form 3 — `tools` (allow-list binding)

From `stock_analysis_aisp`:

```json
{ "rule": "Use only the bundled EXMP data and indicator script. Never place, execute or recommend trades.", "enforced_by": "tools" }
```

The list contains `filesystem` and `shell`. A shell can perform actions beyond named tools. Inspect the executor's actual restrictions and review the report itself. The list alone establishes neither the absence of trading capability nor the content of the answer.

---

## How M4 Machine-Verifies a Binding

Conformance rule **M4** (`FAIL`) checks every `non_negotiable[].enforced_by`:

1. **Parse the form.** For a step, use `<node>.stepN:sys.assert` or `<node>.stepN:sys.io.confirm`. Use a positive decimal number without a leading zero. The other forms are exactly `aisop.main` and `tools`.
2. **Check the step.** The complete call must match the named mechanism. A bound assertion needs a quoted AISOP expression with a variable reference. A variable name inside a literal does not qualify. Trace reachability from `aisop.main`, including branch and error paths, invoked subgraphs and reachable `map` iterators. A `wait_for` dependency alone does not execute its target. A proven unreachable binding fails. Incomplete analysis leaves reachability unverified and requires review.
3. For `aisop.main`, check graph presence only. Review all relevant paths separately.
4. For `tools`, check the restricted list against the calls used. `filesystem` covers `sys.io.read` and `sys.io.write`, `code` covers `sys.code.exec`, and `shell` covers `sys.run`, `sys.run.bg` and `sys.run.timeout`.
5. A missing function or execution step fails with `AISP_E_M4_PHANTOM`. Invalid call bindings, invalid assertion expressions and unreachable checks have separate [diagnostics](error-codes.md).

---

## Common Mistakes

| Mistake | Why it fails |
|---------|--------------|
| `enforced_by` points to a non-existent step, or to metadata such as `step_note` | Phantom guarantee — M4 FAIL (`AISP_E_M4_PHANTOM`) |
| `enforced_by: "interpret.step3"` (no mechanism) | Missing `:<mechanism>` — the binding is not verifiable (M4 FAIL `AISP_E_M4_NO_MECHANISM`) |
| Naming the field `assert` | `assert` is `sys.assert` (deterministic check); the declaration field is `non_negotiable` |
| Counting `enforced_by: tools` as hard on a permission-free runtime | `tools` is hard only when the runtime enforces permissions |
| Relying on the `rule` prose alone | Instructions guide the model. Verify the specific check or permission boundary that the executor enforces. |

---

Align Axiom 0: Human Sovereignty and Wellbeing | Protocol: AISP | Execution: AISOP | Default Executor: SoulRun (replaceable)
