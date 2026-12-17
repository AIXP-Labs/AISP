# Validator Coverage Matrix

> Reference map for what the AISP reference tools check, what remains runtime-evidence-only, and what is outside local validation.

The reference toolchain is a conformance gate, not a trust oracle. A passing static validator, README check, bridge check, runtime trace check, or schema check proves only the property that tool is designed to prove.

For the runnable publication checklist and warning policy, see the [Release Evidence Matrix](release-evidence-matrix.md). This page explains coverage; the release matrix explains how to use that coverage before publishing.

---

## Tool Scope

| Tool | Scope | Proves | Does not prove |
|------|-------|--------|----------------|
| `tools/aisp_validate.py` | Native AISP skill folders and `aisp/` directories | Static M1-M7 plus static SE/EC checks; bounded v1 capability-shape validation and optional event/provenance-bearing R6 evidence criteria | Full runtime behavior, external trust, registry approval |
| `tools/aisp_check_runtime_trace.py` | Runtime trace JSON for one skill | Published v1 trace shape plus selected R1/R3/R6/R7 and confirm-bypass checks | Generic schema-engine behavior, complete runtime conformance, independent event authenticity or provenance/signature authentication |
| `tools/aisp_hash.py` | Contract/resource/package hash manifest | Recomputable local integrity records | Safety, trust, or registry approval |
| `tools/aisp_readme.py` | Generated per-skill `README.md` projections | Consistency with `aisp.aisop.json` and declared resource bytes | Skill safety or trust |
| `tools/aisp_skill_md.py` | Required same-folder Agent Skills interface (M7) | Existence, skill-derived name/description/license, fixed bootstrap and launch configuration and version-policy format | Executor availability/certification, external trust, runtime behavior or completion |
| `tools/aisp_validate_agent_skill_bridge.py` | Required generated Agent Skills compatibility interfaces | Same shared read-only M7 check, existing frontmatter/injection/path checks and native AISP validation | Host runtime behavior, trust or executor certification |
| `tools/check_doc_sync.py` | English/Chinese references and protocol layout | Commands, one ordered set of numbered protocol sections, intact M3 rule, snapshot metadata/hashes and ADR mirrors | General prose/translation quality, complete normative equivalence or upstream origin |
| `tools/check_markdown_links.py` | Confined Markdown scan targets, prose links and heading anchors | Missing/out-of-root targets fail; ordinary backtick/tilde fences and inline examples do not create links/anchors | Complete CommonMark rendering, every container/HTML construct, MkDocs build-directory boundaries, external availability or semantic correctness |

---

## Rule Coverage

The runtime tools use only the standard library and do not invoke jsonschema.
The checker implements the bounded published v1 trace shape: required fields,
types, enums and dispatch-event conditionals. Optional development tests compare
these cases with the JSON Schema; unknown fields/events remain permitted.
Malformed modes and string booleans fail before runtime-rule checks.
R7 checks coverage across all declared agent functions. An unselected branch
may lack an event in a single run. Missing evidence fails the coverage check
without proving inline execution. R7 also requires
every recorded dispatch for an agent node to declare both mode and dispatch as
agent; a later valid event cannot hide an earlier contradiction. R6 rejects
hard declarations conflicting with advisory/unknown events. It also checks for
contradictory events on the same declared tool without a top-level declaration. This is not a
generic schema engine, event authentication or full runtime certification.
Recorded events for known inline nodes must also declare inline mode/dispatch,
including nodes with no explicit mode. This adds no mandatory inline-event
coverage; statically invalid declarations still belong to core validation.
`runtime_conformant` still means no implemented check failed.

| Rule | Static validator | Runtime trace checker | Bridge validator | Notes |
|------|------------------|-----------------------|------------------|-------|
| M1 AISP entry and AISOP language | Original identity, copied language input | No | Via native AISP validation | Strict JSON and character checks, exact AISP entry, required metadata, optional field types and standalone AISOP checks (§4.3). On complete graphs warn on unreachable nodes, absent terminals and work nodes without functions. Do not infer execution. |
| M2 Folder/file/id shape | Package and immediate child scan | No | Via native AISP validation | Checks `<id>/aisp.aisop.json` for standalone and registered skills. The folder name must match the full `id` ending in `_aisp`. A directory scan also reports immediate child folders containing the entry without the suffix, excluding `_shared`, dot folders and symlinks from this probe. Verify placement under `aisp/` at registration. The validator does not check the collection root name. |
| M3 `aisp_contract` | Structure and exact profile | No | Via native AISP validation | Requires an object with `aisp.skill.v1`, invocation and red lines. This cannot verify delivery to a model. |
| M4 `enforced_by` | Selected static references | No | Via native AISP validation | Check complete calls, parsed assertion expressions with a variable, step reachability and bound tool lists. An `aisop.main` binding checks only graph presence. Partial reachability and broad capabilities need review. |
| M5 Resources | Declared files and selected uses | No | Via native AISP validation | Check presence, spelling, confinement and supplied SHA-256 in every mode. Reject duplicate normalized relative paths within or across scopes. Undeclared use can warn. |
| M6 No self-declared trust | Selected fields in system content and contract | No | Via native AISP validation | Review free-text claims separately. Trust comes from the registry, user or runtime. |
| M7 Required generated compatibility interface | Shared full static check | No | The same function, without core callback | Launch strings and frozen version policy prove format only, not compatibility or execution |
| R1 Contract read and node fidelity | No | Partial contract-read/identity claims plus explicit false/event contradiction rejection | No | General node fidelity needs separate runtime evidence; accepting a trace is not event authentication |
| R2 Enforce `enforced_by` | Static binding only | No general assertion/semantic check | No | Separate R6/R7 and SE7 checks do not prove that every bound assertion was evaluated |
| R3 Contract delivery | No | Visibility claims and selected contradictions | No | Does not attest to complete delivery to each model context, sub-agent or final-answer step. |
| R4 AISP recognition | Entry and profile only | No | No | Check explicit runtime refusal of invalid AISP input and absence of silent fallback independently. |
| R5 Trust gate / prefer index | No | No | No | Registry/runtime/user policy concern; not verified by the reference trace checker |
| R6 Tool-enforcement declaration | Warning or strict evidence checks | Trace events and conflicts | No | [Trace-only strict checks](registry-runtime-artifacts.md#runtime-trace) require a top-level hard declaration and hard events covering all declared tools in one run. |
| R7 `execute_mode` dispatch fidelity | Static declaration only | Trace evidence | No | Static validation checks missing/invalid declarations and warns when non-agent nodes exceed the 10-step review heuristic; real sub-agent dispatch requires runtime events |
| R8 Termination and delivery | No | No | No | Review actual termination, delivered results and any in-progress effects. A successful CLI call alone is insufficient. |
| SE1 Path confinement | Resolved resource and shared-root confinement | No | Bridge path confinement for `metadata.aisp_program`; SKILL.md link identity retained | Checked before reads; not a guarantee against hostile concurrent filesystem changes |
| SE2 Remote resources | Static rejection | No | Reject URL program pointers | A remote address cannot be a resource path. |
| SE3 Mode gating | Selected literal reads and commands | No | No | Check supported Python invocations, lexical aliases and conflicts for the same physical file. No permission merging or proof of runtime enforcement. |
| SE4 Least authority | Static script/tool warning | No | No | Requires review/runtime policy for full assurance |
| SE5 Discovery script safety | Bounded AST scan of selected imports/calls | No | No | Confines and checks `aisp_list.py` without executing it; not arbitrary-code verification or a sandbox; trust gate/manual review remain necessary |
| SE6 No self trust | Selected affirmative trust fields | No | Via native AISP validation | Mirrors M6 |
| SE7 Confirm invariant | Static references only | Trace confirm-bypass evidence | No | Hard guarantee requires runtime behavior |
| SE8 Read-only during execution | No | No | No | Requires separate runtime/file-change evidence; the reference trace checker has no SE8 enforcement check |
| EC1 `aisp/` directory contract | Collection only | No | No | Missing `aisp/README.md` causes FAIL. Missing `aisp_list.py` and `aisp_list.json` each cause one WARN. Review the four README topics manually. EC2 and SE5 check the index and script when present. Checking a single package skips EC1. |
| EC2 Index/folder consistency | Static directory check | No | No | Compare id, name, path, summary, category, tags, mode, when_to_use, when_not_to_use and risk_level. The validator warns on drift. The index script's `--check` fails. |
| EC3 `_shared/` scope | Static directory/resource check | No | No | Shared resources are not skills |
| EC4 Registry provenance | Hash/schema artifact support | No | No | Registry-side evidence |
| EC5 Generation | Advisory/documented | No | No | Check M1–M7 for a draft. Check placement, parent README and any discovery index separately on registration. |
| EC6 Evolution safety | Advisory/documented | No | No | Needs diff/review workflow |
| EC7 Legacy interoperability mapping | Missing/old/drifted interface fails M7; no opt-out | No | M7 plus existing bridge checks | `agent_skills_bridge`; fixed bootstrap is not business-logic copying |
| EC8 Generated per-skill README | Warning/default or strict fail in main validator | No | Via native AISP validation when `--strict-readme` is used | Derivation consistency only |

---

## Creator Candidate Gate

`scripts/check_generated_candidate.py` inside the Creator example is a static
preflight plus executable regression runner, not a read-only/no-network
sandbox. Static failures prevent candidate-script execution; every script
case is shape-checked before any replay, and unexpected failures stop later
cases. Reject entries for undeclared or non-executable resources before
replay. A conformant native report must have an integer failure count of
zero and coded results with consistent status (`INFO` passed, `WARN`
did not pass). Retain warnings in the candidate summary. Replay
success does not prove safety or faithful runtime enforcement; trust/review
the tools and commands, and use an isolated host. Schema resources follow
their declared skill/shared scope; behavior cases need declared inputs and
non-empty expectations.

When replaying executable cases, supply an empty, private `--replay-workspace`
separate from the draft `--workspace`, Creator and delivery destination.
See the [replay example](../guides/snapshot-release-workflow.md).

Package residue guards reject `.execution_cache/` and `.soulrun_cache/` along
with Python bytecode and local evolution residue. These are engineering-package
checks, not a complete private-data detector or runtime enforcement mechanism.
Reviewed evidence directories such as `evals/runtime-traces/` are not hidden by
the ignore policy or rejected merely for containing regression records.

Native and bridge success claims cannot override failed summaries/results or
empty result lists. Bridge warnings remain visible and legacy release-blocking
warnings still fail. Candidate JSON inputs (including schema/eval artifacts and
checker output) reject duplicate keys and non-JSON numeric constants. Consistent
report structure does not authenticate a checker or prove its claims.

The Creator lightweight validator agrees on the selected M1 metadata types,
including optional tools arrays, and the missing/blank-string license warning.
It also checks the existing M4 non-empty allow-list requirement when a red line
binds to tools; an unbound omitted/empty inventory remains allowed. This does
not evaluate R6 hardness or grant permissions.
It remains a subset; its success alone does not replace reference M1-M7, M4/R6
tool-binding/evidence checks or the candidate gate.

Repository snapshot auditing rejects malformed/duplicate-key manifests and
escaping paths before reading listed file bytes. Resource-use matching keeps
dotfiles such as `.env` distinct from `env`; a basename coincidence must not
borrow another resource's mode.

## Release Gate Recommendation

For repository CI and release candidates, run:

```bash
python -B tools/aisp_validate.py examples/aisp
python -B tools/aisp_validate.py --json examples/aisp/yijing_aisp
python -B tools/aisp_validate.py --strict-tools --runtime-trace examples/aisp/stock_analysis_aisp/evals/runtime-traces/hard-pass.json examples/aisp/stock_analysis_aisp
python -B tools/aisp_validate.py --strict-tools --runtime-trace examples/aisp/aisp_creator_evolution_aisp/evals/runtime-traces/hard-pass.json examples/aisp/aisp_creator_evolution_aisp
python -B tools/aisp_check_runtime_trace.py examples/aisp/stock_analysis_aisp examples/aisp/stock_analysis_aisp/evals/runtime-traces/hard-pass.json
python -B tools/aisp_check_runtime_trace.py examples/aisp/aisp_creator_evolution_aisp examples/aisp/aisp_creator_evolution_aisp/evals/runtime-traces/hard-pass.json
python -B tools/aisp_hash.py --json examples/aisp/yijing_aisp
python -B examples/aisp/aisp_list.py --check
python -B tools/aisp_readme.py examples --check-all
python -B tools/aisp_skill_md.py examples --check-all
python -B tools/aisp_validate.py --strict-readme examples/aisp
python -B tools/aisp_validate_agent_skill_bridge.py examples/aisp --strict-readme
python -B tools/check_doc_sync.py --root .
python -B tools/check_markdown_links.py --root .
git diff --check
git diff --exit-code
git diff --cached --exit-code
git status --porcelain=v1 --untracked-files=all
python -B -m unittest discover -s tests
```

`git diff --exit-code` checks unstaged changes to tracked files. `git diff --cached --exit-code` checks staged changes. For a clean tree, `git status --porcelain=v1 --untracked-files=all` must also print nothing. This covers untracked files as well.

Regenerate derived files only when you intentionally update them:

```bash
python -B examples/aisp/aisp_list.py --json
python -B tools/aisp_readme.py examples/aisp/yijing_aisp --write
python -B tools/aisp_skill_md.py examples/aisp/yijing_aisp --write
```

This gate is intentionally layered:

- Static conformance catches malformed or inconsistent packages before execution.
- Runtime trace checks can detect missing or inconsistent records. Authenticating the source and confirming actual enforcement require independent evidence.
- README checks prove derivation consistency. M7 checks the required interface's derived header, fixed bootstrap and launch configuration and version-policy format; neither certifies an executor, safety, trust or completed execution.
- Version resolution is a generation step. The bundled interfaces declare `soulrun>=1.0.4` explicitly. An older stored policy can still pass a format check. Compare the actual installation command, requirement and package version before use.
- Hash manifests prove local integrity, not trust.

The checked-in traces are fixtures. The reference checker does not authenticate an event or a provenance claim simply because the required fields are present. Offline checks cannot discharge a real-host assertion failure, certify independent human gate handling, or grant publication authorization.

For documentation-site delivery, run a separate strict MkDocs build to a
dedicated directory outside the checkout. A repository-local link can exist
on disk yet still point outside MkDocs' `docs/` input tree and fail the build.

---

Align Axiom 0: Human Sovereignty and Wellbeing | Protocol: AISP | Execution: AISOP | Default Executor: SoulRun (replaceable)
