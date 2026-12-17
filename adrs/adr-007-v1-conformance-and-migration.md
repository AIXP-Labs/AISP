# ADR-007: AISP V1.0.0 conformance and migration

## Status

Accepted

The 2026-12-14 revision clarifies [ADR-001](adr-001-skill-package-layer-on-aisop.md) and amends the scope of [ADR-002](adr-002-aisp_contract-in-user-message.md) and [ADR-004](adr-004-enforced_by-policy-as-code.md).

## Context

An AISP skill has its own entry sentence and a user-message contract. Checking only the surrounding fields can miss a malformed call. Applying the standalone AISOP entry rule directly rejects the AISP sentence. A generated discovery interface also cannot establish which contract reached a model, which step ran or whether a user approved the resulting action.

## Decision

1. Check the original AISP identity, exact sentence and `aisp.skill.v1` profile by default. Run the standalone AISOP V1.0.0 check in memory with only the instruction changed (§4.3). Keep all original diagnostics. Never save or execute the copy. The executor must reject invalid AISP entries and contracts without fallback (R4).
2. Verify binding references, local files and declared digests. A binding to `aisop.main` guides the model and checks only graph presence. R1 prohibits skipping required nodes or confirmations. R2 requires actual checks at bound steps. R3 requires the original entry and complete contract in every working context. R6 distinguishes enforced permissions from advisory lists. Keep invocation conditions complete in the index and internal entries private to the author's context.
3. Specify a reproducible `SKILL.md` in §20 and Appendix G. Its layout follows the AIAP V1.0.0 interface. The target remains a single AISP program. A host verifies the actual launcher and plan before use. A conforming executor is still required.
4. Separate static findings from evidence of context delivery, confirmation, dispatch, termination and actual output (R1–R8). In Creator a delivery decision cannot authorize replacement or publication.
5. Keep AISP V1.0.0 and `aisp.skill.v1`. Publish corrections and tightened rules as dated revisions and document migration in the CHANGELOG. Only an incompatible contract format gets a new profile. A published change to a skill SHOULD update its own `system.content.version`. Axiom 0 takes precedence.
6. Resolve command arguments under §13.1. Commands start in the user's working folder. Name permitted files explicitly, respect declared resource modes and preserve argument boundaries. A temporary relative output may be invisible to a command.
7. Check the entry filename and skill folder for any draft. Verify collection placement and the parent README at registration. A standalone check cannot attest to the parent directory or authorize changes to it.
8. Keep the reference R7 check conservative. The v1 trace cannot prove which branches were reachable on one invocation. Report missing dispatch evidence for a declared node as incomplete coverage and distinguish it from a recorded mode conflict. Do not merge invocations to make a trace pass.

9. Keep EC1 severity specific to the missing file. A missing collection README fails registration checks. A missing list script or index gives a warning for each missing item. A standalone package uses the full skill id as its directory name.
10. Make the Creator retry input explicit and bounded. Preserve the original request and permission limits, carry forward revisions and gaps, and require a fresh approval for the revised draft. In the meeting minutes guide, check current save intent and state again before asking. Test these transitions separately from live executor behavior.
11. Keep the English specification and its Chinese translation aligned on the scope of package checks, runtime duties and the generated interface. Preserve literal commands, field names and machine examples in both editions. Identify partial examples and their limits. Exercise these invariants against the core rules and collection index.

## Consequences

Some previously accepted inputs require repairs or deliberate interface regeneration. Some valid AISOP constructs previously rejected by local checks can pass. [Migration notes](https://github.com/AIXP-Labs/AISP/blob/main/CHANGELOG.md) list affected cases and how to preserve earlier packages. Keep prior tools and generated files together for rollback.

The maintainers decide the change, its version and whether and when to release it under the [AISP governance process](https://github.com/AIXP-Labs/AISP/blob/main/GOVERNANCE.md#decision-process). Support for each executor version, host or distribution channel requires its own test evidence.

---

Align Axiom 0: Human Sovereignty and Wellbeing. AISP — AI Skill Protocol V1.0.0. www.aisp.dev
