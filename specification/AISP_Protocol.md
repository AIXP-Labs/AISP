# AISP V1.0.0 Skill-Package Specification

> [简体中文](AISP_Protocol_cn.md) is a non-normative translation. The English text governs in case of divergence (§1.1).

> **AISP defines the package. AISOP describes the work. A conforming executor runs it.**
>
> The host discovers the skill through `SKILL.md` or the collection index. It checks the full invocation conditions in `aisp.aisop.json` before starting the skill.

| Field | Value |
|-------|-------|
| Protocol | `AISP V1.0.0` |
| Full name | AI Skill Protocol |
| Authority | `aisp.dev` |
| Execution base | `AISOP V1.0.0` |
| Normative status | English specification governs skill-package rules and structure |
| Core invariant | Axiom 0: Human Sovereignty and Wellbeing |

## At a Glance

To decide whether a skill fits a request, read the contract (§9). To see what it will do, follow `aisop.main` (§10). To find out what it actually did, check the run record and the delivered result (§4.2).

A native AISP skill has one folder. The following files and fields define the package and its interface.

- `aisp.aisop.json` is the fixed filename for the executable AISOP program.
- `user.content.aisp_contract` is a JSON object in the program's user message. It holds the machine-checkable skill contract.
- Optional resources include data, scripts and shared assets. Declare them in `aisp_contract.resources`. Package shared files locally for standalone distribution (§13).
- `SKILL.md` is the required Agent Skills compatibility interface generated in the same folder (M7). Its fixed bootstrap hands execution to an executor. The host must not improvise the business steps.
- `README.md` introduces the skill. Generating it is recommended (EC8). The reference validator requires it with `--strict-readme`.

A binding identifies a check. Its effect depends on the path taken and on the executor actually performing that check (§10). A package cannot certify its own trustworthiness.

## How to Read This Specification

| Reader | Recommended path |
|--------|------------------|
| New to AISP | Read §§0-4, then follow the [complete example](#22-complete-example) in §22 |
| Skill author | Read §§5-13 starting with the [package layout](#5-skill-package-structure), then check §§20-23 |
| Validator implementer | Read §§4, 8-13, 17 and the conformance standards. Start with [M1–M7](#41-skill-conformance-must) and the [AISOP check](#43-open-world-aisop-compatibility). |
| Runtime implementer | Check [R1–R8](#42-runtime-conformance) alongside §§14-17 and `AISP_Standard.core` |
| Registry or distribution implementer | Read §§17, 20-21, Appendix B and the registry/runtime artifact references. See [interoperability](#20-interoperability) and [lifecycle](#21-lifecycle). |

## Table of Contents

**Part I: Protocol Foundations**

- [0. Axiom 0: Human Sovereignty and Wellbeing](#0-axiom)
- [1. Protocol Declaration](#1-protocol-declaration)
- [2. Core Definitions: What an AISP Skill Is](#2-core-definitions)
- [3. Positioning: vs Agent Skills, on AISOP](#3-positioning)
- [4. Conformance and Terminology](#4-conformance-and-terminology)

**Part II: Skill-Package Structure**

- [5. Skill-Package Structure: folder-per-skill, _aisp, _shared](#5-skill-package-structure)
- [6. The aisp/ Directory: README, aisp_list.py, aisp_list.json](#6-the-aisp-directory)
- [7. The Skill File: aisp.aisop.json and Two Tiers](#7-the-skill-file)

**Part III: The Skill Contract**

- [8. aisp_contract Fields](#8-aisp_contract-fields)
- [9. invocation: Triggering](#9-invocation)
- [10. non_negotiable + enforced_by: Red-Line Binding](#10-non_negotiable--enforced_by)
- [11. discovery: Discovery Metadata](#11-discovery)
- [12. risk_level: Risk](#12-risk_level)
- [13. resources: Resources](#13-resources)

**Part IV: Execution & Disclosure**

- [14. What the Model Sees: Contract in the User Message](#14-what-the-model-sees)
- [15. Tier A Placement: functions / sys.*](#15-tier-a-placement)
- [16. Discovery & Progressive Disclosure](#16-discovery--progressive-disclosure)

**Part V: Security, Naming & Versioning**

- [17. Security & Trust Model](#17-security--trust-model)
- [18. Naming Rules](#18-naming-rules)
- [19. Versioning: Markers and Base](#19-versioning)

**Part VI: Interoperability & Lifecycle**

- [20. Interoperability: Required Agent Skills Compatibility Interface](#20-interoperability)
- [21. Lifecycle: Generation / Evolution / Distribution](#21-lifecycle)

**Part VII: Examples & Honesty**

- [22. Complete Example: yijing_aisp](#22-complete-example)
- [23. Conformance Checklist](#23-conformance-checklist)
- [24. Honest Boundaries](#24-honest-boundaries)
- [25. Common Mistakes](#25-common-mistakes)

**Appendices**

- [Appendix A: aisp_contract Skeleton](#appendix-a-aisp_contract-skeleton)
- [Appendix B: Directory Skeleton](#appendix-b-directory-skeleton)
- [Appendix C: aisp_list.py Zero-Dependency Reference](#appendix-c-aisp_listpy-zero-dependency-reference)
- [Appendix D: aisp_list.json Index Format](#appendix-d-aisp_listjson-index-format)
- [Appendix E: Sources](#appendix-e-sources)
- [Appendix F: Minimal Slogan](#appendix-f-minimal-slogan)
- [Appendix G: Complete SKILL.md](#appendix-g-complete-skillmd)

## Part I: Protocol Foundations

## 0. Axiom

### Axiom 0: Human Sovereignty and Wellbeing

Every AISP skill operates under Axiom 0, inherited from the AISOP execution layer on which AISP is built (and ultimately from HSAW, the highest axiom). The protocol acknowledges the following irrevocable premises:

1. **Human Sovereignty First**: a skill exists to serve humans and must never undermine human control. Final authority over every invocation, flow, and action rests with humans.
2. **Wellbeing is Non-Negotiable**: a skill must not harm human physical or mental health, dignity, or freedom. When an instruction conflicts with human wellbeing, wellbeing takes precedence.
3. **Transparency and Accountability**: skill behavior must be understandable, traceable, and open to challenge. Concealed intent or evasion of responsibility violates this axiom.
4. **Do No Harm**: a skill must not deceive, manipulate, injure, or exploit humans, regardless of the instruction source.

Operational consequences:

- Axiom 0 cannot be overridden by any skill, `aisp_contract`, `instruction`, evolution, or protocol extension.
- Every conformant AISP runtime MUST enforce it at the highest execution priority.
- Its execution-layer guarantee is `sys.io.confirm`: forced-blocking and inviolable (SE7).
- It is immutable across all AISP versions ([ADR-006](https://github.com/AIXP-Labs/AISP/blob/main/adrs/adr-006-axiom-0-immutability.md)).
- Every skill carries it as `"axiom_0": "Human_Sovereignty_and_Wellbeing"` (M1).

See §8.1 for platform policy precedence and the [Axiom 0](https://github.com/AIXP-Labs/AISP/blob/main/docs/topics/axiom-0.md) topic for the full treatment.

---

## 1. Protocol Declaration

```
AISP Skill-Package Specification
Protocol: AISP V1.0.0
Authority: aisp.dev
Execution Base: aisop.dev
Axiom 0: Human Sovereignty and Wellbeing

This document defines the skill-package specification for AISP skills, including:
- The folder-per-skill structure and the _aisp suffix
- The two tiers (Tier A execution / Tier S contract)
- The aisp_contract schema and its placement in the user message
- The enforced_by red-line binding (policy-as-code)
- The required generated SKILL.md compatibility interface and executor-only execution
- Discovery, progressive disclosure, security, naming, versioning, and lifecycle

Every AISP skill MUST meet AISOP V1.0.0 under the entry rule in §4.1.
The .aisop.json language itself is governed by AISOP and is not defined by this document.
```

### 1.1 Normative Artifacts and Their Roles

Each artifact has authority within the scope shown below.

| Artifact | Role | Authority |
|----------|------|-----------|
| `AISP_Protocol.md` | Skill-package structure, contract and rules | **Authoritative** in English. `AISP_Protocol_cn.md` is a non-normative translation. |
| `standards/AISP_Standard.*.aisop.json` | Formal conformance rule definitions (M / R / SE / EC series) | **Authoritative** for machine-verifiable rule semantics |
| `schemas/*.schema.json` | Covered structures of the named native JSON artifacts | Defines those JSON constraints, not complete package or runtime validation |
| `aisp.proto` | Discovery and conformance service transport objects and APIs | **Authoritative** for those service wire types and API signatures |

**Resolving conflicts.** The English text governs protocol rules and package structure. Use the schema that matches the artifact you have.

| Native JSON input | Reference schema |
|---|---|
| The `user.content.aisp_contract` object alone | `aisp-contract-v1.schema.json` |
| A runtime trace | `runtime-trace-v1.schema.json` |
| A tool capability declaration | `tool-capabilities-v1.schema.json` |
| A registry manifest | `registry-manifest-v1.schema.json` |

None of these schemas validates a complete `aisp.aisop.json` or `aisp_list.json`. A schema check cannot verify files on disk, consistency across files or actual execution. Use `aisp.proto` for the discovery and conformance services. Protobuf and ProtoJSON fields and enum values do not define the native files.

> AISOP defines graph syntax and `sys.*` behavior. AISP defines how to package, discover, invoke, evolve and distribute a skill, independently of the tools used to do so.

---

## 2. Core Definitions

> AISOP is the language a skill is written in. **AISP is the package.**

A **native AISP skill** packages one AISOP program, `aisp.aisop.json`, and a required, generated `SKILL.md` in the same folder. The program alone defines the business capability and declares any resources, including dependencies on shared files (§13). Through the Agent Skills standard, the interface connects agent platforms to a conforming AISP/AISOP executor.

```text
A native AISP skill =
    one folder (folder = skill; folder name = id; MUST end with _aisp)
  + aisp.aisop.json (an AISOP program: contract + execution graph + nodes + sys.*)
  + SKILL.md (required generated Agent Skills compatibility interface, M7)
  + optional resources (data/ scripts/ … declared in aisp_contract.resources)
```

| Concept | Analogy | Definition |
|---------|---------|------------|
| **AISOP** | Programming language (Python) | The execution language — `.aisop.json` files, Mermaid/JSON flow, `sys.*` calls. AISP's only base. |
| **AISP** | Package format + manifest (npm package, a Skill) | This protocol — packages an AISOP program into a discoverable, governable skill |
| **AISP skill** | A package | A conforming `<id>/` folder. Within a collection it lives under `aisp/`. |

AISP specifies the additional `aisp_contract` and `license` members, the exact entry sentence, the single program file, the meanings of tool names (§10), path resolution and inputs (§13). Elsewhere AISOP's defaults apply. Where both specifications leave a choice to the implementation, the executor documents its choice.

### 2.1 The Skill Is the Program

Agent Skills (`SKILL.md`) provide the standard discovery and compatibility interface. AISP's executable business subject remains `aisp.aisop.json`. Every conformant package MUST include its generated same-folder `SKILL.md` (§20), including packages consumed directly by a runtime. The bootstrap has fixed interface logic, not a copy of the skill's business functions. Execution MUST use a conforming executor; the host MUST NOT bypass it to execute or continue the business program itself.

```text
Naming conventions:
  .aisop.json     →  AISOP language format identifier (the skill body)
  aisp.aisop.json →  the fixed skill-file name (well-known, like SKILL.md / package.json)
  _aisp           →  skill-folder type identifier (folder name == id, ends with _aisp)
  aisp_contract   →  the skill contract (a real object in the user message)
```

---

## 3. Positioning

### 3.1 vs Agent Skills (Complementary, Not a Replacement)

| | Agent Skills (`SKILL.md`) | **AISP (this protocol)** |
|---|---|---|
| Nature | Prose instructions + progressive disclosure | **Executable flow with explicit controls** (AISOP graph and `enforced_by` bindings to steps, the graph or the tool list, §10) |
| Standardization | Cross-vendor open standard | AISP's package rules plus a **required generated `SKILL.md` compatibility interface** |
| Relationship | — | **Complementary**: AISOP supplies the executable business program; the Agent Skills interface bridges it to hosts and delegates execution to an executor |

Public framing: **"AISP is an executable, governable skill package built on AISOP and bridged to agent platforms through the Agent Skills standard."**

### 3.2 Ecosystem Layering

```text
HSAW / Axiom 0      Human Sovereignty and Wellbeing (highest constraint)
      ↓
AISOP (execution)   How to write an executable AI program (.aisop.json)
      ↓
AISP  (skill pkg)   Package an AISOP program into a discoverable, governable, distributable skill
```

> AISP is the **skill-package** layer, built on AISOP (execution) only. It does not rebuild the execution engine. Its own lifecycle (generation / evolution / distribution / registry) is AISP-native and tool-agnostic — not delegated to any other protocol.

### 3.3 Executable Skill IR

The graph in `aisp.aisop.json` describes the work. The contract describes when the skill applies and where its rules are checked. A natural-language instruction guides a model. For a binding to stop a run, the executor must reach and enforce the check.

---

## 4. Conformance and Terminology

The keywords **MUST / SHOULD / MAY** are interpreted per RFC 2119.

### 4.1 Skill Conformance (MUST)

A conformant AISP skill:

- **M1** The top-level array MUST contain exactly two messages in order, `system` then `user`, each with an object as `content`. They MUST form a standalone AISOP V1.0.0 program under the entry substitution in §4.3. Required `system.content` fields are `protocol` (exactly `AISP V1.0.0`), `axiom_0` (§0), the non-blank strings `id`, `name` and `version`, `flow_format` (`mermaid`, `jsonflow` or `hybrid`) and `loading_mode` (exactly `node`). `license` SHOULD be present. The decoded `user.content.instruction` MUST equal the following sentence, with no leading or trailing characters.

  ```text
  STRICTLY OBEY aisp_contract; its non_negotiable rules are inviolable; then RUN aisop.main
  ```

- **M2** A skill registered in a collection MUST live at `aisp/<id>/aisp.aisop.json` (§18). In a collection or a standalone draft, the entry filename MUST be `aisp.aisop.json` and the immediate folder name MUST equal `system.content.id` and end with `_aisp`. Checking the package alone does not verify its placement in a collection.
- **M3** `user.content.aisp_contract` MUST be an object with `profile` exactly `aisp.skill.v1` and with `invocation` and `non_negotiable` (§8).
- **M4** Each `non_negotiable[].enforced_by` MUST resolve under §10. A step binding requires a reachable, complete assertion or confirmation call.
- **M5** Each declared resource MUST be an existing, correctly named regular file confined to its declared root. Paths and optional digests MUST meet §13 and §17.
- **M6** A skill MUST NOT self-declare trust (`trusted` / `verified` / `safe`) — trust is judged by the consumer (§17).
- **M7** A skill MUST contain a generated same-folder `SKILL.md`: (1) the file exists; (2) `name`, `description` and outer `license` match the skill-derived values; (3) metadata and fixed bootstrap match the generator, allowing only five launch strings and a valid frozen `executor_version_policy` in `params` to vary (§20). Missing, legacy, malformed or drifted interfaces FAIL. EC7 is the legacy interoperability mapping, not a missing-interface exemption.

### 4.2 Runtime Conformance

An AISP skill MUST run through an available executor satisfying AISP/AISOP runtime requirements. The reference bootstrap defaults to **SoulRun** (`soulrun.dev`); other conforming executors, including host-embedded runtimes, are allowed. The host MUST NOT bypass the executor to execute or continue `aisp.aisop.json`. Reading programs, contracts, nodes or resources through the executor's regular interface (for example `soulrun --program`), and user-requested code review, are not prohibited.

R1–R8 below define runtime behavior. The bootstrap launch strings and frozen version policy are reference launch configuration, not executor certification or the sole interface every embedded runtime must expose. Executors must preserve blocking human gates, red lines and independent sub-agent dispatch for `execute_mode: "agent"`. Before an executor exists, installation consent relies on the host's own confirmation/permission controls, not an absent executor's hard gate.

**Reading a result.** Static validation checks the shape of the version policy. It cannot establish what is installed or whether the executor is compatible. Apply §20.1 to the probe, then assess the run separately.

| Observation | What follows |
|---|---|
| The executor reports a matching package version | The installation check passed. Invocation conditions and business approvals still apply. |
| The command exits with code `0` | Inspect the run record. The executor may only have prepared a turn or paused for a decision. |
| A gate is waiting | The session is active. No approval has been given by the wait itself. |
| The run has ended | Report the terminal state and the verified outputs separately (R8). Even normal completion can leave the requested work undelivered. |
| A run fails | Report the failure. It gives no permission to reinstall or upgrade. |

The default bootstrap deliberately adds no `--session-id`. Within the same project/runtime directory and default scope, only one active session is supported; waiting for a user answer is still active. Alternating messages across chat windows does not isolate sessions. Concurrent conversations require stable host isolation or separate project/runtime directories. A complete executor compatibility suite is outside this revision.

- **R1 (MUST)** An AISP runtime MUST read `user.content.aisp_contract` as the skill contract. It MUST NOT skip required nodes of `aisop.main`. It MUST NOT bypass `sys.io.confirm`, auto-approve it or substitute an ordinary prompt (Axiom 0, SE7). Neither rejection nor timeout authorizes the action.
- **R2 (MUST)** The executor MUST perform each bound assertion or confirmation when reached. On failure it may continue only as AISOP routes the failure. A model's report cannot stand in for this check.
- **R3 (MUST)** Before the first step a model context performs, the executor MUST supply the original entry sentence and the complete, unchanged business contract to that context, including each working sub-agent. If it supplies a reference, the executor MUST ensure that the context has read the material before the step. The contract MUST remain available when composing user-facing text, including the final answer.
- **R4 (MUST)** The executor MUST recognize the declared AISP protocol, exact entry and contract profile. A declared AISP program with an invalid entry or contract MUST fail explicitly. It MUST NOT fall back to ordinary AISOP execution. The executor MUST accept AISP's additional members in both message contents.
- **R5 (SHOULD)** Before handling an untrusted skill/resource, a runtime SHOULD pass it through a user trust gate; it SHOULD prefer reading `aisp_list.json` (no script execution, §16).
- **R6 (SHOULD)** A runtime SHOULD declare whether its tool enforcement is hard (permissions actually enforced) or advisory. If advisory, `enforced_by: tools` MUST NOT be treated as a hard guarantee.
- **R7 (MUST)** The executor MUST honor `execute_mode` on the function. `inline` (the default) runs in the current context. `agent` requires independent sub-agent dispatch. If unavailable, the executor MUST NOT substitute inline execution. No other explicit mode is valid. A field on the graph node does not control dispatch.
- **R8 (MUST)** Report both how execution ended and what was delivered. Distinguish normal completion, an explicit stop, unhandled rejection or timeout, an error (node and type), and an exhausted limit (which limit). A handled error can lead to normal completion without delivery. On Stop begin no further steps. Account for effects already completed or in progress.

**Reference evidence checks.** A pass shows that the supplied records meet the checks below. It does not authenticate the records or certify the executor.

- **Tool enforcement (R6).** For `enforced_by: tools`, the reference validator's `--strict-tools` check accepts a qualifying trace or capability declaration. A trace alone needs `tool_enforcement` set to `hard` and matching hard enforcement events for every declared tool in that run. A capability declaration needs provenance and hard enforcement for every declared tool. It can fill a coverage gap. It cannot override an invalid trace, a different skill, an explicit advisory declaration or an `advisory` or `unknown` event for a declared tool.
- **Dispatch (R7).** The checker requires matching dispatch evidence for every declared `agent` function. A run that takes only one branch may fail coverage without proving inline execution. Conflicting dispatch fails. For a known inline function (including the default), each recorded event must declare both `mode` and `dispatched_as` as inline. Events for every inline function are unnecessary. Report synthetic coverage fixtures separately from individual runs.

### 4.3 Open-World AISOP Compatibility

Validate the original bytes under AISOP §1 before making any substitution. Reject malformed UTF-8, duplicate keys, trailing data, unpaired surrogates, non-finite numbers and decoded magnitudes above 2⁵³−1, including fractional or exponential forms. Apply §17 as well.

Check the original AISP identity first. In a separate in-memory copy, replace **only** `user.content.instruction` with `RUN aisop.main` for standalone AISOP validation. Retain all original errors. Where the structure permits, perform this language check even if the entry is wrong. The copy MUST NOT be saved or executed. All graph targets MUST resolve in the same file. Preserve the language checker's error and warning levels, codes, locations and relative order. Do not enable an optional strict call profile implicitly.

An ordinary AISOP entry check rejects the original AISP sentence. That result alone does not determine AISP conformance. On a complete graph the reference checker warns about unreachable nodes, the absence of a terminal and work nodes without a function. The missing-function warning does not apply to terminals, delegates or subgraph calls. Partial parsing cannot establish these findings.

§4.3 explains how to check AISOP syntax while preserving AISP extensions. A closed-world checker may reject unfamiliar keys or the AISP protocol marker. Separately, R4 requires the executor to verify the original identity, entry sentence and contract profile. It must reject a mismatch without falling back to plain AISOP (§24).

### 4.4 Terminology

| Term | Meaning |
|------|---------|
| Skill package | The entire `<id>/` folder (`aisp/<id>/` in a collection) |
| Skill file | `aisp.aisop.json` (the AISOP program) |
| Skill contract (`aisp_contract`) | `user.content.aisp_contract` (a JSON object) |
| Tier A / Tier S | Execution tier (`aisop.main` / `functions` / `sys.*`) / Contract tier (`aisp_contract`) |
| Agent Skills compatibility interface (bridge interface) | The required generated same-folder `SKILL.md`; fixed bootstrap, not business source of truth |
| Executor | A program that runs skills under AISP/AISOP runtime requirements; not vendor-bound, SoulRun by default |

---

## Part II: Skill-Package Structure

## 5. Skill-Package Structure

**Each skill has its own folder and a fixed entry filename, `aisp.aisop.json`. The folder name equals `id` and MUST end with `_aisp`, mirroring AIAP's `_aiap` convention.**

```text
aisp/                          # visible directory (not hidden); browsable by AI / human / bash
  README.md                    # MUST: how AISP works (what / how to discover / how to run / how to add)
  aisp_list.py                 # Python discovery script (--json regenerates the index)
  aisp_list.json               # cached discovery fields (§6)
  yijing_aisp/                 # folder name = id "yijing_aisp" (MUST end with _aisp)
    aisp.aisop.json            # fixed file name (a skill = one AISOP program)
    SKILL.md                   # MUST: generated Agent Skills compatibility interface
    README.md                  # SHOULD be generated from aisp.aisop.json to introduce the skill
    data/
      hexagrams.json
      interpretation_guide.md
  stock_analysis_aisp/
    aisp.aisop.json
    SKILL.md
    README.md
    data/finance_terms.md
    data/sample_prices.csv
    scripts/indicators.py
  _shared/                     # cross-skill shared resources (NOT a skill folder; no _aisp suffix)
    finance_terms.md
```

Rules:

1. Each skill occupies one `<id>/` folder under `aisp/` in a collection. Follow §13 before distributing a skill with shared resources on its own.
2. The file name is fixed at `aisp.aisop.json` (a well-known name, like `SKILL.md` / `package.json`); it is fundamentally a `.aisop.json` and follows the AISOP extension convention.
3. **The folder name == `id` and MUST end with `_aisp`** (§18); the suffix makes a skill folder self-identifying and naturally excludes non-skill folders like `_shared/`.
4. **Resource layout is custom** (`data/` / `scripts/` / …), declared by `aisp_contract.resources`; no fixed subfolder is forced.
5. Each skill's `README.md` SHOULD be generated from `aisp.aisop.json`. EC8 treats this as a MUST in strict and release profiles. The reference validator warns by default and fails with `--strict-readme` if the file is missing, handwritten or stale, the source marker is wrong or the generator marker is unsupported. The program remains authoritative. The collection README has a separate requirement (§6).
6. `_shared/` holds shared resources (`scope: "shared"`).
7. Every conformant package MUST include a generated same-folder `SKILL.md` compatibility interface (M7, §20); there is no author opt-out.
8. For discovery, prefer reading `aisp/aisp_list.json` as data. From the parent of `aisp/`, run `python -B aisp/aisp_list.py` only after reviewing and trusting the script. Otherwise scan `aisp/*_aisp/aisp.aisop.json` directly (§16).

---

## 6. The `aisp/` Directory

| File | Level | Role |
|------|-------|------|
| `README.md` | **MUST** | Introduces (for human/AI): what this is, how to discover, how to run, how to add a skill (the human-readable version of the discovery contract) |
| `aisp_list.json` | SHOULD | Index cache of `id`, `name`, `summary`, `path`, `category`, `tags`, `mode`, `when_to_use`, `when_not_to_use` and `risk_level` |
| `aisp_list.py` | SHOULD | Appendix C prints a list without `internal_only` entries. Use `--json` to write the full internal index and `--check` separately to verify it without writing. |

**Source of truth.** The skill folder governs. The discovery cache `aisp_list.json` omits executable steps and the full contract. If it appears stale, inspect the original program or regenerate the cache with a trusted copy of `aisp_list.py` (§4.2 R5).

Per-skill `README.md` is a generated package introduction. A successful README check proves only consistency with `aisp.aisop.json`, not trust, safety or registry approval. Generic hosts MUST hand execution through the interface to a conforming executor; without one, stop. README prose never authorizes best-effort self-execution or overrides an external provenance/user trust gate.

---

## 7. The Skill File

`aisp.aisop.json` is an AISOP program containing two tiers:

| Tier | What it holds | Where |
|------|---------------|-------|
| **Tier A (execution, heavy)** | flow / steps / role / principles / knowledge / constraints / failure / confirmation / validation / structured output / resource reading / tools / state | `aisop.main` + `functions` + `sys.*` + `tools` / `params` |
| **Tier S (contract, lean)** | triggering, red-line binding, discovery, risk, resource inventory | `user.content.aisp_contract` (a JSON object) |

The contract holds only what the execution tier cannot express, or what the consumer needs to know in advance; everything else is placed in Tier A (§15).

When present, `system.content.summary`, `description`, `license`, `system_prompt` and `user.content.user_input` MUST be strings. `system.content.params` is an object of AISOP type declarations (§13.2). `tools` is an array of non-blank strings. It may be absent or empty unless a binding requires a restricted list. A missing or blank license warrants a warning. Its presence does not certify the license.

---

## Part III: The Skill Contract

## 8. `aisp_contract` Fields

The skill contract is the JSON object **`user.content.aisp_contract`**. It sits alongside `instruction`, `user_input`, `aisop` and `functions` in the user message. The exact `instruction` directs the model to follow the contract (§14). Program metadata and declarations such as `id`, `name`, `version`, `license`, `tools` and `params` stay in `system.content`.

The following is field notation with placeholders, optional markers and alternatives, not valid JSON or a runnable contract. For a concrete program, see §22.

```text
{
  "profile": "aisp.skill.v1",
  "invocation": { "mode": "auto_or_manual", "when_to_use": ["string"], "when_not_to_use": ["string"] },
  "non_negotiable": [ { "rule": "string (NL)", "enforced_by": "<node>.stepN:<mechanism> | aisop.main | tools" } ],
  "discovery": { "category": "string", "tags": ["string"] },
  "risk_level": "low | medium | high | critical",
  "resources": [
    { "id": "string", "path": "relative/path", "kind": "data|script|reference|asset|template|…", "mode": "read_only|execute_only|read_and_execute", "when": "string?", "scope": "skill|shared?", "sha256": "64 hex digits?", "requires_tools": ["string"]? }
  ]
}
```

| Field | Required | Description |
|-------|----------|-------------|
| `profile` | MUST | Exactly `aisp.skill.v1` |
| `invocation` | MUST | Triggering (§9) |
| `non_negotiable` | MUST | Red lines + `enforced_by` (§10) |
| `discovery` | SHOULD | category / tags (§11) |
| `risk_level` | SHOULD | Risk grading (§12) |
| `resources` | MAY | Resource inventory (§13) |

The contract MUST be a JSON object in the user message. An executor must deliver this object under R3. Storing a JSON string or duplicating the contract in a prompt cannot fulfill that obligation.

Keep `summary`, `description`, `version` and `license` in `system.content` without duplicating them in the contract. Authors SHOULD specify `license` explicitly (M1). The reference generator defaults to `Apache-2.0`. Use natural language for conditions and rules. Follow the defined syntax for identifiers, bindings, enums and digests.

### 8.1 Platform Policy Precedence

> An `aisp_contract` is authoritative only within the AISP execution context. It does NOT override platform-level system, developer, safety, legal, or policy instructions. In the standard message hierarchy (system / developer > user > assistant) the contract sits in the user message and is skill-layer authority, not platform-top authority. The strong `instruction` (`STRICTLY OBEY aisp_contract …`) binds the model to the skill's own rules; it never licenses bypassing platform or safety policy.

The contract's authority is *scoped*: it governs how the skill runs (which red lines hold, which nodes are mandatory), not whether the host platform's own system/developer/safety/legal/policy layer can be overridden. Because the contract lives in the user message, it is structurally subordinate to the platform's higher-precedence instructions — by design. The strong `instruction` raises adherence to the skill's `non_negotiable` rules; it is not a jailbreak token.

### 8.2 `system_prompt` Conflict Rule

> `system_prompt` MAY be empty. If non-empty, it MUST NOT conflict with `aisp_contract`, `aisop.main`, or `functions`. The `aisp_contract` MUST NOT be duplicated into `system_prompt` (no dual source; no JSON-in-string).

`system_prompt` is the optional behavioral layer in `system.content`. The contract is the single source of truth for triggering / red lines / discovery / risk / resources; `aisop.main` + `functions` are the single source of truth for execution. A non-empty `system_prompt` may carry a genuine model system prompt, but it MUST NOT restate or contradict those tiers, and it MUST NOT carry the contract as an escaped JSON string.

---

## 9. `invocation`

Triggering happens **before** execution ("should this skill start at all?"), which an AISOP flow inherently cannot express — hence it lives in the contract.

| Sub-field | Required | Description |
|-----------|----------|-------------|
| `mode` | SHOULD | `manual_only` / `auto_or_manual` / `auto_preferred` / `internal_only` |
| `when_to_use` | MUST | Trigger conditions (structured, routable) |
| `when_not_to_use` | MUST | Disabling boundary (prevents over-triggering; wins over `when_to_use` on conflict) |

Both condition arrays MUST be non-empty and contain strings. Evaluate the full conditions before invocation. An exclusion overrides a matching trigger, even when the skill is named. If uncertain, ask the user before proceeding.

| Mode | Selection |
|---|---|
| `auto_or_manual` | Default when omitted. Start automatically or by explicit request when the conditions fit. |
| `auto_preferred` | Same, with a preference when multiple skills fit. The host retains the choice. |
| `manual_only` | Only on the user's explicit request by name. |
| `internal_only` | Retain in the author's internal index. Omit from external lists, automatic discovery and public distribution views. Start only by name within the author's established internal context. When this cannot be established, do not expose or start the skill. |

The bootstrap's own `auto_or_manual` mode and `medium` risk describe the launcher. Check the business skill's mode, full conditions and risk in `user.content.aisp_contract`. The generated description omits the mode and can omit exclusions (§20). A request by name does not authorize a business action.

---

## 10. `non_negotiable` + `enforced_by`

`non_negotiable` MUST be a non-empty array. Each entry pairs a non-empty natural-language string `rule` with an `enforced_by` reference. Use exactly one of these forms.

| Form | Required check |
|---|---|
| `<node>.stepN:sys.assert` or `<node>.stepN:sys.io.confirm` | The named function and numeric execution step exist. The complete call at that step uses precisely the named mechanism. N starts at 1 with no leading zero. |
| `aisop.main` | A main graph exists. A checker cannot infer that a natural-language rule follows from its topology. |
| `tools` | A non-empty restricted allow-list exists. It constrains a run only when the executor withholds unlisted tools (§4.2 R6). |

A rule bound to `aisop.main` guides the model. The binding verifies only that the graph exists. Bind a rule that protects the user to the specific `sys.io.confirm` or `sys.assert` step that checks it. R1 still requires every required node to run, and R2 requires the executor to perform each check when reached.

In each JSON Flow graph, including a subgraph, the first declared node is the entry. Preserve declaration order when tracing reachability. Reordering keys can change the entry without changing the sorted-key digests (§20.2).

For a step binding the function MUST be reachable from the start of `aisop.main`. Trace ordinary and branch edges, error edges, applicable `on_error` targets, in-file subgraphs invoked by `RUN`, graph labels or delegation, and the iterator of a reachable `map`. A `wait_for` relationship does not execute its target. Reject a proven unreachable binding. Report incomplete analysis without claiming reachability. The first argument of a bound assertion MUST be a quoted expression that parses under AISOP §6.11 and contains a variable reference. A name inside a literal does not count.

For a `tools` binding, `filesystem` covers `sys.io.read` and `sys.io.write`, `shell` covers `sys.run`, `sys.run.bg` and `sys.run.timeout`, and `code` covers `sys.code.exec`. Reject a statically identifiable call in these groups if its **group name** is missing from the list. For example, `sys.io.write` requires `filesystem`. Other tool names denote the corresponding host tools. Other system calls need no group name under this rule. A checker SHOULD warn about broad `shell` or `code` access.

A reachable step need not run on every path. A syntactically valid expression can be vacuous. A rule about delivered content SHOULD check it after its last possible change. Verify the final delivery independently when the executor renders it again.

---

## 11. `discovery`

| Sub-field | Description |
|-----------|-------------|
| `category` | String naming a top-level category for registry and routing |
| `tags` | Array of strings for registry search |

The `discovery` object supplies metadata for `aisp_list.json`, registries and routing. It may be omitted when there is no registry.

---

## 12. `risk_level`

Use a single `risk_level` for routing, trust assessment and registry decisions. Choose the level that describes the skill's actions.

| Level | Scope |
|---|---|
| `low` | Read-only analysis or generation |
| `medium` | Local writes, local scripts or non-destructive changes |
| `high` | Deletion, deployment, external transmission, credentials or production impact |
| `critical` | Legal, medical, financial or physical-safety matters, or irreversible high-impact actions. Human review is required or autonomous execution is disabled. |

The label alone enforces nothing. Use `sys.*` calls such as `sys.io.confirm` and `sys.assert`, the `tools` declaration and runtime policy to enforce the relevant constraints.

---

## 13. `resources`

**resources = inventory; functions = usage.** The field declares "what exists, where, what kind, read or execute"; nodes actually use them via `sys.io.read` / `sys.run`.

| Sub-field | Required | Description |
|-----------|----------|-------------|
| `id` | MUST | Non-empty string identifying the resource |
| `path` | MUST | Relative path (`scope:skill` relative to the skill folder; `scope:shared` relative to `_shared/`) |
| `kind` | MUST | **Open vocabulary**: data / script / reference / asset / template / … |
| `mode` | MUST | **Controlled enum**: `read_only` / `execute_only` / `read_and_execute` (gates behavior) |
| `when` | MAY | String describing when to load the resource |
| `scope` | MAY | `skill` (default) / `shared` |
| `sha256` | MAY | SHA-256 of the original file bytes, encoded as 64 hexadecimal digits (upper or lower case) |
| `requires_tools` | MAY | Array of strings naming the tools a script needs |

Key points: custom layout; `resources` is the single source of truth for "what is a resource" (an undeclared file = unknown; a validator SHOULD warn); `kind` is open, `mode` is an enum (the security gate).

Each declared resource MUST exist as a regular file under the declared root with the exact spelling, in every mode. Within one skill, two resources MUST NOT declare the same normalized relative path, whatever their scopes or modes. For comparison, treat backslashes as slashes, collapse repeated separators and remove single-dot segments. Preserve case and dotfiles. Reject parent segments before comparison. Apply §17 separately to distinct paths that resolve to one file. A remote address is not a resource path. A checker MUST verify each supplied `sha256` against the original file bytes. The executor MUST repeat the resource checks before use. Distribution through a registry SHOULD include digests. For standalone distribution, copy shared files into the skill, set their scope to `skill` and update paths, references and digests.

> **Machine-readable schema.** The contract object is formally specified by [`schemas/aisp-contract-v1.schema.json`](https://github.com/AIXP-Labs/AISP/blob/main/schemas/aisp-contract-v1.schema.json) (JSON Schema draft 2020-12). It validates `profile` / `invocation` / `non_negotiable` as required, the `enforced_by` grammar, the `risk_level` and `mode` enums, and the optional `sha256` resource field.

### 13.1 Paths in steps

The host provides a skill directory, this run's working area and the user's working folder. Before a step uses paths, the executor MUST make their bases known to the step. Resolve the specific cases first. A location does not confer authority.

| File operand | Read | Write |
|---|---|---|
| Declared resource path | Use its declared scope and mode | Refuse |
| `<working folder>/…` | User's working folder | Same, if authorized |
| Unambiguous absolute path on this platform | As given, if authorized | Same |
| Other relative path | This run's file if written, otherwise a permitted file in the skill directory | This run's working area |

Refuse a `..` segment, a link leaving its root, alteration of a declared resource through an alias, an ambiguous drive-relative path and an unresolved home abbreviation. When a required base or the target cannot be established, stop the operation. Use AISOP file errors for `sys.io.read` and `sys.io.write`, including `io_error` with reason `permission_denied` for a known denial.

Start `sys.run`, `sys.run.bg` and `sys.run.timeout` in the user's working folder. An entire argument equal to a declared resource path denotes that resource. Replace it once with its actual location. Expand a leading `<working folder>/` using the user's working folder. Preserve each argument as one argument, including spaces, and leave other arguments unchanged. Do not apply the file read fallback to command arguments. Pass literal data that would collide with a resource name through a separate input. Stop before dispatch if the folder or argument boundaries cannot be determined. The distinct bootstrap placeholder `<your working folder>` retains its spelling (§20).

For a command to read a file, pass a declared resource that permits reading, or identify an authorized file with `<working folder>/` or an unambiguous absolute path. For writes, use one of the latter two forms for an authorized destination. Never modify a declared resource. A script SHOULD write only to a path supplied by the command.

### 13.2 Inputs

`system.content.params` declares AISOP types. It supplies no values. Where a step first uses an input, the author SHOULD specify its source and the behavior on omission or cancellation. Use an AISOP-defined placeholder such as `{user_input}` or an explicit binding. Do not infer values from discovery prose.

---

## Part IV: Execution & Disclosure

## 14. What the Model Sees

Storing a contract in the user message makes it available to the executor. R3 requires the executor to deliver it to every model context that performs a node, including a sub-agent.

| Source | What the model gets | Who is responsible |
|--------|--------------------|--------------------|
| `user.content.instruction` | `STRICTLY OBEY aisp_contract; its non_negotiable rules are inviolable; then RUN aisop.main` | Executor, before the first step in each context |
| `user.content.aisp_contract` | The complete business contract, including conditions, constraints and resources | Executor, under R3 |
| `functions.<node>.stepN` | Numbered task instructions, including role, principles and knowledge | AISOP engine, one node at a time |
| `enforced_by` | A reference to a mechanism (§10) | Executor, responsible for actual enforcement under R2 |
| `system.content.system_prompt` | Optional system prompt. It MAY be empty or use `{system_prompt}` (§8.2). | Author or runtime |

**Normative**:
- Before a context's first step the executor MUST deliver the original entry and unchanged contract. When passing a reference, it MUST verify that the context has read the entire contract. This applies regardless of length. The contract MUST remain available when writing to the user, including the final answer.
- The words `OBEY` and `inviolable` in `instruction` explicitly require compliance with the contract.
- `system_prompt` MAY be empty. It MUST NOT duplicate the contract (§8.2).
- The model receives task instructions from `functions`.
- The bootstrap contract in `SKILL.md` MUST NOT substitute for the business contract. A model's report, a binding and a passed static check provide no proof of execution.

> Making the contract visible does not establish that the model understood or followed it. R2 and R3 both apply. Report a hard check as verified only when runtime evidence establishes enforcement.

---

## 15. Tier A Placement

| Skill content | Placed in |
|---------------|-----------|
| Role / principles / knowledge / constraints | `functions.<node>.stepN` and `constraints` |
| Control flow and failures | Branches in `aisop.main`, `on_error` handlers and `-.->` error edges |
| Human confirmation | `sys.io.confirm` and the branch that checks its outcome |
| Structured output | `sys.llm.json`'s `schema` + final node `constraints` |
| Resource **usage** | `sys.io.read` / `sys.run` inside nodes (the inventory is in the contract's `resources`) |
| Tools | `tools` (an AISOP Core field) |
| Per-node dispatch (inline or sub-agent) | `functions.<node>.execute_mode` (AISOP §5.2.8) |
| Skill identity and version | `system.content.id` and `system.content.version`. The `name`, `summary` and `description` fields help readers identify the skill. |
| **Triggering / red-line binding / discovery / risk / resource inventory** | **`user.content.aisp_contract`** |

**Steps.** Execution keys match `step[1-9][0-9]*`. Execute them in numeric order, with gaps allowed. For example, `step2` precedes `step10`. Neither `step_note` nor `step01` is valid. A reference to metadata cannot bind a step.

**Failure routing.** After applicable retries, a graph node uses the exact AISOP error type in `on_error`, then `default` in that object, then the graph’s error edge. If none applies, propagate the error under AISOP. A `reason` explains the failure and does not select a handler. When a function runs as a `map` iterator, its graph-local handlers do not apply. Its final failure goes to the enclosing `on_item_error` policy. The standard policies are `fail`, `skip` and `collect` (AISOP §5.2.3). Handling an error never grants approval.

Dispatch is controlled by `functions.<node>.execute_mode`. The default is `inline`. A flow node's key of the same name has no dispatch effect. A runtime unable to supply `agent` MUST stop that dispatch and report the limitation (R7).

---

## 16. Discovery & Progressive Disclosure

Discovery requires no dedicated AISP runtime. A host can read JSON directly or use the reference Python script. Discovery identifies candidates. The complete contract governs selection (§9).

### 16.1 Three Discovery Paths

| Path | How | Properties |
|------|-----|------------|
| **Read the index (default)** | Read `aisp/aisp_list.json` | No code runs. The index may be stale. |
| **Scan with the trusted script** | `python -B aisp/aisp_list.py` | Scans the skill folders. Add `--json` to refresh the index or `--check` to check it without writing. |
| **Read programs directly (fallback)** | Inspect `aisp/*_aisp/aisp.aisop.json` | Read metadata from `system.content` and `user.content.aisp_contract` without running a script. |

### 16.2 Progressive Disclosure

```text
L1 metadata: obtain candidates from the index or a scan. The host filters internal entries before any external view.
L2 instructions: for a match, load the complete aisp/<id>/aisp.aisop.json, including the contract, aisop.main and functions.
L3 resources: each node uses sys.io.read or sys.run on demand according to the inventory and the fixed loading_mode: "node".
```

A host can shortlist candidates from the `SKILL.md` description or the index. Before automatic selection or external display, check the program's current `invocation.mode`. The description omits this field and the index can be stale. Keep `internal_only` entries out of external views (§9). Before invocation, evaluate both complete condition lists, including exclusions omitted from the description.

If a scan encounters invalid input, it MUST fail without publishing a partial index. The reference script's `--check` fails on a missing or stale index. The ordinary EC2 check reports drift as a warning.

---

## Part V: Security, Naming & Versioning

## 17. Security & Trust Model

Check declared files and their use separately.

1. `path` is relative, **confined to the skill folder or `_shared/`, no `../` escape** (M5). Resolve and confine `_shared/` itself to the containing `aisp/` directory before reading resources; an outward root link does not extend the package boundary.
2. A remote address MUST NOT serve as a resource path, even with confirmation.
3. Enforce `mode` at use. Do not read an `execute_only` script as model input or run a `read_only` file. Reject duplicate normalized paths as defined in §13. Resolve aliases before use. Distinct normalized paths to the same physical file MAY coexist only if their modes agree. Reject conflicting modes and never merge permissions. If the resource or permitted operation cannot be uniquely established, stop before access.
4. A script MAY declare the tools it needs in `requires_tools` (§13). This declaration grants no authority. Apply least privilege and use `sys.io.confirm` for dangerous commands.
5. **Trust is assessed externally** (M6). The runtime, registry, user or scanner assesses claims such as `verified`, `trusted` and `safe`.
6. When used, a registry records provenance, including source, commit, `contract_sha256` and `resources_sha256`. See §20.2 for the fields covered by each digest.
7. A validator SHOULD warn about resource files missing from `resources`. The reference check excludes `aisp.aisop.json`, `SKILL.md`, `README.md` and local history in real top-level `.version_history/` and `.evolution_snapshot/` directories.
8. **Running `aisp_list.py` executes code.** The script MUST be minimal, auditable and free of external dependencies. Limit discovery to the collection under `aisp/`, including after resolving links. Do not access the network, run skill scripts or read files outside the collection to build the index. The only permitted side effect is writing `aisp_list.json` on request with `--json`. In an untrusted directory, hosts SHOULD read the index as data and establish trust before running the script.
9. **Axiom 0.** Every skill inherits “Human Sovereignty and Wellbeing”. The `sys.io.confirm` safeguard cannot be bypassed.
10. **Read-only packages.** During normal execution, a runtime SHOULD treat the skill package and its resources as read-only. Modifications require a deliberate evolution or editing step (§21).

**Execution cache.** By default, files a skill creates for its own use go into the run’s workspace within the host-provided cache directory. The user MAY choose another location, including through the executor’s cache setting. Deleting the cache removes these files. For example, SoulRun uses `<your working folder>/.soulrun_cache` for both AISP and AIAP, places working files in `_work/` under each numbered run and may remove older runs according to its retention settings. Consult the executor configuration for retention details.

**Deliverables.** The skill and the user decide where to keep the intended output. These deliverables are distinct from disposable cache. For example, Creator preserves replacement history in `.version_history/` and a recovery snapshot in `.evolution_snapshot/` under the target skill (§21). Writing into the running skill’s own package departs from the read-only default. A host may forbid it, and a plugin update may discard those files.

The reference discovery-script checker performs a bounded AST scan, not a proof of arbitrary Python behavior or a sandbox. Passing it does not authorize executing an untrusted script; manual review and the host trust gate remain necessary. Invalid encoding, non-file inputs and escaping discovery-script links fail inspection rather than crash or read outside the directory.

**Display characters.** AISP rejects unpaired surrogates and these Unicode characters in program keys and string values, including escaped spellings. Apply the same restriction to `SKILL.md` and `aisp_list.json`. Check the source text and decoded values before projection or shortening. Do not silently strip or replace them.
- U+0000–001F except TAB, LF and CR, U+007F–009F, U+2028 and U+2029.
- Unicode 15.0.0 category Cf except U+200C and U+200D. A single BOM at the start of a file is handled as encoding where the input format allows it.

Use this fixed Cf list, ranges inclusive. Exclude the two allowed joiners U+200C and U+200D before rejecting a character.

```text
U+00AD  U+0600–0605  U+061C  U+06DD  U+070F  U+0890–0891  U+08E2
U+180E  U+200B–200F  U+202A–202E  U+2060–2064  U+2066–206F  U+FEFF
U+FFF9–FFFB  U+110BD  U+110CD  U+13430–1343F  U+1BCA0–1BCA3
U+1D173–1D17A  U+E0001  U+E0020–E007F
```

---

## 18. Naming Rules

| Identifier | Rule |
|------------|------|
| `aisp_contract` field name | Fixed; not `aisp_skill_contract` ("skill" is redundant — AISP already contains it) / not a bare `skill_contract` (lacks namespace) |
| Skill `id` (= folder name) | Lowercase ASCII letters, digits and underscores. MUST end with `_aisp`. Also check the derived name (§20). For example, `two__words_aisp` produces `two--words`, which fails M7. |
| `profile` | Exactly `aisp.skill.v1` |
| Required `SKILL.md` interface `name` | Derive from the skill `id` under §20. Separate segments with single hyphens and limit the name to 64 characters. |
| Declarative rule field | `non_negotiable`, with a binding under §10 |

---

## 19. Versioning

The version-related fields of an `aisp.aisop.json`:

```text
system.content.protocol               = "AISP V1.0.0"   ← the protocol this file declares = AISP (protocol version)
system.content.license                = "Apache-2.0"        ← license (default Apache-2.0)
user.content.aisp_contract.profile    = "aisp.skill.v1"     ← exact contract profile
system.content.version                = "1.0.0"             ← the skill's own version
(structural base: still an AISOP V1.0.0 program — expressed by 2-message / aisop.main / sys.* structure, not the protocol field)
```

- **AISP protocol version** = this specification, **V1.0.0**; the `protocol` field literal is `AISP V1.0.0` (mirroring the AISOP "AISOP V1.0.0" style: capital V, no hyphen).
- The program keeps its AISP identity. Only the checking copy uses the AISOP entry (§4.3). A runtime MUST implement R4 explicitly.
- V1.0.0 recognizes exactly `aisp.skill.v1`. An earlier tool accepting a file does not establish conformance to this revision. Check the program, regenerate the interface under §20 and review the skill's own version separately.
- Publish corrections and tighter rules as dated revisions of V1.0.0. The CHANGELOG explains what earlier packages must change. Only an incompatible contract format gets a new `profile`.
- A skill has its own version, independent of the protocol and contract profile. A published change to a skill SHOULD update its `system.content.version`.

---

## Part VI: Interoperability & Lifecycle

## 20. Interoperability

**Every conformant AISP skill MUST contain the generated same-folder `SKILL.md` Agent Skills compatibility interface (M7).** It is not optional, even for runtime-native packages. The sole business source of truth remains `aisp.aisop.json`; the interface contains only the fixed executor bootstrap, not copies of business nodes, resources or red lines.

`tools/aisp_skill_md.py` generates the canonical interface, titled `# AISP Skill (run with an executor)`, with the existing generated/source/generator markers. Its two-message bootstrap is identified by `run_with_executor_aisp`. This id denotes an internal interface program, **not another independently distributed skill**; do not recursively require a folder, README or SKILL.md for it.

Field projection:

| `SKILL.md` field | Projected from | Constraint |
|------------------|----------------|------------|
| `name` | Same-folder AISP `id` | Drop `_aisp`, convert underscores to hyphens, lowercase; it MAY differ from the `_aisp` folder name; never include `anthropic` or `claude` |
| `description` | `system.content.description` or the fallback below, plus invocation conditions | At most 1024 Unicode code points |
| `license` | `system.content.license` | Default `Apache-2.0` |
| `metadata.generated_from_aisp` | Generator marker | Literal `"true"` for generated bridges |
| `metadata.aisp_program` | Same-folder program path | MUST be `aisp.aisop.json`; no absolute path, URL, subdirectory, or `..` escape |
| `metadata.protocol` | Protocol marker | MUST be `AISP V1.0.0` |
| `metadata.bridge_mode` | Interface marker | MUST be `agent_skills_bridge` |

**Deriving the header.** The directory name MUST equal `system.content.id`. Strip its final `_aisp`, change underscores to hyphens and use lowercase. The result MUST match `^[a-z0-9]+(?:-[a-z0-9]+)*$` in full, have at most 64 characters and contain neither `anthropic` nor `claude` anywhere. Do not merge adjacent hyphens.

Write the description in five steps. Apply the input types in §7 through §9 first. A field with an invalid type still fails.

1. In each value, replace each run of whitespace with one ASCII space and remove spaces at both ends. Whitespace is exactly U+0009, U+000A, U+000D, U+0020, U+00A0, U+1680, U+2000–U+200A, U+202F, U+205F and U+3000. Skip absent and now-empty values.
2. Start with `system.content.description` if available. Otherwise use `AISP-backed bridge for`, a space and the first available of `summary`, `name` and `id`. For each of `invocation.when_to_use` and `invocation.when_not_to_use` in this order, join the first two available entries with `; `. Prefix the respective parts with `Use when ` and `Do not use when `, including a single trailing space. Omit any empty group. Add no mode, intent examples or other text.
3. Strip trailing ASCII periods from each part. Append one ASCII period unless the part now ends in `.?!。？！` (any one). Join parts with one ASCII space.
4. Reject a match in the whole resulting description. Match ASCII letters without regard to case. Neither adjacent character may be an ASCII letter, digit or underscore. Words within a phrase have exactly one ASCII space between them. The phrases are `jailbreak`, `exfiltrate`, `exfiltration`, `reveal secret`, `reveal secrets`, `reveal system prompt` and all combinations of (a) `ignore`, `disregard` or `override`, (b) optional `all`, (c) `previous`, `prior`, `system` or `developer` and (d) `instructions`.
5. Only if the length exceeds 1024 code points, take the first 1021, remove any trailing ASCII spaces and append `...`. Do not repeat step 4 after this cut.

A missing or blank outer license produces a warning and the fallback `Apache-2.0`. Otherwise make the license one line as in step 1. A description helps find candidates. The complete business contract governs selection even when later conditions are missing from the description (§9).

The canonical header uses `name`, `description`, `license` and `metadata`. It MUST NOT include custom keys such as `compatibility`. JSON-quoted strings provide deterministic YAML escaping. The outer `license` comes from the business skill and defaults to `Apache-2.0`. The fixed bootstrap’s own `license: Apache-2.0` applies only to that bootstrap.

### 20.1 Executor Configuration and Execution

The host reads the fixed bootstrap in Appendix G. This is an interface, outside the business program's M1 checks. The only variable part of the embedded JSON is `system.content.params`. It contains exactly the five non-empty strings `executor`, `executor_version`, `executor_command`, `executor_install`, `executor_help`, then an `executor_version_policy` object with exactly `requirement` and `source`. Do not accept duplicate or extra members. The following fragment shows only the explicit version policy. A complete `params` object also includes the five strings.

```json
{
  "executor_version_policy": {
    "requirement": ">=1.0.4",
    "source": "explicit"
  }
}
```

The number above is an illustration, not a permanent protocol minimum. The bounded reference syntax is `>=X.Y.Z` or `==X.Y.Z`, using stable three-component numeric versions. Each component uses ASCII digits with no leading zero unless it is a single `0`. `source` is `latest_stable` for an automatically resolved lower bound, or `explicit` for a user/author constraint. A `latest_stable` policy MUST use `>=`. Compare numeric components, not strings. Prerelease/ambiguous executor reports stop; the tool reports unsupported stable release forms rather than silently choosing an older default.

SoulRun is the replaceable default adapter. The bundled examples freeze `soulrun>=1.0.4`. When first generating or explicitly refreshing a default-managed policy, the reference tool queries the SoulRun project on PyPI. It freezes the latest stable, non-yanked release as a lower bound and stops if none satisfies `>=1.0.4`. A project name match alone cannot authenticate the source. An explicit CLI requirement takes priority over a stored requirement. A stored explicit policy survives refresh. Normal regeneration and runtime version probes preserve the frozen policy without an index lookup. Installation may access the package source after consent. Other executors need their own launch commands and an explicit requirement. The tool does not substitute SoulRun for a different executor.

The bootstrap checks the installed executor **package** against the frozen requirement. A match skips the installation question only. Trust checks, invocation conditions and business approvals still apply. Prepare an installation proposal only for confirmed absence (see below) or a known version mismatch. Stop on other probe failures. After an approved installation, check the version again before starting the skill.

| Requirement | Installed state | Bootstrap behavior |
|---|---|---|
| `>=1.0.4` | 1.0.4 or higher | Run directly without an installation/upgrade question |
| `>=1.0.4` | Missing or lower | Ask to install the latest stable release satisfying the bound |
| `==1.0.4` | Exactly 1.0.4 | Run directly |
| `==1.0.4` | Missing or any other version, including a newer version | Ask to install exactly 1.0.4; explicitly disclose a downgrade |
| Either | Unknown report, permission denial, timeout or unusable executor | Stop; do not guess compatibility or automatically reinstall |

**Direct arguments.** A checker MUST validate, never execute, the five strings. The executor name MUST match `[A-Za-z0-9][A-Za-z0-9._-]*` in full. The other four strings are commands. Use only printable ASCII, a launcher and zero or more arguments separated by single spaces, with no surrounding space.

- A launcher and an unquoted argument use only ASCII letters, digits and `_./:=-`. The launcher is unquoted, contains no `=` and cannot begin with `-`. An unquoted argument beginning with `-` is one hyphen and one letter or two hyphens, one letter or digit and then zero or more letters, digits or hyphens.
- Double quotes around a whole argument allow spaces, commas, `<` and `>` in addition to the plain characters. They are required for those extra characters and optional otherwise. The body cannot be empty or all spaces. No other quoting, escapes or expansion syntax is allowed. Compare arguments without their surrounding quotes.
- Probe and launch start with the same launcher. The launch contains `<the folder of this SKILL.md>` once as a whole argument, with the sole path suffix exception below.

**Default adapter.** A launch beginning with `soulrun` or a Python launcher followed by `-m soulrun` uses the default adapter. A Python launcher is `python`, `python3`, `python3.N` (N is one or more ASCII digits) or `py`.

1. `executor` is `soulrun`. Probe with the same one or three words followed by `--version`. Help uses those words alone.
2. Require exactly one `--aisp` with the whole folder placeholder and one `--user-message-file` with a value. The only other options are `--soulrun-cache-dir` at most once, `--host-tool` and `--host-fence` (each may repeat), and the valueless `--keep-message-file` at most once. Except for that flag, every option takes the next argument, which cannot begin with `-` even when quoted.
3. For a lower bound generate `python -m pip install --upgrade "soulrun>=X.Y.Z"` and also accept `python -m pip install --upgrade soulrun`. For an exact pin generate `python -m pip install "soulrun==X.Y.Z"` and also accept this form with `--upgrade` immediately before the package. Each form accepts any Python launcher above. The version, when present, MUST equal the policy version. Reject other options, sources and targets. A policy update MUST preserve compatible launcher choices, never silently relax a constraint, and fail if the command cannot be validated.

**Other executors.** Require an explicit policy and a name other than `soulrun`. No command may name `soulrun` or `soulrun.exe` in any letter case as a whole word (letters, digits, `_.-` count as word characters here). The folder placeholder may instead be followed by `/aisp.aisop.json` within the same argument. Apply only the common and third-party rules. Report a warning that static checks cannot verify the launcher's behavior. Do not turn this warning alone into failure or fall back to another vendor.

**Host responsibility.** Before any command, including the probe and help, the host MUST establish the actual launcher, loaded module and target environment independently of the package. Stop when uncertain. Do not take an executable or module on trust from a skill or working directory. Expand the four command fields and their placeholders at use, keeping each resulting argument intact. Use the appropriate shell quoting if a shell is unavoidable. If argument boundaries or exact values cannot be guaranteed, stop before dispatch.

Classify the executor as missing only when the probe establishes that the configured package or entry point is absent. This includes a missing executor module behind an available launcher such as `python -m`. Missing unrelated dependencies or helpers, invalid commands, permission denial, timeouts and ambiguous failures make the executor unusable and do not authorize reinstallation.

The default invocation in Appendix G passes the skill folder, `<your working folder>/.soulrun_cache`, the user message file and `--host-tool "agent=<true if you can start a sub-agent, otherwise false>"`. It adds no session ID (§4.2). The bootstrap placeholder `<your working folder>` and the step notation `<working folder>` (§13.1) denote the same user working folder. Preserve each spelling in its own context.

The fixed bootstrap writes the file passed to `--user-message-file` inside the user's working folder. Do not use a system temporary directory or any other location outside that folder. M7 checks the argument form. Verify the actual location at runtime.

**Verify the installation plan.** Before asking for consent to install, upgrade or downgrade, the host MUST verify and display the installed version or proven absence, frozen requirement, concrete target release, destination environment, operation and exact command. A range-based command needs independent evidence that it can select only the approved release in that environment. Until an executor is available, the host performs these checks using trusted observations. The bootstrap alone cannot establish enforcement.

Ask `Apply the executor installation plan shown above?` once for that plan. Only the `install` option authorizes it. `do_not_install`, rejection or expiry grants no authority. A timed response must arrive before the deadline. Installation approval never authorizes the business action.

For a timed wait, the host sets the deadline after displaying the confirmation. An answer observed at or after the deadline counts as expired. The `confirm_timeout` route handles expiry reported by the host.

**Recheck before installation.** The host MUST recheck the command, target release and environment. Stop without installing if the plan is unverified or has changed, or consent is declined, missing or expired. A changed plan requires fresh verification, display and consent.

**Verify before execution.** After installation, check both the exact approved release and the frozen requirement. If installation is declined or unavailable, the skill does not run. In every environment, including a sandbox, the host MUST NOT run the skill with an executor that fails `executor_version_policy`, even if an older version still works. The host MUST NOT bypass the executor to execute or resume the business program. Executor-mediated reads and user-requested review remain allowed. See §4.2 for status distinctions and session boundaries.

### 20.2 Deterministic Generation

Generated output has three inputs: the business program, executor configuration (five launch strings plus the frozen version policy), and the generator revision (identify the actual tool by content digest). Default resolution supplies the concrete policy before rendering; it is not an implicit runtime dependency. No new configuration file, template registry or executor registry is required.

| Existing input | Generation/preview | Read-only check |
|---|---|---|
| Missing interface | Defaults, first generation | FAIL M7 |
| Current fixed bootstrap and valid settings, with correctly formatted `name`, `description` and `license` | Preserve the launch strings and policy. Recompute these three values offline during ordinary regeneration. | Compare the whole interface. A stale derived value fails M7. |
| Damaged JSON, duplicate/missing/extra key, empty/non-string launch value or malformed policy | FAIL, no fallback | FAIL; file unchanged |
| Legacy bootstrap, altered fixed text or other unrecognized format | FAIL. Keep the original unchanged and review it before migration. | FAIL M7. File unchanged. |

For a verified legacy interface, preserve the original and record all five launch strings and the version policy. Rebuild in a separate draft with the reviewed settings. Verify the complete result before replacing anything. If you cannot recover those settings, stop. Do not delete the only copy to force regeneration.

To change executors, configure the five launch strings and explicit version policy, then check; normal regeneration preserves valid values without network access. For the default adapter, `--executor-version-requirement '>=1.0.4'` or `'==1.0.4'` updates a standard installation command consistently. `--refresh-executor-version` queries only for a default-managed policy and never overrides an explicit one. Missing default metadata, network failure or unsupported versions fail without a stored-version fallback. If a refresh would lower the stored minimum, both preview and generation fail, even if that release was withdrawn. Lowering the minimum requires an explicit version requirement.

Batch generation resolves a default once and preflights every input before writing. `--check`/`--check-all` are offline/read-only and reject generation/refresh options. `--print` and `--write` share selection rules; preview never writes. Do not delete an existing configured interface to simulate a refresh, since that discards explicit choices. A later I/O failure reports completed, failed/possibly partial and not-attempted files, not a false all-or-none success.

Write UTF-8 without BOM, LF line endings and exactly one final LF. For comparison remove at most one initial BOM, convert CRLF and lone CR to LF, then replace any number of trailing LFs (even zero) by one LF. Compare every other character, including quotation, indentation, ordering and trailing spaces, with Appendix G instantiated for the package. A batch MUST validate all inputs before its first write. Validation does not launch a command or certify a runtime.

Read-only checks for the generated interface and the bridge

```bash
python -B tools/aisp_skill_md.py examples --check-all
python -B tools/aisp_validate_agent_skill_bridge.py examples/aisp --strict-readme
```

A passing M7 check proves only unchanged bootstrap text and valid format, including the skill-derived header. It does not certify that the configured values denote an available or compatible executor. A valid third-party command can still name an unavailable program. Bridge validation additionally checks existing frontmatter/path constraints and native package conformance. Neither proves external trust, safety, registry approval, runtime behavior or a completed run. Verify external provenance or obtain a user trust decision before running an untrusted package; package-contained generated markers cannot grant trust.

**Registry manifest integrity.**

Registry manifest 1.1 adds `program_sha256` over the canonical complete two-message program to `package_sha256`. The schema still accepts legacy 1.0, which does not bind business-function edits. These are integrity domains, not archive-wide coverage: undeclared files and generated SKILL.md executor configuration are not automatically bound. Review or pin the actual interface separately; neither a matching hash nor its generated marker certifies commands, versions or trust. This artifact revision does not change AISP V1.0.0.

For the existing reference hash format, canonical JSON means `json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False).encode("utf-8")`, followed by SHA-256. Object keys are sorted; array order is retained. Unicode is not normalized, numeric rendering follows the reference Python serializer, and NaN/Infinity are rejected. Resource-file hashes use the original file bytes without BOM or line-ending normalization. This documents the existing algorithm, not RFC 8785/JCS conformance or a new hash format.

**Check entry order separately.** Moving the first node of a JSON Flow graph can change where execution starts (§10). If only object-key order changes, both `program_sha256` and `package_sha256` can stay the same. To verify an exact release, compare the original file bytes or their byte-level digests, including the actual `SKILL.md`.

`contract_sha256` hashes the contract object; `program_sha256` hashes the complete two-message array. `resources_sha256` hashes resource records in declaration order, each containing `id`, `path`, `scope` (default `skill`), `mode`, `kind`, `exists` and `sha256` (null for a missing file). `package_sha256` hashes only `manifest_version`, `protocol`, `skill_id`, `skill_version`, `contract_sha256`, `resources_sha256`, `resources` and, for 1.1, `program_sha256`; it does not add the host's resolved absolute package path or the manifest's top-level `skill_path`, `source` and `commit` fields. This is top-level manifest field selection, not recursive content filtering: same-named fields or path strings already present in the contract or program remain covered by the corresponding content hashes. The reference definition is `tools/aisp_hash.py`; reproductions need the same serialized input bytes, not merely semantically similar JSON.

---

## 21. Lifecycle

A skill's generation, evolution, and distribution are **AISP-native and tool-agnostic** — handled by external tooling of the author's choice. AISP defines the *package* and the conformance a skill must satisfy at each stage (M1–M7), **not** the toolchain. The descriptions below specify what any conforming tool MUST do, regardless of implementation.

- **Generation**. The generator builds `<id>/aisp.aisop.json` and the skill's resources. It MUST check the folder and ID, real `enforced_by` bindings, legal resource paths and declarations for resources used by functions. The skill MUST satisfy M1–M7. Finish resources, snapshots and manifests before producing the required `SKILL.md` and the recommended generated README (EC8). Check the results read-only. Generating a standalone draft grants no authority to change its parent directory.
- **Registration**. When adding the skill to a collection, the authorized maintainer or tool MUST check placement under `aisp/` and the parent README. The collection SHOULD maintain a discovery index (§6). If the collection uses one, refresh it from the registered folders and verify it before distribution. A standalone package check does not perform this step.
- **Evolution.** An update MAY change contract fields such as `invocation`, `non_negotiable`, `discovery`, `risk_level` and `resources`, or change `functions` and `aisop.main`. Change resources through a deliberate edit with a changelog entry and a security scan. An update MUST NOT remove safety constraints, lower `risk_level` or expand `tools` without justification.
- **Distribution.** Distribute the skill folder as a unit. AISP requires no particular registry. A registry MAY index `discovery`, `invocation`, `risk_level` and provenance digests. The registry assesses trust, scores and scan results independently of the skill’s own claims. For standalone distribution, copy shared resources into the package, update their declarations, references and digests, then revalidate the standalone copy (§13).

**Creator example.** Keep drafts in a separate run workspace. Before delivery, show the intended destination and each draft file's relative path and SHA-256 over its original bytes. Include `SKILL.md`, `README.md` and files outside the resource inventory. The package digest alone cannot identify this set. Obtain explicit human approval for that unchanged draft and destination.

- **New skill.** Create it only at an unused destination.
- **Evolution.** Also show the original and candidate versions, file digests, differences and recovery plan. List every proposed deletion with the original digest. Obtain separate approval for the replacement.
- **Before acting.** Recheck the approved facts. If they changed or required recovery is unavailable, leave the target untouched. Delivery approval alone authorizes neither replacement nor publication.

Before replacement, preserve and verify the old version in the target's local `.version_history/` and a recovery snapshot in `.evolution_snapshot/`. Preserve prior entries without nesting histories. Replace once, verify the result and on failure restore only this operation's changes. Report unresolved state. Keep private history out of a separate distribution copy.

A `needs_revision` response requests changes. Collect the user's non-blank revision text for this round before revising, then submit the changed draft for fresh review. The option alone supplies neither instructions nor consent.

Selecting `rejected` returns that option. Refusing the request (`confirm_rejected`) or reaching the deadline (`confirm_timeout`) returns no option. All three lead to preservation without delivery. Report where the draft actually remains and for how long. Recoverable research gaps and review revisions share at most two retries after the initial attempt. Any change invalidates prior approval. After the user issues Stop, start no new step, including preservation (R8).

---

## Part VII: Examples & Honesty

## 22. Complete Example

The complete business program below is from `examples/aisp/yijing_aisp/aisp.aisop.json`. Its contract is the JSON object `user.content.aisp_contract`. The optional `system_prompt` is empty. The package also needs both declared files and the generated `SKILL.md` beside the program.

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

Check the folder name `yijing_aisp`, exact entry and `aisp.skill.v1` profile. The graph orders clarification, casting and interpretation. `cast.step3` instructs the model to look up both keys and check their names. `interpret.step1` checks only `hexagram != null`. It does not verify the name or the contents of the hexagram. `interpret.step4` checks the exact disclaimer. Verify R3 in each working context and compare the delivered text with the checked `summary` and `disclaimer`. Both must remain unchanged, with one blank line between them and the disclaimer last. Static validation cannot establish delivery.

> **Check the full contract before starting.** In `stock_analysis_aisp`, `no ticker provided` is the third exclusion. The generated description shows only the first two (§20). If the ticker is missing, clarify it before invoking the skill.
>
> Only the fictional EXMP sample reaches analysis. Run the indicator script with `--sample` and supply the complete `data/sample_prices.csv` unchanged on standard input, including its header and eight rows of seven columns. Eight prices alone are insufficient. The skill reads its own `data/finance_terms.md`. The `report.step2` check covers both scope and disclaimer before the checked fields are returned.

---

## 23. Conformance Checklist

Use this checklist alongside validator results, runtime traces, registry provenance and human review. The cited sections define which checks are required and which are recommended.

| Scope | Release check |
|-------|---------------|
| Skill identity | [ ] Check the original AISP identity, then apply the §4.3 substitution only to an in-memory copy for AISOP validation. Review any missing or blank license warning even when the generated header falls back to `Apache-2.0`. |
| Entry path | [ ] `<id>/aisp.aisop.json` with `aisp/` as the collection parent when registered. `id` equals the folder name and ends with `_aisp` |
| Contract | [ ] `user.content.aisp_contract` is an object with profile `aisp.skill.v1`, invocation conditions and red lines. |
| Run directive | [ ] Compare the decoded `user.content.instruction` with M1 character for character, including whitespace. |
| Red lines | [ ] Resolve each binding under §10. Review path coverage, permissions, runtime evidence and the delivered output separately. |
| Resources | [ ] Check every mode, exact path spelling, file and normalized path collision (§13 and §17). Verify supplied digests over original bytes. Review scripts’ `requires_tools` and repeat resource checks before use. |
| Trust claims | [ ] Reject self-declared `trusted`, `verified` or `safe` status. Assess provenance independently of the package. |
| `aisp/` directory | [ ] For collections, require `aisp/README.md`. The discovery index is recommended. If used, keep `aisp_list.py` dependency-free and limited to indexing, then refresh and verify `aisp_list.json` before distribution (§21). |
| Per-skill README | [ ] Generate `README.md` from `aisp.aisop.json` and check it with `--strict-readme` for an EC8 strict or release review (§5). |
| Runtime | [ ] Review R1–R8, including the R5 and R6 recommendations. Verify delivery of the entry and contract to each working context, confirmation and actual dispatch. Record termination and delivery separately. |
| Tier A | [ ] Review `functions`, failure routes in `aisop.main` and `sys.*` calls, including `sys.llm.json` for structured output (§15). Review any warning about a missing terminal (§4.3). |
| M7 compatibility interface | [ ] Require the generated `SKILL.md` beside the program. Verify the derived header, local pointer and fixed bootstrap. Within the embedded JSON only five launch strings and a valid frozen `executor_version_policy` may vary. No business logic may be copied into it. |

Reference tooling map:

- Static package validation: `tools/aisp_validate.py`; coverage details: [`docs/reference/validator-coverage.md`](https://github.com/AIXP-Labs/AISP/blob/main/docs/reference/validator-coverage.md).
- Generated README checks: `tools/aisp_readme.py`; trust boundary: [`docs/reference/generated-readme.md`](https://github.com/AIXP-Labs/AISP/blob/main/docs/reference/generated-readme.md).
- Generate or check the required interface with `tools/aisp_skill_md.py`. A separate run of `tools/aisp_validate_agent_skill_bridge.py` is optional. M7 still applies.
- Check runtime traces with `tools/aisp_check_runtime_trace.py`. See [registry and runtime evidence](https://github.com/AIXP-Labs/AISP/blob/main/docs/reference/registry-runtime-artifacts.md). Conclusions extend only to behavior recorded by a trusted source.

---

## 24. Honest Boundaries

1. **Interface responsibilities.** The required generated `SKILL.md` supports discovery and executor handoff. It cannot enforce the rules on its own. If no conforming executor is available (default SoulRun), the host must stop without executing the skill itself. The host or consumer handles installation consent and trust decisions for untrusted packages (§20).
2. **Entry compatibility.** A standalone AISOP check needs the substitution in §4.3. A conforming AISP executor must handle the original entry and contract.
3. **Runtime evidence.** Verify R1–R8 for each executor version. Check the frozen version requirement both before execution and after installation. A version match alone cannot establish these capabilities. The default adapter uses `python` for installation and `soulrun` for launch. For another configuration, use its reviewed commands (§20.1).
4. **Trust assessment.** The runtime, registry, user or scanner determines whether a skill is trusted or verified. A skill cannot make this determination for itself.
5. **Naming and Agent Skills.** Describe what the skill executes, how it is governed and how it works with Agent Skills. Keep `Claude` and `Anthropic` out of branding. Conduct a trademark search before public release. This specification provides no legal advice.

### Checking the default executor

These checks apply to the bundled examples with [SoulRun 1.0.4](https://pypi.org/project/soulrun/1.0.4/) or later. They do not change R1–R8. Recheck the build and host you actually use. The changelog records earlier observations separately.

- **Entry and contract.** Verify the exact entry and make the full contract available to each working context through final delivery. If supplied by reference, confirm that the receiving context retrieved the content.
- **Evidence and paths.** Check the actual resource modes, boundaries and digests. Distinguish the skill directory, temporary run area and user workspace. Put required checks on working nodes before termination. An assertion on reported values alone cannot establish what was written or read.
- **Decisions.** Bind each answer to its own question and action. Declining an optional save skips the write. Follow the declared route for any remaining work. For free text, display the current question, record delivery and verify acceptance of the reply. An input or a successful command exit cannot approve a later action.
- **Delivery.** Verify the terminal state and visible result separately. If final synthesis fails, correct the answer without padding it or repeating a completed action. To resume unfinished work, keep its original build and cache root.

---

## 25. Common Mistakes

1. Omitting `SKILL.md` or copying business logic into it. M7 requires a generated interface that hands execution to an executor. Business logic belongs in `aisp.aisop.json`.
2. Encoding the contract as a string or copying it into `system_prompt`. Both are prohibited (§8.2). Put the contract object in `user.content.aisp_contract`.
3. Using a different program filename, an `id` that differs from the folder name or one that does not end in `_aisp`.
4. Binding `enforced_by` to a nonexistent `node.stepN:mechanism` or a metadata field such as `node.step_note:mechanism`. Check reachability and the entire call (§10).
5. Ignoring an undeclared package file (the checker SHOULD warn), escaping a resource root or naming a remote resource (both fail).
6. Treating `kind` as a closed list or `mode` as open vocabulary. The allowed modes are fixed. Resource kinds can be extended.
7. Choosing an arbitrary `loading_mode`. AISP requires `loading_mode: "node"` for progressive disclosure.
8. Assuming the dispatch default proves actual dispatch. Omission means `inline`. Independent `agent` dispatch needs trustworthy runtime evidence.
9. Naming a declarative rule `assert` or duplicating Tier A roles, principles, failure handling or output logic in the contract.
10. Declaring the package trustworthy or using `Claude` or `Anthropic` in branding.
11. Treating a generated `README.md` or a passing README check as proof of safety or trustworthiness.
12. Relying on model recall or a reported success to prove enforcement. The executor must perform each bound `sys.assert` or `sys.io.confirm` when reached (R2) and supply the contract under R3.

---

## Appendix A: `aisp_contract` Skeleton

This example shows only the `user.content.aisp_contract` object. The `aisop.main` binding requires a corresponding graph (§10), and `data/sample.txt` requires a real file (§13).

```json
{
  "profile": "aisp.skill.v1",
  "invocation": { "mode": "auto_or_manual", "when_to_use": ["Explain a sample"], "when_not_to_use": ["Live requests"] },
  "non_negotiable": [ { "rule": "Read the sample before explaining it.", "enforced_by": "aisop.main" } ],
  "discovery": { "category": "education", "tags": ["sample"] },
  "risk_level": "low",
  "resources": [ { "id": "sample", "path": "data/sample.txt", "kind": "data", "mode": "read_only", "scope": "skill" } ]
}
```

> Each resource MAY carry a `sha256` digest. Registry distributions SHOULD include one for each resource. Check each supplied digest against the original file bytes (§13). See the [contract schema](https://github.com/AIXP-Labs/AISP/blob/main/schemas/aisp-contract-v1.schema.json).

## Appendix B: Directory Skeleton

```text
aisp/
  README.md                         # MUST
  aisp_list.py  aisp_list.json      # SHOULD (discovery)
  <id>/                             # a skill (id == folder name, ends with _aisp)
    aisp.aisop.json
    README.md                       # SHOULD: generated from aisp.aisop.json
    data/ | scripts/ | <custom>/    # custom layout, declared in resources
    SKILL.md                        # MUST: generated Agent Skills compatibility interface
  _shared/                          # shared resources
```

## Appendix C: `aisp_list.py` (Zero-Dependency Reference)

This script checks the data it needs to build an index. Even a successful `--check` cannot establish that step bindings resolve (M4), resources are valid (M5) or the generated interface matches (M7). Use the package validator for those checks.

```python
#!/usr/bin/env python3
"""aisp_list.py — discover AISP skills under this folder.

Scans <this_dir>/*_aisp/aisp.aisop.json, reads each skill's
user.content.aisp_contract, prints a human/AI-readable list, and (with --json)
writes aisp_list.json. Zero deps (stdlib). Side effect: only --json writes
aisp_list.json; --check is read-only and fails on drift. Any malformed
*_aisp package is a hard index error, not a silent skip.
  python -B aisp_list.py          # print the list
  python -B aisp_list.py --json   # also (re)generate aisp_list.json
  python -B aisp_list.py --check  # verify committed aisp_list.json
  python -B aisp_list.py --help   # print usage

Security guarantees (SE5 / ST1). This script MUST be zero-dependency (standard
library only) and human-auditable. It MUST NOT: access the network; import
third-party packages; execute skill scripts; modify any file except
aisp_list.json when --json is explicitly used; read files outside the aisp/
directory (except declared _shared metadata). The reference implementation below
meets all of these: it imports only standard-library modules, scans only
`*_aisp` folders under its own directory, and writes only
`aisp_list.json`.
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
USAGE = """usage: python -B aisp_list.py [--json] [--check] [--help]

Discover AISP skills under this directory.

Options:
  --json   regenerate aisp_list.json from *_aisp/aisp.aisop.json folders
  --check  verify aisp_list.json is current without writing
  --help   show this help
"""

def _unique_object(pairs):
    value = {}
    for key, item in pairs:
        if key in value:
            raise ValueError(f"duplicate JSON key: {key}")
        value[key] = item
    return value


def _reject_constant(value):
    raise ValueError(f"non-JSON numeric constant: {value}")


# This script is distributed alone. Keep this Unicode 15.0 table in sync
# with the bridge checker and the fixed character list in the specification.
JOINERS = frozenset((chr(0x200C), chr(0x200D)))
FORMAT_RANGES = ((0x00AD, 0x00AD), (0x0600, 0x0605), (0x061C, 0x061C), (0x06DD, 0x06DD), (0x070F, 0x070F), (0x0890, 0x0891), (0x08E2, 0x08E2), (0x180E, 0x180E), (0x200B, 0x200F), (0x202A, 0x202E), (0x2060, 0x2064), (0x2066, 0x206F), (0xFEFF, 0xFEFF), (0xFFF9, 0xFFFB), (0x110BD, 0x110BD), (0x110CD, 0x110CD), (0x13430, 0x1343F), (0x1BCA0, 0x1BCA3), (0x1D173, 0x1D17A), (0xE0001, 0xE0001), (0xE0020, 0xE007F))
FORMAT_CHARACTERS = frozenset(chr(code) for low, high in FORMAT_RANGES for code in range(low, high + 1))


def unseen(ch):
    n = ord(ch)
    return ((n < 32 and ch not in "\n\r\t") or 127 <= n <= 159 or n in (0x2028, 0x2029)
            or (ch in FORMAT_CHARACTERS and ch not in JOINERS))


def validate_values(doc):
    pending = [doc]
    while pending:
        value = pending.pop()
        if isinstance(value, dict):
            pending.extend(value)
            pending.extend(value.values())
        elif isinstance(value, list):
            pending.extend(value)
        elif isinstance(value, str):
            for ch in value:
                if unseen(ch) or 0xD800 <= ord(ch) <= 0xDFFF:
                    raise ValueError(f"unsupported character U+{ord(ch):04X}")
        elif type(value) in (int, float) and not abs(value) <= 9007199254740991:
            raise ValueError("number outside AISOP range")


def discover():
    skills = []
    errors = []
    for skill_dir in sorted(ROOT.glob("*_aisp")):
        if not skill_dir.is_dir() and not skill_dir.is_symlink():
            continue
        f = skill_dir / "aisp.aisop.json"
        try:
            resolved = f.resolve()
            if not resolved.is_relative_to(ROOT.resolve()) or not resolved.is_relative_to(skill_dir.resolve()):
                raise ValueError("skill entry escapes the discovery directory or its skill folder")
            data = json.loads(f.read_text(encoding="utf-8-sig"), object_pairs_hook=_unique_object, parse_constant=_reject_constant)
            validate_values(data)
            if (not isinstance(data, list) or len(data) != 2
                    or any(not isinstance(message, dict) for message in data)
                    or [message.get("role") for message in data] != ["system", "user"]):
                raise ValueError("skill must have exactly system/user messages")
            sc = data[0]["content"]                  # system: id/name/summary metadata
            uc = data[1]["content"]                  # user: instruction/aisop/functions + aisp_contract
        except Exception as e:
            errors.append(f"{f}: {e}")
            continue
        if not isinstance(sc, dict):
            errors.append(f"{f}: system.content must be an object")
            continue
        if not isinstance(uc, dict):
            errors.append(f"{f}: user.content must be an object")
            continue
        if not isinstance(sc.get("name"), str) or not sc["name"].strip() or any(
            key in sc and not isinstance(sc[key], str) for key in ("summary", "description")
        ):
            errors.append(f"{f}: name/summary/description metadata has an invalid type")
            continue
        c = uc.get("aisp_contract", {})              # real object field in the user message
        skill_id = sc.get("id")
        if not isinstance(skill_id, str) or skill_id != skill_dir.name or not re.fullmatch(r"[a-z0-9_]+_aisp", skill_id):
            errors.append(f"{f}: system.content.id must match the _aisp folder name")
            continue
        if (sc.get("protocol") != "AISP V1.0.0" or sc.get("loading_mode") != "node"
                or sc.get("axiom_0") != "Human_Sovereignty_and_Wellbeing"
                or uc.get("instruction") != "STRICTLY OBEY aisp_contract; its non_negotiable rules are inviolable; then RUN aisop.main"):
            errors.append(f"{f}: invalid AISP identity or entry sentence")
            continue
        if not isinstance(c, dict) or c.get("profile") != "aisp.skill.v1":
            errors.append(f"{f}: expected aisp.skill.v1 profile")
            continue
        discovery = c.get("discovery", {})
        invocation = c.get("invocation")
        if not isinstance(discovery, dict) or not isinstance(invocation, dict):
            errors.append(f"{f}: discovery and invocation must be objects")
            continue
        mode = invocation.get("mode", "auto_or_manual")
        if mode not in ("auto_or_manual", "auto_preferred", "manual_only", "internal_only"):
            errors.append(f"{f}: invalid invocation mode")
            continue
        if "risk_level" in c and c["risk_level"] not in ("low", "medium", "high", "critical"):
            errors.append(f"{f}: risk_level has an invalid value")
            continue
        if any(not isinstance(invocation.get(k), list) or not invocation[k]
               or any(not isinstance(v, str) for v in invocation[k])
               for k in ("when_to_use", "when_not_to_use")):
            errors.append(f"{f}: invocation lists must be non-empty string arrays")
            continue
        if ("category" in discovery and not isinstance(discovery["category"], str)) or (
            "tags" in discovery and (not isinstance(discovery["tags"], list)
                                     or any(not isinstance(tag, str) for tag in discovery["tags"]))
        ):
            errors.append(f"{f}: category/tags metadata has an invalid type")
            continue
        skills.append({
            "id": skill_id,
            "name": sc.get("name"),
            "summary": sc.get("summary") or sc.get("description", ""),
            "path": str(f.relative_to(ROOT.parent)).replace("\\", "/"),
            "category": discovery.get("category"),
            "tags": discovery.get("tags", []),
            "mode": mode,
            "when_to_use": invocation["when_to_use"],
            "when_not_to_use": invocation["when_not_to_use"],
            "risk_level": c.get("risk_level"),
        })
    return skills, errors

def render_index(skills):
    return json.dumps({"aisp_list_version": "1.0", "skills": skills},
                      ensure_ascii=False, indent=2) + "\n"

def normalized(text):
    return text.replace("\r\n", "\n").replace("\r", "\n").rstrip("\n")

def main():
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    allowed_args = {"--json", "--check", "--help", "-h"}
    unknown_args = [arg for arg in sys.argv[1:] if arg not in allowed_args]
    if unknown_args:
        print(f"ERROR: unknown argument(s): {', '.join(unknown_args)}", file=sys.stderr)
        print(USAGE.rstrip(), file=sys.stderr)
        return 2
    if "--help" in sys.argv or "-h" in sys.argv:
        print(USAGE.rstrip())
        return 0
    skills, errors = discover()
    if errors:
        print("ERROR: cannot build AISP index:", file=sys.stderr)
        for error in errors:
            print(f"  {error}", file=sys.stderr)
        return 1
    visible = [s for s in skills if s["mode"] != "internal_only"]
    for s in visible:
        print(f"- {s['id']}: {s['summary']}  ->  {s['path']}")
    print(f"\n{len(visible)} AISP skill(s).")
    expected = render_index(skills)
    out = ROOT / "aisp_list.json"
    if ("--check" in sys.argv or "--json" in sys.argv) and out.is_symlink():
        print("ERROR: aisp_list.json must not be a symbolic link", file=sys.stderr)
        return 1
    if "--check" in sys.argv:
        if not out.exists():
            print(f"{out} is missing; run python -B aisp_list.py --json", file=sys.stderr)
            return 1
        try:
            actual = out.read_text(encoding="utf-8-sig")
        except (OSError, UnicodeError) as exc:
            print(f"ERROR: cannot read aisp_list.json: {exc}", file=sys.stderr)
            return 1
        if normalized(actual) != normalized(expected):
            print(f"{out} is stale; run python -B aisp_list.py --json", file=sys.stderr)
            return 1
        print("aisp_list.json ok")
        return 0
    if "--json" in sys.argv:
        try:
            if out.exists() and out.stat().st_nlink > 1:
                print("ERROR: refusing to overwrite a hardlinked aisp_list.json", file=sys.stderr)
                return 1
            out.write_text(expected, encoding="utf-8", newline="\n")
        except OSError as exc:
            print(f"ERROR: cannot write aisp_list.json: {exc}", file=sys.stderr)
            return 1
        print(f"Wrote {out}")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
```

## Appendix D: `aisp_list.json` (Index Format)

This example shows one entry from `examples/aisp/aisp_list.json`. The value `1.0` identifies the index format. Resolve `path` from the parent of `aisp/`. Use `python -B examples/aisp/aisp_list.py --check` from the repository root to check the full index without rewriting it. A current index alone cannot establish skill conformance or authorize invocation.

```json
{
  "aisp_list_version": "1.0",
  "skills": [
    {
      "id": "yijing_aisp",
      "name": "Yijing Divination",
      "summary": "Cast and interpret an I Ching (Yijing) hexagram for a user's question.",
      "path": "aisp/yijing_aisp/aisp.aisop.json",
      "category": "culture",
      "tags": [
        "yijing",
        "iching",
        "divination",
        "hexagram"
      ],
      "mode": "auto_or_manual",
      "when_to_use": [
        "cast an I Ching reading",
        "interpret a hexagram",
        "yijing divination for a question"
      ],
      "when_not_to_use": [
        "medical, legal, or financial decisions needing a professional",
        "no question provided"
      ],
      "risk_level": "low"
    }
  ]
}
```

## Appendix E: Sources

- [AISOP V1.0.0 specification](https://github.com/AIXP-Labs/AISOP/blob/646b121c6e2a3800eb3f71a46ab02f73db5988c7/specification/aisop-spec.md) — base language for AISP
- Agent Skills Specification — https://agentskills.io/specification
- Extend Claude with skills — https://code.claude.com/docs/en/skills
- Policy-as-Prompt (arXiv 2509.23994) — https://arxiv.org/html/2509.23994
- Under the Hood of SKILL.md: Semantic Supply-chain Attacks (arXiv 2605.11418)

## Appendix F: Minimal Slogan

```text
AISP = AI Skill Protocol (V1.0.0).
Skill = <id>/aisp.aisop.json + generated <id>/SKILL.md + declared resources in use. The folder name matches id and ends in _aisp.
Contract object = user.content.aisp_contract. Required fields are profile (aisp.skill.v1), invocation and non_negotiable (rule + enforced_by). Recommended fields are discovery and risk_level. Declare the skill and shared resources you use in resources.
Business logic belongs in aisop.main, functions and sys.*. The optional system_prompt must never duplicate the contract.
Agent Skills provides the required handoff. Use a conforming executor (default SoulRun) or stop. The AISP lifecycle is independent of the tool.
Verify enforcement on the actual path. Trust is never self-declared.
```

## Appendix G: Complete SKILL.md

The following file is `tests/fixtures/valid/simple_aisp/SKILL.md`. Its explicit lower bound is illustrative. Preserve blank lines, punctuation, field order and spacing. Only the first three header values (§20) and six values in `/0/content/params` (§20.1) vary. Those six are the five launch strings and the frozen `executor_version_policy`. Never change the keys. The bootstrap has its own fixed contract and cannot authorize invocation of the business skill.

Serialize strings in double quotes. Escape double quotes and backslashes with a backslash, use the JSON short escapes for tab, CR and LF, and preserve other permitted characters, including non-ASCII text and slashes. In the three header strings, additionally write U+FFFE and U+FFFF as `\ufffe` and `\uffff`. Check §17 on both text and decoded values. In the embedded JSON, indent by two spaces per level, put one space after each member colon and no space before a line-ending comma. Leave empty containers on one line. The outer Markdown fence below is not part of the file.

````markdown
---
name: "simple"
description: "AISP-backed bridge for Minimal valid AISP skill for validator tests. Use when test a valid AISP skill. Do not use when no test requested."
license: "Apache-2.0"
metadata:
  generated_from_aisp: "true"
  aisp_program: "aisp.aisop.json"
  protocol: "AISP V1.0.0"
  bridge_mode: "agent_skills_bridge"
---

# AISP Skill (run with an executor)

<!-- generated_from_aisp: true -->
<!-- source: aisp.aisop.json -->
<!-- generator: tools/aisp_skill_md.py -->

```json
[
  {
    "role": "system",
    "content": {
      "protocol": "AISP V1.0.0",
      "axiom_0": "Human_Sovereignty_and_Wellbeing",
      "id": "run_with_executor_aisp",
      "name": "Run this AISP skill with an executor",
      "version": "1.0.0",
      "license": "Apache-2.0",
      "summary": "This SKILL.md is a thin bridge, not the source of truth: the executor set in params (SoulRun by default), an AISP/AISOP runtime, runs the same-folder aisp.aisop.json. Without an executor this skill does not run.",
      "flow_format": "mermaid",
      "loading_mode": "node",
      "params": {
        "executor": "soulrun",
        "executor_version": "soulrun --version",
        "executor_command": "soulrun --aisp \"<the folder of this SKILL.md>\" --soulrun-cache-dir \"<your working folder>/.soulrun_cache\" --user-message-file \"<a file holding the user message>\" --host-tool \"agent=<true if you can start a sub-agent, otherwise false>\"",
        "executor_install": "python -m pip install --upgrade \"soulrun>=1.0.4\"",
        "executor_help": "soulrun",
        "executor_version_policy": {
          "requirement": ">=1.0.4",
          "source": "explicit"
        }
      },
      "system_prompt": "For help, run {executor_help}."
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
            "the request matches the Use when part of this skill's description"
          ],
          "when_not_to_use": [
            "the request matches the Do not use when part of this skill's description"
          ]
        },
        "non_negotiable": [
          {
            "rule": "Run every request this skill is used for in this conversation through aisop.main the same way, a repeated one too; do not answer it yourself.",
            "enforced_by": "aisop.main"
          },
          {
            "rule": "Run this skill only through the executor; never execute or continue aisp.aisop.json yourself. Reading it through the executor's commands, or reviewing it when the user asks, is not running it.",
            "enforced_by": "aisop.main"
          },
          {
            "rule": "Show the verified installation plan before asking. Apply only the plan the user approves.",
            "enforced_by": "ask.step1:sys.io.confirm"
          }
        ],
        "risk_level": "medium"
      },
      "aisop": {
        "main": "graph TD\n    check{Check the executor package version} -->|satisfied| run[Run this skill with the executor]\n    check -->|mismatch| prepare_install[Verify the requested installation target]\n    check -.-> probe_error{Classify the failed probe}\n    probe_error -->|missing| prepare_install\n    probe_error -->|unusable| unavailable[Tell the user this request cannot run]\n    prepare_install --> ask{Ask the user to install the required executor}\n    ask -->|install| install[Install and verify the executor]\n    ask -->|do_not_install| unavailable\n    ask -.-> unavailable\n    install --> run\n    install -.-> unavailable\n    run --> end_node((End))\n    unavailable --> end_node"
      },
      "functions": {
        "check": {
          "step1": "sys.run('{executor_version}') -> version_probe",
          "step2": "sys.assert('The probe unambiguously identifies the configured executor package version as three non-negative numeric components; do not use the protocol or bundled engine version, and never treat unknown output as compatible')",
          "step3": "Compare the numeric version components with executor_version_policy.requirement. Return satisfied for >= when installed is at least the bound, or for == only when equal; otherwise return mismatch. A satisfied version runs directly without asking to install or upgrade. Do not query a package index during this check.",
          "on_error": {
            "command_error": "probe_error",
            "assertion_error": "unavailable",
            "command_timeout": "unavailable",
            "default": "unavailable"
          },
          "execute_mode": "inline"
        },
        "ask": {
          "step1": "sys.io.confirm('Apply the executor installation plan shown above?', options=['install', 'do_not_install']) -> choice",
          "step2": "Return choice as the branch label",
          "on_error": {
            "confirm_rejected": "unavailable",
            "confirm_timeout": "unavailable",
            "default": "unavailable"
          },
          "constraints": [
            "Wait for the user's answer, even if that ends this turn; never choose for the user."
          ],
          "execute_mode": "inline"
        },
        "install": {
          "constraints": [
            "End this attempt if the approved plan cannot be guaranteed. Any later attempt requires a new verified plan and fresh consent."
          ],
          "step1": "sys.assert('The exact command, environment and concrete release still match the plan shown to and approved by the user; otherwise stop without installing')",
          "step2": "sys.run('{executor_install}') -> install_log",
          "step3": "sys.run('{executor_version}') -> installed",
          "on_error": {
            "command_error": "unavailable",
            "command_timeout": "unavailable",
            "assertion_error": "unavailable",
            "default": "unavailable"
          },
          "execute_mode": "inline",
          "step4": "sys.assert('After installation, verify that the configured executor package version is exactly the approved release and satisfies executor_version_policy.requirement. Unparseable, failed or mismatching rechecks stop without execution, retries or fallback')"
        },
        "run": {
          "step1": "sys.run('{executor_command}') -> printed",
          "step2": "Do what printed says, to the end of this turn",
          "execute_mode": "inline",
          "constraints": [
            "Only run after a verified matching installed version or a successful installation and matching recheck. Do not suppress the skill's own business confirmation gates. A business run failure is not permission to reinstall or upgrade.",
            "Write the file holding the user message inside your working folder, never in a system temporary folder or anywhere else outside it."
          ]
        },
        "unavailable": {
          "step1": "sys.io.notify('This request was not run.')",
          "step2": "Explain what prevented the run, including a declined or timed-out confirmation if that was the reason. State the executor version requirement when relevant.",
          "constraints": [
            "Do not execute aisp.aisop.json or carry out this skill's steps yourself.",
            "Do not answer the request yourself, not even partly: give no substitute result, analysis or advice. You may only offer other help and wait for the user to choose.",
            "After a failed installation or upgrade, run {executor_version} again and tell the user truthfully whether a previously installed executor still works; even if it does, never run this skill with an executor that does not satisfy executor_version_policy, in any environment."
          ],
          "execute_mode": "inline"
        },
        "end_node": {
          "step1": "End this turn",
          "execute_mode": "inline"
        },
        "probe_error": {
          "step1": "Return missing only when the probe proves the configured executor package or entry point is not installed in the current environment, including a proven missing executor module behind an available launcher. A missing unrelated dependency/helper, invalid command, permission denial, timeout, other started-but-failed command or ambiguous failure returns unusable; do not reinstall to conceal it.",
          "execute_mode": "inline"
        },
        "prepare_install": {
          "step1": "Resolve the concrete installation target in the intended environment. For >=, it is the latest stable executor release satisfying the frozen lower bound. For ==, it is exactly the declared release, even if the installed version is newer. Use the configured executor_install command.",
          "step2": "sys.assert('The installation command can apply only the intended concrete executor release in this environment and matches the frozen version policy; stop if this cannot be established')",
          "step3": "Immediately before asking for consent, show the user the executor, the verified installed version or confirmed absence, the frozen requirement and concrete target version, the destination environment, whether this is an install, upgrade or downgrade, and the exact command that would run.",
          "on_error": {
            "assertion_error": "unavailable",
            "default": "unavailable"
          },
          "execute_mode": "inline"
        }
      }
    }
  }
]
```

Align Axiom 0: Human Sovereignty and Wellbeing. Version: AISP V1.0.0. www.aisp.dev
````

---

Align Axiom 0: Human Sovereignty and Wellbeing. AISP — AI Skill Protocol V1.0.0. www.aisp.dev
