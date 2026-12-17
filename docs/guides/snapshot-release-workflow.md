# Snapshot Release Workflow

The `aisp_creator_evolution_aisp` example carries offline snapshots of AISP
specification files, protocol schemas, reference tools, and AISOP specification
files. These snapshots make the example package reviewable when it is copied or
distributed outside the repository.

Use a reviewed checkout at the repository root. Local snapshot hashes let you
compare bytes. Trust, freshness and publication status require separate evidence.

---

## When To Refresh

Refresh the relevant snapshot whenever one of these source areas changes:

| Source area | Snapshot directory |
|-------------|--------------------|
| `specification/` | `examples/aisp/aisp_creator_evolution_aisp/aisp_specification/` |
| `schemas/` | `examples/aisp/aisp_creator_evolution_aisp/aisp_protocol_schemas/` |
| `tools/` | `examples/aisp/aisp_creator_evolution_aisp/aisp_reference_tools/` |
| AISOP upstream specification | `examples/aisp/aisp_creator_evolution_aisp/aisop_specification/` |

Keep the bundled `_aisop_reference.py` byte-identical to the selected official
AISOP reference, including its license and attribution. Refresh the Creator copy
with the other tools. Verify the main and embedded validators on the same valid
program and the same invalid entry. A fallback to a different installed checker
would hide a missing dependency.

If a new reference tool is added, update these files as well.

- `examples/aisp/aisp_creator_evolution_aisp/aisp.aisop.json`
- `examples/aisp/aisp_creator_evolution_aisp/aisp_reference_tools/README.md`
- `examples/aisp/aisp_creator_evolution_aisp/aisp_reference_tools/MANIFEST.sha256.json`
- `examples/aisp/aisp_creator_evolution_aisp/README.md` via `aisp_readme.py --write`
- `examples/aisp/aisp_creator_evolution_aisp/SKILL.md` via `aisp_skill_md.py --write`

---

## Working-Tree Snapshot

Before committed source provenance has been verified, use an honest working-tree
state such as the current `working_tree_revision` (older snapshots may use
`working_tree_uncommitted`) and identify unverified source as
`uncommitted-working-tree`. Match the README and manifest metadata. These markers
mean local working-tree content, not an immutable published commit. Do not query
Git or refresh upstream sources without authorization.

Update each affected manifest and matching snapshot README before regenerating dependent files. Creator declares both as resources, along with its Chinese `README_CN.md`. If any of their bytes change, regenerate the Creator `README.md` using the commands under [Final Release Snapshot](#final-release-snapshot). Compare its `resources_sha256` with the value from `python -B tools/aisp_hash.py --json examples/aisp/aisp_creator_evolution_aisp`.

Preserve the existing interface and its frozen version settings. If its fixed body is
obsolete, set the original aside and review a deliberate rebuild in a clean
copy using an explicit version requirement. A first generation without one
can query the package index.

For this revision the three bundled interfaces use `soulrun>=1.0.4`. Check
the installation string and explicit policy together, then compare the raw
interface bytes. Use `--executor-version-requirement ">=1.0.4"` for an
intentional migration to that lower bound. Preserve unrelated user settings.

For the repository tests, prepare Python 3.11+, `jsonschema>=4` and `setuptools>=84.1.0`. Inspect skipped tests. On Windows, the release script's `-PrivacyOnly` mode checks the source before the Python checks. The commands below include the reviewed discovery script and Git checks. Use the final Git commands to identify any local edits left in the checkout.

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
python -B -m unittest discover -s tests
git diff --check
git diff --exit-code
git status --porcelain=v1 --untracked-files=all
```

`git diff --exit-code` detects unstaged tracked edits. Use the final status
command to check staged changes and untracked files as well. Expect no output
from status for a clean checkout. Review intentional edits before publication. On Windows, run `powershell -NoProfile -File scripts\release_check.ps1 -RequireClean` for the final release check. Add `-IncludePytest` only in an environment with pytest installed.
See [Conformance walkthrough](conformance-walkthrough.md) for the difference
between fixture checks and runtime evidence.

---

## Final Release Snapshot

With separate publication/source-verification authorization, verify the source for each snapshot before recording a release claim.

1. Identify the source commit. For each entry in the three AISP manifests, compare the source bytes at that commit against the corresponding snapshot using the mapping above. This revision has 6 specification files, 4 schemas and 10 reference tools. Record the source path, snapshot path, byte count and SHA-256 for each pair.
2. Verify AISOP separately against its own source commit. Its manifest distinguishes the upstream `source_files` from the bundled `files`. Check the recorded `link_projections` before comparing the resulting bytes.
3. Check that each manifest and its README agree on source commit, snapshot date and state. `check_doc_sync.py` verifies local metadata and snapshot integrity. It does not fetch the source commit or compare the upstream bytes.

Record the source commit whose files were verified. A later packaging commit can carry the snapshot metadata and regenerated documentation. A tracked manifest cannot contain its own final commit hash. Only after source verification may the state
be changed to a maintainer-chosen committed-source state. An unavailable source
commit must not be replaced by an invented hash or a claim of verification.

After changing the manifest or any declared resource, use the following regeneration commands with a current interface and reviewed settings. Inspect the diff before repeating the checks. Skip the write commands on an unchanged checkout.

```bash
python -B tools/aisp_readme.py examples/aisp/aisp_creator_evolution_aisp --write
python -B tools/aisp_skill_md.py examples/aisp/aisp_creator_evolution_aisp --write
```

Repeat the checks above and the following Creator checks. The simulator checks the static flow only. Use the clean-tree check after the intended changes have been recorded.

```bash
python -B tools/check_doc_sync.py --root .
python -B tools/check_markdown_links.py --root .
git diff --check
git diff --exit-code
python -B examples/aisp/aisp_list.py --check
python -B tools/aisp_readme.py examples/aisp --check-all
python -B tools/aisp_skill_md.py examples/aisp --check-all
python -B tools/aisp_validate.py --strict-readme examples/aisp
python -B examples/aisp/aisp_creator_evolution_aisp/scripts/simulate_aisp_flow.py examples/aisp/aisp_creator_evolution_aisp
```

For the delivery check, first review Creator's scripts and the arguments in
`evals/script-behavior.json`. Use an isolated environment with the required Python
dependencies. The scripts run with the caller's permissions. A temporary copy
keeps ordinary test output separate but does not restrict access outside it.

Review the draft for local settings, chat logs, keys and hidden files before
running the gate. A recognized private name stops the check before inventory
or replay. Prepare a separate clean copy and review the exact files again.
Child processes receive a limited environment but can still access resources
available to their OS account. Use a private environment without credentials.

Run this Python snippet from the repository root. It gives the draft a fresh
absolute workspace, keeps its folder name and uses the original Creator for
the reference checks. For executable cases, authorize a second empty private
directory with `--replay-workspace`. Keep it separate from the draft workspace,
Creator and delivery destination. The gate removes its temporary copy on both
success and failure. Omit the replay option for drafts without scripts. A passing report has `"pass": true` and lists the
actual cases in `artifacts.script_cases`. A nonzero exit or unexpected file
change stops the check. Keep the report outside the checkout. Its
`candidate_root` and `creator_root` can identify local folders. Review nested
diagnostics and share only a separately labelled, redacted copy. Preserve the
original report and its digest privately.

```python
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

creator = Path("examples/aisp/aisp_creator_evolution_aisp").resolve()
with tempfile.TemporaryDirectory() as tmp, tempfile.TemporaryDirectory() as replay:
    workspace = Path(tmp).resolve()
    draft = shutil.copytree(creator, workspace / creator.name)
    subprocess.run([
        sys.executable, "-B", str(creator / "scripts/check_generated_candidate.py"),
        str(draft), "--creator-root", str(creator), "--workspace", str(workspace),
        "--replay-workspace", str(Path(replay).resolve()),
    ], check=True)
```

Repository releases preserve existing history. Reinitializing this repository
or force-pushing rewritten history is prohibited. Normal commits and ordinary
pushes require explicit authorization.

Keep the evidence and the digest of the exact package you tested. If you change the snapshot metadata or regenerate files after validation, recompute the package digest and verify the final files before distribution.

---

## Trust Boundary

Snapshot hashes prove only that the local snapshot contents match the recorded
manifest. They do not prove that the upstream source is trustworthy, current, or
safe. Publication trust still requires external provenance, registry policy, or
signature evidence outside the skill package.

> Align Axiom 0: Human Sovereignty and Wellbeing. AISP — AI Skill Protocol V1.0.0. www.aisp.dev
