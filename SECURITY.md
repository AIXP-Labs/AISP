# Security Policy

## Reporting a Vulnerability

If you discover a security vulnerability in the AISP protocol specification or reference implementations, please report it responsibly through GitHub's private security advisory channel:

**[Report a vulnerability on GitHub](https://github.com/AIXP-Labs/AISP/security/advisories/new)**

Use a synthetic reproduction where possible. Keep tokens, personal inputs, private paths and unredacted execution records out of public issues, examples and attachments. If private reporting is unavailable, request a private contact channel without disclosing the vulnerability.

Please include:

- Description of the vulnerability
- Steps to reproduce (if applicable)
- Potential impact assessment
- Suggested fix (if any)

## A Note on the Skill Attack Surface

A skill can include data, templates and executable scripts. A collection may also include a discovery script (`aisp_list.py`). Review the collection script separately from the skills it lists.

- **Resource path escape** — a `resources[].path` that traverses outside the skill folder or `_shared/` (`../`).
- **Undeclared resources** — investigate files the program reads or executes that are absent from `aisp_contract.resources`. Also inspect extra files in the distribution, including anything outside the resource digest.
- **Phantom enforcement** — a `non_negotiable.enforced_by` that points to a node/step/mechanism that does not exist, giving a false sense of a hard guarantee.
- **Discovery script side effects** — `aisp_list.py` doing anything beyond scanning folders and (with `--json`) writing `aisp_list.json`.
- **Self-declared trust** — a skill claiming to be `verified` / `trusted` / `safe`.
- **Remote resources** — reject a remote URL in `resources[].path` even with user confirmation (§17). Network access by a running tool is a separate operation subject to its own permissions and applicable confirmations.
- **Executor bootstrap configuration** — malicious version, installation or execution commands in `SKILL.md`; a generated marker or valid M7 format does not authenticate those commands.
- **Unintended disclosure** — the discovery script omits `internal_only` skills from its printed list, but the local JSON index retains their metadata. Review the distribution copy separately.
- **Misleading evidence** — fabricated traces, provenance fields or version reports that pass format checks but do not establish actual enforcement or external trust.

## Response Timeline

- **Acknowledgment**: Within 48 hours
- **Initial Assessment**: Within 7 days
- **Resolution Plan**: Within 14 days

## Scope

This security policy covers:

- The AISP protocol specification (`specification/AISP_Protocol.md`)
- The AISP conformance standards (`specification/standards/`)
- The AISP proto definition (`specification/aisp.proto`)
- The reference discovery script (`examples/aisp/aisp_list.py`)
- Reference validators, hash tools and README/SKILL.md generators (`tools/`)
- Official documentation and examples

Out of scope:

- Third-party AISP implementations and runtimes (report to those projects directly)
- The AISOP execution language itself (report to the [AISOP-Protocol](https://github.com/AIXP-Labs/AISOP) repository)
- AIAP governance rules — a separate sibling protocol in the AIXP family (report to the [AIAP-Protocol](https://github.com/AIXP-Labs/AIAP) repository)
- SoulRun or SoulBot runtime issues (report to the [SoulRun](https://github.com/AIXP-Labs/SoulRun) or [SoulBot](https://github.com/AIXP-Labs/SoulBot) repository)
- Skills authored by third parties (report to their respective authors / registries)

## Repository Hygiene

Use a private workspace outside the checkout for real requests, logs and
execution records. Keep original evidence private. Issue reports and examples
should use synthetic data or a clearly marked, separately redacted copy.

The root and standalone Creator ignore files cover selected environment and
credential files, key containers, rotated logs, caches and `aisp-demo-run/`.
Keep local AI client records outside the tree. Both ignore files, the release
preflight, Creator's draft check and the source archive rules cover
`.claude/history.jsonl` and `.codex/archived_sessions/` at any depth.
Only a reviewed `.env.example` **file** may hold placeholder values. A directory
with that name is excluded. Public certificates, example JSON and synthetic
runtime fixtures remain reviewable. [Git ignore rules](https://git-scm.com/docs/gitignore)
apply to untracked files. They cannot protect previously committed content.

Run `pwsh -NoProfile -File scripts/release_check.ps1 -PrivacyOnly` on a clean
source copy. The preflight inspects ignored files too, excluding root Git
metadata. It checks selected names, profile paths, private key markers,
credentials in HTTP(S) URLs and common token and password patterns. The
template filename exception never exempts the contents. The assignment
check looks for values of at least 12 characters, including punctuation.
It recognizes common Python environment lookups and checks quoted defaults.
Review shorter, encoded or assembled values separately. A match is a
reason for private review. Keep the original outside the publication copy.
Use placeholders such as `API_KEY=<value>` and synthetic fixtures.
Unreadable input, links, binary indicators and files at or above 5 MiB stop
the check. Review these separately before preparing a clean tree. A passing
result cannot establish the absence of personal data or credentials.
CI and the local release wrapper repeat the preflight after tests. Child
command output can include paths, arguments or fixture data. The wrappers
withhold it and retain the failed step. Rerun that step privately to diagnose it.

Creator stops on recognized private draft names before inventory and replay.
It leaves the originals in place. Review and prepare a separate clean draft.
The checker and simulator limit the environment passed to child processes.
Those processes still have the current account's file and network access.
Review executable cases and use an isolated account without credentials.
Keep raw reports private even after successful checks.

Build the site from reviewed sources. MkDocs excludes selected private paths,
uses system fonts and does not expand Markdown file snippets. Inspect the
rendered pages, search index and copied assets. If private data has already
been shared, follow the private reporting process above and handle any
credential rotation or history cleanup separately.

Reference tools use only the Python standard library. `jsonschema` is a test
extra; pytest and MkDocs Material are optional tooling, not runtime requirements.
Setuptools is build-only, with a floor of 84.1.0 excluding older affected releases
described by the upstream [PackageIndex advisory](https://github.com/pypa/setuptools/security/advisories/GHSA-5rjg-fvgr-3xxf)
and [legacy wheel-installation advisory](https://github.com/pypa/setuptools/security/advisories/GHSA-xmj3-9gf7-h52w).
This does not establish that every dependency or code path is vulnerability-free.
Upstream also reports [Unicode-sensitive sdist exclusion](https://github.com/pypa/setuptools/security/advisories/GHSA-h35f-9h28-mq5c);
do not treat filename exclusions as proof that an archive is safe.

The distribution explicitly lists `LICENSE` and `NOTICE`. This keeps similarly
named backups out of automatically selected license files. Review that list
whenever a new license must ship. Build only from a reviewed source tree.

`include-package-data = false` limits wheel data, not sdist selection. A stale
`*.egg-info/SOURCES.txt` can retain private files; `MANIFEST.in` explicitly
excludes known credential/key/log/cache patterns even in that case, preserving
reviewed `.env.example` templates outside private cache directories. The exclusions
also cover selected test/build and `.venv` residue at root and nested paths.
The build hook in [setup.py](setup.py) gives setuptools a fresh temporary
build directory. This prevents an old `build/lib/` from contributing files to
the wheel and leaves previous build output in place. Keep the hook in source
copies and inspect both archives. For more detail, see the upstream
[distribution/cache guidance](https://setuptools.pypa.io/en/latest/userguide/miscellaneous.html).

CI actions are pinned to verified release commits, with read-only contents
permission and checkout credential persistence disabled, following
[GitHub's secure-use guidance](https://docs.github.com/en/actions/reference/security/secure-use).
These are local configuration safeguards, not proof of a completed hosted run.

## Coordinated Disclosure

We follow a coordinated disclosure process. Please do not publicly disclose vulnerabilities until a fix has been released and announced.

---

Align Axiom 0: Human Sovereignty and Wellbeing. AISP — AI Skill Protocol V1.0.0. www.aisp.dev
