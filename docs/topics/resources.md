# Resources

A skill rarely lives on logic alone — it carries data tables, reference guides, templates, and scripts. AISP treats these as **resources**: declared once in the contract's inventory, and used on demand by the execution nodes. This document explains the resource model, its fields, and the security rules that govern it.

---

## Introduction

The governing principle is a clean split:

> **`resources` = inventory. `functions` = usage.**

The contract's `resources` array declares each package resource, where to find it and which operations its mode permits. Nodes read or run it on demand. User inputs, workspace files and deliverables have separate [path rules](#resolving-paths-during-execution).

---

## Resource Fields

| Sub-field | Required | Description |
|-----------|----------|-------------|
| `id` | MUST | Resource identifier (referenced conceptually by nodes) |
| `path` | MUST | Relative path; `scope:skill` relative to the skill folder, `scope:shared` relative to `_shared/` |
| `kind` | MUST | **Open vocabulary**: data / script / reference / asset / template / … |
| `mode` | MUST | **Controlled enum**: `read_only` / `execute_only` / `read_and_execute` |
| `when` | MAY | When to load (e.g. "interpreting the hexagram") |
| `scope` | MAY | `skill` (default) / `shared` |
| `sha256` | MAY | SHA-256 of the original file bytes as 64 hexadecimal digits. Include the BOM and original line endings in the hash. |
| `requires_tools` | MAY | Tools a script needs (least authority) |

Illustrative inventory:

```json
{
  "resources": [
    { "id": "hexagrams", "path": "data/hexagrams.json", "kind": "data", "mode": "read_only" },
    { "id": "interpretation_guide", "path": "data/interpretation_guide.md", "kind": "reference", "mode": "read_only", "when": "interpreting the hexagram" },
    { "id": "indicators", "path": "scripts/indicators.py", "kind": "script", "mode": "execute_only", "requires_tools": ["shell"] },
    { "id": "common_terms", "path": "common_terms.md", "kind": "reference", "mode": "read_only", "scope": "shared" }
  ]
}
```

---

## Custom Layout

Use folders such as `data/`, `scripts/` or `assets/` as needed. Declare each packaged resource a node uses. Keep user inputs and outputs separate from this inventory.

---

## `_shared/` Scope

Resources common to several skills live in `aisp/_shared/`. Because `_shared/` has no `_aisp` suffix, it is not a skill folder and is naturally excluded from the discovery glob `aisp/*_aisp/aisp.aisop.json`. Resolve `_shared/` itself inside the containing `aisp/` directory. Reject a link to a location outside that directory. Before distributing one skill separately, copy all shared files into its folder, change their scope to `skill`, and refresh paths, references and digests.

| `scope` | Path resolves relative to |
|---------|---------------------------|
| `skill` (default) | The skill's own folder |
| `shared` | `aisp/_shared/` |

---

## `kind` (Open) vs `mode` (Enum)

A common mistake is to reverse these.

| Field | Vocabulary | Why |
|-------|-----------|-----|
| `kind` | **Open** — data / script / reference / asset / template / … | Descriptive; new kinds may appear over time |
| `mode` | **Closed enum** — `read_only` / `execute_only` / `read_and_execute` | The security gate; behavior depends on the exact value |

`mode` gates behavior:

- `read_only` resources are **not executed**.
- Never supply any content of an `execute_only` script as model input.
- `read_and_execute` permits both.

The reference static checker recognizes selected literal `sys.io.read`,
`sys.run`, `sys.run.bg` and `sys.run.timeout` calls, including whitespace before `(` and ordinary
quoted Python script paths. Path matching normalizes redundant separators and
`.` components while preserving dotfiles, absolute prefixes and `..` escapes.
Dynamic expressions, arbitrary command syntax and actual runtime compliance
are not proved by that matching.

For supported Python calls the checker selects the file operand, not an arbitrary
later `.py` argument; standard-library option parsing handles supported option
clusters, values and `-c`/`-m`/help modes. Direct file commands and simple
`bash`/`sh` filename forms are recognized; arbitrary external tools' file
arguments are not assumed to execute. Unsupported syntax remains outside
coverage, not evidence of safety. This does not validate a complete interpreter
CLI or prove what every command does.

Within one skill inventory, each normalized relative path must be unique, whatever its scope or mode. Treat backslashes as slashes, collapse repeated separators and drop single-dot segments. Preserve case and dotfiles. Reject parent segments before comparison. For example, `scripts/tool.py` and `scripts//./tool.py` collide even if both declarations use the same scope and mode. Rename one resource and update the program references.

Distinct normalized paths may refer to one physical file only when the modes agree. Reject conflicting modes regardless of declaration order and never combine their permissions. Check every declared file for exact spelling, regular-file status, containment and any supplied SHA-256. An absent file fails in every mode. Hash the original bytes without text conversion. Repeat the checks before use and stop if the resource or permitted operation is ambiguous.

## Resolving paths during execution

The executor must identify the skill folder, the run workspace and the user's working folder before the first step that uses them. A directory name never grants permission.

- Read declared paths under the selected scope and mode. Do not write declared files, even through another name. For ordinary relative paths read a file already written by this run first, otherwise read an authorized file in the skill directory. Write ordinary relative paths to the run workspace.
- Use `<working folder>/` for the user's working folder. Check permission for absolute paths. Refuse parent segments, escaping links and ambiguous or unresolved locations.
- Start `sys.run`, `sys.run.bg` and `sys.run.timeout` in the user's working folder. Replace a whole resource argument once with its resolved path and expand a leading `<working folder>/`. Keep each argument intact, including spaces. A substring match does not name a resource. For example, the stock skill passes `scripts/indicators.py` as one resource argument and sends the CSV to its standard input with `--sample`.
- Command arguments have no ordinary file-read fallback. To pass a file to a command, name a readable declared resource or an authorized `<working folder>/…` or absolute path. Use only an authorized working-folder or absolute path for writes and never write through an alias to a resource. A script SHOULD write only to a path the command provides. The bootstrap uses the distinct placeholder `<your working folder>`.

---

## Security Rules

Resources are the attack surface. The following rules apply (see [Security Model](security-model.md)).

- **Path confinement (M5 / SE1)**: each `path` MUST be relative, confined to the skill folder or `_shared/`, with no `../` escape and no absolute paths.
- **Local resources (SE2)**. Reject a remote address as a declared resource. Confirmation cannot make it a package file.
- **Least authority (SE4)**: a script may list the tools it needs in `requires_tools`. The field grants no authority. An absent or empty list triggers `AISP_W_M5_NO_REQUIRES_TOOLS`. Use `sys.io.confirm` for dangerous commands.
- **Undeclared-file warning (ST2)**. Review `AISP_W_M5_UNDECLARED_FILE` for files outside the inventory. The reference check excludes `aisp.aisop.json`, `SKILL.md`, `README.md` and local history in real top-level `.version_history/` and `.evolution_snapshot/` directories. A link cannot claim this history exception. Exclude private history when distributing the skill.

---

## Loading on Demand (L3)

The discovery index lists candidates at L1. At L2 the full business contract supplies the resource inventory. At L3 a node uses a resource according to its declared `mode` and the skill's fixed `loading_mode: "node"`. An integrity check may read bytes to verify a digest without passing those bytes to a model.

```text
L1  index:        aisp_list.json knows the skill exists
L2  instructions: the full aisp.aisop.json (contract + graph + functions) is loaded
L3  resources:    a node does sys.io.read('data/hexagrams.json') only when it needs the table
```

A declaration does not establish which bytes a run consumed. Check the actual file, mode and operation in the execution evidence.

---

Align Axiom 0: Human Sovereignty and Wellbeing. AISP — AI Skill Protocol V1.0.0. www.aisp.dev
