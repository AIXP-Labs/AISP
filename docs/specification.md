# AISP Protocol Specification

AISP defines how to package a skill. AISOP defines the language of its program. A conforming executor runs the program and enforces runtime requirements.

Use [§1.1 of the English specification](https://github.com/AIXP-Labs/AISP/blob/main/specification/AISP_Protocol.md#11-normative-artifacts-and-their-roles) to choose the governing artifact. Links below point to the repository's `main` branch. When reviewing a particular revision, use the specification, standards and schemas from the same commit as the package.

## Start Here

| Reader | Recommended path |
|--------|------------------|
| New to AISP | Read §§0-4, then the [complete example](https://github.com/AIXP-Labs/AISP/blob/main/specification/AISP_Protocol.md#22-complete-example) and the [conformance walkthrough](guides/conformance-walkthrough.md). |
| Skill author | Use §§5–13 for layout and contract fields, §20 for the interface and §23 for the checklist. See [your first skill](guides/first-aisp-skill.md). |
| Validator implementer | Read §§4, 8–13 and 17. Apply §4.3 to the original entry and the separate AISOP validation copy. Compare [rule definitions](reference/conformance-rules.md) with [validator coverage](reference/validator-coverage.md). |
| Runtime implementer | Review §§14–17 on execution, disclosure and trust, R1–R8 in §4.2, and [runtime evidence](reference/registry-runtime-artifacts.md). |
| Registry or distribution implementer | Review §§17, 20–21, Appendix B and [package integrity and provenance](topics/discovery-and-registry.md). |

---

## Normative Specification

- **[AISP Skill-Package Specification (English)](https://github.com/AIXP-Labs/AISP/blob/main/specification/AISP_Protocol.md)** --- The authoritative normative specification
- **[AISP Skill-Package Specification (Chinese)](https://github.com/AIXP-Labs/AISP/blob/main/specification/AISP_Protocol_cn.md)** --- Chinese translation (non-normative)

---

## Conformance Standards

The conformance rules are distributed across three `AISP_Standard.*` files. Rule codes within a series (e.g. `M`, `R`, `SE`, `EC`) are declared in the file relevant to their domain. The authoritative semantics come from the JSON files themselves, not this table.

| Standard File | Scope | Rule Codes Declared |
|---------------|-------|---------------------|
| [AISP_Standard.core](https://github.com/AIXP-Labs/AISP/blob/main/specification/standards/AISP_Standard.core.aisop.json) | Core conformance — the baseline every skill must pass | M1-M7 (skill), R1-R8 (runtime) |
| [AISP_Standard.security](https://github.com/AIXP-Labs/AISP/blob/main/specification/standards/AISP_Standard.security.aisop.json) | Security extension: resource attack surface, mode gating, discovery-script safety, threat taxonomy | SE1-SE8, ST1-ST6 |
| [AISP_Standard.ecosystem](https://github.com/AIXP-Labs/AISP/blob/main/specification/standards/AISP_Standard.ecosystem.aisop.json) | Ecosystem / lifecycle: directory/index integrity, `_shared/`, lifecycle, required-interface EC7-to-M7 mapping, generated README | EC1-EC8 |

Conformance series overview:

| Series | Count | Domain |
|--------|-------|--------|
| **M** (Skill conformance) | 7 | Original identity, AISOP language check under §4.3, folder, contract, bindings, files, trust and required generated interface |
| **R** (Runtime conformance) | 8 | Contract delivery, enforcement, entry recognition, trust, tool permissions, dispatch, termination and actual delivery |
| **SE** (Security) | 8 | Resource attack surface, mode gating, discovery-script safety |
| **ST** (Skill threats) | 6 | Threat taxonomy mapped to SE mitigations |
| **EC** (Ecosystem) | 8 | Directory/index integrity, lifecycle, EC7-to-M7 interface mapping, generated README |

## JSON Schemas

Choose the schema for the object you have. Valid JSON alone cannot establish that a resource exists, that a rule points to a reachable step or that a runtime event occurred.

| Input | Schema | Further checks |
|---|---|---|
| The `user.content.aisp_contract` object extracted from a program | [Skill contract](https://github.com/AIXP-Labs/AISP/blob/main/schemas/aisp-contract-v1.schema.json) | Check the program, bindings, files and generated interface together. |
| A recorded execution trace | [Runtime trace](https://github.com/AIXP-Labs/AISP/blob/main/schemas/runtime-trace-v1.schema.json) | Compare events with the actual skill and verify their source. |
| A record of enforced tool permissions | [Tool capabilities](https://github.com/AIXP-Labs/AISP/blob/main/schemas/tool-capabilities-v1.schema.json) | Check coverage of each declared tool and the provenance of enforcement claims. |
| A package manifest | [Registry manifest](https://github.com/AIXP-Labs/AISP/blob/main/schemas/registry-manifest-v1.schema.json) | Recompute the covered hashes and independently verify the source commit. |

The generated interface and other distributed files outside a manifest's hash scope need separate review. See the [release evidence matrix](reference/release-evidence-matrix.md).

---

## Proto Definition

The [aisp.proto](https://github.com/AIXP-Labs/AISP/blob/main/specification/aisp.proto) file provides the proto3 definition of the AISP service: its transport messages (skill, skill contract, discovery, conformance) and operations. It can be used to generate typed client and server code in any language supported by Protocol Buffers.

Per `AISP_Protocol.md` §1.1 (Normative Artifacts and Their Roles), `aisp.proto` is **authoritative only for those service transport objects and API signatures**. It does not govern the native `aisp.aisop.json`, index, trace or manifest file formats, which follow `AISP_Protocol.md` and the applicable JSON Schemas. `AISP_Protocol.md` is the tie-breaker for **protocol rules and package structure**.

---

> Align Axiom 0: Human Sovereignty and Wellbeing. AISP — AI Skill Protocol V1.0.0. www.aisp.dev
