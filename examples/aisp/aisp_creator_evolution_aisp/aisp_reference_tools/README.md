# AISP Reference Tools Snapshot

This directory is an offline snapshot of the AISP reference tools from
`https://github.com/AIXP-Labs/AISP/tree/main/tools`.

- source commit: `uncommitted-working-tree`
- snapshot date: `2026-12-17`
- snapshot state: `working_tree_revision`
- snapshot note: local internal protocol candidate copied from the working tree;
  no Git or network verification. Manifest hashes prove local integrity only,
  not an unchanged upstream commit or external trust.
- manifest: `MANIFEST.sha256.json`

## Files

- `aisp_validate.py`
- `aisp_hash.py`
- `aisp_readme.py`
- `aisp_skill_md.py`
- `aisp_check_runtime_trace.py`
- `aisp_validate_agent_skill_bridge.py`
- `check_doc_sync.py`
- `check_markdown_links.py`
- `__init__.py`
- `_aisop_reference.py` (unchanged AISOP v1.0.0 Python reference, Apache-2.0, copyright 2026 AIXP Labs)

## Boundary

These files are reference implementations and optional local helpers. They are
not a trust root.

Checks and ordinary regeneration work offline. The bundled Creator uses
`soulrun>=1.0.4`. For a new offline interface using that same policy, pass
`--executor-version-requirement ">=1.0.4"`. With no explicit policy, first
generation or a refresh of a default-managed policy selects the latest
non-yanked stable release on PyPI. It stops if none meets the adapter
minimum of 1.0.4. Refresh preserves explicit policies. These tools do not
install or invoke the executor.

To switch executors, update the five launch fields and explicit version policy
in `SKILL.md` as described in [§20.1](../aisp_specification/AISP_Protocol.md).
Keep the generated formatting, run `aisp_skill_md.py <skill-folder> --check`
and record the interface file's SHA-256 separately from the package digest.
Normal regeneration preserves valid settings.

Use `aisp_validate.py`, `aisp_hash.py`, `aisp_readme.py`,
`aisp_skill_md.py`, `aisp_check_runtime_trace.py`, and
`aisp_validate_agent_skill_bridge.py` for
stronger local checks when their inputs are available. `check_doc_sync.py` and
`check_markdown_links.py` are repository-doc oriented and should be treated as
read-only reference material inside this standalone skill package.

Passing a reference tool check means only that the checked artifact satisfies
the rules implemented by that tool for the supplied inputs. Runtime enforcement,
tool-hardness, signatures, registry provenance, and publication trust still
require independent external evidence.
