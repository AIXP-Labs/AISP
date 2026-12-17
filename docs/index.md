# AISP Protocol Documentation

Start by checking a skill, building one, or handing it to an executor. AISP V1.0.0 defines the package and its rules. The program uses AISOP V1.0.0.

[English README](https://github.com/AIXP-Labs/AISP/blob/main/README.md) · [中文说明](https://github.com/AIXP-Labs/AISP/blob/main/README_CN.md) · [Specification](specification.md)

| Goal | Guide | What you need |
|---|---|---|
| Check an example | [Getting started](guides/getting-started.md) | A trusted checkout and Python 3.11+ |
| Build a reading card | [First skill](guides/first-aisp-skill.md) · [中文](guides/first-aisp-skill_CN.md) | A new skill folder and the reference tools |
| Convert an existing task | [Meeting minutes](guides/convert-a-skill.md) · [中文](guides/convert-a-skill_CN.md) | A private draft and a separate working folder for the trial |
| Run an example | [First run](guides/run-your-first-skill.md) · [中文](guides/run-your-first-skill_CN.md) | A trusted host and a conforming executor |

From the [repository root](https://github.com/AIXP-Labs/AISP), try this offline check.

```bash
python -B tools/aisp_validate.py --strict-readme examples/aisp/yijing_aisp
```

Expect `PASS`, the package path and `(0 fail, 0 warn)`. This checks the program, its declared resources, the generated interface and README. It runs no model and produces no reading.

---

## What is AISP?

A native skill lives in a folder named after its full ID, such as `yijing_aisp/`. Start with [the Yijing package](https://github.com/AIXP-Labs/AISP/tree/main/examples/aisp/yijing_aisp).

| Where to look | What to inspect |
|---|---|
| `aisp.aisop.json` | The two-message program. The first message identifies the skill. The second carries the exact entry instruction, contract, graph and functions. |
| `user.content.aisp_contract` inside that program | The `aisp.skill.v1` object describes when to invoke the skill, what rules apply and which resources it may use. |
| `SKILL.md` | The required generated interface (M7) handles discovery and handoff. The business steps stay in the program. |
| `README.md` | The recommended generated introduction. The reference checker requires it in `--strict-readme` mode. |
| Declared resources | This example reads two files under `data/`. A collection can also share files through `aisp/_shared/`. [Check resource scope](topics/resources.md) before distributing a skill separately. |

AISP protects **Axiom 0 — Human Sovereignty and Wellbeing**. Trace each rule to its [binding](topics/enforced-by-and-sys.md). A reference to `aisop.main` establishes that the graph exists. A step binding identifies a particular assertion or confirmation. Actual execution and tool restrictions require runtime evidence.

The bundled skills use [SoulRun 1.0.4 or later](https://pypi.org/project/soulrun/1.0.4/) by default. A host checks the stored version requirement and obtains consent before installation. Without a conforming executor, stop. See [interface and version policy](topics/interoperability-with-agent-skills.md).

For execution, verify that every working model context receives the original entry and complete contract before its first step and retains access through the final answer (R3). Check the termination reason and the actual delivery separately (R8).

---

## Quick Navigation

### Choose a Path

| Audience | Best entry point | Why |
|----------|------------------|-----|
| Runtime implementers | [Registry & Runtime Artifacts](reference/registry-runtime-artifacts.md) | Understand runtime traces, R-series evidence, and tool capability artifacts. |
| Release reviewers | [Release Evidence Matrix](reference/release-evidence-matrix.md) | Run the publication gate and interpret static checks, runtime evidence, expected warnings, and clean-tree checks. |
| Registry maintainers | [Discovery & Registry](topics/discovery-and-registry.md) | Separate package integrity, provenance, registry policy, and trust decisions. |

### For Newcomers

| Resource | Description |
|----------|-------------|
| [What is AISP?](topics/what-is-aisp.md) | Understanding the protocol and why it exists |
| [Getting Started](guides/getting-started.md) | Quick introduction for first-time users |
| [Core Concepts](topics/core-concepts.md) | Key ideas: the skill folder, the two tiers, the contract, discovery |
| [Repository README](https://github.com/AIXP-Labs/AISP#readme) | Fastest path to local validation commands and repository scope |

### For Developers

| Resource | Description |
|----------|-------------|
| [Discovering Skills](guides/discovering-skills.md) | How `aisp_list.py` / `aisp_list.json` discovery works |
| [Snapshot Release Workflow](guides/snapshot-release-workflow.md) | Refreshing embedded specification/tool snapshots and release metadata |
| [The Skill Contract](topics/skill-contract.md) | Deep dive into `user.content.aisp_contract` |
| [enforced_by & sys.*](topics/enforced-by-and-sys.md) | What M4 checks and which claims need runtime evidence |

### For Reviewers

| Resource | Description |
|----------|-------------|
| [Specification](specification.md) | English specification, Chinese translation, JSON rules, schemas and service definitions |
| [Conformance Walkthrough](guides/conformance-walkthrough.md) · [中文](guides/conformance-walkthrough_CN.md) | Checking a skill against M1-M7 / R1-R8 |
| [Release Evidence Matrix](reference/release-evidence-matrix.md) · [中文](reference/release-evidence-matrix_CN.md) | Publication gate, evidence levels, expected warnings, and trust boundaries |
| [Security Model](topics/security-model.md) | Resource attack surface, trust, the threat taxonomy |
| [Axiom 0](topics/axiom-0.md) | The immutable alignment principle |

### Reference

| Resource | Description |
|----------|-------------|
| [aisp.aisop.json Fields](reference/aisp-fields.md) | Complete reference for the skill-file fields |
| [aisp_contract Fields](reference/aisp_contract-fields.md) | Complete reference for the contract fields |
| [enforced_by Grammar](reference/enforced_by-grammar.md) | The red-line binding grammar |
| [Conformance Rules](reference/conformance-rules.md) | All conformance rules (M / R / SE / EC series) |
| [Validator Coverage](reference/validator-coverage.md) | What the reference tools cover statically, from trace evidence, and from bridge checks |
| [Release Evidence Matrix](reference/release-evidence-matrix.md) | Runnable release checklist and interpretation matrix |
| [Generated Skill README](reference/generated-readme.md) | Per-skill README generation, checking, and trust boundaries |
| [Threat Taxonomy](reference/threat-taxonomy.md) | Skill threat categories and mitigations |
| [Error Codes](reference/error-codes.md) | Error code reference |
| [Glossary](reference/glossary.md) | Term definitions for the AISP vocabulary |

### Project Governance

| Resource | Description |
|----------|-------------|
| [Governance](https://github.com/AIXP-Labs/AISP/blob/main/GOVERNANCE.md) | Layered chain, Axiom 0 immutability, steering, and communication |
| [Contributing](https://github.com/AIXP-Labs/AISP/blob/main/CONTRIBUTING.md) · [中文](https://github.com/AIXP-Labs/AISP/blob/main/CONTRIBUTING_CN.md) | Current contribution policy and writing guidelines |
| [Security](https://github.com/AIXP-Labs/AISP/blob/main/SECURITY.md) | Vulnerability reporting and security scope |
| [Code of Conduct](https://github.com/AIXP-Labs/AISP/blob/main/CODE_OF_CONDUCT.md) | Axiom 0 pledge and community standards |

---

## Ecosystem

AISP is an **independent skill-package protocol** whose only base is AISOP:

- **AISOP (AI Standard Operating Protocol)** is the execution language a skill body is written in — AISP's only base.
- **Agent Skills (`SKILL.md`)** provides AISP's required generated compatibility interface; business truth stays in `aisp.aisop.json`. Without an available executor, stop rather than execute or continue the program yourself.
- **AIAP (AI Application Protocol)** and the other AIXP protocols are **sibling projects**, not part of AISP's stack.

AISP packages an AISOP program into a discoverable, governable, distributable skill, without rebuilding the engine. Its lifecycle (generation / evolution / distribution / registry) is AISP-native and tool-agnostic.

---

## Contributing

Propose changes through [GitHub Issues](https://github.com/AIXP-Labs/AISP/issues). Maintainers currently handle implementations. For vulnerabilities, use the [private reporting channel](https://github.com/AIXP-Labs/AISP/blob/main/SECURITY.md).

- **Repository**: [github.com/AIXP-Labs/AISP](https://github.com/AIXP-Labs/AISP)
- **Website**: [aisp.dev](https://aisp.dev)

---

> Align Axiom 0: Human Sovereignty and Wellbeing. AISP — AI Skill Protocol V1.0.0. www.aisp.dev
