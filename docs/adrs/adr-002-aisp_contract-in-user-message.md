# ADR-002: The Skill Contract Lives in the User Message as a Real Object

## Status

Accepted

> **Scope.** [ADR-007](adr-007-v1-conformance-and-migration.md) amends the validation and delivery assumptions below. The contract stays in the user message. Its location alone cannot show which model contexts received it.

## Context

A skill needs a contract: the metadata a consumer must know *before and during* execution — when to trigger it, its red lines, its discovery tags, its risk, its resource inventory. Earlier drafts (the `06`–`12` documents) struggled with *where* and *in what form* this contract should live. Several options were tried:

1. **Inside `system_prompt` as a JSON-in-string.** This forced escaping, a string/object dual form, and a "wire vs display" split — brittle and machine-hostile.
2. **As a new field on `system.content`** (`system.content.aisp_contract`, a real object). Better — no escaping — but `system.content` is program-identity metadata, and there was no guarantee the model would actually *read* the contract this turn without the runtime rendering it.
3. **As a real object on `user.content`** (`user.content.aisp_contract`), alongside `instruction` / `user_input` / `aisop` / `functions`, with a strong `instruction` commanding obedience.

The core question: how do we expose the contract directly in the model's context, without a separate rendering dependency, while keeping it a clean, machine-friendly object?

## Decision

**The skill contract is `user.content.aisp_contract` — a real JSON object in the user message.**

1. It is a real object — no escaping, no string/object dual form, no JSON-in-string.
2. The **user message** carries the contract alongside the program. R3 requires the executor to supply the unchanged contract and original entry to each working context, including each sub-agent, before its first step. Verify that a supplied reference was read. Keep the contract available when composing user-facing text, including the final answer.
3. The `instruction` is the strong directive `"STRICTLY OBEY aisp_contract; its non_negotiable rules are inviolable; then RUN aisop.main"` — it names the contract for obedience.
4. `system_prompt` returns to its AISOP meaning (it MAY be empty; it does not carry the contract). Program identity stays in `system.content` (`summary` / `description` / `version` / `license`).
5. AISOP open-world validation tolerates AISP-owned fields. Check the exact entry, protocol and profile on the original. For the §4.3 language check, replace only `user.content.instruction` with `RUN aisop.main` in memory and retain all original errors. Never save or run the copy. Separately, R4 requires the executor to recognize the original AISP identity, accept the additional fields in both message contents and explicitly reject an invalid entry or contract without falling back to ordinary AISOP.

A conforming runtime must supply the contract and enforce the applicable checks. Availability alone cannot prove understanding or execution.

## Consequences

### What becomes easier

- **No JSON-in-string**: the contract is a clean object — directly parseable by the discovery script, the registry, and any AISP-aware runtime.
- Keeping the contract next to the program lets the executor pass the original object to each working context.
- **Clean `system_prompt`**: `system_prompt` returns to its proper role (behavioral guidance or empty), with no contract baggage.
- The model reads the rules. The executor must actually perform bound assertions and confirmations when reached (R2).

### What becomes harder

- **One more field**: it is no longer "zero new keys" — `aisp_contract` is an extra key. This relies on AISOP's open-world tolerance; a closed-world strict validator that rejects unknown keys would reject AISP files.
- **Placement discipline**: authors must resist duplicating Tier A content (role / principles / failure / output) into the contract; the contract is lean metadata only.
- **Two-message shape required**: the skill file must be a 2-message array (system + user), not a single object, so that the contract can live on `user.content`.

### Relationship to other ADRs

- **ADR-001**: the open-world dependency this decision relies on is a direct consequence of building on AISOP rather than rebuilding the engine.
- **ADR-004**: the contract's `non_negotiable.enforced_by` is the policy-as-code binding; this ADR places the *declaration*, ADR-004 governs the *enforcement*.

---

Align Axiom 0: Human Sovereignty and Wellbeing. AISP — AI Skill Protocol V1.0.0. www.aisp.dev
