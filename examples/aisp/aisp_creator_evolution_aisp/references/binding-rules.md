# enforced_by Binding Rules (AISP)

How to bind each `non_negotiable` red line to a real mechanism. Hard guarantees require a conforming runtime to enforce the bound operation; a `sys.*` name alone is not proof. Natural-language rules are policy-as-prompt (soft); `enforced_by: tools` is hard only when the runtime actually enforces tool permissions (otherwise advisory, R6).

## Grammar

```
enforced_by := <node>.<step>:<mechanism>   # e.g. interpret.step1:sys.assert
             | aisop.main                    # guidance, checked for graph existence
             | tools                          # the runtime tool allow-list enforces it
```

The referenced `<node>.<step>` MUST exist in `functions`, and name a reachable, complete `sys.assert` or `sys.io.confirm` step (`sys.assert_fake` is not `sys.assert`). `aisop.main` MUST be the entry graph. Dangling references fail M4. Static matching does not evaluate an assertion. Use AISOP-supported comparisons and boolean operators. Python methods and comprehensions are unsupported. An assertion must name a variable and parse as an AISOP expression. Bind checks on delivered output after its last edit.

Test a false condition and a missing variable separately. Reading a missing
variable raises `AISOP_E_EXPR_UNDEFINED`. At `sys.assert`, both failures raise
`assertion_error`, preserving any reason code. Limit each claim to what the
expression checks. A caller can supply the same flags as an executor.

## Choosing a mechanism

| Red line is about… | Bind to | Why |
|--------------------|---------|-----|
| A precondition / postcondition that must hold | `<node>.<stepN>:sys.assert` | Deterministic check; hard fail on violation |
| A human gate before an irreversible action | `<node>.<stepN>:sys.io.confirm` | Forced-blocking confirmation (Axiom 0 / SE7) |
| Required ordering or a mandatory node | `aisop.main` | Only the graph’s existence is checked |
| Capability restriction (no network, no writes outside scope, no trades) | `tools` | The tool allow-list bounds what the runtime can do |
| Resource confinement | `tools` | Requires runtime enforcement of both the tool list and file scope |

## Rules

1. Prefer `sys.assert` or `sys.io.confirm` over `tools` over prose whenever a deterministic check exists.
2. Never bind a red line to a node/step that does not exist — generate the step first.
3. A confirmation red line MUST use `sys.io.confirm`, never a prose "ask the user".
4. Keep red lines minimal and machine-checkable; descriptive guidance belongs in `functions` (Tier A), not in `non_negotiable`.
5. Do not weaken an inherited red line during evolution (no removing a constraint, lowering `risk_level`, or expanding `tools`). An intentional policy change requires separate explicit human authorization and a documented decision; supporting evidence alone is not permission.

## Review a revised action

Start with the original request. On review, interpret only the new answer
against `research_input.current_requirements`. Keep unaffected requirements.
Stop on ambiguity or conflict. A revision invalidates prior approvals and
cannot grant new permissions.

Use the full output of `--prepare-research initial` as `previous` on the
first retry. For later retries use the last successful output of
`--prepare-research retry`. Send the current research status and gaps.
Only a review revision adds the exact answer and a map of changes. Each
entry replaces or adds one named requirement. Use JSON null only to remove
a requirement the user explicitly withdrew. Each answer appears once in
`accepted_corrections`. Do not apply `revision_request` again at design
or validation. A retry for incomplete research carries the requirements
forward without another answer. Review the actual draft against the new
requirements and the original permission limits.

For example, a summary skill may offer a preview alone or a preview followed
by an optional save after confirmation. Start with the requested mode in
`previous`. For each clear correction use `change` equal to `keep` for an
unrelated edit, or the explicitly requested new mode. An unresolved change
matches neither row. Carry the selected mode into the next correction.
For `keep`, omit `result_action` from the changes. For a switch, supply
the new `result_action`. The derived `result_write_path` is `forbidden`
for preview and `after_confirmation` for save. It is null when neither
mode applies. This describes the design and grants no write permission.

| Check | Example expression |
| --- | --- |
| Preview only | `change == 'preview' \|\| change == 'keep' && previous == 'preview'` |
| Save after approval | `change == 'save' \|\| change == 'keep' && previous == 'save'` |

These local examples check an interpretation supplied by the reviewer.
They cannot interpret free text. Check the result against the actual graph.
Preview alone excludes a result write. A requested save needs a reachable
confirmation, a guarded write, readback after a confirmed write and a
no-write path. Package delivery has its own approval.

## File saves that require approval

The executor's confirmation step obtains the human decision. Do not ask the
model to attest host capabilities before the question. An ordinary text
save can reach confirmation when the request, destination, effect and
permission to offer that operation are clear. Confirming a plan does not
establish permission to dispatch it. Use the exact field names expected by
the write checks. Missing or unknown evidence blocks the write. Apply any
stricter user, policy or host requirements before asking.

| Check | Example expression |
| --- | --- |
| Protect identity and bytes | `identity_bound && original_bytes_bound && protection_through_dispatch` |

### Trace text through a review

Before generating a save path, follow the actual value from the draft to
the displayed text, plan, confirmation, dispatch arguments and readback.
At each comparison identify the producer, the selected field, its runtime
type and which review it belongs to. Check the value that the executor
accepted, not just how a reader renders it.

- Use a complete native string for text equality when that representation
  is permitted. Preserve every character. A reference, a display excerpt,
  a digest or a claim that two values match is not the text. Keep required
  file references as evidence; never duplicate a file into a field to get
  past a required reference, or change an accepted assertion snapshot.
- A revision invalidates the previous review even if the words did not
  change. Use the executor's current source and review evidence, not the
  first readable occurrence or matching text. Recheck the full proposed
  text against what was shown. A model cannot certify its own selection.
- If the executor cannot bind a required comparison to the current complete
  text, report which comparison is unavailable. Keep the preview; do not
  offer an operation whose review cannot be established. If the gap arises
  after approval, do not dispatch. If readback is inconclusive, report
  verification unavailable, not a mismatch. Never remove a check to make
  a candidate pass.

These are design checks, not new protocol fields. An ordinary text save
does not require special raw-byte or file-identity guarantees just to ask.

Compare the actual write operand, not a flag about it. For example, if
`sys.io.write(target, body)` will use `body` and the current reviewed
string is `plan.shown`, keep `body != null && body == plan.shown` in
an assertion before asking and in the final guard before the write.
Both checks must fail closed. Use the draft's own bindings. Do not
compare a field with itself or let a second copy of the proposal stand
in for the displayed text. Keep the separate source, revision, consent,
target and original-state checks. Equality does not establish consent.

When testing each guard separately, hold permission and match flags
true. Replace only the write operand with a reference to the same text,
then with different text of the same length. Neither may pass. If a
required address prevents a reliable comparison, keep the preview and
stop. Do not change a reference into inline data to force the test.

#### Typed pair: compare the accepted values

Suppose an action checks `plan.text == preview` and the current preview
is the permitted inline string `"Draft A\n"`. The plan's text is also
`"Draft A\n"`. A reference object pointing to that exact string is not a
string, even if an input reader shows the same characters. Keep the current
source, visit, field and revision in the existing review evidence. Check
the full current message and the intended operation and target separately.

Test both representations before offering the action. Use the actual
accepted values for every assertion. Do not normalize whitespace, put a
reference in a scalar slot, or replace a required address with a copy.
If the runtime requires an address and no permitted comparison exists,
keep the preview and explain why the action cannot be offered. Do not
mark that path verified. A later readback is a separate observation.

For readback, check how the executor stores the comparison field. Even
an initially plain string may become a reference when it matches a capture
or an artifact. If the comparison cannot be bound to two complete strings,
report insufficient evidence through the existing verification path. A
reference beside the original string cannot prove that the text changed.
Do not suppress the source file or turn this check into a condition for
asking the original question.

### Keep the preview distinct from its evidence

Obtain the proposed write value first. Show the complete preview once
for that revision. Do not also emit the comparison value as an output
of the display step: the executor can store a matching message as an
address, even when the submitted field was a string. In a later step,
use the actual message from that review and check its source and visit.
Reusing the proposal, or retyping the message, proves nothing about
what the user saw. An old message with identical words is still stale.

Keep the presentation intact. Do not pad, trim, split or relabel text
to avoid addressing. If a required operand is an address or the current
display cannot be established, keep the preview and stop the save path.
Test this with a standalone message as well as an edited preview.

### Check the retained readback before reporting a difference

An executor may turn a string into a reference after the reader returns.
For example, the saved text and a matching file may both contain
`Draft A`, but the retained readback can be an address. Comparing that
address with the string gives `!=` without establishing a text difference.
Flags recorded before this conversion cannot establish the retained type.

In a separate step, inspect the accepted readback and approved text with
their original sources. Do not expand references or recopy an operand.
Require reliable evidence of two complete, comparable native strings and
the same target and write. Keep the direct comparison for each verdict.
Do not rely on a model's claim, a failed equality test or a non-null value.
If the host cannot establish these facts, report the confirmed write as
unverified. Do not retry. This check belongs after the write, not before
the original confirmation.

Check the final operands, not just a previous type label. Start with a
real difference. If the readback is then replaced by a reference, a stale
`different` result can still agree with `!=`. The comparison must not pass.
Where the host already permits the independently bound native strings,
check the retained readback against the original value of this one read,
and the approved operand against the actual reviewed text. Require these
checks for both verdicts in addition to the direct comparison. A second
read, a second name for the operand, a digest alone or a model's copy is
not an independent observation. Never expand a required address to obtain
a passing comparison. If the binding cannot be established, keep the
confirmed write distinct from its unverified contents.

For example, the last assertion for each verdict needs **all** the
existing prerequisites and the corresponding comparisons below. These
are local names, not new fields in a host contract.

| Verdict | Comparisons in the same assertion |
| --- | --- |
| Match | `approved == review.original && actual == read.original && actual == approved` |
| Difference | `approved == review.original && actual == read.original && actual != approved` |

Here `review.original` comes from the approved presentation event, and
`read.original` from the independent return record of this same read.
Neither is assigned from the operand being checked. All four values must
be complete native strings with verified provenance. If a prerequisite
fails, neither expression proves anything about the saved contents.

### Ordinary text saves

An ordinary request to save a result after approval does not require
exclusive creation. Keep the proposed destination. Offer creation if
absent. If an existing file may be replaced, make the question explicitly
cover replacement. Never assume consent, silently rename the target or
override a user, policy or host restriction.

1. Show the complete text and the resolved path in the user's working folder
   (or the full path the user specified). Use forward slashes. A bare name
   may refer to temporary storage. Identify the target before asking. If the
   location or effect is unclear, keep the draft and stop.
2. Record whether the file exists. For an existing file, keep a private
   comparison of its original contents without displaying the old text.
   Explain that saving replaces those contents and whether a backup will
   exist. Never assume that a request to create a file permits replacement.
3. Ask once with `sys.io.confirm`. Preserve the original question. An ordinary
   save need not wait for executor proof of file identity or raw bytes.
   An absent target limits this approval to creation. Stop if a file
   appears. If the user, policy or host forbids overwriting, verify that
   this write guarantees exclusive creation before asking.

4. Use a fresh, unused approval for this exact text, target and reviewed
   state. Refusal, cancellation, timeout or a decision to skip saving means
   no write. A skip option is a value. Only an explicit refusal raises
   `confirm_rejected`. Cancellation ends the wait with `confirm_timeout`.
   Never dispatch another step after Stop.
5. Immediately before writing, verify that the user has not withdrawn
   approval. Check host permission separately. In the dispatch example,
   `approval_current` includes continued consent for this exact review.
   `permission_current` covers the host's authority. Neither implies the
   other. Unknown consent or authority blocks dispatch.
   Recheck the working folder,
   destination, text and original contents. Stop without writing if any
   check fails, a file appeared or disappeared, the complete original text
   changed (even at the same length), or the host observed a replacement.
   Compare without normalizing line endings. Existence and size alone are
   insufficient. Any observed change requires fresh review and approval.
   Equal text cannot reveal a different file with identical contents.
   Ordinary checks cannot guarantee file identity or an atomic update.

6. Consume the current approval once at dispatch, including a failed attempt.
   Write once. Never retry automatically. A reported failure is a failure
   even without a reason. If the outcome is unknown, say so and do not read back.
7. For a confirmed write, read the same target back and compare the text
   with the approved text. Report a difference only for a reliable comparison.
   If readback failed or cannot be tied to this write, report the write as
   confirmed but unverified. A matching path, timing or text alone does not
   link a read to a write. Missing, conflicting or incomplete evidence cannot
   establish a match or mismatch. Text equality does not establish byte equality.
   Never overwrite a later edit to repair a discrepancy.

Deletion, payment and sending require their own approval. Saving a result
does not authorize those actions or replacement of a skill package.

For an existing file, combine the dispatch conditions below with this
ordinary check. The names are local examples. A failed read or an uncertain
comparison must stop the write. Never default an unknown
`replacement_observed` to false. Use the stronger checks if required.

Separate the observation from the check. Prefer a positive result such as
`original_check_passed`: the required comparison was completed and the
available observations show no replacement. This is not proof of file
identity. A missing observation is not a completed check. Before offering
replacement, require evidence that the applicable restrictions allow it.

In the example below, `false` must mean a completed check with a negative
finding. If the result is unknown, stop instead of supplying a default.
Test loss of each fact on its own, including loss of the overwrite policy
before asking and loss of the replacement observation before dispatch.

| Check | Example expression |
| --- | --- |
| Ordinary existing | `still_present && original_text_matches && replacement_observed == false` |

### Strict checks

When the user, policy or host forbids overwriting, require an absent
target and a host operation that guarantees exclusive creation. Stop
before asking if the target exists or the operation is unavailable.
If another writer creates the file first, leave it untouched. Do not fall
back to replacement or a new name. An absence check alone cannot
enforce this rule.

| Check | Example expression |
| --- | --- |
| Create only | `still_absent && exclusive_create_supported` |

The remaining identity and byte checks apply when the task or policy
requires those guarantees. Combine them with exclusive creation if both
apply. If a required protection is unavailable, stop before asking and
explain the limit. Never silently relax it.

Before asking, show the content and canonical target. Bind the approved
encoding and bytes, working folder, parent identity, permissions and original
state. For an existing file, bind both its identity and exact original bytes.
For an absent file, bind absence. If the executor cannot protect this state
through dispatch, stop before asking.

At dispatch, require a current, unused approval for that review. Recheck all
bindings and consume the approval once as part of the guarded operation.
A prior existence check alone cannot protect a subsequent write. A changed
or unverifiable binding requires fresh review. Never dispatch on refusal,
timeout, cancellation or a pre-dispatch Stop.

These illustrative AISOP expressions use **local** names for facts a trusted
executor has already established. They do not define protocol fields or grant
permission. Never populate them from user input, model assertions or an
untrusted tool result. Pick the original-state condition from the review,
even if the current state differs. Require both that condition and the common
dispatch condition.

| Check | Example expression |
| --- | --- |
| Dispatch | `approval_current && approval_unused && context_matches && parent_matches && target_matches && permission_current && content_matches` |
| Originally present | `still_present && original_identity_matches && original_bytes_match` |
| Originally absent | `still_absent` |
| Verified equal | `write_confirmed && executor_attested && target_matches && single_write_matches && evidence_consistent && raw_compared && raw_equal == true` |
| Verified mismatch | `write_confirmed && executor_attested && target_matches && single_write_matches && evidence_consistent && raw_compared && raw_equal == false` |

For byte-exact verification, use the actual raw bytes read from the same
target for that one write, including any BOM and line endings. Re-establish
the target at readback. A successful dispatch check cannot substitute for
this evidence. Set `evidence_consistent` to true only when all required
observations agree. For example, different decoded text under the same
decoding rules contradicts a claim of identical bytes. Matching normalized
text can still hide a real byte difference such as CRLF versus LF.
Missing, inconsistent or ill-typed facts cannot prove either comparison. Never infer mismatch just because the equality check failed.
