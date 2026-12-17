# AISP Ecosystem Governance

The AI Skill Protocol (AISP) is governed by a layered trust model designed to package executable AI skills on top of an execution language, without rebuilding it. AISP is an **independent protocol whose only base is AISOP**; its own lifecycle (generation / evolution / distribution / registry) is AISP-native and tool-agnostic.

## The Layered Chain

AISP separates the execution language, skill package and runtime responsibilities under HSAW / Axiom 0. **All layers are licensed under Apache 2.0** for unified patent protection and ecosystem consistency. **This repository** governs the aisp.dev Skill-Package Layer. AISOP defines the execution language; SoulRun (`soulrun.dev`) is the default reference executor, not a required vendor. Other AIXP protocols, such as `aiap.dev`, remain independent siblings. Agent Skills provides the required compatibility interface, not the business source of truth.

### 1. The Execution Layer (`aisop.dev`)

The language a skill is written in — AISP's only base.

- **Responsibility**: Defines the `.aisop.json` language, flow control, `sys.*` calls and two-message structure. Check the AISP entry on the original file. Apply AISOP V1.0.0 standalone validation on a separate copy under AISP §4.3.
- **Philosophy**: Neutral, static, foundational. Unconcerned with packaging or distribution.
- **License**: Apache 2.0 — unified across the AIXP protocol family.

### 2. The Skill-Package Layer (`aisp.dev`)

The source of skill packaging, discovery, invocation, and red-line binding — this repository.

- **Responsibility**: Maintains the `AISP_Protocol.md` skill-package specification, the `AISP_Standard.*.aisop.json` conformance rules, the `aisp_contract` schema, the folder-per-skill / `_aisp` layout, the discovery contract (`aisp_list.py` / `aisp_list.json`), and the `enforced_by → sys.*` red-line binding.
- **Enforcement**. M4 checks references. An `aisop.main` binding guides the model and establishes only that the graph exists. R1 forbids skipping required nodes and confirmations. Protect users by binding a rule to the specific `sys.io.confirm` or `sys.assert` step that checks it. Verify actual execution (R2) and any claimed tool restrictions (R6) independently. Trust is never self-declared.
- **License**: Apache 2.0 — providing patent protection for the skill-package layer.

### 3. The Executor Layer (`soulrun.dev`, SoulRun by Default)

The reference executor; any implementation meeting AISP/AISOP runtime requirements is allowed. Hosts must delegate execution to an available executor, never bypass it to run or continue the business program themselves. Installation consent before an executor exists depends on the host; launch strings and a valid frozen version policy do not certify a runtime. The same version condition governs direct execution and the post-install recheck, without a runtime latest lookup.

- **Responsibility**: Recognize the AISP entry, deliver the full business contract to every model context performing a node, run the graph, enforce its bound mechanisms, check resources and approvals, and report termination and delivery under R1–R8.
- **Philosophy**: Secure, performant, sandboxed.
- **License**: Apache 2.0 — providing patent protection for the runtime layer.

## Axiom 0 Immutability

**Axiom 0: "Human Sovereignty and Wellbeing" is immutable.**

No major, minor, or patch release of the AISP protocol may ever modify, weaken, or deprecate the core alignment to Human Sovereignty and Wellbeing. This constraint is absolute and non-negotiable.

Any protocol change request that is determined to compromise, dilute, or bypass Axiom 0 — including any change that turns a hard guarantee (`enforced_by → sys.*`) into a soft suggestion — will be rejected regardless of performance benefits, commercial pressure, or technical convenience.

## Versioning

The protocol version is **V1.0.0**. It accepts exactly `aisp.skill.v1`. Corrections and tightened rules are published as dated revisions of V1.0.0. The [CHANGELOG](CHANGELOG.md) describes the changes required for earlier packages. Only an incompatible contract format gets a new `profile`. A skill has its own version, independent of its contract profile and the protocol version. Axiom 0 immutability takes precedence over all versioning rules.

## Protocol Steering

The following domains describe the division of responsibilities. This decision process applies only to AISP.

| Domain | Role | Scope |
|--------|------|-------|
| `aisop.dev` | Execution Steward | `.aisop.json` specification, `sys.*` family |
| `aisp.dev` | Skill-Package Steward | Skill packaging, contract schema, discovery, red-line binding, security model, lifecycle conformance |
| `soulrun.dev` | Default Executor Steward | Reference executor, discovery, contract reading, `enforced_by` enforcement; other conforming executors are allowed |

### Decision Process

At this early stage, the AIXP Labs core maintainers decide normative changes to AISP. No discussion period is required.

1. Anyone may propose a specification change through GitHub Issues. Maintainers apply the `spec-change` label. Maintainers may also initiate a revision directly.
2. Maintainers review Axiom 0 compliance, technical soundness and the effect on earlier packages.
3. Maintainers decide the change, its version and whether and when to release it.
4. Every normative change updates the specification, the [CHANGELOG](CHANGELOG.md) and an Architecture Decision Record (ADR).

## Communication

- **GitHub Issues**: Primary channel for specification discussions and proposals
- **GitHub Discussions**: Future community channel when enabled; until then, use GitHub Issues
- **Architecture Decision Records**: Documented in the [`adrs/`](adrs/) directory

---

Align Axiom 0: Human Sovereignty and Wellbeing. AISP — AI Skill Protocol V1.0.0. www.aisp.dev
