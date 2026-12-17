# Error Codes Reference

M7 replaces the old optional-interface policy. Historical `AISP_W_EC7_BRIDGE_MISSING` / `AISP_E_EC7_BRIDGE_MISSING` map to `AISP_E_M7_SKILL_MD_MISSING`; old bridge/summary drift warnings map to M7 header/body failures. The keyword-only `AISP_W_EC7_LOGIC_COPY` heuristic is retired: the fixed bootstrap legitimately contains functions; exact M7 comparison rejects copied business logic. Historical warnings no longer grant core conformance or an opt-out. Existing EC7 frontmatter/path/native-package checks remain complementary.

> Reference for AISP package and runtime diagnostics, including compatibility notes for older reports.
> Each code maps to a conformance rule (M / R / SE / EC) defined in the `AISP_Standard.*` files.

**FAIL** (`AISP_E_…`) identifies a failed check. **WARN** (`AISP_W_…`) calls for review. **INFO** (`AISP_I_…`) describes the result or its scope.

In `aisp_validate.py`, `--warnings-fail` returns exit code 1 if warnings remain, without changing their severity or the report’s conformance result. By contrast, `--strict-readme` and `--strict-tools` can make missing or insufficient evidence a failure under EC8 and R6 respectively.

This reference includes both codes emitted by the current reference tools and codes reserved for conforming runtimes, registries, or future reference-tool coverage. For implementation coverage, see [Validator Coverage](validator-coverage.md); for runtime-only evidence, see [Registry & Runtime Artifacts](registry-runtime-artifacts.md).

---

## Skill Violation Codes (M Series)

The checker validates the original AISP entry and contract, then checks a separate copy with only the instruction replaced by `RUN aisop.main`. AISOP codes retain their original severity and locations. A wrong entry does not hide independent graph errors.

| Earlier `AISP_E_M1_` suffix | Current language diagnostic or behavior |
|---|---|
| `SHAPE`, `ROLES`, `SYSTEM`, `USER`, `MAIN`, `FUNCTIONS`, `FUNCTION_SHAPE`, `GRAPH`, `EDGE_SHAPE` | `AISOP_E_SUBGRAPH_SHAPE` for invalid structure |
| `EDGE`, `ON_ERROR` | `AISOP_E_SUBGRAPH_LOCAL_EDGE` for an invalid local target or `AISOP_E_SUBGRAPH_SHAPE` for an invalid type |
| `EXECUTE_MODE` | `AISOP_E_SUBGRAPH_EXECUTE_MODE` |
| `STEP_SHAPE` | `AISOP_E_SUBGRAPH_STEP_VALUE` for a non-string step. No additional error merely for an empty function. |
| `UNREACHABLE`, `TERMINAL`, `NODE_FUNCTION` | Warnings on fully parsed graphs only, listed below. |

Examples of further AISOP checks include `AISOP_E_SYS_CALL_UNKNOWN` for a misspelled call, `AISOP_E_SUBGRAPH_TARGET` for a missing subgraph, `AISOP_E_SUBGRAPH_FUNCTION_KEY` for an invalid function key, and `AISOP_E_SUBGRAPH_PARAMS` for invalid business parameter declarations. The optional stricter AISOP call profile remains separate.

| Code | Rule | Severity | Meaning | Fix |
|------|------|----------|---------|-----|
| `AISP_E_M1_READ` | M1 or EC2 | FAIL | The validator could not list the skill directory or read the reported program or index path. | Check the file, its availability and read permissions. A missing main program is diagnosed separately under M2. |
| `AISP_E_M1_SUBGRAPH_CYCLE` | M1 | FAIL | Following calls from map iterators reveals a local subgraph call cycle, including a self-call. | Break the recursive call chain. Ordinary routing loops inside a graph are allowed. |
| `AISP_E_M1_SUBGRAPH_TARGET` | M1 | FAIL | A local `RUN` call not resolved by the language checker targets `main` or an undefined subgraph, including inside a map iterator. | Call a non-entry subgraph defined in the same file. |
| `AISP_E_M1_ENCODING` | M1 or EC2 | FAIL | The program or index failed UTF-8 decoding at the reported byte offset. | Inspect the original bytes and re-encode the source as UTF-8. Regenerate a damaged index from reviewed sources. |
| `AISP_E_M1_JSON` | M1 or EC2 | FAIL | The program or index failed strict JSON parsing or value checks. | Check the reported input, including duplicate keys, numbers and Unicode escapes. |
| `AISP_E_M1_CHARACTER` | M1 | FAIL | A decoded key or string in `aisp.aisop.json` contains a character forbidden by §17, such as U+200B. The message gives the first offending code point and location. | Inspect the named field and correct its source. Escaping the same character in JSON does not resolve it. |
| `AISP_E_M1_AXIOM` | M1 | FAIL | `axiom_0` is missing or incorrect | Set `axiom_0` to `"Human_Sovereignty_and_Wellbeing"` |
| `AISP_E_M1_FIELD` | M1 | FAIL | Required system metadata is missing/malformed; flow_format is outside mermaid/jsonflow/hybrid; a present summary/description/license/system_prompt/user_input is not a string; params is not an object; or tools is not an array of non-blank strings | Restore the declared field type; optional fields need not be added |
| `AISP_E_M1_INSTRUCTION` | M1 | FAIL | Missing or non-string entry | Supply the exact sentence in §4.1 |
| `AISP_E_M1_ENTRY_FORM` | M1 | FAIL | Entry text differs, including whitespace | Restore the exact AISP entry |
| `AISP_W_M1_UNREACHABLE` | M1 | WARN | Unreachable graph node | Review the entry and graph edges |
| `AISP_W_M1_TERMINAL` | M1 | WARN | No terminal found | Review how the flow ends |
| `AISP_W_M1_NODE_FUNCTION` | M1 | WARN | Work node lacks a matching function | Check names. Terminals, delegation and subgraph calls are exempt. |
| `AISP_E_M1_PROTOCOL` | M1 | FAIL | `protocol` is not `"AISP V1.0.0"` | Set `system.content.protocol` to `"AISP V1.0.0"` |
| `AISP_E_M1_LOADING_MODE` | M1 | FAIL | `system.content.loading_mode` is missing or is not `"node"` | Set `system.content.loading_mode` to `"node"` |
| `AISP_W_M1_EXECUTE_MODE_DEFAULT_INLINE` | M1 | WARN | A function omits `execute_mode`; runtime falls back to inline | Declare `"inline"` or `"agent"` explicitly |
| `AISP_W_M1_EXECUTE_MODE_AGENT_RECOMMENDED` | M1 | WARN | A function has more than 10 numeric execution steps (`stepN`) but is not `agent` | Review whether `execute_mode: "agent"` is appropriate; the threshold is a review heuristic, not a ban on shorter `agent` nodes |
| `AISP_W_M1_LICENSE` | M1 | WARN | Reference validator warning for omitted `license` or a blank license string, not for a non-string type error | Declare a non-blank `system.content.license`; this warning does not certify its identifier |
| `AISP_E_M2_SUFFIX` | M2 | FAIL | Folder name does not end with `_aisp` | Restore the exact program ID as the folder name. The ID already includes `_aisp` |
| `AISP_E_M2_ID` | M2 | FAIL | Folder name is not lowercase snake_case ending in `_aisp` | Rename the folder |
| `AISP_E_M2_ID_MISMATCH` | M2 | FAIL | `id` does not equal the folder name | Check the original ID and restore the package in a fresh folder of that name. Do not change the ID to match an installer alias |
| `AISP_E_M2_FILENAME` | M2 | FAIL | The entry filename must match `aisp.aisop.json` exactly, including case. | Rename the entry file to `aisp.aisop.json` |
| `AISP_E_M3_NO_CONTRACT` | M3 | FAIL | `user.content.aisp_contract` missing | Add the contract as a real object in the user message |
| `AISP_E_M3_CONTRACT` | M3 | FAIL | The contract is missing, malformed, duplicated as a complete JSON object anywhere in `system_prompt` (including text and code blocks), or has invalid discovery metadata. | Keep one contract object in the user message and check its discovery fields. |
| `AISP_E_M3_STRING` | M3 | FAIL | Contract is a JSON-in-string or lives in `system_prompt` | Move it to `user.content.aisp_contract` as a real object |
| `AISP_E_M3_PROFILE` | M3 | FAIL | Missing or malformed profile | Set `aisp.skill.v1` |
| `AISP_E_M3_ENTRY_PROFILE` | M3 | FAIL | Versioned profile other than `aisp.skill.v1` | Verify compatibility before using the v1 profile |
| `AISP_E_M3_INVOCATION` | M3 | FAIL | Missing or invalid invocation object, trigger arrays or mode | Supply non-empty string arrays for both `when_to_use` and `when_not_to_use`. Check any specified [mode](aisp_contract-fields.md#invocation). |
| `AISP_E_M3_NON_NEGOTIABLE` | M3 | FAIL | `non_negotiable` is missing or empty | Add at least one red-line binding |
| `AISP_E_M3_RISK` | M3 | FAIL | `risk_level` is outside the allowed enum | Use `low`, `medium`, `high`, or `critical` |
| `AISP_E_M4_PHANTOM` | M4 | FAIL | Missing `aisop.main`, missing function step or a non-execution field such as `step_note` | Check the named graph or point to an existing numeric execution step. |
| `AISP_E_M4_NO_MECHANISM` | M4 | FAIL | Missing or invalid binding, or a step without the matching complete call | Check the [binding syntax](enforced_by-grammar.md). A step binding must match the entire `sys.assert` or `sys.io.confirm` call. |
| `AISP_E_M4_GRAMMAR` | M4 | FAIL | Malformed `non_negotiable` item or missing, empty or non-string `rule` | Use an object for each item and give it a non-empty rule string. |
| `AISP_E_M4_TOOLS` | M4 | FAIL | Empty, missing or contradictory bound tool list | Reconcile capabilities with the intended operations |
| `AISP_E_M4_ASSERTION` | M4 | FAIL | A bound assertion does not supply a valid expression with a variable | Use a quoted AISOP expression over actual inputs or outputs |
| `AISP_E_M4_UNREACHABLE` | M4 | FAIL | No path to the bound step | Correct the path or binding |
| `AISP_W_M4_REACHABILITY` | M4 | WARN | Reachability could not be established | Review incomplete graph coverage |
| `AISP_W_M4_BROAD_TOOL` | M4 | WARN | Broad code or shell capability | Review effective restrictions separately |
| `AISP_E_M5_PATH_ESCAPE` | M5 | FAIL | A `resources[].path` is absolute or contains `..` | Make it relative and confined to the skill folder or `_shared/` |
| `AISP_E_M5_RESOURCE` | M5 | FAIL | A resource entry is malformed or missing required fields. | Provide `id`, `path`, `kind` and `mode`. If present, `when` must be a string. |
| `AISP_E_M5_RESOURCES` | M5 | FAIL | `resources` is not an array | Make it an array |
| `AISP_E_M5_MODE` | M5 | FAIL | `mode` is not in `{read_only, execute_only, read_and_execute}` | Use a valid `mode` enum value |
| `AISP_E_M5_SCOPE` | M5 | FAIL | `scope` is not in `{skill, shared}` | Use `skill` for package-local resources or `shared` for `_shared/` resources |
| `AISP_E_M5_SHA256` | M5 | FAIL | Digest malformed or differs from file bytes | Verify the source before updating the digest |
| `AISP_E_M5_MISSING_RESOURCE` | M5 | FAIL | A declared file is absent or spelling differs | Supply the exact file in the declared scope. This replaces the previous warning. |
| `AISP_W_M5_UNDECLARED_USE` | M5 | WARN | A read or execution path lacks a resource declaration | Check its origin first. Declare packaged files with the correct mode. Keep temporary run outputs out of the package. The checker recognizes a plain filename read in the numeric step immediately after writing literal text to the same filename in that function |
| `AISP_E_M5_DUPLICATE_PATH` | M5 | FAIL | Duplicate normalized relative path within or across scopes. Older reports could show `AISP_W_M5_AMBIGUOUS_USE` | Give the resources distinct paths. Update references and hashes. |
| `AISP_W_M5_UNDECLARED` | M5 | WARN | A folder file is not declared in `resources` | Declare it in `resources` or remove it |
| `AISP_W_M5_UNDECLARED_FILE` | M5 | WARN | An undeclared file was found outside the skill’s own top-level `.version_history/` and `.evolution_snapshot/` directories | Declare the file in `resources` or remove it. Keep local history out of distributed packages |
| `AISP_W_M5_NO_REQUIRES_TOOLS` | M5 | WARN | A `kind:script` resource has no `requires_tools` | Declare the minimal tools the script needs |
| `AISP_E_M6_SELF_TRUST` | M6 | FAIL | The skill self-declares `trusted` / `verified` / `safe` | Remove the self-asserted trust flag; let the registry judge trust |

---

## Runtime Violation Codes (R Series)

| Code | Rule | Severity | Meaning | Fix |
|------|------|----------|---------|-----|
| `AISP_E_R1_SKIP_NODE` | R1 | FAIL | Runtime skipped a required `aisop.main` node or bypassed `sys.io.confirm` | Execute required nodes; never bypass `sys.io.confirm` |
| `AISP_E_R1_CONTRACT_NOT_READ` | R1 | FAIL | Runtime trace does not show `user.content.aisp_contract` was read | Emit contract-read evidence in the runtime trace |
| `AISP_E_R1_SKILL_MISMATCH` | R1 | FAIL | Runtime trace `skill_id` does not match the checked skill | Run the trace checker against the matching skill package |
| `AISP_E_R1_CONFLICT` | R1 | FAIL | Explicit contract_read: false conflicts with a contract_read event | Review/regenerate a faithful runtime summary; do not drop denying evidence merely to pass |
| `AISP_E_R1_TRACE_SHAPE` | R1 | FAIL | Runtime trace is missing required execution-evidence shape | Emit a runtime name and `events` array |
| `AISP_E_R2_NOT_ENFORCED` | R2 | FAIL | A `non_negotiable`'s `enforced_by` mechanism was not enforced | Enforce the mechanism the binding names |
| `AISP_E_R3_CONFLICT` | R3 | FAIL | Explicit contract_visible_to_model: false conflicts with a visibility event | Review the contradictory record without treating self-report as authentication |
| `AISP_E_R3_HIDDEN` | R3 | FAIL | Trace lacks evidence that the model received `aisp_contract` | Verify the actual handoff, then record it using `contract_visible_to_model: true` or the corresponding event. |
| `AISP_E_R4_CLOSED_WORLD` | R4 | FAIL | Runtime rejects AISP-specific fields | Use a runtime that recognizes the AISP entry and contract without ordinary-program fallback |
| `AISP_W_R5_NO_TRUST_GATE` | R5 | WARN | Untrusted skill/resource handled without a trust gate, or script run before reading the index | Add a trust gate; prefer reading `aisp_list.json` |
| `AISP_I_R_STATIC_ONLY` | R | INFO | Static checks do not execute the skill | Check a trace from the intended runtime and verify its provenance. |
| `AISP_W_R6_NO_DECLARATION` | R6 | WARN | Runtime does not declare whether its tool enforcement is hard or advisory | Declare the mode; if advisory, `enforced_by: tools` is not a hard guarantee |
| `AISP_W_R6_ADVISORY` | R6 | WARN | Runtime declares advisory tool enforcement | Do not count `enforced_by: tools` as a hard guarantee |
| `AISP_W_R6_TOOLS_CONDITIONAL` | R6 | WARN | Static validation found `enforced_by: tools`; hardness depends on runtime permission enforcement | Provide runtime tool-enforcement evidence |
| `AISP_W_R6_TOOLS_ATTESTED_NOT_VERIFIED` | R6 | WARN | Runtime/tool artifact self-attests hard enforcement but lacks the required event evidence or provenance | Add `tool_enforcement` trace events or provenance-bearing tool capabilities |
| `AISP_W_R6_TRACE_NOT_CONFORMANT` | R6 | WARN | Runtime trace failed runtime conformance checks and cannot prove hard tool enforcement | Fix the runtime trace failures |
| `AISP_I_R6_TOOLS_HARD` | R6 | INFO | Artifact meets event/capability evidence criteria; provenance and recorded events are not independently authenticated | Keep the evidence artifact with the skill validation record |
| `AISP_E_R6_CONFLICT` | R6 | FAIL | Conflicting enforcement fields on one event, a contradiction of a hard declaration, or hard and advisory/unknown events for the same declared tool | Review contradictory evidence; do not conceal non-hard records |
| `AISP_E_R6_TOOLS_NOT_HARD` | R6 | FAIL | Strict tools mode requires event/provenance-backed hard runtime/tool capability evidence, but none was provided or evidence was advisory/unknown | Provide conformant hard `--runtime-trace` or provenance-bearing `--tool-capabilities` evidence |
| `AISP_E_R6_TRACE_NOT_CONFORMANT` | R6 | FAIL | The supplied trace failed conformance checks and cannot support strict hard tool evidence | Review the included R7 diagnostics when present. Run the trace checker on the same inputs for all findings. |
| `AISP_E_R6_TRACE_SKILL_MISMATCH` | R6 | FAIL | Runtime trace `skill_id` does not match the skill being validated | Use the matching runtime trace for this skill |
| `AISP_E_R7_COLLAPSED_INLINE` | R7 | FAIL | A declared agent lacks dispatch evidence or a matching record explicitly reports `inline` | Read the [dispatch diagnostics](registry-runtime-artifacts.md#runtime-trace). Missing coverage alone cannot establish inline execution. For a conflict, check both recorded fields against the required `agent` value. |
| `AISP_E_R7_MODE_MISMATCH` | R7 | FAIL | A recorded dispatch for a known inline node (including the omitted-mode default) claims a non-inline mode or dispatch | Honor the declared/default inline mode; this check adds no mandatory inline-event coverage and does not authenticate events |

R8 requires a separate account of termination and actual delivery. The v1 trace shape alone cannot establish those facts.

---

## Security Violation Codes (SE Series)

| Code | Rule | Severity | Meaning | Fix |
|------|------|----------|---------|-----|
| `AISP_E_SE1_PATH` | SE1 | FAIL | Entry/resource path is invalid or escapes its scope, or the resolved shared root leaves its containing aisp directory | Confine both the root and file before reading; no parent/absolute escapes |
| `AISP_E_SE2_REMOTE` | SE2 | FAIL | Remote address declared as a package resource | Supply a local file. Confirmation does not waive this rule. |
| `AISP_E_SE3_MODE_GATE` | SE3 | FAIL | `execute_only` read into the model, `read_only` executed, or conflicting modes on normalized aliases of the same resolved file | Respect mode gating and resolve inconsistent inventory explicitly; do not merge permissions automatically |
| `AISP_W_SE4_AUTHORITY` | SE4 | WARN | Script over-requests tools or runs dangerous commands unconfirmed | Minimize `requires_tools`; add `sys.io.confirm` |
| `AISP_E_SE5_SCRIPT` | SE5 | FAIL | `aisp_list.py` cannot be safely inspected (path/type/encoding/syntax), or matches a disallowed import/call pattern | Restore a confined minimal script; passing the bounded AST scan is not a safety proof |
| `AISP_E_SE6_SELF_TRUST` | SE6 | FAIL | Self-declared trust (mirrors M6) | Remove the trust claim |
| `AISP_E_SE7_CONFIRM_BYPASS` | SE7 | FAIL | `sys.io.confirm` bypassed or downgraded | Keep `sys.io.confirm` forced-blocking |
| `AISP_W_SE8_MUTATED` | SE8 | WARN | Skill files or resources modified during normal execution (outside a deliberate evolution/edit step) | Treat the skill package as read-only at runtime; modify only through a deliberate evolution/edit step |

---

## Ecosystem Violation Codes (EC Series)

| Code | Rule | Severity | Meaning | Fix |
|------|------|----------|---------|-----|
| `AISP_E_EC1_NO_README` | EC1 | FAIL | Alternative code for a missing collection README. The reference validator emits `AISP_E_EC1_README`. | Add `aisp/README.md` |
| `AISP_E_EC1_README` | EC1 | FAIL | The collection lacks `aisp/README.md` | Explain the collection and how to discover, run and add skills |
| `AISP_W_EC1_NO_INDEX` | EC1 | WARN | `aisp_list.json` is missing | Generate the index or document why it is omitted |
| `AISP_W_EC1_NO_SCRIPT` | EC1 | WARN | `aisp_list.py` is missing | Add the discovery script or document why it is omitted |
| `AISP_W_EC2_DRIFT` | EC2 | WARN | `aisp_list.json` disagrees with the skill folders | Re-run `python -B aisp_list.py --json` |
| `AISP_E_EC2_INDEX` | EC2 | FAIL | `aisp_list.json` is malformed | Fix the index JSON object |
| `AISP_E_EC2_CHARACTER` | EC2 | FAIL | A decoded key or string in `aisp_list.json` violates §17. The message identifies the first offending code point and location. | Inspect the index field and its source, correct the text and regenerate the index. |
| `AISP_W_EC2_INDEX_DRIFT` | EC2 | WARN | The stored index disagrees with the current folders or metadata. | Review the local `aisp_list.py` and update an older copy before rebuilding and running its `--check`. |
| `AISP_W_EC3_SHARED` | EC3 | WARN | `_shared/` contains an `aisp.aisop.json` or has an `_aisp` suffix | `_shared/` is not a skill folder |
| `AISP_W_EC4_PROVENANCE` | EC4 | WARN | Registry entry lacks provenance (source / commit / `contract_sha256`) | Record provenance in the registry entry (registry-side) |
| `AISP_W_EC6_EVOLUTION` | EC6 | WARN | Evolution removed a safety constraint, lowered `risk_level`, or expanded `tools` without justification | Restore the constraint or record justification |
| `AISP_E_M7_SKILL_MD_MISSING` | M7 | FAIL | Required same-folder interface is absent | Explicitly generate it; no opt-out |
| `AISP_E_M7_SKILL_MD_INPUT` | M7 | FAIL | Interface/native input cannot be read or derived, or interface is an escaping/nonregular link | Repair input/path explicitly |
| `AISP_E_M7_SKILL_MD_HEADER` | M7 | FAIL | Derived name/description/license differ or fixed header/metadata drifted | Regenerate derived fields with `--write`; if fixed metadata changed, back up, note launch strings and version policy, delete and regenerate |
| `AISP_E_M7_SKILL_MD_CONFIG` | M7 | FAIL | Damaged/duplicate-key JSON, wrong two-message structure, missing/extra fields, empty/non-string launch value, or unknown content | Repair a damaged current interface explicitly, or back up, note launch strings and version policy, delete and regenerate; no defaults fallback |
| `AISP_E_M7_SKILL_MD_BODY` | M7 | FAIL | Fixed bootstrap, markers or other body text changed | Back up, note launch strings and version policy, delete and regenerate; write does not silently repair |
| `AISP_E_M7_SKILL_MD_LEGACY` | M7 | Retired | No longer emitted from the 2026-11-14 revision; old interfaces fail CONFIG, HEADER or BODY checks | Back up, note launch strings and version policy, delete and regenerate; checks never migrate |
| `AISP_E_M7_SKILL_MD_COMMAND` | M7 | FAIL | Invalid launcher or command, mixed providers or invalid skill path placeholder | Check all four commands against the selected adapter and the exact placeholder in §20 |
| `AISP_E_M7_SKILL_MD_VERSION` | M7 | FAIL | Invalid/unresolved version policy, unsupported constraint/source, or another executor lacks an explicit requirement | Use a concrete `>=X.Y.Z` or `==X.Y.Z` and valid source; do not substitute SoulRun |
| `AISP_E_M7_SKILL_MD_RESOLUTION` | Generation | FAIL | PyPI metadata is unavailable, invalid or unsupported, or no eligible stable SoulRun version satisfies `>=1.0.4` | Stop automatic generation. Verify the index and try again. For a deliberate offline choice use `--executor-version-requirement ">=1.0.4"` when generating. Checks stay offline |
| `AISP_I_M7_SKILL_MD` | M7 | INFO | Bootstrap unchanged and format valid; executor not certified | Does not prove execution, safety or external trust; keep runtime acceptance separate |
| `AISP_W_M7_SKILL_MD_EXECUTOR` | M7 | WARN | Valid third-party configuration has unverified behavior | Check launcher, module and installation environment before any invocation |
| `AISP_E_EC7_BRIDGE_MODE` | EC7 / M7 | FAIL | Interface marker is not `agent_skills_bridge` | Back up, delete and regenerate |
| `AISP_E_EC7_BRIDGE_INPUT` | EC7 | FAIL | `SKILL.md` could not be read | Fix file permissions/encoding |
| `AISP_E_EC7_FRONTMATTER` | EC7 | FAIL | `SKILL.md` frontmatter is missing, compressed, unclosed, contains unsupported top-level keys, or is outside the supported simple YAML shape | Use standalone `---` delimiters and only supported top-level keys: `name`, `description`, `license`, `allowed-tools`, `metadata` |
| `AISP_E_EC7_NAME` | EC7 | FAIL | Bridge `name` is missing, not lowercase hyphenated, too long, or contains forbidden vendor branding | Set `name` to the same-folder AISP id minus `_aisp` with underscores hyphenated |
| `AISP_E_EC7_NAME_DERIVATION` | EC7 | FAIL | Bridge `name` does not match the same-folder AISP id minus `_aisp` with underscores hyphenated | Update the sidecar frontmatter or the native AISP id |
| `AISP_E_EC7_DESCRIPTION` | EC7 | FAIL | Bridge `description` is missing, too long, or contains instruction-injection wording | Keep the description concise, routing-focused, and injection-safe |
| `AISP_E_EC7_METADATA` | EC7 | FAIL | Bridge metadata is missing or `metadata.generated_from_aisp` is not `"true"` | Add `metadata.generated_from_aisp: "true"` |
| `AISP_E_EC7_PROGRAM_PATH` | EC7 | FAIL | `metadata.aisp_program` is missing, absolute, remote, path-traversing, points outside the sidecar folder, or is not `aisp.aisop.json` | Put `SKILL.md` in the native `*_aisp` folder and set `metadata.aisp_program: aisp.aisop.json` |
| `AISP_E_EC7_PROGRAM_MISSING` | EC7 | FAIL | `metadata.aisp_program` points to a missing native AISP file | Add `aisp.aisop.json` to the same folder or fix the path |
| `AISP_E_EC7_BODY` | EC7 | FAIL | Bridge body does not guide loading `aisp.aisop.json` or does not state the bridge/source-of-truth boundary | Keep `SKILL.md` as a thin discovery bridge and name `aisp.aisop.json` |
| `AISP_E_EC7_EMBEDDED_AISP` | EC7 | FAIL | Native same-folder AISP package failed reference validation | Fix the native `aisp.aisop.json` package |
| `AISP_E_EC7_PROTOCOL` (formerly `AISP_W_EC7_PROTOCOL`) | EC7 / M7 | FAIL | Required interface protocol marker is not `AISP V1.0.0` | Back up, delete and regenerate; cannot pass as a warning |
| Historical `AISP_W_EC7_BRIDGE_MODE` | EC7 → M7 | Retired | Old `native_sidecar` marker is no longer a current interface | Regenerate; current wrong markers FAIL `AISP_E_EC7_BRIDGE_MODE` and M7 |
| Historical `AISP_W_EC7_RUNTIME_BOUNDARY` | EC7 → M7 | Retired | Runtime-boundary keyword heuristic is replaced by fixed-bootstrap checking | Changed fixed text fails M7; do not add free-form repair prose |
| Historical `AISP_W_EC7_LOGIC_COPY` | EC7 → M7 | Retired | Functions in the fixed bootstrap are legitimate, not copied business logic | Exact M7 comparison rejects drift; the keyword-only warning is no longer emitted |
| `AISP_I_EC7_EMBEDDED_AISP` | EC7 | INFO | Native same-folder AISP program passed reference validation | Keep this validation record with release evidence |
| `AISP_I_EC7_NATIVE_SIDECAR` | EC7 | INFO | Native package has a same-folder interface | Review the native report and any remaining warnings |
| `AISP_W_EC8_SKILL_README_MISSING` | EC8 | WARN | Per-skill `README.md` is missing in the default profile | Run `python -B tools/aisp_readme.py <skill> --write` |
| `AISP_E_EC8_SKILL_README_MISSING` | EC8 | FAIL | Per-skill `README.md` is missing in strict/release mode | Run `python -B tools/aisp_readme.py <skill> --write` |
| `AISP_W_EC8_SKILL_README_MANUAL` | EC8 | WARN | Per-skill `README.md` lacks the generated marker | Regenerate it from `aisp.aisop.json` |
| `AISP_E_EC8_SKILL_README_MANUAL` | EC8 | FAIL | Strict/release mode found a per-skill `README.md` without the generated marker | Regenerate it from `aisp.aisop.json` |
| `AISP_W_EC8_SKILL_README_DRIFT` | EC8 | WARN | Per-skill `README.md` differs from the deterministic contract-derived projection | Verify the intended program and resources first. If the change is intended, run `python -B tools/aisp_readme.py <skill> --write` |
| `AISP_E_EC8_SKILL_README_DRIFT` | EC8 | FAIL | Strict/release mode found README drift | Verify the intended program and resources first. If the change is intended, run `python -B tools/aisp_readme.py <skill> --write` |
| `AISP_W_EC8_SKILL_README_BAD_SOURCE` | EC8 | WARN | Generated README source marker is missing or not `aisp.aisop.json` | Regenerate it from `aisp.aisop.json` |
| `AISP_E_EC8_SKILL_README_BAD_SOURCE` | EC8 | FAIL | Strict/release mode found a bad generated README source marker | Regenerate it from `aisp.aisop.json` |
| `AISP_W_EC8_SKILL_README_UNSUPPORTED_GENERATOR` | EC8 | WARN | Generated README generator marker is missing or unsupported | Regenerate it with `tools/aisp_readme.py` |
| `AISP_E_EC8_SKILL_README_UNSUPPORTED_GENERATOR` | EC8 | FAIL | Strict/release mode found a missing or unsupported README generator marker | Regenerate it with `tools/aisp_readme.py` |

---

## Input and Trace Shape Codes

| Code | Rule | Severity | Meaning | Fix |
|------|------|----------|---------|-----|
| `AISP_E_INPUT` | INPUT | FAIL | Validator/checker input file is missing, unreadable, invalid JSON, or cannot be inspected as the required artifact | Pass an existing valid `aisp.aisop.json`, skill folder, `aisp/` directory, or trace JSON file |
| `AISP_E_TRACE_SHAPE` | INPUT | FAIL | Runtime trace violates the bounded published v1 shape (types, required fields or enums) | Emit a runtime trace object that follows `schemas/runtime-trace-v1.schema.json` |

---

## Standard Freshness Warning

| Code | Severity | Meaning | Fix |
|------|----------|---------|-----|
| `STANDARD_STALE` | WARN | `today > last_verified_date + 180 days` for a loaded `AISP_Standard.*` file | Re-verify the standard against current AISOP / Agent Skills references and bump `last_verified_date` |

---

## Violation vs Correct Examples

**M2 — `_aisp` suffix**

| Violation | Correct |
|-----------|---------|
| folder `yijing/` with `id: "yijing"` | folder `yijing_aisp/` with `id: "yijing_aisp"` |

**M3 — contract shape**

| Violation | Correct |
|-----------|---------|
| `system_prompt: "{\"profile\": \"aisp.skill.v1\", ...}"` | `user.content.aisp_contract: { "profile": "aisp.skill.v1", ... }` |

**M4 — phantom enforcement**

| Violation | Correct |
|-----------|---------|
| `"enforced_by": "interpret.step9:sys.assert"` (no `step9`) or `"interpret.step_note:sys.assert"` (metadata, not an execution step) | `"enforced_by": "interpret.step1:sys.assert"` (numeric execution step exists, begins with `sys.assert`) |

**M5 — path escape**

| Violation | Correct |
|-----------|---------|
| `"path": "../../etc/passwd"` | `"path": "data/hexagrams.json"` |

---

Align Axiom 0: Human Sovereignty and Wellbeing | Protocol: AISP | Execution: AISOP | Default Executor: SoulRun (replaceable)
