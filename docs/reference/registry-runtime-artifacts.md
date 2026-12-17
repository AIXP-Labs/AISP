# Registry & Runtime Artifacts

> Reference for machine-readable artifacts that sit around an AISP skill package: runtime traces, registry manifests, and optional tool capability declarations.

The skill folder remains the source of truth. These artifacts are evidence and metadata produced by runtimes, registries, or validation tools.

Hashing resolves resource paths before reading; the shared root itself must stay
inside the containing `aisp/` directory. A link to an external root cannot grant
additional read authority. These checks are not a hostile-filesystem concurrency
guarantee and do not authenticate the bytes or their origin.

---

## Runtime Trace

Schema: [`schemas/runtime-trace-v1.schema.json`](https://github.com/AIXP-Labs/AISP/blob/main/schemas/runtime-trace-v1.schema.json)

A runtime trace records execution evidence for R-series checks that cannot be proven from a static `aisp.aisop.json` file.

Keep original traces private. For public examples, prefer synthetic records.
If a redacted copy is needed, label it, remove identifying text and paths, and
compute its own digest. Keep the original digest with the original record.

The v1 schema requires `runtime`, `skill_id` and `events`. Each event must have a string `type`. A trace can satisfy these structural requirements and still lack evidence for a runtime rule.

| Field | Description |
|-------|-------------|
| `runtime` | Runtime name / implementation identifier |
| `skill_id` | Skill id, ending with `_aisp` |
| `contract_read` | Whether `user.content.aisp_contract` was read |
| `contract_visible_to_model` | Whether the contract was handed to the model/user-message context |
| `tool_enforcement` | Runtime-level attestation: `"hard"` or `"advisory"` |
| `events[]` | Execution events such as `contract_read`, `tool_enforcement`, `execute_mode_dispatch`, and `sys_call` |

For `execute_mode_dispatch` events, the trace schema requires `node`, `mode`,
and `dispatched_as`. The v1 reference checker requires at least one matching
event for **every function declared as `agent`** in the skill. It cannot verify
which branches a particular run took. A self-reported `skipped` event grants
no exemption.

Two failures retain the same code, `AISP_E_R7_COLLAPSED_INLINE`. Read the
message for the reason.

- **Missing evidence.** A declared agent has no matching event. The trace
  cannot distinguish an unselected branch from an omitted dispatch record
  or establish that the executor ran the function inline.
- **Conflicting record.** A matching event reports `inline` in `mode` or
  `dispatched_as`. The checker shows both recorded values. Every matching
  event must report `agent` in both fields. A later valid record cannot
  cancel an earlier conflict.

The checked-in `evals/runtime-traces/hard-pass.json` files are synthetic
coverage fixtures. Creator's fixture explicitly lists `filesystem`,
`shell` and `web_search` so that a newly declared tool requires an updated
fixture. It covers all five agents, including
`design_skill` for creation and `design_evolution` for evolution. A single
run that selects just one design branch falls short of this check. The
stock fixture covers `analyze`, which an out-of-scope request can legitimately
skip. Preserve each run separately. Never add unobserved events or combine
runs to make a trace pass.

For known inline nodes, including the default when `execute_mode` is omitted,
any recorded dispatch must use both `mode: "inline"` and
`dispatched_as: "inline"`. A contradictory event fails with
`AISP_E_R7_MODE_MISMATCH`. Inline events are not newly required for every node;
this checks supplied records, not execution completeness or event authenticity.

The zero-dependency CLI checks the published v1 trace's required fields, types,
enums and dispatch-event conditionals. It does not implement a general-purpose
JSON Schema engine. Contradictory hard/non-hard tool evidence
fails. A reported `runtime_conformant: true` means no implemented check failed.
It cannot certify complete R-series conformance or authenticate execution.

The contract-read and visibility flags describe run-level claims, not initial
pre-event state. If explicitly false while a corresponding affirmative event
is present, the checker fails with `AISP_E_R1_CONFLICT` or
`AISP_E_R3_CONFLICT`; an absent flag can still use event evidence. Review or
regenerate a faithful record, not discard denying evidence to obtain a pass.
Consistency is not proof that any event actually occurred.

Reference check:

```bash
python -B tools/aisp_check_runtime_trace.py examples/aisp/stock_analysis_aisp examples/aisp/stock_analysis_aisp/evals/runtime-traces/hard-pass.json
```

An accepted v1 trace checks selected R1, R3, R6, R7 and SE7 claims. It cannot attest to actual delivery of the full contract to every context or the final response, nor does it establish the termination and delivery facts required by R8. Verify those separately.

A top-level `tool_enforcement: "hard"` field is only an attestation. To count as hard tool evidence, a trace must also contain a `tool_enforcement` event, for example:

```json
{ "type": "tool_enforcement", "enforcement": "hard", "tools": ["filesystem", "shell"] }
```

The static validator can also consume runtime trace evidence to resolve `enforced_by: tools`:

```bash
python -B tools/aisp_validate.py --strict-tools --runtime-trace examples/aisp/stock_analysis_aisp/evals/runtime-traces/hard-pass.json examples/aisp/stock_analysis_aisp
```

When a rule uses `enforced_by: tools` and the trace is the only evidence, `--strict-tools` requires all three conditions.

1. The trace matches the skill’s `skill_id` and passes runtime conformance checks.
2. The trace declares `tool_enforcement: "hard"` at the top level.
3. Hard `tool_enforcement` events in that run cover every declared tool.

A top-level hard declaration alone lacks event evidence. Conversely, hard events without a top-level declaration can leave the trace checker at `runtime_conformant: true` with `AISP_W_R6_NO_DECLARATION`. The strict validator still fails that trace alone with `AISP_E_R6_TOOLS_NOT_HARD`.

If the matching trace fails R7, the validator reports `AISP_E_R6_TRACE_NOT_CONFORMANT` with dispatch diagnostics in strict tools mode or `AISP_W_R6_TRACE_NOT_CONFORMANT` by default. Even complete hard tool events cannot override that failure. Without a tools binding, `--strict-tools` does not check dispatch. Run the trace checker separately to assess R7 for any skill.

In Python, pass a full trace as `ToolEvidence(runtime_document=...)` to run the same checks as a trace file. The validator derives the skill identity, enforcement mode and events from that document. If you supply only `runtime_mode` and `runtime_events`, the validator checks event structure, tool coverage and conflicts for R6. Those fields alone cannot establish conformance with the other runtime rules.

A single trace may have separate hard events for different tools. Together they must cover every tool in the skill's allow-list. An event without a `tools` field applies to all tools. An explicit empty list covers none. Duplicate names add no coverage. Do not pool records across runs. Partial coverage produces a trace warning and is insufficient on its own for a rule bound to tools.

If a separate capability file is provided, the validator checks that file for full coverage and provenance. It cannot override a conflicting trace or a trace for a different skill. Even when the top-level declaration is absent, a hard event and an advisory or unknown event covering the same declared tool conflict. A capability file cannot establish hard enforcement for a tool whose observed enforcement was advisory or unknown. If an event also uses the legacy `mode` spelling for enforcement, conflicting enforcement values fail even when another event covers all tools.

These are evidence-shape/consistency rules, not event authentication. A fabricated event may still satisfy them, and the checked-in traces are regression fixtures rather than independent live-run recordings. A strict PASS does not authenticate the runtime or prove that the recorded permission boundary physically held.

---

### Reproduce the two checks

The repository and source distribution include `tests/conformance/runtime.json` and the instructions in `tests/conformance/README.md`. The trace checker inspects a supplied observation. The package validator uses the same observation when evaluating an `enforced_by: tools` rule. In one validator invocation, the supplied trace is loaded once for all targets. Start a new invocation to inspect a changed trace. Reuse of a parsed document does not establish trust in its producer.

## Registry Manifest

Schema: [`schemas/registry-manifest-v1.schema.json`](https://github.com/AIXP-Labs/AISP/blob/main/schemas/registry-manifest-v1.schema.json)

A registry manifest records provenance for a distributed skill folder. It is registry-side evidence; the skill must not self-declare trust.

Core fields:

| Field | Description |
|-------|-------------|
| `manifest_version` | Artifact version: new output `"1.1"`; legacy `"1.0"` remains accepted |
| `protocol` | `"AISP V1.0.0"` |
| `skill_id` | Skill id |
| `skill_version` | Skill version from `system.content.version` |
| `source` | Optional source repository / registry URL |
| `commit` | Optional source commit |
| `skill_path` | Portable package-internal skill folder label; in v1 this is the skill id and never a host absolute path |
| `contract_sha256` | Canonical hash of `user.content.aisp_contract` |
| `program_sha256` | Canonical hash of the complete two-message program; required in manifest 1.1 |
| `resources_sha256` | Canonical hash of declared resource records |
| `package_sha256` | Canonical hash of package content evidence; excludes top-level manifest `skill_path`, `source` and `commit` |
| `resources[]` | Per-resource existence and content hash records |

Review `--source` and `--commit` before writing a public manifest. The tool
copies supplied values into the output. Omit private provenance or use a public
repository URL without credentials, query strings or fragments and a public
commit ID. A matching digest cannot detect a sensitive value in these fields.

`package_sha256` is content evidence, not a trust proof. It is intentionally stable when the same skill folder is copied to another local directory or when registry-side `source` / `commit` metadata changes. Trust still comes from external provenance, registry policy, signatures, or human approval.

Host-resolved absolute package paths are not added to these hash inputs. The exclusions refer only to top-level manifest metadata: keys or path strings already present inside the contract or program remain hashed as content. Do not recursively filter such content when reproducing the hashes.

Manifest 1.1 hashes the identity, contract/resource evidence and `program_sha256`
into `package_sha256`; 1.0 omitted the program body and therefore cannot detect
business-function-only edits. Hashes change on migration to 1.1. Neither version
automatically covers undeclared files or the generated SKILL.md executor
configuration. Resource records use the original file bytes.

For example, the bundled skills declare `soulrun>=1.0.4` in `SKILL.md`. Record the
interface digest separately. For a run, capture the resolved package version,
engine version and build alongside the trace. A lower bound cannot identify the build.

**JSON Flow entry order.** The reference tool sorts JSON object keys before hashing the program. JSON Flow uses the first declared node as its entry. For example, `{"a":{},"b":{}}` starts at `a`, while `{"b":{},"a":{}}` starts at `b`. If this is the only change, both `program_sha256` and `package_sha256` stay the same. A match cannot establish identical source bytes or execution order.

When archiving a release, keep the manifest and separately record the SHA-256 of the original `aisp.aisop.json` bytes before parsing or reformatting. Compare that digest when restoring the file and inspect the first node of each JSON Flow graph. This extra record leaves the manifest format unchanged.

The `--out` destination must not be the business-program file, a declared
resource input or a filesystem alias of either, including hardlinks. Output
uses single-file atomic UTF-8/LF replacement. This prevents overwriting hash
inputs; it is not an immutable snapshot or a hostile-filesystem concurrency
guarantee. Keep publication manifests external to their own hash inputs.

Generate a manifest:

```bash
python -B tools/aisp_hash.py --json examples/aisp/yijing_aisp
python -B tools/aisp_hash.py examples/aisp/yijing_aisp --out yijing_aisp.manifest.json
```

---

## Tool Capabilities

Schema: [`schemas/tool-capabilities-v1.schema.json`](https://github.com/AIXP-Labs/AISP/blob/main/schemas/tool-capabilities-v1.schema.json)

Tool capability declarations let a runtime or registry say whether a tool permission is hard-enforced or advisory, and what risk level it carries.

This is especially important for `enforced_by: tools`, because that binding is hard only when the runtime truly enforces tool permissions.

Example shape:

```json
{
  "tool_capabilities_version": "1.0",
  "provenance": {
    "source": "registry.example/fixtures/hard-tools",
    "generated_by": "reference-runtime"
  },
  "tools": {
    "filesystem": {
      "risk_level": "medium",
      "enforcement": "hard",
      "capabilities": ["read", "write"]
    },
    "shell": {
      "risk_level": "high",
      "enforcement": "hard",
      "capabilities": ["execute"]
    }
  }
}
```

Validator use:

```bash
python -B tools/aisp_validate.py --tool-capabilities tests/fixtures/tool_capabilities/hard_tools.json examples/aisp/stock_analysis_aisp
python -B tools/aisp_validate.py --strict-tools --tool-capabilities tests/fixtures/tool_capabilities/hard_tools.json examples/aisp/stock_analysis_aisp
```

For a rule bound to `tools`, the validator warns about missing, advisory or unverified evidence by default. Under `--strict-tools`, a supplied capability file must declare `hard` enforcement for **every** tool in the skill’s allow-list, even if a trace already covers some or all tools.

Include at least one non-blank string in the `provenance` object under `source`, `generated_by`, `runtime`, `registry` or `signature`. The validator checks that a claim is present. Verify its authenticity separately.

The CLI checks the published v1 capability shape before consuming evidence:
version `1.0`, required tool risk/enforcement fields, optional string arrays,
and known provenance-field types. Malformed input produces `AISP_E_INPUT` even
outside strict-tools mode; open extension fields remain allowed. These are
bounded standard-library checks, not a generic schema engine.

An explicitly supplied empty capability map is incomplete evidence for declared tools, not the absence of an artifact: a hard trace cannot override it. Strict tools fails; non-strict mode retains a warning. The presence of `provenance` fields is not verification of their truth, signatures or publisher identity. Consumers need an external trust policy and verification appropriate to their runtime or registry.

---

Align Axiom 0: Human Sovereignty and Wellbeing | Protocol: AISP | Execution: AISOP | Default Executor: SoulRun (replaceable)
