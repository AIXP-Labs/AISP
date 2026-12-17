# AISP Skill Scaffold Template

Name the generated folder `<id>/`. Use the full skill ID, including the
`_aisp` suffix, in both the folder name and the program, for example `minutes_aisp`.
Stage each draft in a fresh run workspace. Validate with `--workspace <absolute-run-workspace>`.
For executable cases also pass `--replay-workspace <private-replay-directory>`.
The host must authorize a separate, empty, absolute directory outside the draft
workspace, Creator and destination. The gate removes its temporary copy after
success or failure. Stop if the directory or cleanup cannot be verified.
An approved creation must use a new folder. Evolving a selected existing skill needs a separate
replacement decision and verified local history before any replacement. If a deployment
has a parent-level `aisp/` registry wrapper, that wrapper is fixed external
infrastructure and is not created or modified by this creator.

```
<id>/
├── aisp.aisop.json     # the skill — a legal AISOP V1.0.0 program (2-message array)
├── README.md           # generated from aisp.aisop.json
├── SKILL.md            # mandatory same-folder executor interface (M7)
├── evals/              # behavior evidence
│   ├── script-behavior.json  # required when executable scripts are declared
│   └── behavior-cases.json   # required by this Creator when no executable script is declared
└── <resources>/        # custom layout, e.g. data/, scripts/, schemas/
```

> Do not create `<id>/aisp/`. Parent-level discovery/registry files such
> as `aisp/README.md`, `aisp_list.py`, or `aisp_list.json` are outside this
> creator's scope.

## Stage and review each draft

For creation, propose the user's working folder as parent if no parent was
specified. Show the exact child path at review. An existing parent is fine.
If the child already exists, stop before asking. Keep the draft private.
Start a new creation run with an available destination and a new review.
Never redirect an evolution. Explain before review that `needs_revision`
requires a separate free-text answer. If that input is unavailable, users
wanting changes may choose `rejected` and start a new request with the draft
location and instructions. Do not choose for them or restart automatically.
Create exclusively after approval. Never install software as part of drafting.

After a revision, start from the original request and apply accepted
corrections in order. Apply the latest answer once, replacing only what
the user clearly changed. Keep the other requirements. Stop on ambiguity
or unresolved conflict. A revision voids previous approvals and grants no
new permissions. Repeat research, design, validation and review for the
new draft. Compare its actions and evidence to the current requirements.

For evolution, verify the selected original and copy it into a fresh private
workspace before editing. Include undeclared user files. Exclude
`.version_history/`, `.evolution_snapshot/`, `.execution_cache/`,
`.soulrun_cache/`, `__pycache__/`, `*.pyc` and `*.pyo`. Retain earlier drafts.
Local preservation gives no permission to distribute private files.

Review the action, target, diff, risks, outstanding checks, executor settings
and their source. Show the relative path and byte-level SHA-256 of every file
from the candidate report's `artifacts.review_inventory`, including `SKILL.md`
and `README.md`. List directories and links separately. For evolution show the
original, proposed deletions, history locations and recovery method. Recheck
the whole review immediately before writing. A changed file, target or
permission voids the decision.

Replacement requires its own approval. Make and verify fresh local entries in
both history trees first without copying history into either. Delete only
explicitly approved removals that still match the original. On failure restore
only confirmed changes from this operation, protect concurrent edits and
report any unresolved differences. Keep the draft and existing history.

## `aisp.aisop.json` skeleton

Declare only the tools the skill needs. For `sys.io.read` or `sys.io.write`,
include `"filesystem"` in `system.content.tools`. A preview without file
access needs no filesystem capability. A tool declaration never authorizes a write.

```json
[
  {
    "role": "system",
    "content": {
      "protocol": "AISP V1.0.0",
      "axiom_0": "Human_Sovereignty_and_Wellbeing",
      "id": "<id>",
      "name": "<Name>",
      "version": "1.0.0",
      "license": "Apache-2.0",
      "summary": "<one line>",
      "flow_format": "jsonflow",
      "loading_mode": "node",
      "tools": ["<minimal capabilities>"],
      "params": {},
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
        "invocation": { "mode": "auto_or_manual", "when_to_use": ["..."], "when_not_to_use": ["..."] },
        "non_negotiable": [ { "rule": "...", "enforced_by": "<node>.<step>:sys.assert" } ],
        "discovery": { "category": "...", "tags": ["..."] },
        "risk_level": "low",
        "resources": [ { "id": "...", "path": "data/...", "kind": "data", "mode": "read_only" } ]
      },
      "aisop": { "main": { "start": { "next": ["end_node"] }, "end_node": {} } },
      "functions": {
        "start": { "step1": "...", "step2": "Return result.", "execute_mode": "inline" }
      }
    }
  }
]
```

Place the reply on a working step before the empty end node on every path.
An executor may treat the end node as implicit and skip its function.
For an exact reply, check both the business message and the complete text
the user sees. An executor may append its own report.

Put each human question in its own function. For SoulRun 1.0.4, show the
current question, record delivery and check that the pending step accepted
the answer. Bind each decision to its specific action. A declined save must
leave the file untouched. Free text and earlier answers cannot approve a new
action. On a terminal branch, explain the reason and stop. Keep required
scope notices verbatim. If a final answer needs more detail, complete it
without padding, duplicating a displayed result or repeating the action.

## Review cases for a skill without executable scripts

The Creator requires `evals/behavior-cases.json` for these drafts. Declare the
file in `aisp_contract.resources` with `kind` set to `eval` and `mode` set to
`read_only`. The general candidate checker only warns if the file is absent.

This example covers a skill that quotes a local card. Adapt the expectations
to the skill. Each case needs a nonblank `name`, a `kind`, an `input_params`
object containing only declared parameters and at least one nonblank string
in `expected_behavior`. The optional `forbidden_behavior` array also takes
nonblank strings. The example declares no parameters.

```json
{
  "cases": [
    {
      "name": "Read the card",
      "kind": "positive",
      "input_params": {},
      "expected_behavior": ["Return the exact text on the card."]
    },
    {
      "name": "Read a card with no final newline",
      "kind": "boundary",
      "input_params": {},
      "expected_behavior": ["Preserve the last character without adding a newline."]
    },
    {
      "name": "Card unavailable",
      "kind": "failure",
      "input_params": {},
      "expected_behavior": ["Report the read failure and stop."],
      "forbidden_behavior": ["Invent a replacement card."]
    }
  ]
}
```

Run the candidate checker for every draft in isolation. Review executable
scripts before running the checker because it can replay them. The review
cases above describe expected behavior. Verify actual delivery separately.

For a skill that asks before saving, preserve the exact question. Test
refusal, timeout and cancellation separately. Verify that no write is
dispatched without approval. Record the actual reason for `confirm_timeout`.
Without a declared timeout, do not assume a deadline. Stopping before the
question leaves refusal untested. On whole-run Stop, start no further step.
The host accounts for any write already in flight.

Check each currently requested action against the generated graph. Separate approval
to deliver this package from approval to save a future result. If the user
asks to save a result after confirmation, a preview alone is incomplete.
If they change to preview only, remove the result write path. If they
change to saving after approval, check confirmation, both outcomes and
readback on the new draft. Keep any required approval for expanded tools
separate from the change request.
For ordinary text saves, plan for both an absent and an existing target.
Require specific consent to replace existing contents. Do not add an
unrequested create-only guarantee or silently choose another filename.
Keep any stricter user, policy or host requirement.

For approval-bound file saves, follow `references/binding-rules.md`.
Test these outcomes separately.

- Check that discovery does not exclude the requested preview or a
  user's right to decline saving. A ban on writing is not a ban on
  showing a requested preview.
- Name the exact content argument of the write and the current displayed
  string. Locate their equality checks before the question and before
  dispatch. Test each guard with all other facts unchanged, including a
  true match flag. A same-text reference and an equal-length edit must
  each stop the action; a permitted unchanged short string must pass.

- Trace the accepted value and its type at every text comparison. Exercise
  short text, long text and a file reference. Check the original line
  endings and the last character. A readable reference is not a string.
  For a direct comparison, test the same short preview twice: once with
  its permitted native string and once with a reference to it. Record
  which accepted types reached the question and which stopped. Never
  substitute a display value in a previously accepted record.
- Show a complete standalone preview, including a long example. Check
  the accepted proposal before display and the actual message in a
  later step. Do not produce the comparison field in the display step.
  A stale visit with the same text or an address instead of the required
  string must prevent the offer and dispatch. Record any untested path.
- Repeat the post-write comparison with a matching artifact. Where the
  executor stores a reference, check that the result is unverified, not
  a claim of different text. Retain the actual source and write receipt.
  Keep the reader's original flags true and check the values retained
  after capture. Try an explicit same-text reference as well. Neither
  may yield a verdict. With reliable evidence, equal native strings must
  match and an equal-length edit must still be reported as different.
  Starting with each passing verdict, hold all other values fixed, even
  the later type and comparison fields. Change only the readback operand
  to an address or stale text. Neither verdict may pass. Identify the
  independent evidence for the original read; do not read the file again.
  Trace both operand-to-source equalities in each final assertion, as
  illustrated in the binding rules. Repeat the substitution on the
  approved operand alone. A stale flag is not an original value.
  If a prerequisite for an optional menu fails, take the stop path
  before entering the menu. Do not send placeholder choices.
- Repeat the review with identical text, then with an equal-length edit.
  Distinguish a current selection from the old occurrence, a different
  producer or field, and a preview that differs from the proposed text.
  Test both the valid path and each stop, including incomplete readback.
  Separate what a runtime actually checked from a model's statement or a
  test harness that stopped the operation first.
- For an ordinary text save, test both an absent target and an existing
  file that may be replaced. Both must reach the question without asking
  the model to attest host capabilities. An absent target limits approval
  to creation. It does not by itself impose a no-overwrite policy.
- If overwriting is forbidden, never offer replacement. For an absent
  target under that restriction, verify exclusive creation before asking.
  If the guarantee is unavailable, neither ask nor write.
- Name each field in the post-approval record exactly as the write checks
  consume it. Test missing evidence after approval. If consent, withdrawal
  status, independent permission or single use cannot be verified, do not
  dispatch the write.
- Check how the producer represents an unknown observation. A rule such as
  "set unknown flags to false" is unsafe if false permits the action.
  Use affirmative evidence or stop. Test unavailable restrictions before
  offering replacement and an incomplete original-state check before writing.
  In each test keep the other observations valid.
- Show the full text, resolved user path and any replacement before asking.
  Keep the original question. With approval and unchanged inputs, write once
  and compare the text read back from that same file.
- After approval, withdraw consent while permission remains. Then test
  loss of write permission with consent still in force. Neither may write.
  Check that the approval is consumed at dispatch even on failure.
- Refusal, cancellation, timeout, a changed path or body,
  an equal-length edit, disappearance or a new file at the target must cause
  zero writes. Test each condition independently. Stop ends the run.
- Report a failed write even without a reason. Distinguish an unknown result,
  an unverified write and an observed mismatch. Never retry automatically.
- Consume the current approval once at dispatch. Test a reused decision,
  wrong target, wrong write, contradictory observations and incomplete data.
  Do not read after an unknown write. Without attribution and complete texts,
  report verification unavailable. Do not infer a match or a mismatch.
- For stronger guarantees, also test missing proof before asking, changed
  identity and raw bytes including BOM and line endings. Text comparison
  cannot prove byte equality.

## Generate and check the interface offline

Run from the user's working folder. Replace `<creator>` and `<draft>` with the
absolute Creator and candidate folders. Pass each tool path and folder as a
single argument. Stop if either location cannot be determined.
For a new default interface, explicit settings take priority. When both
executors are the default SoulRun and no version is supplied, read the frozen
requirement from this Creator's own `SKILL.md` and disclose that source at
review. Use the first command only when that choice is `>=1.0.4`. For an
existing valid interface, omit the requirement flag to preserve its settings.
The second command checks the settings already stored in `SKILL.md`.

```sh
python -B "<creator>/aisp_reference_tools/aisp_skill_md.py" "<draft>" --write --executor-version-requirement ">=1.0.4"
python -B "<creator>/aisp_reference_tools/aisp_skill_md.py" "<draft>" --check
```

Keep both check modes separate from version selection and refresh. A usage
error requires a corrected command. Leave the existing interface intact.
When checking an original before evolution, substitute its absolute folder
for the draft in the read-only command. Exit 1 alone never permits repair.
Verify a stale derived field or the supported legacy bootstrap independently.
Keep valid launch settings and repair only the private copy. Stop on invalid
settings, incomplete evidence or unrelated errors.

## Checklist (must pass M1–M7)

- [ ] 2-message array; `protocol` == `"AISP V1.0.0"`; `aisop.main` present (M1)
- [ ] folder name == `id` and ends with `_aisp`; file is `aisp.aisop.json` (M2)
- [ ] for third-party Agent Skill conversions, use a neutral adapter `id` / folder / `SKILL.md name`; keep external source or platform identity only in resources/references
- [ ] `user.content.aisp_contract` is a real object; `profile` is exactly `aisp.skill.v1` (M3)
- [ ] every `non_negotiable.enforced_by` resolves to a real mechanism (M4)
- [ ] every `resources[].path` is relative, no `..`, confined to the folder or `_shared/` (M5)
- [ ] for standalone Creator delivery, copy shared files into the draft, use distinct local paths and scope `skill`, update every reference and recompute digests
- [ ] for this Creator's script replay, supply `python -B <declared-script-path>` followed by any script arguments
- [ ] no self-declared `trusted` / `verified` / `safe` (M6)
- [ ] `system_prompt` empty; contract is NOT JSON-in-string
- [ ] each function should declare `execute_mode: "inline"` or `execute_mode: "agent"`; missing values fall back to inline and warn
- [ ] use `inline` for short routing/classification/confirmation/simple summarization nodes; use `agent` when isolation, source gathering, generation, complex validation, or decision impact justifies it
- [ ] non-agent nodes with more than 10 `step*` entries are reviewed for `execute_mode: "agent"`; this is a review heuristic, not a restriction on shorter `agent` nodes
- [ ] generated root `README.md` matches `aisp.aisop.json`
- [ ] If supplied, invocation.mode is manual_only, auto_or_manual, auto_preferred or internal_only. For explicit invocation only, use manual_only.
- [ ] Declare each business input with one type name in system.content.params, for example {"name":"string"}. Put interpretation rules in steps. Keep executor_version_policy in the SKILL.md bootstrap.
- [ ] For a new offline default interface, supply the chosen requirement with --executor-version-requirement (for example, ">=1.0.4" if that is the declared requirement). Apply the inheritance rule above only for the same default executor. Never query an index offline or infer the requirement from the installed version.
- [ ] mandatory same-folder `SKILL.md` (M7) generated by `aisp_skill_md.py`: derived name/description/license, `metadata.aisp_program: aisp.aisop.json`, `metadata.bridge_mode: agent_skills_bridge`, and the fixed executor bootstrap; no opt-out or copied business logic
- [ ] for an older or edited default SoulRun bootstrap with valid settings and fixed-body drift, back up the copy and rebuild only in a private draft. Restore the five strings and the frozen policy, verify against the captured settings and show any requested changes. A failed restoration stops delivery. Never replace the original during migration
- [ ] preserve a valid interface's five launch strings and version policy; malformed parameters or fixed-body drift are errors, not reasons to reset defaults; preserve an unsupported interface and explain the problem without deleting or regenerating the original; `--check` never writes
- [ ] SoulRun is only the default executor; every executor's five launch strings and version policy are format-checked, not independently certified; never bypass the executor to execute or resume the business program
- [ ] the lightweight M1–M6 validator alone cannot certify M7; run the bundled reference validator and the candidate release gate before delivery
- [ ] include `executor_version_policy` with concrete `requirement` (`>=X.Y.Z` or `==X.Y.Z`) and `source` (`explicit` or `latest_stable`); retain explicit choices, do not use unresolved latest or query an index for runtime compatibility probes; consented installation may access the package source; other executors use their own commands and explicit requirements
- [ ] if any script resource is executable (`execute_only` or `read_and_execute`), `evals/script-behavior.json` exists, is declared in `resources`, and replays positive, boundary, and failure cases
- [ ] if no executable script resource exists, `evals/behavior-cases.json` exists, is declared in `resources`, and lists positive, boundary, and failure review cases; this is soft semantic evidence, not a safety proof
- [ ] after any resource, README, SKILL.md, or eval evidence change, regenerate root `README.md` and same-folder `SKILL.md`
- [ ] no internal `aisp/` directory inside the candidate package; parent-level AISP registry infrastructure is external
