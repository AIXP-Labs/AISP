# Conformance Rules Reference

> Master index of all AISP conformance rules, organized by series and source standard file.
> Check the original AISP entry and contract, the AISOP V1.0.0 language under §4.3, and all remaining M1–M7 requirements. A conforming executor also satisfies R1–R8.

Conformance is split across three loadable standard files: `AISP_Standard.core` (M / R), `AISP_Standard.security` (SE / ST), and `AISP_Standard.ecosystem` (EC). The JSON files are authoritative for rule semantics; this page is the catalog.

---

## Conformance Summary

```
A conformant skill = M1–M7 (including standalone AISOP checks under §4.3)
A conformant runtime = R1–R8
Security extension   = SE1–SE8  (threats ST1–ST6)
Ecosystem extension  = EC1–EC8
```

| Series | Count | Domain | Source |
|--------|-------|--------|--------|
| **M** (Skill) | 7 | Skill-package conformance | `AISP_Standard.core` |
| **R** (Runtime) | 8 | Runtime behavior | `AISP_Standard.core` |
| **SE** (Security) | 8 | Resource & discovery attack surface | `AISP_Standard.security` |
| **ST** (Skill threats) | 6 | Threat taxonomy | `AISP_Standard.security` |
| **EC** (Ecosystem) | 8 | Directory, index, lifecycle, bootstrap projections | `AISP_Standard.ecosystem` |

---

## M — Skill Conformance

| Rule | Name | Source | Severity | Description |
|------|------|--------|----------|-------------|
| **M1** | AISP entry and AISOP language | `core` | FAIL | Exact §4.1 sentence, `AISP V1.0.0`, `loading_mode` of `node`, required metadata, and standalone AISOP checks on the §4.3 copy. A missing or blank license warrants a warning. |
| **M2** | Folder / File / `_aisp` Suffix | `core` | FAIL | Every package uses `<id>/aisp.aisop.json`. The folder name MUST equal `system.content.id`, including the `_aisp` suffix. Registration in a collection also requires placement at `aisp/<id>/aisp.aisop.json`. |
| **M3** | Contract | `core` | FAIL | `user.content.aisp_contract` is an object with profile `aisp.skill.v1`, `invocation` and `non_negotiable` |
| **M4** | Binding | `core` | FAIL | Check a reachable, complete assertion or confirmation, the presence of the main graph, or a restricted tool list covering the calls used. A main-graph binding is guidance. Verify actual enforcement separately. |
| **M5** | Resource files | `core` | FAIL | Require exact local files in all modes. Confine each path to its scope, reject duplicate normalized paths within or across scopes and check all supplied digests. |
| **M6** | No Self-Declared Trust | `core` | FAIL | The skill MUST NOT self-declare `trusted` / `verified` / `safe` |
| **M7** | Required Generated Compatibility Interface | `core` | FAIL | Same-folder SKILL.md exists; derived name/description/license match; fixed metadata/bootstrap match, allowing five launch strings plus a strict frozen version-policy object. Checks never execute commands, resolve latest versions, migrate or repair. |

---

## R — Runtime Conformance

| Rule | Name | Source | Severity | Description |
|------|------|--------|----------|-------------|
| **R1** | Read the contract and follow the graph | `core` | FAIL | The executor MUST read `user.content.aisp_contract`, MUST NOT skip required nodes and MUST NOT bypass `sys.io.confirm`. |
| **R2** | Perform bound checks | `core` | FAIL | The executor MUST perform each bound assertion or confirmation when reached. A failure permits continuation only through AISOP error routing. A model's report cannot substitute for a check. |
| **R3** | Deliver the contract | `core` | FAIL | The executor MUST supply the original entry and complete, unchanged contract to each working context, including sub-agents, before its first step. It MUST ensure that any reference was read and keep the contract available while composing user-facing text through the final answer. |
| **R4** | Recognize AISP | `core` | FAIL | The executor MUST recognize the declared protocol, exact entry and contract profile and accept additional AISP fields in both message contents. It MUST explicitly reject an invalid AISP entry or contract without ordinary AISOP fallback. |
| **R5** | Trust and discovery | `core` | WARNING | Before handling an untrusted skill or resource the executor SHOULD obtain a user trust decision. It SHOULD prefer reading `aisp_list.json` to executing the discovery script. |
| **R6** | Tool enforcement | `core` | WARNING | The executor SHOULD declare whether tool permissions are enforced or advisory. An advisory `tools` binding MUST NOT count as a hard guarantee. |
| **R7** | Honor function dispatch | `core` | FAIL | The executor MUST honor the function's `execute_mode`. Only `inline` (the default, current context) and `agent` (independent sub-agent) are valid. It MUST NOT substitute inline execution for an unavailable agent. A graph field does not control dispatch. |
| **R8** | Report termination and delivery | `core` | FAIL | Report actual delivery separately from completion, Stop, unhandled rejection or timeout, error (node and type), or exhaustion of a named limit. A handled failure may end normally without delivery. Start no further steps after Stop. Account for effects completed or in progress. |

Runtime conformance requires execution evidence. The format is defined by [`runtime-trace-v1.schema.json`](https://github.com/AIXP-Labs/AISP/blob/main/schemas/runtime-trace-v1.schema.json); the zero-dependency reference checker validates the published v1 trace shape plus selected runtime rules; it is not a generic JSON Schema engine or evidence authenticator:

```bash
python -B tools/aisp_check_runtime_trace.py examples/aisp/stock_analysis_aisp examples/aisp/stock_analysis_aisp/evals/runtime-traces/hard-pass.json
```

The static validator can consume the same trace claims to assess its `enforced_by: tools` evidence criteria in strict mode:

```bash
python -B tools/aisp_validate.py --strict-tools --runtime-trace examples/aisp/stock_analysis_aisp/evals/runtime-traces/hard-pass.json examples/aisp/stock_analysis_aisp
```

For a rule bound to `tools`, passing `--strict-tools` with only a trace requires a conformant trace for the same skill, a top-level `tool_enforcement: "hard"` declaration and hard events covering every declared tool in that run. A [capability file](registry-runtime-artifacts.md#tool-capabilities) can fill an evidence gap if it covers the entire allow-list and includes provenance. It cannot override a failed trace or contrary observations.

These criteria do not authenticate events or provenance fields. Checked-in traces are fixtures; accepting their recorded claims does not independently prove live runtime enforcement. See [Validator Coverage](validator-coverage.md) for the exact partial R-series coverage.

---

## Open-World AISOP Compatibility

Check the exact AISP entry in the original file. When the structure permits, use a separate in-memory copy for standalone AISOP checks. Replace only `user.content.instruction` with `RUN aisop.main` and retain every original error. Never save or run the copy.

The copy checks language syntax and semantics under §4.3. Open-world validation accepts additional fields. Verify R4 separately against the executor using the original AISP identity and invalid inputs. Verify contract delivery under R3.

---

## SE — Security Conformance

| Rule | Name | Source | Severity | Description |
|------|------|--------|----------|-------------|
| **SE1** | Path Confinement | `security` | FAIL | Resource paths relative and confined to the skill folder or `_shared/`; no `../`, no absolute paths |
| **SE2** | Local resources | `security` | FAIL | Refuse remote resources even when a confirmation exists. |
| **SE3** | mode Gating | `security` | FAIL | Never supply any `execute_only` script content as model input. Never execute `read_only` resources. `mode` is a closed enum. |
| **SE4** | Least-Authority Scripts | `security` | WARNING | Optional `requires_tools` grants no authority. Apply least privilege and use `sys.io.confirm` for dangerous commands. |
| **SE5** | Discovery Script Safety | `security` | FAIL | `aisp_list.py` minimal, auditable, zero-dependency, only writes `aisp_list.json` |
| **SE6** | Trust Not Self-Declared | `security` | FAIL | Trust judged by runtime / registry / user / scanner; provenance recorded by registry |
| **SE7** | Axiom 0 Confirm Invariant | `security` | FAIL | `sys.io.confirm` is forced-blocking; MUST NOT be bypassed regardless of mode or `risk_level` |
| **SE8** | Read-Only During Execution | `security` | WARNING | Runtimes SHOULD treat skill files and resources as read-only during normal execution. Modifications happen only through a deliberate evolution/edit step |

---

## ST — Skill Threat Taxonomy

| Threat | Name | Vector | Mitigation |
|--------|------|--------|------------|
| **ST1** | Skill Discovery Poisoning | Malicious `aisp_list.py` / tampered `aisp_list.json` executes code or misrepresents skills | SE5 |
| **ST2** | Undeclared Resource | A file outside the declared inventory | M5 warns on [undeclared files within its scan](threat-taxonomy.md#st2-undeclared-resource). Inspect the full distribution too. |
| **ST3** | Indirect Injection via Remote Content | A resource references remote content carrying an injected payload | SE2 |
| **ST4** | Path Traversal / Resource Escape | A `resources[].path` uses `../` or an absolute path | SE1 / M5 |
| **ST5** | Excessive Authority | A script requests/uses more tools than needed; dangerous commands unconfirmed | SE4 |
| **ST6** | Trust Spoofing | A skill claims to be verified/trusted/safe | SE6 / M6 |

See the [Threat Taxonomy](threat-taxonomy.md) reference for per-threat detail.

---

## EC — Ecosystem Conformance

| Rule | Name | Source | Severity | Description |
|------|------|--------|----------|-------------|
| **EC1** | `aisp/` Directory Contract | `ecosystem` | FAIL / WARNING | Collections only. `aisp/README.md` MUST exist (FAIL if missing). `aisp_list.py` and `aisp_list.json` SHOULD exist in `aisp/` (one WARNING for each missing file). |
| **EC2** | Index consistency | `ecosystem` | WARNING | Cache discovery data including `mode` and both condition arrays. Prefer the original skill and filter `internal_only` before external listings. |
| **EC3** | `_shared/` Scope | `ecosystem` | WARNING | `_shared/` holds shared resources, is not a skill folder, has no `_aisp` suffix |
| **EC4** | Registry Provenance | `ecosystem` | WARNING | Registry records provenance (source / commit / `contract_sha256` / `resources_sha256`) |
| **EC5** | Generation | `ecosystem` | ADVISORY | Generated skills still satisfy M1–M7 (generation is AISP-native and tool-agnostic) |
| **EC6** | Evolution Safety | `ecosystem` | WARNING | An evolution MUST NOT remove a safety constraint, lower `risk_level`, or expand `tools` without justification |
| **EC7** | Compatibility Mapping to M7 | `ecosystem` | FAIL | Required same-folder generated executor-only interface; no opt-out. Keep frontmatter, injection, same-folder path and native package checks. `bridge_mode` is `agent_skills_bridge`; fixed bootstrap functions are not copied business logic. |
| **EC8** | Generated Per-Skill README | `ecosystem` | WARNING / strict FAIL | Each `*_aisp/README.md` SHOULD be generated from `aisp.aisop.json`; strict/release profiles treat missing/manual/drifted README, bad source markers, and unsupported generator markers as FAIL |

Validate Agent Skills bridges with:

```bash
python -B tools/aisp_skill_md.py examples --check-all
python -B tools/aisp_validate_agent_skill_bridge.py examples/aisp --strict-readme
```

The shared M7 check proves unchanged bootstrap text and valid format, including derived header consistency; five strings do not certify an executor. The bridge validator additionally checks same-folder path safety and native package conformance. Neither proves trust, safety, runtime behavior or completion. Execution MUST use a conforming AISP/AISOP executor (SoulRun by default); without one, stop rather than improvise execution.

For the three bundled skills, check that `executor_install` names `soulrun>=1.0.4` and `executor_version_policy` stores the matching explicit requirement. M7 accepts other valid policies. Check the [actual launcher](../guides/run-your-first-skill.md) separately.

From the repository root, regenerate the example’s README and SKILL.md, then check all bundled skills. The two `--write` commands update files. For a read-only review, run only the final three commands.

```bash
python -B tools/aisp_readme.py examples/aisp/yijing_aisp --write
python -B tools/aisp_skill_md.py examples/aisp/yijing_aisp --write
python -B tools/aisp_readme.py examples --check-all
python -B tools/aisp_skill_md.py examples --check-all
python -B tools/aisp_validate.py --strict-readme examples/aisp
```

EC8 checks derivation consistency only. A passing README check does not prove the skill is safe or trustworthy; trust still comes from external provenance, registry/scanner output, and human approval. A generic non-AISOP agent can use a generated README as bootstrap guidance only; hard guarantees (`sys.assert`, tool gates, `sys.io.confirm`) require a conforming AISOP runtime. README-integrity hashes are local integrity hints, not trust claims; publication-time `package_sha256` is computed by the registry/provenance workflow instead of embedded in the README. See [Generated Skill README](generated-readme.md).

To calculate local manifest hashes for comparison with a separately trusted source, run the following command.

```bash
python -B tools/aisp_hash.py --json examples/aisp/yijing_aisp
```

See [Registry & Runtime Artifacts](registry-runtime-artifacts.md).

---

## Severity Semantics

| Severity | Meaning | Effect |
|----------|---------|--------|
| **FAIL** | MUST violation | The checked package, collection or runtime is non-conformant |
| **WARNING** | SHOULD violation | Conformant but flagged; fix recommended |
| **ADVISORY** | Informative | Reference / lifecycle guidance, not a gate |

For EC1, `severity` gives the maximum level. Report each missing file at the level in `severity_by_missing_file`. The reference validator spells WARNING as `WARN`. A collection missing only the two discovery files remains conformant with two warnings.

---

Align Axiom 0: Human Sovereignty and Wellbeing | Protocol: AISP | Execution: AISOP | Default Executor: SoulRun (replaceable)
