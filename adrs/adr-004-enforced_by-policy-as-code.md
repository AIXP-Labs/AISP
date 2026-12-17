# ADR-004: Red Lines Bind to Enforcement via `enforced_by` (Policy-as-Code), Not Prose

## Status

Accepted

> **Scope.** [ADR-007](adr-007-v1-conformance-and-migration.md) amends how this decision distinguishes a binding reference from runtime enforcement. In particular, a main-graph binding provides guidance only.

## Context

Agent Skills (`SKILL.md`) express their rules as prose: "always confirm before deleting," "never give financial advice." Prose rules are policy-as-prompt — the model is asked to follow them, but nothing stops it if it does not. In a probabilistic system, a prose rule is a hope, not a guarantee.

AISP claims to be "executable + governable." For that claim to be meaningful, a skill's red lines must be more than prose. The question: how does a declared red line become a *real* guarantee that a machine can verify, without pretending that every rule can be made hard?

The relevant background: AISOP already provides a deterministic `sys.*` family (`sys.assert`, `sys.io.confirm`, etc.) handled by the runtime, not by LLM reasoning. AISP can bind a declared rule to one of these mechanisms.

## Decision

Each `non_negotiable` entry names a rule and an `enforced_by` reference. M4 checks the reference. Evidence from the executor is needed to establish what the run actually enforced.

1. A step binding such as `interpret.step1:sys.assert` must name a reachable numeric step containing the complete matching `sys.assert` or `sys.io.confirm` call. A bound assertion needs a quoted AISOP expression with a variable. Incomplete graph analysis leaves reachability unverified.
2. A binding to `aisop.main` guides the model. For this binding M4 checks only that the graph exists. Even a graph with no confirmation can satisfy this check. R1 still prohibits skipping required nodes or bypassing confirmations.
3. A `tools` binding needs a restricted list covering the calls used. Under R6 an advisory list offers no hard guarantee. Check actual permission enforcement and the provenance of any supporting evidence.

Bind a rule that protects the user to the specific step that checks the relevant condition. R2 requires the executor to perform each bound assertion or confirmation when reached and follow AISOP error routing on failure. A model's claim of success cannot substitute for this check.

## Consequences

### What becomes easier

- M4 can identify missing steps, mismatched operations and demonstrably unreachable checks before a run.
- Reviewers can distinguish guidance, checkable references and verified runtime behavior.

### What becomes harder

- Authors must ensure the condition actually protects the user on every relevant path. Review the operation, the value it checks and the action it controls.
- Reviewers need evidence of actual execution and tool restrictions. Unsupported assertions and self-reported tool settings leave the corresponding guarantees unverified.

### Relationship to other ADRs

- **ADR-002**: this ADR governs the *enforcement* side of the contract; ADR-002 places the *declaration* in the user message.
- **ADR-001**: the `sys.*` mechanisms that make a binding hard are provided by AISOP — AISP reuses, rather than rebuilds, the enforcement primitives.

---

Align Axiom 0: Human Sovereignty and Wellbeing. AISP — AI Skill Protocol V1.0.0. www.aisp.dev
