# Contributing to AISP

[中文版](CONTRIBUTING_CN.md)

Thank you for your interest in contributing to the AI Skill Protocol! This document provides guidelines for contributing to the project.

> ⚠️ **Contribution Status (Current Stage)**
>
> We welcome **discussion through GitHub Issues** at this stage of development.
>
> **External Pull Requests are not currently accepted.** If you have a proposal — bug report, feature idea, specification clarification, or conformance rule suggestion — please open an issue describing it. If we agree it adds value, maintainers will implement it and credit you.
>
> This policy may be revisited in the future.

> **Stage Status (V1.0.0)**
>
> At this early stage of AISP V1.0.0, the AIXP Labs core maintainers decide normative changes under the [governance process](GOVERNANCE.md#decision-process).

## How to Contribute

### Reporting Issues

- For vulnerabilities, follow the [private reporting instructions](SECURITY.md#reporting-a-vulnerability). Keep sensitive details out of public issues.
- Use [GitHub Issues](https://github.com/AIXP-Labs/AISP/issues) for other bugs, features and specification changes. Maintainers apply the `spec-change` label to specification proposals.
- For a reproducible bug, give the revision, working directory relative to the checkout, command, expected result and observed rule code. Use a minimal synthetic example. Remove local paths and private input from any output you share.

### What Happens to a Proposal

Maintainers may ask for clarification in the issue. If they accept your suggestion, they implement it and credit you in the commit or release notes.

### Specification Changes

Anyone may propose an AISP specification change through GitHub Issues. Maintainers can also initiate revisions directly. No public discussion period is required at this stage.

1. Maintainers review Axiom 0 compliance, technical soundness and the effect on earlier packages.
2. They decide the change, its version and whether and when to release it.
3. For every normative change, update the specification, [CHANGELOG](CHANGELOG.md) and related documentation. Record the affected packages, migration steps and version decision in an Architecture Decision Record (ADR) in `adrs/`.

### Documentation Changes

Suggestions for non-normative content (topics, guides, reference) are welcome via issues — typo fixes, clarifications, additional examples are particularly valued. Maintainers will implement accepted suggestions.

## Writing Guidelines

### RFC 2119 Keywords

When writing normative specification text, use the keywords defined in [RFC 2119](https://tools.ietf.org/html/rfc2119):

- **MUST** / **MUST NOT** — Absolute requirements
- **SHOULD** / **SHOULD NOT** — Strong recommendations with documented exceptions
- **MAY** — Truly optional behavior

These keywords MUST be capitalized when used in their normative sense.

### Terminology

- Use "AISP skill" (not "AISP agent" or "AISP application") for a governed skill package
- Use "skill folder" for `<id>/` (`aisp/<id>/` in a collection) and "skill file" for its `aisp.aisop.json`. The full `<id>` includes `_aisp`. Write `<stem>_aisp` only when showing how to form the ID.
- Use "skill contract" for `user.content.aisp_contract`
- Capitalize "Axiom 0" (it is a proper noun)
- Write "Tier A" (execution) and "Tier S" (contract)
- Never use "Claude" or "Anthropic" as branding; the suffix is always `_aisp`

### Document Structure

- Begin each topic document with a one-paragraph introduction
- Use tables for field specifications
- Use code blocks with language annotations for examples
- Use Mermaid diagrams for flow and architecture illustrations
- Use relative links within the documentation-site tree; link repository-only specifications/schemas through public source URLs so MkDocs does not emit broken outside-tree links
- Keep existing English/Chinese pairs aligned in requirements, commands, examples and limitations; do not imply that English-only references already have translations
- Explain one version-gated bootstrap, not several bootstrap types; preserve explicit constraints, consent, post-install checks and executor neutrality
- Separate static/fixture success, real-host results and publication authorization; never remove red lines or hide runtime warnings to make a check pass

### Documentation Checks

Before submitting changes, run `pwsh -NoProfile -File scripts/release_check.ps1 -PrivacyOnly`
from the root of a clean source copy. It checks local files without running
Git or the test suite. Keep personal settings, chat inputs and logs outside
the checkout. Use synthetic evidence in public examples. Review the actual
diff, site, packages and logs separately before sharing them.

Keep agent session histories, browser captures (`.har`) and local authentication
files out of public examples. A template such as `.env.example` still undergoes
content checks. If a CI or release step fails, rerun that command privately.
Share only a redacted reproduction. Keep original diagnostics outside the repository.

Keep runtime/evolution caches, logs, private keys and local credential files out
of distributable packages. `.gitignore` is protection against accidental addition,
not access control, a secret scanner or removal of already tracked/history data.
The public `.env.example` exception is for reviewed placeholders only. Do not
blanket-ignore JSON/Markdown, fixtures or evidence directories to hide findings.

Build in an isolated environment satisfying `setuptools>=84.1.0`; the reference
tools still have no runtime dependencies. Tests use the separate `jsonschema>=4`
extra; pytest and MkDocs Material remain optional, separately installed tools.
Inspect wheel/sdist contents, not only the checkout. CI uses verified full action
SHAs and read-only contents permission, with credential persistence disabled;
updating those pins requires a fresh upstream check. These settings do not prove
that hosted CI or a complete vulnerability audit has passed.

Build from a clean source copy. Leave client history and archived sessions
outside the copy. Keep [setup.py](setup.py) with the source. It gives each
wheel build a fresh temporary directory so old files under `build/lib/` stay
out of the wheel. `MANIFEST.in` filters known private paths from stale
`*.egg-info/SOURCES.txt` lists. The regression tests supply both a stale
list and a synthetic file left in the build directory.
Selected public data controls remain in sdist, not in the tools-only wheel;
required Python modules and legal files are compared byte-for-byte with the source
in both formats, not merely checked for matching filenames.
Retention does not mean that the tools distributions include the entire repository.
CI installs the declared build backend and sets
`AISP_REQUIRE_ARCHIVE_TEST=1`, making missing/old backends fail rather than skip.
The local release wrapper requires this test too; it does not install the backend
for you. Without this required profile, an older or missing active backend makes
this specific local test skip, not pass; use an
isolated test environment rather than changing global packages automatically.

Choose a setup for your task. Run commands from a trusted checkout with a Python 3.11+ environment outside the repository.

| Task | Setup |
|---|---|
| Inspect a package or check documentation links | Run the source scripts directly with the standard library. |
| Run schema and mandatory archive tests | Run `python -m pip install "jsonschema>=4" "setuptools>=84.1.0"` in the test environment. |
| Work on the installed tools | Optionally use `python -m pip install -e ".[dev]"`. This includes `jsonschema`. Check the active environment separately for the archive test backend. |
| Exercise a live example | In a separate environment, `python -m pip install -e ".[dev,soulrun]"` adds `soulrun>=1.0.4`. Follow the [first run guide](docs/guides/run-your-first-skill.md). |

The offline suite needs no executor. Install `pytest` separately if you use it. Editable installs can create build metadata in the checkout. Use a clean copy for release checks.

When editing documentation declared as a skill resource, review the generated README as well. For example, changing Creator's Chinese guide changes its resource digest. Preview the result before writing it.

```bash
python -B tools/aisp_readme.py examples/aisp/aisp_creator_evolution_aisp --print
python -B tools/aisp_readme.py examples/aisp/aisp_creator_evolution_aisp --check
```

A mismatch is expected if the digest has changed. After reviewing the diff, replace `--print` with `--write` and repeat `--check`. Keep the English and Chinese guides aligned. Mirror any changes to published ADRs in both `adrs/` and `docs/adrs/`.

To build the site, install its separate dependency in your chosen environment:

```bash
python -m pip install mkdocs-material
```

From the repository root, choose a dedicated build-output directory outside the
checkout that contains no personal files; MkDocs cleans its output directory:

```bash
python -B tools/check_doc_sync.py --root .
python -B tools/check_markdown_links.py --root .
python -B -m mkdocs build --strict --site-dir ../aisp-docs-site
```

These checks do not run models or authorize publication. A local-link check alone
does not test MkDocs' `docs/` boundary. The full `release_check.ps1` wrapper invokes
Git even without `-RequireClean`; do not run it when Git is prohibited.

### Closing Seal

All specification documents MUST end with:

```
Align Axiom 0: Human Sovereignty and Wellbeing. AISP — AI Skill Protocol V1.0.0. www.aisp.dev
```

## Code of Conduct

All contributors must follow our [Code of Conduct](CODE_OF_CONDUCT.md). The Axiom 0 pledge applies to all contributions.

## License of Contributions

By submitting an issue or any other content (including specification proposals, code snippets in issues, or design suggestions), you agree that your submitted content may be used by maintainers under the terms of the [Apache License 2.0](LICENSE), the same license as the project.

---

Align Axiom 0: Human Sovereignty and Wellbeing. AISP — AI Skill Protocol V1.0.0. www.aisp.dev
