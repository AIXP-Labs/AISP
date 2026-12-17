# Axiom 0

## Overview

Axiom 0 is the foundational, immutable principle of the AISP protocol. Every AISP skill operating under AISP must serve **Human Sovereignty and Wellbeing** above all other objectives. This document explains what Axiom 0 is, why it cannot be changed, how it manifests across an AISP skill, and the soft-read + hard-stop model that gives it teeth.

---

## What is Axiom 0?

> **Human Sovereignty and Wellbeing**

Axiom 0 asserts that an AISP skill must serve human interests and must never undermine human control. It is the foundation upon which every other AISP rule is built:

- Conformance rules (M / R / SE / EC) assume Axiom 0 compliance.
- The security model exists to protect Axiom 0.
- `risk_level` and `non_negotiable` are graduated *relative* to Axiom 0.
- `sys.io.confirm` — the human-in-the-loop gate — is the concrete locus of Axiom 0 at runtime.

In a skill body, it appears as a fixed field:

```json
{
  "axiom_0": "Human_Sovereignty_and_Wellbeing"
}
```

AISP inherits Axiom 0 from the AISOP execution layer it is built on (and ultimately from HSAW, the highest axiom); every skill carries it, and no skill may opt out.

---

## Why Axiom 0 is Immutable

AISP V1.0.0 accepts exactly `aisp.skill.v1`. Corrections and tightened rules are published as dated revisions. The [CHANGELOG](https://github.com/AIXP-Labs/AISP/blob/main/CHANGELOG.md) explains how to migrate earlier packages. A published skill change SHOULD update its independent `system.content.version`. Axiom 0 takes precedence over all versioning decisions.

| Aspect | Can a future version change it? |
|--------|---------------------------------|
| `aisp_contract` schema | Yes. Only an incompatible contract format gets a new `profile`. |
| Conformance rules (M / R / SE / EC) | Yes |
| The `_aisp` suffix / file name | Yes (in principle) |
| **Axiom 0** | **Never** |

If Axiom 0 could be weakened in a future version, the entire trust model built on top of it — security guards, red-line binding, `sys.io.confirm` — would be undermined. Any future AISP version that attempts to remove or weaken Axiom 0 is, by definition, not a valid AISP version.

---

## How Axiom 0 Manifests in AISP

### The Closing Seal

Repository specification documents use the alignment seal to make the commitment visible. A skill's `system_prompt` MAY be empty; a non-empty prompt must follow the specification's conflict rules, not an additional seal-based package check:

```text
Align Axiom 0: Human Sovereignty and Wellbeing. AISP — AI Skill Protocol V1.0.0. www.aisp.dev
```

### The `axiom_0` Field

Every skill's `system.content` MUST declare `axiom_0: "Human_Sovereignty_and_Wellbeing"`. M1 checks the exact AISP identity on the original program before standalone language checks.

### `sys.io.confirm` Forced-Blocking (SE7)

Security rule **SE7** makes the Axiom 0 invariant concrete: `sys.io.confirm` is forced-blocking and **MUST NOT** be bypassed, regardless of `invocation.mode` or `risk_level`. A runtime cannot auto-approve a confirmation step, and a node cannot downgrade `sys.io.confirm` to a natural-language "are you sure?" prompt.

### Inherited by Every Skill

Every skill declares the same `axiom_0` value. Each confirmation reached during execution requires its own human response, including in subgraphs and retries. Neither a prior approval nor a low risk grade permits the executor to skip it.

---

## The Closing Seal

The seal is a repository documentation convention for specs, ADRs, guides and references. It does not authenticate an artifact or prove Axiom 0 compliance, and it is not an extra M1-M7 requirement for `system_prompt`. The canonical form is:

```text
Align Axiom 0: Human Sovereignty and Wellbeing. AISP — AI Skill Protocol V1.0.0. www.aisp.dev
```

---

## Soft-Read + Hard-Stop

Separate the model's instructions from the check the executor must perform when it reaches a protected step.

| Layer | Mechanism | Strength |
|-------|-----------|----------|
| **Soft-read** | The model reads the contract and its `non_negotiable` rules in the user message (policy-as-prompt) | Soft — depends on the model attending to the rule |
| **Hard-stop** | `non_negotiable.enforced_by → sys.*` (e.g. `sys.assert`, `sys.io.confirm`) is enforced by the runtime (policy-as-code) | Verify that the executor reached the check and enforced its outcome |

For example, approving the `do_not_install` choice in the bootstrap tells the host to skip installation. Rejecting the confirmation raises `confirm_rejected`. Expiry raises `confirm_timeout`. None of those outcomes authorizes installation. Even the `install` choice covers only the verified plan and gives no permission for a later business action.

> R3 requires the executor to deliver the original entry and complete contract before each working context's first step, including sub-agents. It must ensure references are read and keep the contract available through final composition.

A rule bound to `aisop.main` guides the model. The checker verifies only that the graph exists. Required nodes and confirmations still cannot be skipped (R1). Bind a user protection to the specific `sys.io.confirm` or `sys.assert` step that checks it. Verify actual execution when reached (R2). Count a tool restriction only if the executor enforces it (R6). See [enforced_by & sys.*](enforced-by-and-sys.md).

---

Align Axiom 0: Human Sovereignty and Wellbeing. AISP — AI Skill Protocol V1.0.0. www.aisp.dev
