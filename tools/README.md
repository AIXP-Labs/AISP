# AISP Protocol Tools 1.0.0

These Python 3.11+ command-line tools inspect AISP packages without running
the skills. They use the Python standard library. The wheel installs the tools
and their command-line entry points. The source distribution also includes
the portable conformance tests and their data.

## Choose a check

The repository scripts run directly from a checkout. Installing the tools adds the corresponding commands to the active Python environment. Use paths appropriate for your working directory.

| Task | Installed command | What to supply |
|---|---|---|
| Inspect one skill or a collection | `aisp-validate` | A skill folder or collection. Add `--strict-readme` to require the generated introduction. |
| Check a generated file | `aisp-readme` or `aisp-skill-md` | A skill folder and `--check`. Use `--print` to preview a regeneration before any `--write`. |
| Check discovery and handoff | `aisp-validate-agent-skill-bridge` | A collection of native skills with their interfaces. |
| Inspect integrity records | `aisp-hash` | A skill folder and `--json`. Review files outside the manifest's scope separately. |
| Review execution evidence | `aisp-check-runtime-trace` | The skill folder followed by a trace file for that skill. |
| Check project documentation | `aisp-check-doc-sync` or `aisp-check-markdown-links` | `--root` followed by a full AISP repository checkout. |

For an existing valid `SKILL.md`, omit version options to preserve its stored policy. Choosing a new explicit requirement or refreshing a default-managed one is a separate action. Resolving the default version during generation or refresh queries the package index. The check modes work offline.

## Optional execution with SoulRun

Static checks and explicit interface generation work without an executor.
To install the tools and the default executor together from a checkout
or unpacked source distribution, use `python -m pip install ".[soulrun]"`
in a separate Python 3.11+ environment. If you already have the tools,
install only the executor with `python -m pip install --upgrade "soulrun>=1.0.4"`.

Run `soulrun --version` in the host environment and compare the package
version with the skill's stored requirement. Run `soulrun --verify-engine`
to check local engine files. Preserve the original environment and cache
for unfinished runs. See [SoulRun 1.0.4](https://pypi.org/project/soulrun/1.0.4/).

## Check an unpacked source distribution

From the unpacked directory containing `pyproject.toml`, run:

```shell
python -B -m unittest discover -s tests -p test_conformance.py
```

The suite checks static package cases and runtime evidence fixtures offline.
A passing result does not certify a live executor or authorize a skill to run.

## Inspect a skill

After installing the wheel, use `aisp-validate --help` to see the options.
For a folder named `reading_note_aisp` in the current directory, run:

```shell
aisp-validate --strict-readme reading_note_aisp
```

Bring your own package or use the [full AISP repository](https://github.com/AIXP-Labs/AISP)
for examples, schemas, the specification and contributor guides. Neither
distribution includes an executor.
