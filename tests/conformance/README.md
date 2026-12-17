# AISP V1.0.0 conformance examples

## Check a static package

[The dataset](cases.json) contains 84 self-contained packages. Each is a separate test. No installation, model, network or execution of package instructions is needed.

1. Start with a fresh directory for each `id`. The `files` map pairs relative paths with SHA-256 keys in `texts`. Encode each decoded string as UTF-8 without normalizing newlines. Verify the key against these bytes. Write exactly those files, including any sibling `_shared` resources.
2. Validate the `simple_aisp` folder as a standalone package under the default static profile. Preserve object order in JSON Flow. Do not run any steps or the launcher in `SKILL.md`.
3. Compare `expect` (`pass`, `warn` or `fail`) and `conformant`. Both pass and warn are conformant. Compare each non-informational diagnostic against `diagnostics` in order. Locations are relative to the fresh directory. A fragment after `#` identifies the location in the two-message document by role. Multiple occurrences of one code matter.
4. The primary `rule` and `code` identify the first failure or the first warning when there are no failures. A clean pass has rule `M1-M7` and a null code. Independent implementations may map their own names to the corresponding rule, severity and location.

For example, `entry_and_call` has both an extra space at the end of the entry and an unknown system call. Report both. `FR_chain_ghost` remains conformant with a missing-function warning. The `params_bad` case has two distinct diagnostics. `params_nullable` and `params_nested` isolate them. `valid_confirm` and `mismatch` distinguish an exact binding from a different operation. `duplicate_resource` has two readable files with the same logical path. `reserved` demonstrates an ignored field.

## Isolate one change

Compare `valid_package` with `adapter_explicit`. The program and README are byte-identical. A reviewed alternative configuration with an explicit version policy produces one warning. The adapter name and commands are inert examples. Never execute them. The following four variants each change one part of that interface.

| Case | Expected rejection |
|---|---|
| `adapter_mixed` | The help command switches back to the default executor. |
| `adapter_policy` | The lower bound stays `>=1.2.3`. Only the source changes to `latest_stable`, which a third-party executor cannot use. |
| `adapter_header` | A derived value uses a noncanonical escape. |
| `adapter_body` | Fixed bootstrap text differs. |

The cases `contract_as_text`, `missing_binding`, `parent_path`, `remote_path`, `read_executable` and `run_read_only` include both companion documents. Where the invalid source prevents regeneration, the original documents remain in place. Compare the full ordered list in those cases. For example, a string contract stops interface validation before the contract checker reports M3.

## Compare trace evidence and tool enforcement

[The runtime cases](runtime.json) use one inert skill and 23 independent evidence inputs. They exercise two decisions. A trace can be internally consistent yet insufficient to establish hard tool enforcement. No installer, skill, adapter, model or untrusted command needs to run.

1. Create a fresh folder named by `skill_id`. Write the three `files` values as UTF-8 text under their exact filenames and check each against `sha256`. Unlike the static dataset, these values are literal text. Keep this package unchanged across cases.
2. Store each `trace` as a separate JSON document **outside** the folder. Run the trace checker against the package and that document. Compare the ordered diagnostics with `trace_codes`. An empty array means no diagnostics. A warning allows the trace to pass. Any error makes the trace fail.
3. Use the same package and trace with the package validator's `--strict-tools` option. Supply `--tool-capabilities` only when this case includes `capabilities`. Compare the code for rule R6 with `strict_code`, including informational codes. Only `AISP_I_R6_TOOLS_HARD` passes this second check in the dataset. The ordered trace diagnostics and the package's R6 result have different scopes.
4. Reset all inputs between cases. In particular, a capabilities file from an earlier case must never supply a missing tool. Match rule, meaning and severity if another implementation uses different identifiers.

| Compare | What to look for |
|---|---|
| `two_events` and `duplicate_scope` | Two distinct tool claims cover the list. Repeating one leaves the other unverified. |
| `duplicate_scope` and `separate_complete` | The same trace produces the same warning. Only the second case adds a complete capability declaration with provenance, so its strict package check passes. |
| `unscoped_hard` and `unprovenanced` | An explicit capabilities file must meet its own provenance requirement. |
| `conflict_with_capabilities` and `collapse_then_dispatch` | A second claim cannot erase a contradictory event. |
| `confirmation_bypass` | A recorded bypass fails even if every tool is covered. |

These checks cannot authenticate a claim, prove that a user approved anything, or establish the final delivery. Verify those properties against the executor separately.

## Run both datasets

Run the [reference test](../test_conformance.py) from the repository root.

```shell
python -B -m unittest discover -s tests -p test_conformance.py
```
