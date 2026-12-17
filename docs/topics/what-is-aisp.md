# What is AISP?

The AI Skill Protocol (AISP) defines how to package, discover and invoke a reusable skill. Authors declare rules in a contract and identify the checks their executor should perform. Reviewers can inspect the package before running it and compare the declared behavior with what happened.

---

## The Problem

An Agent Skills host can find a candidate through `SKILL.md`. To decide whether to run it, inspect the program, the rules protecting its actions and the files it can use.

### 1. Prose Skills Give No Executable or Governable Guarantee

A prose `SKILL.md` describes *what to do*. Its frontmatter and package layout can be validated, and hosts may provide their own controls; that does not by itself supply AISP's executable graph, required-node topology or contract bindings. AISP adds those structures while retaining the Agent Skills interface.

### 2. Trust by Prose

To review “always confirm before deleting”, locate the confirmation call and trace every path to deletion. Then check the executor's records for the decision on the actual target. A `verified` label supplied by the skill itself cannot answer either question.

### 3. Supply-Chain Risk of SKILL.md

Inspect scripts, templates, data and launch commands before execution. Check the resource inventory against the actual files. Verify the launcher and module even before the bootstrap probes an installed version.

---

## What is AISP?

AISP is an executable, governable skill package built on AISOP and bridged to agent platforms through the Agent Skills standard. Its business body is a real AISOP program; the generated same-folder SKILL.md is a required compatibility interface, not business truth:

```text
A native AISP skill =
    one folder  (folder = skill; folder name = id; MUST end with _aisp)
  + aisp.aisop.json  (an AISOP program: contract + execution graph + nodes + sys.*)
  + SKILL.md  (required generated compatibility interface, M7)
  + custom resources (data/ scripts/ … declared in aisp_contract.resources)
  + optional sibling aisp/_shared/ resources (declared with shared scope)
```

The skill's business source **is** the program. Its contract, `user.content.aisp_contract`, is a real JSON object in the user message carrying triggers, red-line bindings, discovery, risk and resource inventory. A rule bound to `aisop.main` guides the model. M4 checks only that the graph exists for that binding. R1 still requires the executor to run required nodes without bypassing confirmation.

For a promise such as “ask before saving”, bind the rule to the exact `sys.io.confirm` step and verify that the executor obtained approval for the write. R2 requires actual assertions and confirmations when reached. A `tools` list constrains the run only when the executor enforces permissions (R6).

AISP does not rebuild an engine. Execution builds on **AISOP** (AISP's only base). Its lifecycle (generation / evolution / distribution) is AISP-native and tool-agnostic. AISP defines only the *package*.

---

## AISP vs Agent Skills

| | Agent Skills (`SKILL.md`) | **AISP (this protocol)** |
|---|---|---|
| Nature | Prose instructions + progressive disclosure | **Executable flow and governance** with checkable bindings and separate evidence of runtime enforcement |
| Red lines | Sentences the model is asked to follow (soft) | M4 checks `non_negotiable` references. Execution requires independent evidence. |
| Trust | Can self-declare `verified` / `safe` | **Never self-declared** (M6); judged by registry / scanner / user |
| Body | Markdown prose | An `aisp.aisop.json` program with the AISP entry and AISOP V1.0.0 execution semantics (§4.3) |
| Standardization | Cross-vendor open standard | AISP packaging plus a **required generated same-folder compatibility interface** |
| Relationship | — | **Complementary**, not a replacement |

Public framing: **"AISP is an executable, governable skill package built on AISOP and bridged to agent platforms through the Agent Skills standard."**

---

## Core Architecture

An AISP skill has two tiers — the *execution* tier (heavy) and the *contract* tier (lean).

| Tier | Holds | Where |
|------|-------|-------|
| **Tier A — execution** | flow / steps / role / principles / knowledge / failure / confirmation / validation / structured output / resource **usage** / tools / state | `aisop.main` + `functions` + `sys.*` + `tools` / `params` |
| **Tier S — contract** | triggering / red-line binding / discovery / risk / resource **inventory** | `user.content.aisp_contract` (a real object) |

The contract holds only what the execution tier cannot express, or what a consumer needs to know in advance. Everything else lives in Tier A.

---

## The Layered Chain

AISP builds on AISOP. A conforming executor runs the skill.

### aisop.dev — Execution

AISOP defines graph syntax, the `sys.*` family and the system/user execution model. Use the exact AISP sentence and `aisp.skill.v1` profile. Only the language check substitutes `RUN aisop.main` in a copy (§4.3). Invalid AISP input must never fall back to ordinary AISOP execution.

### aisp.dev — Skill-Package (this protocol)

Defines the package itself: the folder-per-skill structure and `_aisp` suffix, the `aisp_contract` schema, discovery (`aisp_list.py` / `aisp_list.json`), and the `enforced_by → sys.*` red-line binding.

### soulrun.dev — Executor (Default, Replaceable)

The bundled examples use [SoulRun](../guides/run-your-first-skill.md) with `soulrun>=1.0.4`. A skill can use any conforming AISP/AISOP executor. A host can discover a skill before it has an executor. To run it, the host must hand it to an executor that reads the contract, follows the graph, enforces blocking gates and dispatches agent nodes independently. If none is available, stop. Check the run's terminal state and actual delivery separately from the command's exit status.

```text
DEFINES   →  aisop.dev   (the execution language a skill is written in)
PACKAGES  →  aisp.dev    (the skill package: folder, contract, discovery, red lines)
EXECUTES  →  soulrun.dev (default reference executor; other conforming executors allowed)
```

---

## AISP in the Skill Stack

```text
┌─────────────────────────────────────────┐
│  HSAW / Axiom 0                          │  Human Sovereignty and Wellbeing
├─────────────────────────────────────────┤
│  ★ AISP — Skill-Package Layer            │  folder + aisp_contract + discovery
├─────────────────────────────────────────┤
│  AISOP — Execution Layer                 │  .aisop.json + sys.* (the skill body)
├─────────────────────────────────────────┤
│  Executor                               │  SoulRun by default; replaceable
└─────────────────────────────────────────┘
```

AISP requires a generated `SKILL.md` in the same folder as the business program (M7). Agent Skills hosts can use this interface to discover the skill and hand it to a conforming executor. See [how the interface is generated and checked](interoperability-with-agent-skills.md).

---

## Key Features

| Feature | Description |
|---------|-------------|
| **Executable Skill IR** | The skill body is a real AISOP V1.0.0 program, not another `SKILL.md`. The skill is the program. |
| **Contract in the user message** | The executor must deliver the original entry and complete business contract to every working model context, including sub-agents, before its first step. Verify that any supplied reference has been read. Keep the contract available through the final answer (R3). |
| **Policy-as-code red lines** | `non_negotiable.enforced_by` binds rules to checkable mechanisms; actual hardness depends on runtime enforcement. |
| **Folder-per-skill, `_aisp` suffix** | The folder name equals `id` and ends with `_aisp`. [Copy shared dependencies into the skill](resources.md#_shared-scope) before standalone distribution. |
| **Runtime-independent discovery** | `aisp_list.py` (zero-dependency) + `aisp_list.json` index + glob fallback. |
| **Two tiers** | Heavy execution (Tier A) / lean contract (Tier S); no duplication. |
| **Conformance** | M1–M7 package checks, R1–R8 runtime requirements, SE/ST security and EC ecosystem rules. Runtime claims require independent evidence. |
| **Required `SKILL.md` interface** | M7 requires the generated same-folder executor bootstrap, with no opt-out. One version condition chooses direct execution or a consented, rechecked installation; business logic remains in the AISP program. |
| **Axiom 0 enforcement** | Every skill inherits "Human Sovereignty and Wellbeing"; `sys.io.confirm` is forced-blocking. |

---

## Next Steps

- [Core Concepts](core-concepts.md) — the skill folder, the two tiers, the file anatomy.
- [The Skill Contract](skill-contract.md) — a deep dive into `user.content.aisp_contract`.
- [enforced_by & sys.*](enforced-by-and-sys.md) — how red lines become real guarantees.
- [Getting Started](../guides/getting-started.md) — your first steps with AISP.

---

Align Axiom 0: Human Sovereignty and Wellbeing. AISP — AI Skill Protocol V1.0.0. www.aisp.dev
