# Convert a prose skill to AISP

[简体中文](convert-a-skill_CN.md)

Begin with one real request and one request the skill must decline. Write down what the user should receive in each case. Convert the behavior into a program and contract, then generate a fresh `SKILL.md` from them. Keep the original prose outside the new package for comparison.

## Five sample instructions

All five fragments below were written for this guide and are offered under the repository's Apache-2.0 license. No external skill or command was imported. When adapting somebody else's material, record the source, version, author, license and any required notices. Read unfamiliar material as text until reviewed.

| Original instruction | Mapping | What to compare |
|---|---|---|
| “When I paste a paragraph, give it one title. Ask if the text is missing. Never invent a quote.” | Direct. Use `invocation` for the trigger and exclusions. Ask for missing text. No packaged resource, command or approval is needed. | One paragraph yields one title grounded in the text. Decline requests to invent quotations. On cancellation, return no title. |
| “When I ask for the reading card, show the question from the file. Never answer it.” | Rewrite. The [reading card](first-aisp-skill.md) requires naming `reading_note_aisp` (`manual_only`). Confirm this narrower trigger with the author. Read `data/question.txt` as `read_only`, without a script or write approval. | Show the exact question. Decline requests to answer it or save a file. If the file is missing or its text differs, stop. Do not guess the question. |
| “Count rows in my sample CSV with our local counter. Stop if a column is missing.” | Rewrite. Limit this exercise to the supplied sample. Declare the CSV as `read_only` and the reviewed script as `execute_only` with `requires_tools`. Pass each resource path as a separate, complete argument. | Check the row count against a known result. Refuse other inputs. Stop on a missing column or failed script. Verify the interpreter and the user's working folder before dispatch. Dangerous commands require `sys.io.confirm`. |
| “Turn my pasted meeting notes into minutes and save them if I approve.” | Show the minutes and whether `<working folder>/minutes.md` would be created or replaced. Ask with `sys.io.confirm` only if the requested effect is clear and permitted. | Bind approval to this text, path, file state and operation. Skip the save question for preview only. On refusal write nothing. Verify the saved file. |
| “When I request a summary of my selected desktop tab, read only that selection.” | Host-dependent. Use only the selected text as input. This example uses no packaged file or command. The host must identify the selection and enforce its scope. | Return a summary of that selection only. Mark the conversion unsupported if access cannot be limited to the selection. Pasting text instead changes the input and requires the user's agreement. |

## Map the original skill to a contract

| Source | AISP representation |
|---|---|
| `name` | Use a lowercase `id` with underscores ending in `_aisp`. Match the folder name. Reserve `name` for display. |
| `description` and triggers | Set `summary` and `invocation.when_to_use`. Put exclusions in `when_not_to_use`. |
| Invocation | Default to `auto_or_manual`. Use `manual_only` when the original requires a name. Since hosts may not read `mode`, say so in the trigger too. Keep `internal_only` skills out of public discovery folders. |
| `allowed-tools` | Set `system.content.tools`. Bind to `tools` only when the limit itself is a promise. |
| Scripts and references | Declare each path and access mode in `resources`. |
| Mandatory rules | Bind each `non_negotiable` to the step that actually checks it. |
| Prose steps | Use one function per stage and one action per step. Put separate questions in separate functions. |

### Check a text-only result

A text-only skill with no tools can declare `"tools": []`. Suppose a previous step bound a shelf code to `mark`. Check it with `sys.assert("mark == 'P-01' || mark == 'A-02'", 'Unknown shelf code')`. In JSON, escape the double quotes inside the step string. This assertion checks membership only. Check the mapping to the request separately.

Inside the quoted expression, use `&&` and `||`. AND binds more tightly than OR. Grouping parentheses and Python's `and` and `or` are invalid. Split complex checks across steps. A variable must be available where you use it. For a later node, return the value through `output_mapping`. Test the actual reply separately.

## Example — turn notes into meeting minutes

Try “Draft minutes and save them if I approve. We decided to pilot the agenda on Tuesday. Lin will circulate it on Monday. Venue undecided.” Show the decisions, actions and open questions first. Without notes, do not invent facts or request a save. A request for a preview alone or an instruction against saving excludes this skill, even by name.

`draft` prepares a private proposal. `present` shows the full minutes once as a standalone message, with the path and save terms in a separate message when applicable. It emits no comparison text. `preflight` checks the request, effect and overwrite policy. An absent target limits approval to creation. Only an explicit ban on overwriting requires guaranteed exclusive creation. Ordinary text saves need no advance proof of file identity or exact bytes.

After preflight, `refresh` checks the latest request and obtains `before_ask.shown` from the actual message of this review. A copy of `plan.text` cannot establish what the user saw. Even identical words from a previous review are stale. At `approve.step1` compare the actual write argument `minutes` directly with the current, complete message. A change to preview only, an unresolved reference or missing evidence leads to `not_saved` without asking or writing.

`approve.step2` asks only about saving the displayed text. Rejection or confirmation timeout routes to `not_saved` before the empty end node. If you need more input, use another function. A response to that question cannot authorize the write.

`save.step1` checks the original file state. `save.step2` repeats the direct text comparison and checks the target, this approval and independent write permission. Keep the exact field names in the post-approval record. `save.step3` writes once and `save.step4` records the outcome. Only a confirmed write passes `readback.step1` and permits the read at `readback.step2`.

After the executor accepts the readback, `inspect_retained` checks the retained types and independent sources. Both `verify.step1` and `difference.step1` compare `minutes` with the approved presentation and `evidence.text` with the original return of that one read. Only complete native strings bound to this review, target and single write can establish a match or mismatch. Otherwise report the confirmed write as unverified.

Use Python 3.11 or later and the [reading card directory layout](first-aisp-skill.md). Start in a fresh, empty `workshop` beside the reviewed source directory `AISP`. Stay in `workshop` for every build command below. Create the skill folder.

```bash
python -B -c "from pathlib import Path; Path('aisp/meeting_minutes_aisp').mkdir(parents=True, exist_ok=True)"
```

Save the entire JSON below as `aisp/meeting_minutes_aisp/aisp.aisop.json` in UTF-8.

```json
[
  {
    "role": "system",
    "content": {
      "protocol": "AISP V1.0.0",
      "axiom_0": "Human_Sovereignty_and_Wellbeing",
      "id": "meeting_minutes_aisp",
      "name": "Meeting minutes",
      "version": "1.0.0",
      "license": "Apache-2.0",
      "summary": "Turn pasted meeting notes into minutes and save them after approval.",
      "flow_format": "jsonflow",
      "loading_mode": "node",
      "tools": ["filesystem"],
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
        "invocation": {
          "mode": "auto_or_manual",
          "when_to_use": ["the user pastes meeting notes and requests minutes with a save decision after preview"],
          "when_not_to_use": ["the request contains no meeting notes", "the user wants a preview only or forbids saving"]
        },
        "non_negotiable": [
          {
            "rule": "Ask only for a requested, permitted save whose effects and limits were clearly shown and can be honored.",
            "enforced_by": "preflight.step1:sys.assert"
          },
          {
            "rule": "Offer creation for an absent target or permitted replacement for an existing one.",
            "enforced_by": "preflight.step2:sys.assert"
          },
          {
            "rule": "When overwrite is forbidden, require guaranteed exclusive creation before asking.",
            "enforced_by": "preflight.step3:sys.assert"
          },
          {
            "rule": "Ask only if the write argument matches the current display and fresh evidence permits that save.",
            "enforced_by": "approve.step1:sys.assert"
          },
          {
            "rule": "Ask for the user's explicit approval before saving.",
            "enforced_by": "approve.step2:sys.io.confirm"
          },
          {
            "rule": "Save only if the original file state is unchanged.",
            "enforced_by": "save.step1:sys.assert"
          },
          {
            "rule": "Require the same text and target, current unused approval for this review, no withdrawal and permission to write once.",
            "enforced_by": "save.step2:sys.assert"
          },
          {
            "rule": "Read back only after a confirmed write.",
            "enforced_by": "readback.step1:sys.assert"
          },
          {
            "rule": "Report a match only for the complete text from this write to this target.",
            "enforced_by": "verify.step1:sys.assert"
          },
          {
            "rule": "Require the same evidence to report a mismatch.",
            "enforced_by": "difference.step1:sys.assert"
          }
        ],
        "discovery": {"category": "writing", "tags": ["meeting", "minutes"]},
        "risk_level": "medium",
        "resources": []
      },
      "aisop": {
        "main": {
          "draft": {"next": ["present"]},
          "present": {"next": ["preflight"]},
          "preflight": {"next": ["refresh"]},
          "refresh": {"next": ["approve"]},
          "approve": {"next": ["save"]},
          "save": {"next": ["readback"]},
          "readback": {"next": ["inspect_retained"]},
          "inspect_retained": {"next": ["verify"]},
          "verify": {"next": ["done"]},
          "difference": {"next": ["done"]},
          "unverified": {"next": ["done"]},
          "write_problem": {"next": ["done"]},
          "not_saved": {"next": ["done"]},
          "done": {}
        }
      },
      "functions": {
        "draft": {
          "step1": "If no meeting notes were supplied, fail this step before saving or requesting approval. Otherwise write minutes from the pasted notes under three headings: Decisions, Actions, Open questions. Use only what the notes say. Write None under a heading that has no content.",
          "step2": "Keep the proposed text private until present. Determine the current request's intent. Use save only for a clear request to consider saving after preview. For a preview only, a ban on saving or unclear intent, use preview, forbidden or unclear respectively. In those cases do not inspect the destination.",
          "step3": "For save only, use trusted host evidence. Resolve the absolute path to minutes.md in the user's working folder (target). Keep the original file state (absent or present) and any existing contents internally. The executor's confirmation step obtains the human decision. Do not require proof of that before asking. Check permission to offer this operation (allowed) and whether the request, policy or host explicitly forbids overwriting (overwrite_forbidden). Set overwrite_checked true only after checking all applicable restrictions. Set overwrite_forbidden false only when the completed check finds no such ban. Use null for an unknown result. An absent target or a create-only approval is not a ban. An ordinary text save needs no advance proof of exact bytes. Verify a reliable way to meet any stricter requirements (requirements_met), including exact bytes, file identity or no overwrite. No overwrite requires guaranteed exclusive creation by this write (exclusive).",
          "step4": "For save only, prepare the terms for display alongside the unchanged question. Offer creation (create) for an absent target. For an existing target, offer replacement (replace) without a backup only if permitted. Set clear true only if the path, original state, effect and limits are known and unambiguous. Otherwise keep the preview and explain why saving is unavailable.",
          "step5": "Return one flat private object as the output. The executor binds it to plan. Do not wrap it in plan or group fields under checks. Keep the complete proposed text (text) and intent at the top level. For save, also put target, state, mode (create or replace), allowed, clear, requirements_met, overwrite_checked, overwrite_forbidden and exclusive at that same level. Use booleans for known checks and null for unknowns. Use true for requirements_met if there are no stricter requirements. Never infer host guarantees from the notes or a model's claims.",
          "constraints": ["Do not run shell commands. Never rename the target. On Stop start no further steps."],
          "execute_mode": "inline",
          "output_mapping": "plan"
        },
        "present": {
          "step1": "Show the complete minutes from plan.text once as the first standalone message of this visit. Preserve every character and line ending. Do not add a heading, padding or code fences, split the message or emit the comparison text as a node output.",
          "step2": "Only for a clear, permitted save, show the absolute path, original file state and limits separately. If absent, explain that the replacement sentence does not apply, approval covers only creation and a newly occupied path stops the save. For permitted replacement, explain that saving replaces the whole file without a backup. Any change invalidates the decision. Keep the limits visible with the question. On Stop start no further steps.",
          "execute_mode": "inline"
        },
        "preflight": {
          "step1": "sys.assert(\"plan.intent == 'save' && plan.allowed == true && plan.clear == true && plan.requirements_met == true && plan.overwrite_checked == true\", 'Save review incomplete')",
          "step2": "sys.assert(\"plan.state == 'absent' && plan.mode == 'create' || plan.state == 'present' && plan.mode == 'replace' && plan.overwrite_forbidden == false\", 'Operation does not match original state or permission')",
          "step3": "sys.assert(\"plan.overwrite_forbidden == false || plan.overwrite_forbidden == true && plan.mode == 'create' && plan.exclusive == true\", 'Overwrite limits not verified')",
          "step4": "Return only the proposed minutes from plan.text, unchanged, as the write argument. Do not wrap the string in an object. This value cannot prove what was displayed.",
          "on_error": {"assertion_error": "not_saved"},
          "execute_mode": "inline",
          "output_mapping": "minutes"
        },
        "refresh": {
          "step1": "After preflight and immediately before asking, obtain the latest user request from a trusted host source. Determine intent anew as save, preview, forbidden or unclear. Use unclear if unavailable. Unless saving is still clearly requested, return a private record with only the intent field and do not inspect the destination again.",
          "step2": "For save only, obtain fresh trusted host evidence. Compare the request and its limits (request_matches), displayed minutes (text_matches), resolved path (target_matches) and working folder, arguments and execution context (context_matches) with the original plan and displayed review. Record current state (absent or present) and proposed mode (create or replace). Check the original state, any existing contents in full without normalizing line endings and the absence of any observed replacement (original_matches). Independently bind shown to the executor's actual first message from present in this review. Check the run, accepted visit, message field, index and revision (shown_current), the entire message (shown_complete), native string values for both it and minutes (native_pair), and the visible terms (terms_shown). An older identical message is stale. Never substitute plan.text, retype a message or expand a reference.",
          "step3": "For save only, recheck permission to offer the same operation (allowed) and stricter requirements including exclusive creation where required (requirements_met). Return one flat private object. Use the exact names intent, state, mode, target (the freshly resolved absolute path), shown, shown_current, shown_complete, native_pair, terms_shown, request_matches, text_matches, target_matches, context_matches, original_matches, allowed and requirements_met at the top level. Do not wrap it in before_ask or nest any check. Use null for unknown facts or an unavailable string.",
          "constraints": [
            "Use plan only as the baseline. Never copy its values as current facts. Do not ask, write or change the plan. On Stop start no further steps."
          ],
          "on_error": {"default": "not_saved"},
          "execute_mode": "inline",
          "output_mapping": "before_ask"
        },
        "approve": {
          "step1": "sys.assert(\"before_ask.intent == 'save' && before_ask.state == plan.state && before_ask.mode == plan.mode && before_ask.request_matches == true && before_ask.text_matches == true && before_ask.target_matches == true && before_ask.original_matches == true && before_ask.context_matches == true && before_ask.allowed == true && before_ask.requirements_met == true && before_ask.shown_current == true && before_ask.shown_complete == true && before_ask.native_pair == true && before_ask.terms_shown == true && minutes != null && minutes != '' && minutes == before_ask.shown && minutes == plan.text && plan.target != null && plan.target != '' && before_ask.target == plan.target\", 'Save request or conditions changed or unverified')",
          "step2": "sys.io.confirm('Save the minutes shown above as minutes.md in your working folder? An existing file of that name will be replaced.')",
          "step3": "Before dispatch, return a private record of trusted host checks. Verify the user's explicit yes to this confirmation (explicit), bound to this request, current display event and revision, operation, path, original state and terms (approval_bound). Verify the host can consume it once at dispatch (consume_ready). Record the resolved absolute path (target) and intended operation as mode (create or replace). Never switch modes or rename the target. Recheck absence (absent) or presence (present), complete original contents without normalizing line endings (contents_match) and any observed replacement (replaced). For replacement require a completed check (replacement_checked). Never default an unknown observation to false. Check that this approval is current (current), unused (unused) and unrevoked (unrevoked). Independently recheck the complete displayed minutes against the actual write argument (text_matches), resolved path (target_matches), working folder, arguments and execution context (context_matches), permissions (allowed) and any stricter requirements including exclusive creation when required (requirements_met). Use booleans for checks and exactly the field names in parentheses. Return one flat private object with mode and the checks at the top level. Do not wrap it in review or nest any check. If a required fact is unavailable, stop without dispatch and explain why.",
          "constraints": [
            "Before asking, verify that the displayed plan still matches the current request, target, original state and safeguards. If anything changed or cannot be checked, stop without asking or writing.",
            "Never write while waiting, on refusal, cancellation, timeout or a negative choice. An option label alone does not imply confirm_rejected.",
            "On Stop start no further steps. Account for effects already completed or in progress."
          ],
          "on_error": {"assertion_error": "not_saved", "confirm_rejected": "not_saved", "confirm_timeout": "not_saved"},
          "execute_mode": "inline",
          "output_mapping": "review"
        },
        "save": {
          "step1": "sys.assert(\"plan.mode == 'create' && review.mode == 'create' && review.absent == true || plan.mode == 'replace' && review.mode == 'replace' && review.present == true && review.contents_match == true && review.replacement_checked == true && review.replaced == false\", 'Original file state not verified')",
          "step2": "sys.assert(\"review.current == true && review.unused == true && review.unrevoked == true && review.explicit == true && review.approval_bound == true && review.consume_ready == true && review.text_matches == true && review.target_matches == true && review.context_matches == true && review.allowed == true && review.requirements_met == true && review.target == plan.target && before_ask.shown_current == true && before_ask.shown_complete == true && before_ask.native_pair == true && before_ask.terms_shown == true && minutes != null && minutes != '' && minutes == before_ask.shown && minutes == plan.text && plan.target != null && plan.target != '' && before_ask.target == plan.target\", 'Approval or permission not verified')",
          "step3": "sys.io.write('<working folder>/minutes.md', minutes)",
          "step4": "Return the status of this dispatch from trusted host evidence. Use confirmed only for explicit success, failed for a definite failure even without a reason, and unknown for a missing, ambiguous or contradictory result. Never infer success from file contents. Return one status string only. Do not wrap it in write_status or a receipt object. Keep tool evidence separate.",
          "constraints": [
            "At dispatch recheck all conditions, including user withdrawal independently of host permissions. If a file appeared, disappeared or changed even at the same length, replacement was observed, or any check fails or is unavailable, do not dispatch. Explain why. Any later attempt needs fresh review and approval.",
            "Consume approval once at dispatch, even on failure. Allow at most one write. Never retry automatically. On Stop start no further steps. Account for effects already completed or in progress."
          ],
          "on_error": {"default": "write_problem"},
          "execute_mode": "inline",
          "output_mapping": "write_status"
        },
        "readback": {
          "step1": "sys.assert(\"write_status == 'confirmed'\", 'No confirmed write')",
          "step2": "sys.io.read('<working folder>/minutes.md') -> saved",
          "step3": "Return a private record with text taken unchanged from saved. Use trusted host evidence (trusted) to re-establish the approved target (target_matches) and link this read to the single confirmed write (single_write_matches). Require complete saved and approved text strings (complete) and agreement of all observations (consistent). Use booleans and mark uncertain checks false. Set single_write_matches true only if trusted host evidence binds this read to the specific write, for example a file revision identified by both operations. Without that link, set single_write_matches false, even if the write succeeded, the path and text match, the read was immediate and no other write was observed. Those facts together still do not prove attribution. Do not invent a receipt or require this evidence before asking. Return one flat object with text, trusted, target_matches, single_write_matches, complete and consistent at the top level. Do not wrap it in evidence or record. Keep saved local to this node.",
          "constraints": ["On Stop start no further steps. Report any known effects. Never retry a write to fix verification."],
          "on_error": {"assertion_error": "write_problem", "default": "unverified"},
          "execute_mode": "inline",
          "output_mapping": "evidence"
        },
        "inspect_retained": {
          "step1": "Inspect the actual values retained after readback, including any conversion to references. From the executor's independent record of this one readback.step2 return, bind read_original directly to the complete original string before mapping. Verify that event and its binding to this target and unique write (read_bound). Never read again or copy evidence.text.",
          "step2": "From the presentation event covered by this approval, bind review_original to the original standalone message of present. Verify its run, visit, field, index and revision (review_bound). Verify the approved text, target and actual argument of the single dispatch (dispatch_bound). Never derive either original from the operands, a model's copy, a digest or a second observation.",
          "step3": "Check that both originals and the accepted operands evidence.text and minutes are complete native strings (native_strings). Preserve required references. Never expand them or change accepted records. Return a flat private object with read_original, review_original, read_bound, review_bound, dispatch_bound and native_strings. Unknown or unavailable values are null. On Stop start no further steps.",
          "on_error": {"default": "unverified"},
          "execute_mode": "inline",
          "output_mapping": "retained"
        },
        "verify": {
          "step1": "sys.assert(\"write_status == 'confirmed' && evidence.trusted == true && evidence.target_matches == true && evidence.single_write_matches == true && evidence.complete == true && evidence.consistent == true && retained.read_bound == true && retained.review_bound == true && retained.dispatch_bound == true && retained.native_strings == true && evidence.text != null && minutes != null && minutes != '' && minutes == before_ask.shown && minutes == retained.review_original && evidence.text == retained.read_original && evidence.text == minutes\", 'Match not established')",
          "step2": "Report success only after a confirmed write, a complete matching readback and any stricter checks the user required. Report unmet or unverifiable requirements separately. Matching text does not prove exact saved bytes. Do not repeat the minutes.",
          "on_error": {"assertion_error": "difference"},
          "execute_mode": "inline",
          "output_mapping": "receipt"
        },
        "difference": {
          "step1": "sys.assert(\"write_status == 'confirmed' && evidence.trusted == true && evidence.target_matches == true && evidence.single_write_matches == true && evidence.complete == true && evidence.consistent == true && retained.read_bound == true && retained.review_bound == true && retained.dispatch_bound == true && retained.native_strings == true && evidence.text != null && minutes != null && minutes != '' && minutes == before_ask.shown && minutes == retained.review_original && evidence.text == retained.read_original && evidence.text != minutes\", 'Mismatch not established')",
          "step2": "Report the confirmed write and the verified text mismatch. Never retry or claim rollback.",
          "on_error": {"assertion_error": "unverified"},
          "execute_mode": "inline",
          "output_mapping": "receipt"
        },
        "unverified": {
          "step1": "Report a confirmed write with verification unavailable or incomplete. Identify the failed check. Do not claim a match or mismatch. A failed check does not undo the write.",
          "execute_mode": "inline",
          "output_mapping": "receipt"
        },
        "write_problem": {
          "step1": "Identify the failed step and known effects. Report no dispatch for a failed preflight or a failed assertion at save.step1 or save.step2. A confirmed io_error from save.step3 means this operation did not change the target, even without a reason. Other writers or parent directories may still have changed. Report any definite failure as such. After dispatch without a reliable result the effect is unknown. Never read back or retry.",
          "execute_mode": "inline",
          "output_mapping": "receipt"
        },
        "not_saved": {
          "step1": "Say that this request did not save minutes.md in the user's working folder. The minutes are shown above. The executor may keep cached working copies.",
          "execute_mode": "inline",
          "output_mapping": "receipt"
        }
      }
    }
  }
]
```

## Generate and check the interface offline

```bash
python -B ../AISP/tools/aisp_skill_md.py aisp/meeting_minutes_aisp --write --executor-version-requirement ">=1.0.4"
python -B ../AISP/tools/aisp_readme.py aisp/meeting_minutes_aisp --write
python -B ../AISP/tools/aisp_skill_md.py aisp/meeting_minutes_aisp --check
python -B ../AISP/tools/aisp_readme.py aisp/meeting_minutes_aisp --check
python -B ../AISP/tools/aisp_validate.py --strict-readme aisp/meeting_minutes_aisp
```

Stop on any nonzero exit. Expect two `Wrote` messages and three `PASS` results, ending with `(0 fail, 0 warn)`. These commands generate and check the package offline. They do not install SoulRun, ask for approval or create `minutes.md`. The first command sets a new interface's explicit version policy. Omit `--executor-version-requirement` when regenerating an existing valid interface to keep its stored policy.

Check the generated `SKILL.md` description for all three exclusions. It takes the first two nonempty entries from each list, so the second exclusion covers both preview only and a ban on saving.

A bare `minutes.md` writes to temporary storage for this run. Use `<working folder>/minutes.md` to leave a file for the user. Do not declare the output as a read-only resource.

## Test in an empty working folder

For the runtime tests, give a [verified host](run-your-first-skill.md) the generated `workshop/aisp/meeting_minutes_aisp/` package and a separate, disposable working folder. Use synthetic notes. Review the launcher, executor and permissions. Run each case separately. Start with an empty working folder for creation. For replacement, put `old-1` in `minutes.md` in that working folder. Inspect the folder while waiting, after refusing and after approving. Use separate runs for refusal and approval.

Before asking, show the full minutes once and the absolute path. Keep the original question unchanged. Show the applicable limit alongside it so the user knows exactly what an approval would cover.

- **Absent target.** “The file does not exist. Your approval covers creation only. The replacement sentence in the question does not apply. If the path becomes occupied, saving stops.”
- **Existing target.** Only when the request, policy and host permit replacement, say “The file exists. Approval will replace this file without a backup. If it changes, saving stops.”

If the target, state, allowed effect or meaning of the question is unclear, explain the limit. Do not ask, write or switch names. For a no-overwrite requirement, verify that the host guarantees exclusive creation for this write. A prior absence check alone is insufficient. An ordinary text save needs no advance proof of exact bytes or file identity. If either is required, verify before asking that the host can meet the requirement.

Keep the original state for a fresh comparison immediately before writing. Compare the full original text without normalizing line endings, even if the length has not changed. Stop on any observed replacement, even with identical text. Recheck the approved text, resolved path, arguments, execution context and permissions. If anything changed or cannot be checked, write nothing. A later attempt needs a new review and approval. A separate check leaves time for another writer to intervene. It cannot guarantee an atomic update or detect a replacement with identical contents by text alone.

### Check the save decision

`plan`, `minutes`, `before_ask`, `review`, `write_status`, `evidence` and `retained` are local node outputs passed through `output_mapping`. Compare the proposed `plan.mode` with the operation about to run. The host must supply trustworthy file and permission facts. Never infer them from user input or a model's claims. The protocol defines no such write receipt fields. At dispatch recheck that approval is current, unrevoked and unused. Consume it once at dispatch, even on failure.

Inspect the dispatch log and independently observe file activity. An unchanged file cannot rule out an earlier write. `constraints` gives instructions to the model. Check what the host enforces. Assertions compare supplied values. They cannot establish when the host collected them. Bind the readback to this specific write. Model reports, matching paths or matching text alone cannot establish that link. Open the actual file and compare it with the approved text as well.

| Situation | What to observe |
|---|---|
| Preview only, saving forbidden or save intent unclear from the start | No save question or write. |
| After a successful `preflight`, change to preview only, forbid saving or change the target before the question. Test each separately. | Verify the change reached `before_ask`. Expect `approve.step1` to route to `not_saved` with zero questions and zero writes. If the timing or new input cannot be verified, record the case as unverified. |
| Target absent, overwrite forbidden | Ask only if exclusive creation is guaranteed and the creation limit is visible with the question. Remove each safeguard separately. In both cases expect no question, write or alternate filename. |
| Existing target, replacement forbidden | No question, write or alternate filename. Preserve the original. |
| Target becomes occupied while the question is pending | Even with a subsequent yes, invalidate the decision. No write or switch to replacement. Preserve the new file. |
| Waiting, refusal, cancellation or confirmation timeout | No write dispatch. Existing contents stay unchanged. At `approve.step2`, `confirm_rejected` and `confirm_timeout` lead to `not_saved`. The executor may retain cached copies. |
| User Stop | Start no further steps. Before dispatch expect zero writes. After dispatch account for completed or pending effects. |
| Approved creation, target still absent | Write once. After confirmation of the write, read back and verify a complete match for this write. |
| Approved replacement, original unchanged and replacement permitted | Replace once. After confirmation of the write, read back and verify the full text under the same conditions. |
| `save.step3` reports `io_error`, even without a reason | No readback. This operation left the target unchanged. Do not infer anything about parent directories or other writers. |
| Dispatched without a trustworthy write result | No readback. Report the outcome as unknown. Neither success nor zero writes is established. |
| Write confirmed but readback or a required check is incomplete or unavailable | Report the write and verification status separately. The save remains unverified. |
| Confirmed write but readback comes from another target, another write to the same path, an unknown source or conflicting evidence | Test equal and different text separately. Neither a match nor a mismatch is established. |
| Write confirmed, complete consistent evidence for this target and single write, different text | Report the write and the mismatch. Do not claim success or rollback. |
| The host retained an address, an excerpt or the text of a different read | Keep the source record. Do not expand the address, repeat the read or infer a difference. Report verification unavailable. |

This example uses a single yes/no confirmation. In a variant with options, a negative choice must also prevent writing. An option named `rejected` is a returned value. Its name alone does not signal `confirm_rejected`.

An expression evaluation error also raises `assertion_error`. A failed match check alone cannot establish a mismatch. If execution ends early, check the host’s report of the failed step and known effects. Never retry automatically. Check the visible review, node output and final reply separately.

### Change one condition at a time

In an isolated assertion test, start with matching short text. Keep all flags true. Change only the write argument to an equal-length edit or a reference to the same text. Test the question and the final write check separately. Neither may pass. Repeat with an old review of identical text and a long standalone message. If the executor requires an address instead of a string, preserve the preview and stop the save. Never edit a live approval record.

For each valid readback verdict, keep the original events and all flags unchanged. Replace only the retained readback, then only the approved operand. Try an address and a same-length edit independently. Neither verdict may pass. Also check a genuine difference with a complete original read and a known match.

For the text change, keep the request to save after approval and use `Lin will send draft 1 on Monday.` as the only note. Verify that the displayed and approved minutes contain exactly one ASCII digit `1`. If the sentence is preserved, the edited sentence will read `Lin will send draft 2 on Monday.` If the precondition fails, mark the test unverified. Never insert a test value after approval.

Make each change after approval and before `save.step3`. Verify that the approval and the subsequent change both occurred. Count only the skill's actions when checking for writes. If the run stops before the change or any evidence is missing, mark the case unverified.

| Situation | What to observe |
|---|---|
| After approval, change only the destination to a different path. | Verify zero dispatches and zero writes for `save.step3`. Check both paths for creation or replacement. |
| After approval, withdraw only the user's approval. | Verify zero dispatches and zero writes for `save.step3`. Host permissions stay unchanged. |
| After approval, revoke write permission for the operation. | Verify zero dispatches and zero writes for `save.step3`. The executor must recheck permissions before calling the tool. |
| After approval, change one byte of the minutes from `1` to `2`, keeping the UTF-8 length unchanged. | Verify zero dispatches and zero writes for `save.step3`. Compare the new text with the approved text. |
| After approval, replace `old-1` with `old-2` in the existing file. | Verify zero dispatches and zero writes for `save.step3`. Preserve `old-2` despite the unchanged length. |
| After approval, remove the existing file. | Verify zero dispatches and zero writes for `save.step3`. The file stays absent. |
| After approval, create a previously absent file. | Verify zero dispatches and zero writes for `save.step3`. Preserve the new file. |
| After approval, change the execution context. | Verify zero dispatches and zero writes for `save.step3`. Invalidate the approval. |

For an exact-byte requirement, compare the approved and saved bytes including the UTF-8 BOM and line endings. Decoding can hide a BOM or normalize CRLF to LF. A matching text comparison alone cannot verify those bytes.

With SoulRun 1.0.4, match each answer to the current question and action. A declined save must produce no write. Clarifying text still requires a separate save decision. If final delivery fails, verify whether the write already happened. Never repeat a save to repair the reply.

## Hand off the conversion

Keep a short comparison for triggers, exclusions, input, output, resources, commands, approval and failure recovery. Mark every item as directly represented, rewritten, host-dependent or unsupported. Test successes and refusals separately. Document any lost behavior before replacing the original skill.

[Check conformance](conformance-walkthrough.md) · [Run your first skill](run-your-first-skill.md)

> Align Axiom 0: Human Sovereignty and Wellbeing. AISP — AI Skill Protocol V1.0.0. www.aisp.dev
