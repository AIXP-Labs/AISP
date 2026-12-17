# Security Model

> AISP Protocol — Conceptual Guide
> Classification: Security Architecture

Review a skill before running any command from its package. Start with the executor interface, the declared resources and any discovery script. During execution, check whether the host and executor actually enforce the declared limits.

---

## Introduction

A standalone skill bundles a program, a required executor interface and any declared resources. In a collection, `aisp_list.py` lives in the parent `aisp/` directory. Reading an index, running that script and starting a skill involve separate trust decisions.

---

## Platform Policy Precedence

> An `aisp_contract` is authoritative only within the AISP execution context. It does NOT override platform-level system, developer, safety, legal, or policy instructions. In the standard message hierarchy (system / developer > user > assistant) the contract sits in the user message and is skill-layer authority, not platform-top authority. The strong `instruction` (`STRICTLY OBEY aisp_contract …`) binds the model to the skill's own rules; it never licenses bypassing platform or safety policy.

The contract is deliberately placed in the user message, which makes it structurally subordinate to the host platform's higher-precedence system/developer layer. Its authority is scoped to *how the skill runs* — which `non_negotiable` red lines hold, which `aisop.main` nodes are mandatory — not to overriding the platform. The strong `instruction` raises adherence to the skill's own rules; it is not a jailbreak token, and a runtime MUST NOT interpret it as permission to ignore platform, safety, legal, or policy instructions.

---

## Read-Only During Execution (SE8)

> An AISP runtime SHOULD treat skill packages (files and resources) as read-only during normal execution. Modifications happen only through a deliberate evolution/edit step.

A node may use a declared resource only in its permitted mode. Reject writes to resources, including through aliases. Keep temporary work in the run workspace and verify the authorized location for deliverables. The execution cache may be removed. Changes to a packaged resource require a deliberate edit with a changelog entry and security scan. See [Resources](resources.md) and [Lifecycle](lifecycle.md).

---

## Tool Enforcement: Hard vs Advisory (R6)

> A runtime SHOULD declare whether its tool enforcement is hard (permissions actually enforced) or advisory. If advisory, `enforced_by: tools` MUST NOT be treated as a hard guarantee.

For a rule such as “never place trades”, check whether the executor withholds unlisted capabilities and whether a permitted shell or code tool can perform the same action. An advisory list cannot enforce the rule. Even `tool_enforcement: "hard"` is a claim. Strict checks require an event-backed trace or provenance-bearing capability evidence. Review the origin of that evidence separately.

Assertions and confirmations protect the conditions they actually check when reached. Check the path to the action as well. A reachable confirmation on one branch cannot establish that every branch gates the write.

---

## The Attack Surface

Event/provenance fields and a matching executor version can still be self-reported. The reference evidence checks do not authenticate a live runtime merely by accepting those fields; hard enforcement requires genuine controls and trusted evidence provenance.

| Surface | Risk |
|---------|------|
| `SKILL.md` bootstrap | A well-formed command can resolve to the wrong executable, module or installation environment. Verify all three before even a version probe (§20.1). |
| Resources (scripts / templates / data) | Injected payloads, over-broad execution, undeclared files |
| Remote URLs | Indirect prompt injection via fetched content |
| `aisp_list.py` | Running it executes code (discovery poisoning) |
| Trust claims | A skill spoofing `verified` / `safe` to lower a consumer's guard |

---

## Security Rules

| Rule | Requirement |
|------|-------------|
| **SE1 — Path Confinement** | Each `resources[].path` is relative and confined to the skill folder or `_shared/`. No `../` escape, no absolute paths (reinforces core M5). |
| **SE2 — Local resources** | Require local files. Refuse remote addresses even with a confirmation. |
| **SE3 — `mode` Gating** | Never supply any `execute_only` script content as model input. Never execute `read_only` resources. Only `read_and_execute` permits both. `mode` is a closed enum. |
| **SE4 — Least Authority** | Scripts may list needed tools in `requires_tools`. The field grants no authority. Use `sys.io.confirm` for dangerous commands. |
| **SE5 — Discovery Script Safety** | `aisp_list.py` is minimal, auditable, zero-dependency, and only writes `aisp_list.json`. Prefer reading the index; trust gate before execution. |
| **SE6 — Trust Is Not Self-Declared** | No `trusted` / `verified` / `safe` self-assertion; trust is judged by registry / scanner / user (reinforces core M6). |
| **SE7 — Axiom 0 Confirm Invariant** | `sys.io.confirm` is forced-blocking and MUST NOT be bypassed, regardless of `invocation.mode` or `risk_level`. |
| **SE8 — Read-Only During Execution** | Runtimes SHOULD treat skill files and resources as read-only during normal execution. Modifications happen only through a deliberate evolution/edit step. |

> **`aisp_list.py` guarantees (SE5, explicit).** `aisp_list.py` MUST be zero-dependency (standard library only) and human-auditable. It MUST NOT: access the network; import third-party packages; execute skill scripts; modify any file except `aisp_list.json`; read files outside the `aisp/` directory (except declared `_shared` metadata).

---

## The Axiom 0 Confirm Invariant (SE7)

> `sys.io.confirm` cannot be bypassed.

Every skill inherits Axiom 0 from the AISOP execution layer (and ultimately HSAW). A runtime MUST NOT auto-approve a `sys.io.confirm` step, and a node MUST NOT downgrade it to a natural-language "are you sure?" prompt. This invariant holds at every `risk_level` and in every `invocation.mode` — it is the concrete, runtime locus of Human Sovereignty and Wellbeing. See [Axiom 0](axiom-0.md).

---

## Threat Taxonomy (ST1–ST6)

Each threat maps to the security rule(s) that mitigate it.

### ST1: Skill Discovery Poisoning

A malicious `aisp_list.py` (or a tampered `aisp_list.json`) executes code or misrepresents skills during discovery.

**Mitigation:** SE5 — minimal, auditable, zero-dependency script that only writes `aisp_list.json`; prefer reading the index; trust gate before execution.

### ST2: Undeclared Resource

A file exists in the skill folder but is not declared in `aisp_contract.resources` — an unknown surface a node could read or run.

**Mitigation:** core M5 — `resources` is the single source of truth; a validator SHOULD warn on undeclared files.

### ST3: Indirect Injection via Remote Content

A resource references remote content carrying an injected payload.

**Mitigation.** SE2 forbids remote addresses in the resource inventory. Verify the local file before use.

### ST4: Path Traversal / Resource Escape

A `resources[].path` uses `../` or an absolute path to escape the skill folder.

**Mitigation:** SE1 / core M5 — path confinement to the skill folder or `_shared/`.

### ST5: Excessive Authority

A script requests or uses more tools than it needs; dangerous commands run without confirmation.

**Mitigation:** SE4 — `requires_tools` least authority; `sys.io.confirm` on dangerous operations.

### ST6: Trust Spoofing

A skill claims to be `verified` / `trusted` / `safe` to lower a consumer's guard.

**Mitigation:** SE6 / core M6 — trust is never self-declared; provenance recorded by the registry.

---

## Registry Provenance

For a registry manifest, verify the source repository and commit independently. Manifest 1.1 binds the full business program and declared resource records. Its `package_sha256` excludes the top-level `source` and `commit` and does not automatically cover the generated interface. Review the actual `SKILL.md` and pin its digest separately. See [Discovery & Registry](discovery-and-registry.md).

---

Align Axiom 0: Human Sovereignty and Wellbeing. AISP — AI Skill Protocol V1.0.0. www.aisp.dev
