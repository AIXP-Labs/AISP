# AISOP V1.0.0 Specification

## 0. Axiom

### Axiom 0: Human Sovereignty and Wellbeing

The AISOP protocol acknowledges the following irrevocable premises:

1. **Human Sovereignty First**: AI systems exist to serve humanity, not to replace or dominate it. Final authority over all instructions, flows, and decisions rests with humans.
2. **Wellbeing is Non-Negotiable**: AI programs must not harm human physical or mental health, dignity, or freedom in any form. When an instruction conflicts with human wellbeing, wellbeing takes precedence.
3. **Transparency and Accountability**: AI behavior must be understandable, traceable, and open to challenge. Concealed intent or evasion of responsibility violates this axiom.
4. **Do No Harm**: AI must not produce outputs that deceive, manipulate, injure, or exploit humans, regardless of the instruction source.

> This axiom cannot be overridden by any program, instruction, or protocol extension. All AISOP-compliant implementations must enforce this axiom at the highest level of execution priority.

---

## 1. File Format

Input bytes must be valid UTF-8; one leading BOM is tolerated once, not two. JSON grammar is strict: reject trailing data, NaN/Infinity extensions and duplicate decoded object keys. Each object's key set is independent; escaped and literal spellings of the same key are duplicates, but case and Unicode normalization are not folded.

All parsed numbers must be finite and have absolute value at most 9007199254740991 (2^53 - 1). This is a parsed-number rule, not decimal exactness: binary64 rounding may turn 1e-400 into 0, and -0 compares equal to 0. Booleans are not numbers. The same bound applies to expression number literals and numeric context values actually read (§6.11).

Decoded keys and strings must contain Unicode scalar values: reject lone surrogate halves; allow valid pairs, non-BMP characters and Chinese. Preserve a BOM inside string data. Do not strip data or change process-wide decoder, integer or depth limits.

The reference load API rejects these input failures with ValueError/Error carrying code AISOP_E_JSON_INPUT. Native IO errors retain their native identity; successfully decoded but structurally invalid AISOP still raises its existing SUBGRAPH error, not JSON_INPUT. Its private iterative number/Unicode walk is limited to the newly parsed JSON tree.

check(data) checks only the structure it visits; it cannot recover duplicate source keys or certify every payload in an already parsed host object. An invalid visited diagnostic key produces SHAPE at a safe ancestor/root instead of crashing during location encoding. This adds no arbitrary-host-object or cyclic-object conformance rule.

AISOP files use the `.aisop.json` extension. A valid file is a JSON array with exactly two elements. The outline below omits message contents. Examples marked as text may omit enclosing objects or members. See §9 for a complete program.

```text
[
  { "role": "system", "content": { ... } },
  { "role": "user",   "content": { ... } }
]
```

Members other than `role` and `content` in a message object, and members not listed in the `system` table (§2) or the `user` table (§3), have no meaning in this specification; a host or consumer protocol may define one. Such a member does not by itself make a program non-conformant.

---

## 2. `system` — Program Metadata

Program identity, description, and system-level configuration.

```json
{
  "role": "system",
  "content": {
    "protocol": "AISOP V1.0.0",
    "axiom_0": "Human_Sovereignty_and_Wellbeing",
    "id": "my_program",
    "name": "My Program",
    "version": "1.0.0",
    "summary": "One-sentence description",
    "description": "Detailed description",
    "flow_format": "mermaid",
    "loading_mode": "normal",
    "tools": ["tool_name"],
    "params": { "param_name": "string" },
    "system_prompt": "{system_prompt}"
  }
}
```

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `protocol` | string | yes | Protocol version, e.g. `"AISOP V1.0.0"` |
| `axiom_0` | string | yes | Immutable Foundation Value: `Human_Sovereignty_and_Wellbeing` |
| `id` | string | yes | Unique program identifier |
| `name` | string | yes | Display name |
| `version` | string | yes | Program version; Semantic Versioning 2.0.0 is recommended |
| `summary` | string | no | One-sentence capability overview |
| `description` | string | no | Detailed description |
| `flow_format` | string | yes | `"mermaid"`, `"jsonflow"`, or `"hybrid"`. Required; no default. |
| `loading_mode` | string | no | `"normal"` = load full program, `"node"` = on-demand function loading, `"lite"` = AI loads functions as needed. Default: `"normal"`. See the `loading_mode` paragraph after this table. |
| `tools` | string[] | no | Tool names declared as metadata. The host or consuming protocol defines the invocation contract. |
| `params` | object | no | Optional simple input types: string, number, boolean, array, object or null (type names are strings); not defaults or required inputs |
| `system_prompt` | string | no | System prompt (supports variable substitution) |

`version` should be a Semantic Versioning 2.0.0 version. Apart from requiring a string, static checking against this specification does not depend on its value.

When declared, `loading_mode` must be a string; `null` and other types are static errors. The loading mode does not change what the program does or which content is valid. An executor may load more of the program than the declared mode requires, including the whole program. A string other than `"normal"`, `"node"` and `"lite"` selects none of these modes, and the program is loaded as for `"normal"`.

---

## 3. `user` — Instruction & Flow

Contains the execution instruction, user input, flow graph, and function definitions.

```text
{
  "role": "user",
  "content": {
    "instruction": "RUN aisop.main",
    "user_input": "{user_input}",
    "aisop": { ... },
    "functions": { ... }
  }
}
```

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `instruction` | string | yes | Execution directive. For validation, ignore only leading and trailing characters in the fixed whitespace set W (§4.2.2). The remaining value MUST be exactly `RUN aisop.main`. See §4.4 and §5.2.1. |
| `user_input` | string | no | User message (supports variable substitution). Optional — not needed for automated/scheduled tasks or Bot-to-Bot invocations. |
| `aisop` | object | yes | Flow graph definition (see §4) |
| `functions` | object | yes | Function definitions (see §5) |

---

## 4. `aisop` — Flow Graph

Defines one or more tasks. Each task value can be:

- **string** — Mermaid flow graph
- **object** — JSON flow graph

To use both formats in one program, declare `flow_format: "hybrid"` (§2 and §4.4). In a hybrid program, the runtime determines each graph’s format by its value type.

```json
{
  "aisop": {
    "main": "graph TD\n    classify{Classify} -->|yes| approve[Approve]\n    classify -->|no| reject[Reject]\n    approve --> end_node((End))\n    reject --> end_node",
    "validation": {
      "check_input": { "next": ["verify"] },
      "verify":      { "next": ["done"] },
      "done":        {}
    }
  }
}
```

### 4.1 Tasks

| Field | Description |
|-------|-------------|
| `main` | Primary task (required). Execution entry point. |
| Other keys | Sub-tasks (optional). Called via delegate nodes (see §4.2) or step-level `RUN aisop.<sub>` (see §5.2.1). |

The first node in each task is the entry node. Graph and node names follow §4.4; main is not a nested call target.

### 4.2 Mermaid Format

In the first nonempty, non-comment graph statement, `graph` and `flowchart` are directionless headers. Each may end with one ASCII semicolon. A header in that position does not declare a node or select an entry. A subsequent bare word or an arrow endpoint uses the ordinary node grammar.

A supported directional header is a whole graph line after trimming outer W: `graph` or `flowchart`, then one or more W, then exactly one of `TD`, `TB`, `BT`, `LR`, `RL`, optionally followed directly by one ASCII semicolon. Letter case must match exactly. Such a line may appear anywhere in the graph and declares no node or edge.

For a Mermaid graph entirely within the supported subset, the entry is the first node name in reading order. Read graph lines from top to bottom, arrow endpoints within a line from left to right, and names joined by `&` in written order. A bare name counts at its first occurrence even if its shape is declared later.

AISOP accepts the Mermaid subset defined here. Names such as `end` and `subgraph` remain usable as node identifiers under the node naming rules. Their use as identifiers does not enable a Mermaid directive. The reference checkers omit unsupported lines from their parsed graph views and report `PARSE_PARTIAL` (§4.2.2). See the [reference compatibility notes](https://github.com/AIXP-Labs/AISOP/blob/646b121c6e2a3800eb3f71a46ab02f73db5988c7/reference/compatibility.md#december-static-reference-checks) for their treatment of partially parsed graphs and shared-node roles under §4.4 rule 11.

For a node in one Mermaid graph, a static checker MAY warn once when a fully parsed explicit declaration differs in role or delegate target from its first comparable declaration. Compare process, decision, end, and delegate declarations. Exclude shapeless references and labels that receive a call-syntax error. Locate the warning at the first differing declaration. The warning preserves conformance, the parsed node view, and routing.

#### 4.2.1 Node Shapes

Mermaid node shapes determine the node's role in the flow:

| Shape | Syntax | Behavior | Example |
|-------|--------|----------|---------|
| Rectangle | `name[text]` | Process — execute then proceed | `greet[Greet User]` |
| Diamond | `name{text}` | Decision — conditional branching | `route{Route Intent}` |
| Circle | `name((text))` | End — terminate the task | `end_node((End))` |
| Rectangle | `name[aisop.sub]` | Delegate — call sub-task `sub` | `call[aisop.validation]` |

In a Mermaid graph entirely within the supported subset, an unambiguous circular end node that has completed its applicable steps and output validation successfully follows no outgoing normal or conditional edge. Such edges remain subject to the existing static rules. Final failure retains the existing routing under §5.3 and §6.12. This rule concerns only the successors of that end node.

A rectangle delegates only when its whole label, after optional outer quotes, equals `aisop.<name>`. A rectangle label starting with `aisop.` but not matching the complete delegate form is invalid, not an ordinary process label. See §4.4.

#### 4.2.2 Edge Types

Mermaid edge types determine the connection semantics:

| Edge | Syntax | Meaning | Example |
|------|--------|---------|---------|
| Solid arrow | `-->` | Normal flow (next) | `greet --> classify` |
| Labeled arrow | `-->\|label\|` | Branch (conditional) | `route -->\|billing\| billing_handler` |
| Dashed arrow | `-.->` | Error routing | `risky_step -.-> error_handler` |

Before parsing a graph line, trim its outer W. An empty line, a line starting with `%%` after trimming, or a supported directional header such as `graph TD` contributes no nodes or edges. Mermaid keywords such as `subgraph` and `end` can be ordinary node names in a node position under the AISOP name grammar. Other Mermaid statement forms outside the supported subset produce PARSE_PARTIAL.

Supported arrows are `-->`, `-->|label|`, `--> |label|`, `-- label -->` and `-.->`. `A & B --> C & D` expands to A→C, A→D, B→C and B→D. In `x["text"]`, outer quotes delimit the label; arrows, &, pipes and brackets inside quotes are text, not connections.

The supported node shapes attach directly to the node name. An endpoint holds one node name with at most one shape, or a group joined by `&`. A node name runs to W, a shape bracket, `&`, `|`, or the endpoint boundary, and must satisfy §4.4 rule 2. In a short labeled arrow, only ASCII space and tab can separate `-->` from `|`. The long arrow form begins with `--` followed by an ASCII space.

An unquoted label may contain balanced bracket pairs. The first complete outer closing delimiter ends the label, and paired brackets inside it are data. A mismatched bracket, a missing delimiter, or more content in the endpoint after a complete shape yields PARSE_PARTIAL for the line. Check every fully parsed label occurrence under §4.4 rule 4.

In the reference subset, quote protection starts when the first non-W character of a node/branch label region is a single or double quote. Its matching, unescaped closing quote may be followed only by W before the label delimiter. Ordinary apostrophes and quotes inside unquoted prose, such as Don't or He said "go", are data and do not start quote protection. Unclosed quotes or extra non-W suffixes produce PARSE_PARTIAL rather than a complete parsed line.

Protection and output are separate: node-label text is not trimmed; remove one outer quote pair only when it occupies the exact first and last characters. Thus `a[ "x ] y" ]` protects the inner bracket but retains its spaces and quotes as label data. Branch-label outer W is trimmed before removing one outer quote pair; quoted inner spaces remain. Within quote protection a backslash protects the next character during boundary recognition. Elsewhere a backslash is ordinary data. In both cases it remains in the output. JSON decoding happens once, not again inside a label.

After grouped endpoints are expanded, each node has one conditional outlet per parsed label and one separate error outlet within its Mermaid graph. Repeating a target in the same outlet is idempotent. Normal edges retain all distinct targets in declaration and expansion order. Different targets in one conditional or error outlet are a route conflict. The reference checker reports one error per conflicting outlet at the first declaration that gives it a different target from its first target. A conflict within a grouped declaration is reported on that declaration's line.

Only fully parsed lines contribute to route conflict checks. An incomplete line keeps its `PARSE_PARTIAL` warning, which can appear alongside a confirmed conflict. The existing limits on checks that require complete topology still apply. Independent diagnostics retain their existing reporting conditions.

AISOP defines the following fixed whitespace set W. Wherever this specification uses W, use exactly this set, without host strip/trim or Unicode-property defaults:

~~~text
[\u0009-\u000D\u0020\u00A0\u1680\u2000-\u200A\u2028\u2029\u202F\u205F\u3000]
~~~

W applies to the outer boundaries of top-level `instruction` for validation (§3), whole-step boundaries, graph-line/endpoint boundaries, directional-header gaps, declaration whitespace, branch-label outer padding and expression token boundaries (§6.11). Node-label data is preserved. Fixed `RUN `, store separators and arrow-token gaps retain their existing ASCII space/TAB rules; do not normalize other separators into valid syntax. Graph lines split only on CRLF, LF or CR; U+2028/U+2029 inside label data remain characters, not new graph lines.

U+001C-U+001F, U+0085 and U+FEFF (B) are not syntax whitespace. W padding around a valid whole call is accepted. Report CALL_SYNTAX for explicitly B-wrapped or invalidly spaced RUN candidates and for mixed steps that meet the candidate rule in §5.2.1. Prose followed by a comma or semicolon (including ，；、) and then an unquoted RUN call is one example. This is finite candidate recognition, not arbitrary prose analysis. Retain definite graph NAME errors and PARSE_PARTIAL/empty-graph SHAPE boundaries; do not silently remove invalid characters or downgrade every case to a warning.

#### 4.2.3 Parallel Fork and Join

**Parallel fork** — one node with multiple `-->` edges to different targets:

```mermaid
graph TD
    prepare[Prepare] --> step_a[Step A]
    prepare --> step_b[Step B]
```

**Parallel join topology fragment.** Multiple nodes converge on one node through `-->` edges. The producing fork is omitted.

```mermaid
graph TD
    step_a[Step A] --> sync[Sync]
    step_b[Step B] --> sync
    sync --> finish[Finish]
```

The join node's runtime behavior (merge strategy, timeout) is configured via the `join` key in functions (see §5.2.2). Mermaid shows the visual convergence; functions define the runtime semantics.

#### 4.2.4 Error Routing

Any node can have a dashed error edge `-.->` to an error handler node:

```mermaid
graph TD
    risky_step[Risky Step] --> continue[Continue]
    risky_step -.-> error_handler[Error Handler]
    error_handler --> end_node((End))
```

The `-.->` edge is a topology-level error edge. For fine-grained error routing by error type, see `on_error` in §5.2.4.

An error edge is considered only on final failure under §5.3 and §6.12. In a Mermaid graph entirely within the supported subset, an explicitly shaped rectangle with an unambiguous process or delegate role and no outgoing normal or conditional edge ends its branch after successful node completion. Complete the applicable node behavior, including any active join or delegation and any declared output validation, under §5.3. This rectangle is not an end node. Its success does not end any other parallel branch. An existing join that awaits this branch records its terminal state as termination (§5.2.2). If the graph has no live branches and no failure remains to be routed, apply the graph completion and return rules (§4.4 rule 8, §6.12).

#### 4.2.5 Control Flow Summary

| Pattern | Mermaid Syntax |
|---------|---------------|
| Sequential | `A --> B` |
| If/else (2-way) | `A -->\|yes\| B`, `A -->\|no\| C` |
| Switch (N-way) | `A -->\|label1\| B`, `A -->\|label2\| C`, ... |
| Parallel fork | `A --> B`, `A --> C` (same source) |
| Parallel join | `B --> D`, `C --> D` (same target) |
| Loop | Branch target points to earlier node |
| Delegate | `A[aisop.sub]` node text |
| Convergence | Multiple nodes `-->` same target |
| Error routing | `A -.-> E` |

### 4.3 JSON Flow Format

A JSON flow graph is an object where each key is a node name and each value defines the node's connections. The first node declared in this object is the graph's entry (§4.4, rule 3). Sorting the node keys by name may change that entry. After reordering the node keys, check that the first declared node is still the intended entry.

#### 4.3.1 Node Structure

| Field | Type | Description |
|-------|------|-------------|
| `next` | string[] | Next node(s). If present, this must be a nonempty array of distinct valid node names declared in this graph. Array item order determines the declared target order. 1 = sequential, 2+ = parallel fork. |
| `branches` | object | Conditional branching: `{label: target_node}` |
| `error` | string | Error handler node |
| `delegate_to` | string | Call a sub-task by name |
| `wait_for` | string[] | Convergence topology; join behavior additionally requires join configuration and multiple normal incoming edges. |

All fields are optional. An empty object `{}` represents an end node.

The reserved keys listed in §5.2 (`join`, `map`, `on_error`, `retry_policy`, `context_filter`, `output_mapping`, `constraints`, and `execute_mode`) configure a function only when declared in its function definition. Members with these names on a JSON Flow node, including a node of a JSON Flow graph in a `hybrid` program, neither set nor override the corresponding function configuration. The value rules in §5.2–§5.2.8 apply to these keys in the function definition. A static checker MAY warn about such a node member. Such a member and any warning about it do not by themselves make the program nonconformant.

#### 4.3.2 Node Type Inference

Node behavior is inferred from structure (by priority, highest first). A provided `next` must meet §4.3.1 even when another field takes priority. An omitted `next` has no default value. These `next` rules also apply to JSON Flow graphs in `hybrid` programs.

| Priority | Structure | Inferred behavior |
|----------|-----------|-------------------|
| 1 | Empty object `{}` | End — terminate the task |
| 2 | Has `delegate_to` | Delegate — call subgraph, then evaluate branches or continue to next |
| 3 | Has `branches` | Decision — route based on condition (§5.3) |
| 4 | Has `wait_for` | Convergence topology — when join is active, complete it and execute this node's steps, then continue to `next` |
| 5 | Has `next` (2+ targets) | Parallel fork — execute targets concurrently |
| 6 | Has `next` (1 target) | Process — execute then proceed |

wait_for describes convergence topology. It does not activate a join or change which branches a join awaits, and its entries are constrained only by its type and §4.4 rule 9. With or without wait_for, join behavior requires join configuration in functions and multiple normal incoming edges (§5.2.2). Apply this priority table only without conflicting node-level modes; delegation with an active join is invalid (§5.3).

Among the fields in §4.3.1, only `next` and `branches` name further nodes on a node's success path (§5.3). `error` applies only on final failure (§4.3.3), and being listed in another node's `wait_for` gives a node no route to that node. A node that has `error`, `delegate_to` or `wait_for` but neither `next` nor `branches` ends its path at that node after it completes successfully, including after its delegation or its active join. The end of that path does not stop other parallel branches. For a join that awaits that branch (§5.2.2), the terminal state of the branch is termination, not failure or skip, and the branch cannot reach that join instance. If every other branch of the graph has ended and no failure remains to be routed (§6.12), the graph completes (§4.4 rule 8). A branch that is waiting, for example for a confirmation, an event or a join, has not ended. Such a node is not an end node (§4.3.1). For example, a node whose only field is `error` ends its path after success and follows `error` only on final failure.

For a reached node in a JSON Flow `main` graph whose nonempty object contains only the reserved function keys named in §4.3.1, apply this rule when the node completes successfully under §5.3 on the graph call's sole live branch. The path ends at this node, and the graph completes under §4.4 rule 8 when no live branch remains and no failure remains to be routed under §6.12. Failed attempts use the existing retry and error routing rules. Apply the static terminal classification in §4.4 rule 11 to the original node object.

#### 4.3.3 Error Routing

A node can define an `error` field as a graph-level fallback. On final failure, when no configured node retry remains, follow this edge if neither an exact-type `on_error` entry nor its `default` entry applies (§5.3, §6.12).

In an ordinary JSON Flow `main` graph with no concurrent branches, a node whose object contains only the `error` member executes its steps. On success, the current graph ends under the existing completion rules. On final failure, apply the error routing above.

```json
{
  "risky_step": {
    "next": ["continue"],
    "error": "error_handler"
  }
}
```

#### 4.3.4 Example

This fragment shows graph topology. A complete program also needs its two-message structure and function definitions. The `wait_for` member describes topology. Join behavior requires the function-level configuration and incoming routes described in §5.2.2.

```json
{
  "aisop": {
    "main": {
      "start":    { "next": ["gen"] },
      "gen":      { "delegate_to": "generate_content", "next": ["fork"] },
      "fork":     { "next": ["branch_a", "branch_b"] },
      "branch_a": { "next": ["merge"] },
      "branch_b": { "next": ["merge"] },
      "merge":    { "wait_for": ["branch_a", "branch_b"], "next": ["end"] },
      "end":      {}
    },
    "generate_content": {
      "scaffold": { "next": ["content"] },
      "content":  { "next": ["done"] },
      "done":     {}
    }
  }
}
```

### 4.4 Subgraphs and Calls

1. **Structure:** main and subgraphs are peers in aisop; no extra subgraph container exists. sub_mermaid and sub_jsonflow describe value formats, not new fields.
2. **Names:** Graph, node and RUN-result variable names match `[A-Za-z_][A-Za-z0-9_]*`. Prefer functional names; sub itself is not forbidden. JSON delegate_to contains only the bare graph name.
3. **Entry:** main is required and entered by the top-level instruction. Nested calls to main are invalid. In a Mermaid graph entirely within the supported subset, the entry is the first node name in reading order (§4.2). In a JSON Flow graph, the entry is the first node declared in the object (§4.3).
4. **Calls:** Use a whole Mermaid label `aisop.<name>` (optional outer quotes), JSON `delegate_to: "<name>"`, or a whole step `RUN aisop.<name>` optionally followed by ` -> <variable>`. Index notation, RUN in node labels and mixed prose/call steps are invalid. A rectangle's reserved `aisop.` prefix must match the complete delegate form. For a fully parsed rectangle, inspect its original label region: trim W/B, remove at most one complete outer quote pair, then trim that layer's W/B. If this copy starts with aisop. but the original is not a valid delegate, report CALL_SYNTAX without repairing it. Public label data remains unchanged; a["'aisop.helper'"] stays ordinary data.
5. **Resolution:** Look in this file first. Invalid local targets cannot be replaced by external ones. A standalone file resolves locally; a program component may use a consumer-supplied resolver. Unresolved targets are not verified. A callback result is a consumer claim, not external trust proof.
6. **Order and count:** Without an explicit same-target RUN, execute preparation steps then the node-level call. With explicit same-target RUN steps, call at each actually reached step and do not add a label/delegate call. Other-target RUN steps remain preparation. Failure, rejection or termination can prevent later calls. Prefer multiple nodes or a loop for repeated calls; this is not an extra lint rule.
7. **Context and result:** The callee can rely on explicitly prepared inputs that the caller is permitted to pass and that the applicable filters allow (§5.2.6). These input and result rules apply to local and externally resolved calls. Migrate programs that relied on implicit caller context to explicitly passed inputs. An absent explicit input supplies no implicit caller binding. Optional `->` binds only the callee's explicitly defined business completion output. An explicitly produced JSON `null` is a value. A successful path with no defined completion output supplies no return binding. Use existing `output_mapping` or `state` for explicit transfer.
8. **Return:** After subgraph completion, resume the caller's next step, then its routing; completing main ends the program. Execute terminal-node steps before completing. Parent node-local variables survive the call until that parent completes (§6.9); child-local variables do not leak.
9. **Local routes and errors:** next, branches, error, wait_for and on_error targets belong to the current graph, including every graph that uses a shared function. Missing runtime targets and unhandled child errors follow §6.12. on_error cannot downgrade static errors.
10. **Cycles:** Local subgraph call cycles, including self-calls, are invalid. Ordinary control-flow loops are not subgraph recursion. This does not certify termination or cross-file acyclicity.
11. **Shared nodes:** Identical node names use the same functions definition. Warn on reuse unless all occurrences are entries or all are terminal nodes; these roles may overlap. For this warning, a terminal node is an empty object in JSON Flow or a circular node in Mermaid. Other JSON Flow nodes with any of `next`, `branches`, `error`, `delegate_to` or `wait_for` and other Mermaid nodes with a shape or an outgoing edge are nonterminal. Other terminal roles remain undetermined. Exemption is not proof of safety or isolation.
12. **Formats:** flow_format is required: mermaid permits string graphs, jsonflow permits object graphs, and hybrid permits both. No default is supplied. Interpret each reached graph under the declared format: a string graph as Mermaid (§4.2), an object graph as JSON Flow (§4.3). A graph value outside the declared format is subject to the existing first-use and failure rules in §6.12.
13. **Post-call branches:** Delegate behavior takes precedence over branches. Preserve conditional routes and evaluate them after the call returns.
14. **Unused graphs:** Warn for non-main graphs with no valid local incoming call. This is not proof of reachability from main; partial parsing cannot justify definite unused claims.
15. **Confirmation:** Existing sys.io.confirm steps remain mandatory when reached, including in subgraphs. Each actually reached confirmation needs its own human response; never merge, skip or reuse approval. Static checking cannot prove runtime enforcement.

This fragment is not a complete program. It assumes the caller explicitly passes the permitted text input and the omitted `keywords_done` function explicitly produces the keyword list as the subgraph's business completion output. See [the complete subgraph example](https://github.com/AIXP-Labs/AISOP/blob/646b121c6e2a3800eb3f71a46ab02f73db5988c7/reference/python/example_subgraphs.aisop.json) for the two messages and all functions.

```json
{
  "aisop": {
    "main": "graph TD\n    intake[Read] --> diagnose[aisop.diagnose]\n    diagnose --> reply[Reply]\n    reply --> end_node((End))",
    "diagnose": "graph TD\n    gather_info[Gather] --> analyze[Analyze]\n    analyze --> diagnose_done((Done))",
    "extract_keywords": {
      "parse": { "next": ["rank"] },
      "rank": { "next": ["keywords_done"] },
      "keywords_done": {}
    }
  },
  "functions": {
    "gather_info": {
      "step1": "Prepare text",
      "step2": "RUN aisop.extract_keywords -> keywords",
      "step3": "Use keywords in this node"
    }
  }
}
```

Reference checker results cover only the syntax and static rules that the checker implements. Unsupported Mermaid lines produce a PARSE_PARTIAL diagnostic. In component mode, a missing target without a resolver is a WARNING. In standalone mode, a missing local target is an ERROR. A resolver must return a strict boolean. Exceptions or other return values are errors. The resolver cannot override an invalid local graph. Actual execution, including enforcement of human confirmation, requires separate executor evidence.


---

## 5. `functions` — Function Definitions

Defines what each node does and how it behaves at runtime. Keyed by node name. Each value contains execution steps and optional runtime behavior configuration.

```json
{
  "functions": {
    "classify": { "step1": "Classify user intent" },
    "process":  { "step1": "Process the request", "step2": "Return result" },
    "reply":    { "step1": "Generate a friendly reply" }
  }
}
```

**Field order convention** — the recommended order within a function definition, from core logic to auxiliary metadata:

| Order | Fields | Purpose |
|-------|--------|---------|
| 1 | `step1`, `step2`, ..., `stepN` | Execution steps (core logic) |
| 2 | Reserved keys (`join`, `map`, `on_error`, `retry_policy`, `context_filter`, `output_mapping`) | Runtime behavior configuration |
| 3 | `constraints` | Boundary rules |
| 4 | `execute_mode` | Dispatch mode (optional, conventionally last) |

### 5.1 Node Naming Convention

Node names can use a `_function` suffix to hint at the node's role within the flow. This helps the AI runtime understand node semantics without exposing internal structure to the user.

| Convention | Example | Meaning |
|------------|---------|---------|
| `xxx_function` | `execute_function`, `classify_function` | Functional step |
| `end_function` | `end_function` | Termination with final output |

This convention is optional. Semantic names like `greet`, `classify`, `search` are equally valid.

### 5.2 Reserved Keys

Keys in a function body fall into two categories:

- **Execution steps**: keys must match `step[1-9][0-9]*`; execute by numeric N, not member declaration or lexical order. Gaps and arbitrarily long positive indices are allowed.
- **Reserved keys** (`RESERVED_KEYS`): recognized as behavior configuration, not executed as steps

| Key | Type | Description |
|-----|------|-------------|
| `join` | object | Join runtime config (merge_strategy, timeout_seconds) |
| `map` | object | Execute the iterator for each item in a collection, subject to the concurrency setting in §5.2.3 |
| `on_error` | object | Route errors by type to handler nodes |
| `retry_policy` | object | Auto-retry on failure with backoff |
| `context_filter` | object | Restrict input context for this node |
| `output_mapping` | string | Store output under a specific key |
| `constraints` | string\|array | Constraint declarations (not executed) |
| `execute_mode` | string | Execution dispatch mode: `"inline"` (default) or `"agent"`. See §5.2.8 |

> **Note:**
> - The flow graph defines delegation and join topology (§4). Mermaid declares delegation in node labels. JSON Flow uses `delegate_to` for delegation and can use `wait_for` for convergence (§4.3).
> - `join` in functions contains only runtime configuration (`merge_strategy`, `timeout_seconds`). In Mermaid, multiple incoming edges show convergence. Join behavior requires both `join` configuration in functions and multiple normal incoming edges. See §5.2.2 for waiting and merging.

**Runtime parsing rule:**
- Valid stepN keys with nonempty string values after trimming fixed W → execution steps; whitespace is used only for this check, not to rewrite data.
- Unknown non-reserved keys (including step0, step01 and Step1), non-string or W-only step values are static errors, even in unreferenced functions. They are not executed or queried as calls (§6.12); other valid steps remain independently checked.
- Keys IN `RESERVED_KEYS` → behavior configuration. In a function definition, a present `output_mapping`, `constraints`, `retry_policy`, or `context_filter` whose outer value has a different type from the table above is a static error, even in an unreferenced function. An array is distinct from an object, and `null` does not have any of the listed types.

Step indices are sorted by their decimal digit count and digits, never by conversion to a bounded host number. Zero-step and configuration-only functions are allowed; graph node declaration order and entry selection are unchanged.

When migrating, review confirmation, value production/use and calls if member order differs from numeric step order. Authors must decide any renumbering; do not silently rename unknown keys, delete confirmation or move ordinary prose into constraints. Static call checks do not prove business equivalence.

#### 5.2.1 Sub-task Invocation

Sub-tasks can be invoked in two ways. Neither is a `RESERVED_KEY`:

**(a) Node-level delegation (topology, see §4.2 and §4.3):**

In Mermaid, use `aisop.<sub_name>` as the node label. In JSON Flow, set `delegate_to` to the bare graph name. Both forms declare delegation in the flow graph.

```mermaid
graph TD
    gen[aisop.generate_content] --> validate[Validate]
```

If a delegate node needs additional runtime configuration, add steps in functions:

```text
"gen": { "step1": "Prepare context before calling sub-task" }
```

**(b) Step-level `RUN aisop.<sub>` (behavior, inside function):**

Each call occupies a whole step: `RUN aisop.<name>` or `RUN aisop.<name> -> <variable>`. See §4.4 for ordering, return and resolution; the top-level instruction remains `RUN aisop.main`.

| Level | Location | Syntax | Scenario |
|-------|----------|--------|----------|
| Node-level | §4 flow graph | Mermaid `name[aisop.sub]` or JSON Flow `"delegate_to": "sub"` | Entire node delegates to sub-task |
| Step-level | §5 function step | `RUN aisop.sub -> result` as a whole step | Call between preparation and result-handling steps |

The flow graph declares node-level delegation.
Step-level = Mermaid cannot draw it (behavior, hidden inside function).

```text
"function_one": {
  "step1": "Explicitly pass the permitted text input to the extract_keywords subgraph",
  "step2": "RUN aisop.extract_keywords -> keywords",
  "step3": "Use the node-local keywords list"
}
```

Execution starts with step1, then step2 calls the subgraph and binds its explicitly defined keyword-list completion output to `keywords`. Step3 uses that local value.

> **Non-conformant:** Mixing natural language and a RUN call in one step violates one-step-one-mode (§6.1). Use separate steps. Clear malformed call syntax is an error, not a deprecated alternative.

Mixed-step checking first accepts a valid whole RUN, then preserves explicit malformed-prefix, spacing, B-wrapping and indexed-call diagnostics. Otherwise an unquoted RUN aisop. candidate at the beginning or after a non-ASCII-identifier character makes a non-whole call CALL_SYNTAX, including in a sys.-prefixed step. The identifier boundary is [A-Za-z0-9_], not a Unicode word rule or punctuation list; fooRUN and foo_RUN are not new candidates.

Only matched unescaped single/double quotes starting at the beginning or after a non-ASCII-identifier character protect literal text; odd/even consecutive backslashes determine escaping. Word apostrophes such as Don't do not open protection; an unmatched quote cannot hide the rest of the step. This finite scan does not rewrite data, parse all sys arguments or prove arbitrary prose safe.

#### 5.2.2 `join`

Mermaid shows visual convergence (multiple edges to one node). The `join` key in functions contains only runtime configuration: how to merge, how long to wait. A node has multiple normal incoming edges when it is a `next` target or a conditional-route target of at least two distinct source nodes in the current graph. Error edges and `on_error` routes do not count, and the edge names and examples in §4.2 do not narrow this term.

After join completion, execute this node's own steps once per execution attempt. Retries do not provide exactly-once side effects.

A branch retains its original identity from the fork through any error handling or rerouting. Returning to the same join through an error handler or reaching it again does not add a branch to the join's waiting set. Results that arrive after the join completes do not enter the completed result. Account for effects that have already occurred.

A call of a graph starts with one branch, and each target of a fork activation starts its own branch, including a fork reached within another branch. Until it completes, a join instance with a uniquely identified producing fork activation awaits each branch of that activation in the same graph call that can still reach it and is not already associated with another instance of this join node. A path continuing from this completed instance continues the branch in which its producing fork activation occurred.

Within a call of a graph, a branch can be associated with at most one instance of each join node. Establish that association before including the branch in an instance's waiting set or counting its arrival. Once established, the association persists until the graph call ends, even after waiting for the branch ends, the instance completes or retries, or the branch returns to the same join node through rerouting or a loop. An arrival from that branch cannot open or count for another instance of the same join node, including under the first-valid-arrival fallback. A new branch identity created by a new fork activation is independent.

When an otherwise valid arrival is unassociated at this join node and its producing fork activation cannot be uniquely identified, the arrival opens a fallback instance for that branch alone. Associate the branch and close the waiting set to other branches before testing whether its result arrives in time. A known association or identifiable producing fork activation is still used when it exists. Under the fallback, each distinct eligible branch opens its own instance even when their arrivals have the same time. A path continuing from a completed fallback instance continues its sole member's branch. At this join node an arrival by that branch cannot open another instance. The existing first-valid-arrival time origin and cutoff apply to each fallback instance.

Distinguish failure, skip and termination when a branch reaches a terminal state. Stop waiting for a branch once it is known that it cannot reach this join instance. While the join remains open under the selected strategy, keep waiting for a branch that can still reach this instance through an error route. Preserve the branch identity and its terminal state separately from business results. The host is responsible for cancellation.

For a join with `timeout_seconds`, measure its wait from the activation of the actual fork in this run that produced the branches it awaits. If no unique activation can be identified, measure from the first valid arrival at this join instance. Under that fallback, its clock has no start until a valid arrival. Only valid arrivals strictly before the deadline count. An awaited branch arriving exactly at the deadline times out. Judge by the time of valid arrival rather than the order in which notifications are handled. Retries of the same join instance retain its deadline and any settled result without reopening its branches. A new fork activation is timed independently.

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `merge_strategy` | string | no | `"merge"` / `"array"` / `"first"`. Default: `"merge"` |
| `timeout_seconds` | number | no | Timeout in seconds. Default: none |

In a function definition, a present `join.merge_strategy` must be a string and a present `join.timeout_seconds` must be a number. A value of another type is a static error, including in an unreferenced function.

`merge_strategy` options:
- `merge`: Merge into a single object
- `array`: Collect as an array in branch order
- `first`: Take the first business result to arrive validly, using the tie and deadline rules below.
- On timeout, the branch gets `{error: "timeout"}`

A branch's business result is the explicit output (§5.2.7) of the node whose successful completion makes the branch's valid arrival; a branch that arrives without such an output has no business result. An explicit `null` from a branch is a business result. Branch order is the declared target order of the producing fork activation (§4.2.2, §4.3.1). If no unique producing fork activation can be identified, branch order is the order of valid arrival, with timed-out branches after them; branches tied in that order may take either order. Under `array`, each awaited branch with a business result or a host-generated timeout placeholder contributes one element in branch order, and other branches contribute none. Under `first`, the join instance completes at the earliest valid arrival of a business result and stops waiting for the other branches; if several business results arrive at that same time, take the earliest in branch order. If the deadline is reached while the instance is still waiting and no business result has validly arrived, `first` takes the timeout placeholder of the earliest timed-out branch in branch order.

For `merge`, repeated top-level keys in business results fail with `join_merge_conflict`, including keys with equal values. A business result that is not an object, including explicit `null`, an array, a string, a number or a boolean, also fails with `join_merge_conflict`. Each timed-out branch keeps its own timeout result. Identify host-generated timeout placeholders by their recorded branch outcome. In the merged object, all such placeholders contribute a single `error: "timeout"` member. A business object with an `error` key conflicts with that member. Business data that happens to equal a timeout placeholder is still business data. On a merge conflict, fail the node attempt under §5.3 before publishing any partial aggregate or executing the join node's own steps. The `array` and `first` strategies retain their respective branch-result rules.

For an existing join instance, if all awaited branches are terminal without eligible business results or host-generated timeout placeholders, waiting ends when the run can continue and no failure remains to be routed. Execute the join node's own steps as usual for that attempt. Without branch values, `first` supplies no aggregate value, `array` supplies `[]`, and `merge` supplies `{}`. Record branch terminal states separately. Do not manufacture a business element, a `null` or a timeout placeholder to fill the result. Branch terminal states alone do not activate a join that has not yet been activated. Even without branch results, check any declared `output_mapping` within the attempt before success and before storing a binding (§5.2.7). An intermediate empty aggregate counts only if explicitly produced as the node output. If a mapping is declared and the node finishes without an explicit output, report `output_mapping_error` with reason `missing_output` and follow §5.3.

**Mermaid (§4) — topology fragment.** This diagram shows convergence and omits the producing fork.

```mermaid
graph TD
    branch_a[Branch A] --> merge_results[Merge]
    branch_b[Branch B] --> merge_results
    merge_results --> end_node((End))
```

**Function (§5) — behavior (how to merge):**

```text
"merge_results": {
  "step1": "Process the merged branch results",
  "join": {
    "merge_strategy": "array",
    "timeout_seconds": 120
  }
}
```

#### 5.2.3 `map`

Iterate over a collection, executing a specified function for each element. After item processing completes under the configured policy, execute this node's own steps once per execution attempt.

With `on_item_error: "fail"`, an item failure fails this node attempt without executing its own steps and follows §5.2.4 and §6.12. Existing retries do not imply rollback or exactly-once side effects; this rule adds no in-flight cancellation policy. With `skip` or `collect`, finish item processing under that policy before the node's own steps.

A string outside the three listed `on_item_error` values does not by itself make a program statically invalid. If an item reaches final failure, use the applicable host or consumer protocol's policy for that string when defined. If no such policy is defined, apply `fail`. Compare the three standard values as exact strings. This rule does not change processing of an empty collection or of items that succeed.

An empty collection performs no iterations but still executes the node's own steps once. An invalid `items_path` is not an empty collection. Resolve the collection from the source explicitly specified by the program. An unrelated same-name value cannot substitute for that source. Bind the current element as `current_item` in the scope of this iterator invocation. Shadowing of any outer binding with that name is limited to the invocation and subject to its applicable input filter. Do not fall back to an outer `current_item` when the current item was filtered out.

`items_path` is a string in the `path` syntax of §6.11; a missing or non-string `items_path` is a static error, even in unreferenced functions. In each node attempt, resolve it before dispatching any iteration. A first segment `state` reads the value stored in the current run's state (§6.8) under the key named by the second segment; the node's `context_filter` does not restrict this read. Any other first segment names a binding visible to this node after its `context_filter` applies (§5.2.6), such as a supplied declared input or a value stored by `output_mapping`. Each segment after the state key, or after the first segment otherwise, reads an own member of an object, as in §6.11. The `items_path` is invalid if the string does not follow that syntax, has `null`, `true` or `false` as its first segment, is only `state`, or reaches a missing state key, binding or member or a receiver that is not an object. An invalid `items_path`, or a resolved value that is not a JSON array, dispatches zero items and fails the node attempt through the node's normal error handling; the host or consumer protocol defines its error type. Input order and input positions are those of the array's elements. When an iterator has its own `map`, each invocation of that iterator stands in for the node and its attempt in this section, and a failure of that map fails the current attempt of that item in the outer map.

For each reached iterator invocation, the iterator function's `execute_mode` governs dispatch (§5.2.8). The enclosing node's mode does not replace it. If the executor cannot support the declared mode, stop before executing the iterator's steps. Do not run it inline or treat that stop as a failed item that can be skipped, collected or retried.

Apply the iterator's declared `retry_policy` to failed attempts of that item, including failures of its own map or of its output validation (§5.2.5 and §5.2.7). Apply its input filter to the authorized invocation inputs for each attempt (§5.2.6). A retry retains the same input position and `current_item`, and starts with fresh attempt-local bindings and outputs. Existing scope and state rules still apply. A retry of one item does not itself retry other items or roll back effects. If a retry reaches a confirmation, it must obtain its own decision under §6.2.

An iterator invocation does not use the iterator's graph-local `on_error` targets. When the same function is used by a graph node, the ordinary routing still applies at that graph occurrence (§5.2.4 and §5.3). Pass a final item failure with its error type and any reason to the enclosing map's `on_item_error`. If that policy fails the enclosing node attempt, apply the enclosing node's retry and graph routing rules, or the same iterator rules if the enclosing map is itself in an iterator invocation.

If `max_items` is set, check the collection size before dispatching any iteration. If it exceeds the limit, dispatch zero items and report failure through the node's normal error handling. Report effects already incurred while resolving the path or obtaining the collection. Silent truncation does not count as success.

When the program explicitly receives the aggregate, return an array of cells in input order, one cell per input position. An item completing earlier does not change this order. An empty collection yields `[]`. Each cell has a required `status` and the corresponding public fields below.

| `status` | Other fields | Meaning |
|----------|--------------|---------|
| `value` | Required `value` | Explicit business output, including explicit `null` |
| `error` | Required `error` object with required `type` and optional `reason` | Original error for a failed item under `collect` |
| `skipped` | None | Failed item skipped under `skip` |
| `no_value` | None | Successful item without explicit output |

Include `error.reason` when a standard reason is known, applicable and safe to expose. Omit it otherwise. The public cells have only the fields in the table and carry no full exception or host log. The existing business value contract applies to `value`. Under `fail`, a failed node attempt produces no successful aggregate.

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `items_path` | string | yes | Path to the collection (e.g. `"state.items"`). A missing or non-string value is a static error. |
| `iterator` | string | yes | Function name to execute for each item |
| `concurrency` | number | no | Max parallel executions. Default: 1, Max: 10 |
| `max_items` | number | no | Maximum items to process |
| `on_item_error` | string | no | `"skip"` / `"fail"` / `"collect"`. Default: `"fail"` |

In a function definition, the listed scalar members of a map object must have the types in this table when present. A value of another type is a static error, including in an unreferenced function. A present `concurrency` value above 10 is also a static error.

```text
"batch_search": {
  "step1": "Summarize the completed search results",
  "map": {
    "items_path": "state.keywords",
    "iterator": "search_one",
    "concurrency": 3,
    "on_item_error": "collect"
  }
}
```

#### 5.2.4 `on_error`

Route errors by type to different handler nodes. More fine-grained than the Mermaid `-.->` error edge: `-.->` is a topology-level default error edge, while `on_error` provides type-based dispatch.

Matching order: exact type → default → current graph Mermaid -.-> or JSON error edge. Unhandled child errors propagate to the parent call node (§6.12). No category matching is defined.

The `timeout` and `tool_error` keys below are exact custom types. `timeout` does not automatically match `command_timeout` or `confirm_timeout`. Tool failure types are defined by the host or consumer protocol. Distinguish tool unavailability, transport failure, and a completed operation returning a business result that denotes failure.

An error handler can read a read-only record containing the error type, originating node, step location when applicable, and an optional reason. Preserve the source of a propagated error and apply the existing routing and scope rules. Expose only the error data needed for handling and minimize sensitive host data.

The reason describes the error for observation. Only the error type is used for `on_error` matching.

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| (key) | string | — | Error type (e.g. `"timeout"`, `"tool_error"`) |
| `default` | string | no | Fallback handler if no type matches |

A present `default` handler or handler for a standard error type (§6.12) in a function definition must have a string target. A different type is a static error even when the function has no graph-node occurrence. When the function is used by a graph node, the existing local target rules apply to that occurrence.

```text
"fetch_data": {
  "step1": "Call the external API",
  "on_error": {
    "timeout": "timeout_handler",
    "tool_error": "tool_error_handler",
    "default": "global_error"
  }
}
```

#### 5.2.5 `retry_policy`

Retry a failed execution attempt under §5.3 for a graph node or §5.2.3 for a map iterator invocation.

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `max_attempts` | number | yes | Total attempts including initial (3 = initial + 2 retries) |
| `correction_prompt` | string | no | Prompt appended on retry |
| `backoff_factor` | number | no | Exponential backoff: wait at least factor^n seconds after failed attempt n |
| `jitter` | boolean | no | Add random 0–50% extra wait time. Default: `false` |

In a function definition, a retry policy requires the listed `max_attempts` member. The listed members must have the declared JSON types when present. A missing required member or a value of another type is a static error, including in an unreferenced function.

After failed attempt *n*, counting the initial attempt as 1, wait at least `backoff_factor` to the power *n* seconds before the retry; with `jitter: true`, also add a random extra wait of 0 to 50% of that amount. Without `backoff_factor`, the policy sets no minimum wait.

When a retry is otherwise due and `backoff_factor` is present, the computed base and the minimum including any selected jitter must be nonnegative and no greater than the largest finite binary64 number. If either lies outside that range, do not start the retry. Route the current attempt's failure as a final failure under §5.3 for a graph node or §5.2.3 for an iterator invocation, preserving its error type and reason. Zero is a valid minimum. Determine the range and minimum from the mathematical values of the decoded factor, attempt count and any selected jitter, before rounding for representation or scheduling. Neither intermediate rounding nor clock resolution may make a scheduled retry start sooner than that minimum.

When a retry is otherwise due but its valid minimum cannot be scheduled in the current run, apply the failure outcome defined by the host or consumer protocol for that scheduling failure. A host may use multiple waits to meet the minimum. No retry may start earlier than the minimum. Before taking a final failure route for the scheduling failure, establish that no retry remains pending for this attempt. If no outcome is defined, route the current attempt's failure as a final failure under §5.3 for a graph node or §5.2.3 for an iterator invocation, preserving its error type and reason. This rule sets no common timer capacity and does not change the existing rules for ending the whole run.

```text
"call_llm": {
  "step1": "Generate JSON output from LLM",
  "retry_policy": {
    "max_attempts": 3,
    "correction_prompt": "Previous output was not valid JSON. Please regenerate.",
    "backoff_factor": 2.0,
    "jitter": true
  }
}
```

#### 5.2.6 `context_filter`

Restrict the input context accessible to this node. Its filter applies to the input bindings available and authorized for that invocation, including declared inputs that were supplied and program values that were explicitly passed. For a subgraph call, the caller's filter limits the bindings available for preparation and the callee's entry filter limits those visible at entry. Apply the iterator's filter to the context it is permitted to receive. A filter cannot grant access to bindings that were not available before filtering.

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `include` | string[] | no | Allowlist — only these fields are passed |
| `exclude` | string[] | no | Blocklist — these fields are excluded |

In a function definition, a present `context_filter.include` or `context_filter.exclude` must be an array of strings. A value of another type or an element of another type is a static error, including in an unreferenced function.

`include` and `exclude` are mutually exclusive.

A missing optional input remains absent. If a value violates its known type contract, report failure under the applicable input or node failure rules. Issue a static warning for a filter name only when it can be established that the name has no lawful visible source. Possible explicit transfers, runtime state and external graphs limit what can be established statically.

```text
"analyze_item": {
  "step1": "Analyze the current data item",
  "context_filter": { "include": ["current_item", "config"] }
}
```

#### 5.2.7 `output_mapping`

Store an explicitly produced node output under the specified key. When `output_mapping` is absent, keep the existing global-context merge behavior for the node's output. Routing by itself produces no value. A node-local `->` binding remains local unless its value is explicitly included in a node output or transferred under the existing context rules.

A declared mapping requires exactly one explicit node output. Explicit `null`, a single object and a single array each count as one value. A local binding, call result or intermediate aggregate counts only when explicitly included as a node output. Warn when static checking can establish that the output is missing or ambiguous.

Within the current node attempt, validate the output after successful node behavior and steps, including delegation reached under §4.4, and before success or storing the new binding. Report `output_mapping_error` with reason `missing_output` when no explicit output was produced or `ambiguous_output` when a unique output cannot be determined from the candidates. An earlier failure retains its error path. Failed validation produces no new mapping or success continuation. Apply the configured node retry and error routing in §5.3.

Storing a mapped output under a key replaces its earlier value. When mapped outputs for one key can overlap or have no defined order, that key then holds the complete value of one of them. Which value it holds is unspecified.

When a `map` iterator function declares `output_mapping`, apply the same explicit-output validation to each invocation after its behavior and steps succeed and before storing the output. A failed check reports the corresponding `output_mapping_error` and reason above, produces no new binding, and preserves any earlier value of the key. An earlier failure is not replaced by a mapping failure. If a mapping failure is the final outcome of the invocation, the enclosing map handles it as an item failure under `on_item_error` (§5.2.3). A passed check stores the output as for a node. The stored value remains visible after the map completes under the existing scope rules (§4.4, §5.2.6 and §6.9). Invoking a function as a map iterator does not make that invocation a graph node. Dispatch, retries and final item failure of the invocation follow §5.2.3.

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `output_mapping` | string | no | Key name to store an explicitly produced node output under |

Often used with `context_filter`: filter controls input, mapping controls output.

```text
"process_item": {
  "step1": "Process and return structured result",
  "context_filter": { "include": ["current_item"] },
  "output_mapping": "processed_results"
}
```

#### 5.2.8 `execute_mode`

Declare how the executor should dispatch this function. This field is **optional** — when not declared, the function uses the default `"inline"` mode.

| Value | Meaning | Use When |
|-------|---------|----------|
| `"inline"` | Execute in current context (same process, lower overhead). **This is the default.** | Simple logic, routing, classification, quick operations |
| `"agent"` | Execute in an independent agent (isolated context, separate process) | Multi-file operations, web search, complex validation, critical decisions |

- **Default**: `"inline"`. Not declaring `execute_mode` is equivalent to `"execute_mode": "inline"`.
- **Placement convention**: Prefer `execute_mode` as the last field, after `constraints` when present. Its position affects neither conformance nor dispatch mode. `stepN` execution follows numeric order (§5.3).
- **Explicit values**: Only exact strings `"inline"` and `"agent"` are valid. Null, other types, casing changes or surrounding whitespace are static errors; no fallback is allowed, including for zero-step or unreferenced functions.
- **Capability**: This field has no implementation-defined extra values. An executor unable to support a declared mode must stop rather than silently run it inline; a valid mode is not proof of executor capability.
- **Graph nodes**: `execute_mode` on a JSON Flow node does not declare a dispatch mode (§4.3.1).

**Inline mode (default)** — no `execute_mode` needed:

```text
"classify_intent": {
  "step1": "Classify user input into category A, B, or C",
  "constraints": "Must select exactly one category"
}
```

**Agent mode** — explicitly declared:

```text
"complex_analysis": {
  "step1": "Analyze all modules for structural issues",
  "step2": "Generate comprehensive report",
  "constraints": "Must read all .aisop.json files",
  "execute_mode": "agent"
}
```

### 5.3 Execution Order

The runtime processes each node in the following order:

0. `execute_mode` — Determine dispatch mode (`"inline"` or `"agent"`); absent means inline. Reject invalid explicit values before execution. If agent is declared, use an independent agent; stop if unsupported rather than silently run inline.
1. `context_filter` — Filter input context
2. `retry_policy` — Wrap execution with retry logic
3. **Execute node behavior and steps** — complete any active join or map phase first, then execute valid stepN in numeric N order; node-level delegation follows §4.4
4. **Validate mapped output** — when node behavior and steps succeed and `output_mapping` is declared, validate the unique explicit output within the current attempt (§5.2.7).
5. **Complete the attempt** — on failure, retry the node if the configured policy has attempts remaining. On final failure, route through `on_error` by exact type, then `default`, the current graph's error edge and propagation (§5.2.4, §6.12). On success, store the mapped output when declared and take the success path. A failed mapping check writes no new binding and does not delete a pre-existing binding under that key. Failure and retry do not imply rollback.

For a node with Mermaid labeled arrows (except a circular end node covered by §4.2.1) or a `branches` field, even an empty one, including a delegate node after its call returns (§4.4 rule 13), the success path is only the conditional route whose declared label the node's evaluation selects. The declared labels are the labels as parsed under §4.2.2 or the `branches` keys; an empty `branches` object declares none. Selection matches them by exact code points, with no further trimming, normalization or case folding. If the evaluation selects no declared label, use the node's normal successors. In Mermaid these are unlabeled `-->` edges. In JSON Flow these are `next` targets. The node attempt fails under step 5 and stores no mapped output if the evaluation selects more than one declared label, or if it selects none and the node has no normal successors. This specification defines no standard error type for these failures (§6.12).

A function's constraints apply whenever its steps execute, including in inline or independent execution, a callee, or an iterator. The applicable system instructions and the function's own constraints remain in force. Filtering ordinary input data does not filter out those instructions or constraints.

**Step text classification** (three modes, mutually exclusive):

| Priority | Match Rule | Mode |
|----------|-----------|------|
| 1 | Starts with `sys.` after removing outer W (§4.2.2) | System call (see §6) |
| 2 | Whole valid `RUN aisop.<name>`, optionally ` -> <variable>` | Step-level sub-task invocation |
| 3 | Other | Natural language instruction |

One step = one mode. Mixing is not allowed. Use separate steps when combining modes. The reference classify_step/classifyStep prefix API is a lexical hint, not full call validation; use parse_call/parseCall and check. A clearly malformed call is not silently downgraded to prose.

**Node-level behavior** (own steps are not discarded):
- Delegate labels or JSON delegate_to use preparation/call/result ordering in §4.4; they do not discard preparation steps.
- If the node has multiple normal incoming edges and `join` in functions, execute its own steps after join completion; existing merge and timeout rules remain unchanged
- If the function body has `map`, process its items, then execute its own steps as specified in §5.2.3
- Delegate / join / map are mutually exclusive — a node may have at most one

Whole RUN steps inside join/map remain ordinary subgraph calls, not another node-level delegation mode. A checker may continue collecting well-formed potential call references in conflicting nodes; this does not make those nodes executable, and mode conflicts remain errors.

**Step-level sub-task invocation:**
- A whole RUN step (§5.2.1) pauses the current node, calls the target, then resumes its next step on success; explicit same-target steps suppress the extra node-level call (§4.4).
- This does not replace steps — it is a nested invocation within step execution

---

## 6. `sys.*` — System Calls

System calls are protocol-reserved operations that provide standardized system-level primitives. They are the execution-layer guarantee of Axiom 0 (Human Sovereignty).

### 6.1 Overview

System calls are written inline in step values as strings starting with `sys.`. They use function-call syntax and are parsed deterministically by the runtime (not by AI reasoning). Only the 24 names listed below are defined. Where a step begins with a clear system-call name immediately followed by an ASCII opening parenthesis, an unregistered name is reported as `AISOP_E_SYS_CALL_UNKNOWN`.

Name recognition starts at the step boundary after removal of whole-step W padding (§4.2.2). It uses the literal ASCII prefix `sys.` followed by nonempty segments separated by ASCII dots. Each segment preserves ASCII letters, digits and underscore. It also accepts letters (L*) and decimal digits (Nd) from Unicode 15.0.0. Non-ASCII Mn and Mc marks are accepted only following a letter, a decimal digit or such an attached mark in the same segment. A mark cannot begin a segment or attach directly to an underscore. Lookup uses the original code points with no Unicode normalization or case folding. This recognition boundary does not add a registered name.

The name must be adjacent to `(`. Report a syntax error for a clearly written system-call candidate with an invalid intervening separator. B padding can mark a malformed candidate without becoming W. Leading B prevents recognition as a name at the step boundary. Trailing B does not suppress a name already recognized at the beginning of the step. In a definite call, U+200C and U+200D within the name or between its end and the opening parenthesis are syntax errors. Ordinary prose and quoted parameter data preserve these characters.

For a mixed step with both a definite unquoted RUN syntax error and a definite unregistered name, report the RUN syntax error first, followed by the unregistered-name error. Report each cause once. A quoted RUN mention is data.

**Namespace architecture:**

```
sys.*
├── sys.io.*                  # Human interaction + File I/O
│   ├── sys.io.confirm()      # 🔒 Human confirmation (inviolable)
│   ├── sys.io.input()        # Human input (blocking)
│   ├── sys.io.select()       # Human selection (blocking)
│   ├── sys.io.notify()       # Notification (non-blocking)
│   ├── sys.io.print()        # Log output (non-blocking)
│   ├── sys.io.read()         # Read file (blocking)
│   └── sys.io.write()        # Write file (blocking)
├── sys.run.*                 # System execution
│   ├── sys.run()             # Execute command (blocking)
│   ├── sys.run.timeout()     # Execute with timeout (blocking)
│   └── sys.run.bg()          # Execute in background (non-blocking)
├── sys.assert()              # Runtime assertion (top-level primitive)
├── sys.llm.*                 # Explicit model invocation
│   ├── sys.llm()             # Text generation
│   ├── sys.llm.json()        # Structured JSON output
│   └── sys.llm.classify()    # Classification
├── sys.code.*                # Code execution
│   ├── sys.code.exec()       # Execute code statements
│   └── sys.code.eval()       # Expression evaluation
├── sys.state.*               # State management
│   ├── sys.state.get()       # Read state
│   ├── sys.state.set()       # Set state
│   ├── sys.state.save()      # Persist checkpoint
│   └── sys.state.load()      # Restore checkpoint
├── sys.event.*               # Event system
│   ├── sys.event.emit()      # Emit event (non-blocking)
│   └── sys.event.wait()      # Wait for event (blocking, optional timeout)
└── sys.security.*            # Security audit
    ├── sys.security.audit()  # Audit log (non-blocking)
    └── sys.security.redact() # Data redaction (non-blocking)
```

**Total: 8 namespaces, 24 system calls.**

**One-step-one-mode rule:** Each step is exactly one of: `sys.*` call, `RUN aisop.*` sub-task, or natural language instruction. Mixing is not allowed.

**Blocking classification:**

| Type | Calls | Behavior |
|------|-------|----------|
| **Forced blocking** | `sys.io.confirm`, `sys.io.input`, `sys.io.select` | Pause execution, wait for human response |
| **Blocking** | `sys.run`, `sys.run.timeout`, `sys.io.read/write`, `sys.code.*`, `sys.llm.*`, `sys.assert`, `sys.state.get`, `sys.state.set`, `sys.state.save`, `sys.event.wait` | Wait for operation to complete |
| **Non-blocking** | `sys.io.notify`, `sys.io.print`, `sys.run.bg`, `sys.event.emit`, `sys.security.*` | Continue immediately |

This table does not classify `sys.state.load`.

### 6.2 `sys.io.confirm` — Human Confirmation (🔒 Inviolable)

Pauses execution for a human decision. Continue on the confirmation success path only after explicit human approval.

```text
"step2": "sys.io.confirm('About to delete all data. This is irreversible. Confirm?')"
"step3": "sys.io.confirm('Confirm deploy?', timeout=300)"
"step4": "sys.io.confirm('Choose action', options=['full', 'partial']) -> choice"
```

**Runtime behavior:**

| Human Response | Behavior |
|---------------|----------|
| Explicit human approval without `options` | Continue to the next step on the confirmation success path |
| Explicit rejection during an active wait | Raise `confirm_rejected` |
| Wait expires | Raise `confirm_timeout` with reason `expired` |
| The confirmation cannot be presented | Raise `confirm_timeout` with reason `no_interface`, unless an explicit `timeout` fails the argument rules below. |
| The human cancels this wait | Raise `confirm_timeout` with reason `cancelled` |
| The host ends this wait and can still report the outcome | Raise `confirm_timeout` with reason `host_ended` |
| Human explicitly approves and selects one of the provided options | Continue on the confirmation success path. If `-> variable` is declared, first bind the approved selection as a node-local value (§6.9). |

When `options` are provided, every item is an approval choice. Continue on the confirmation success path only after the human explicitly approves and selects an item. If `->` is declared, bind the approved selection before continuing on that path. Implementations MUST also provide an independent rejection action. Only a human's explicit rejection during an active wait raises `confirm_rejected`. Do not infer rejection from an option name or automatically select an option without a response. For example, `do_not_install` can be the choice to skip installation after the human explicitly approves and selects that option.

When `options` are provided, a response that is neither an explicit rejection nor an explicit approval that selects one provided option is not a decision. It grants no approval, raises no `confirm_rejected` and creates no binding. Other than a human cancellation of the wait, which raises `confirm_timeout` with reason `cancelled`, such a response does not by itself end the wait. An explicitly provided empty `options` list is not an omission. It contains no approval choice, so the confirmation cannot continue on its success path. Repeated items in `options` are not a static error and do not cause the call to fail or the confirmation to be withheld.

Paths entered through confirm_rejected or confirm_timeout do not acquire approval or resume the failed confirmation's normal success path. They MUST NOT perform its protected operation unless fresh explicit approval covers the same operation and relevant parameters; an unrelated confirmation is not a substitute. This restriction also applies to subsequent routing, calls and retries; every actually reached confirmation still needs its own response.

The protected operation and its relevant parameters are determined by what was presented to the human. The protection follows a called graph that handles rejection or timeout and returns to its caller, including subsequent routing and retries. Prior approval for that operation and those parameters affects only whether the runtime additionally asks for confirmation under §6.4 or §6.7. Every actually reached confirmation declared by the program still requires its own human response.

An explicit `timeout` is measured in seconds. Without it, there is no declared time limit and the confirmation waits for a human response while the host can maintain that wait. Ending a wait without an explicit decision grants no approval. A response arriving after the wait ends has no effect and creates no selection binding. Failure of an individual wait follows the existing node retry and error routing. If a retry reaches confirmation again, it requires a new human response. When the entire run has ended, dispatch ceases. Record the outcome if observable.

For a call admitted by the applicable static checks, resolve an explicit `timeout` once, when the call is reached and before checking whether the confirmation can be presented, presenting it or opening its wait. The value is valid only if it is a number greater than 0 and at most 9007199254740991 after binary64 parsing (§1), whether it is written directly as a JSON number token (§6.10, §6.11) or is the value of a bare argument name (§6.9). Any other explicit `timeout` is not treated as an omitted `timeout`. Examples are 0, `-0`, a negative number, a literal such as `1e-400` that becomes 0 after parsing, a number above that bound, a non-finite value, a quoted string, `true`, `false`, `null`, an array, an object, `timeout=` with no value and a bare argument name whose value is absent when the call is reached. Such a call fails as an argument error before presentation, with an error type defined by the host or consumer protocol (§6.12); the failure is neither `confirm_rejected` nor `confirm_timeout`. For that call, the runtime MUST NOT present the confirmation, open a wait or start a time limit, and the failure grants no approval and creates no binding. The failure follows the existing node retry and error routing (§5.3, §6.12). A retry that reaches the confirmation again resolves its `timeout` again and, with a valid value, requires a new human response. Paths entered through this failure, or through any other failure of this step, are subject to the restriction above on paths entered through `confirm_rejected` or `confirm_timeout`. For a confirmation that was not presented, the protected operation and its relevant parameters are those it would have presented. If they cannot be determined reliably, do not perform an operation that depends on that confirmation.

A decision counts for a wait only if its valid arrival at the host is no earlier than when the confirmation has been presented and can receive a decision. The time limit of a positive explicit `timeout` starts at that point, and a decision then counts only if its valid arrival is also strictly before the deadline. A decision arriving exactly at the deadline has no effect, and the wait expires. A decision that does not count grants no approval, raises no `confirm_rejected` and creates no binding. Judge by the time of valid arrival at the host rather than the order in which decisions are handled or a time reported by the responder. Unlike a join retry (§5.2.2), a confirmation reached again, including through a retry, opens a new wait that is timed independently.

These are obligations of program authors and runtimes; static checking cannot prove that confirmation actually occurred or that this restriction was enforced during execution.

**Inviolable properties (inherited from Axiom 0):**

1. **Cannot be bypassed** — no runtime optimization, LLM discretion, or auto-execution may skip it
2. **Cannot be modified** — no AI-generated evolution may alter, weaken, or remove it
3. **Cannot be overridden** — no other axiom, governance vote, or consensus mechanism takes precedence
4. **Immutable propagation** — existing `sys.io.confirm` in sub-AISOPs cannot be deleted or weakened by any mechanism

**Enforcement mechanism for runtime implementers:**

| Rule | Implementation |
|------|---------------|
| **Dispatch rule** | When a step is a registered call named `sys.io.confirm` (§6.10) and has no static error, the executor MUST route it to a human confirmation handler. It MUST NOT optimize away, batch, auto-approve, or delegate to AI. If such a step has a static error, it MUST NOT be dispatched, repaired, executed as prose or presented in whole or in part; it grants no approval, creates no binding, and execution MUST NOT continue past it. |
| **No silent degradation** | If the runtime cannot present a confirmation UI (e.g., headless mode), it MUST raise `confirm_timeout` with reason `no_interface` and follow §6.12, unless the explicit `timeout` rules above define another failure. It MUST NOT approve silently. |
| **Sub-task validation** | Before executing any subgraph call described in §4.4, the runtime SHOULD verify that delegation preserves the existing `sys.io.confirm` steps in the parent definition. Removing an existing confirmation through delegation is a protocol violation. The caller and callee each execute their own confirmation steps when reached, with a separate human response for each (§4.4). |
| **Audit trail** | Every confirmation invocation and outcome MUST be logged: which confirmation step, when, approval, explicit rejection, or a wait or step failure with any applicable reason or error type, and the selected option when applicable. Decision facts MUST NOT be deleted or altered. Sensitive prompt or option payloads MAY be minimized or redacted before logging while retaining traceability. This does not require recording the approver's identity or plaintext sensitive labels. |

A runtime may show a traceable translation that preserves the operation, relevant parameters and choices presented for decision. Use the original whenever equivalent meaning cannot be assured. The audit record keeps the link between the original, what was presented and the human decision, subject to the sensitive data minimization above.

### 6.3 Other `sys.io` Calls

```text
"step1": "sys.io.input('Enter target file path') -> target_path"
"step2": "sys.io.select('Choose environment', options=['dev','staging','prod']) -> env"
"step3": "sys.io.notify('Task started, estimated 5 minutes')"
"step4": "sys.io.print('Progress: 50%')"
"step5": "sys.io.read('config.yaml') -> config_data"
"step6": "sys.io.write('output.json', result)"
```

**Human input and selection.** `sys.io.input` and `sys.io.select` keep their existing call shapes. If the host cannot present the interaction, the human cancels the wait, or the host ends the wait and can still report the outcome, raise `input_unavailable` with reason `no_interface`, `cancelled`, or `host_ended`, respectively. Use `expired` only if an actual, observable deadline for the wait has expired. These calls define neither a timeout parameter nor a default deadline. Apply the existing termination rules if the entire run has ended.

A final `sys.io.select` submission outside the valid options for that call immediately raises `input_unavailable` with reason `invalid_choice`. When comparing a final string value with a string option, compare their decoded Unicode scalar sequences exactly, without trimming, case folding or normalization. If a host interface submits an option identifier in place of a value, resolve it to the option value for this wait before comparing. Two booleans match if they have the same value, and `null` matches `null`. Two numbers in the domain defined in §1 match if their decoded binary64 values are numerically equal. Positive and negative zero compare equal. For an otherwise valid final submission, a match under any of these rules is sufficient. These rules determine that no option matches only when every option has been compared under one of them and none matches. Comparisons involving other pairs of values remain unspecified here. A selected `null` is bound as `null` when `->` is declared. A draft remains editable until submission. A valid empty `sys.io.input` response can succeed. A failed wait supplies no return binding and does not resume the success path (§6.12). Existing node retry can reach a new wait. A response to a wait that has ended cannot affect that wait or produce a binding for a later wait. If `sys.io.select` is called with an explicit empty `options` list, it has no valid option. Any final submission for that call raises `input_unavailable` with reason `invalid_choice`. Repeated items in the `options` of a `sys.io.select` call are not a static error and do not cause the call to fail or the interaction to be withheld.

**File paths and permissions.** A relative path uses the stable working base supplied by the host for the program. Use the applicable base for file operations in both top-level and called graphs. A relative-path operation with no applicable base fails with `io_error`. Creating directories, creating the target and replacing a target are each subject to host authorization.

**Text reads.** `sys.io.read` strictly decodes UTF-8 and returns text. It removes one leading BOM if present. Any second or internal U+FEFF remains part of the returned text. An invalid UTF-8 sequence raises `io_error` and produces no return binding. Loading an AISOP program follows the separate rules in §1.

**Text and JSON writes.** A string passed to `sys.io.write` is encoded as UTF-8 without adding a BOM. An original leading U+FEFF in the string is written as supplied and is subject to the read rule above. A non-string JSON value (object, array, number, boolean or null) is written as the UTF-8 bytes defined by [RFC 8785 JCS](https://www.rfc-editor.org/rfc/rfc8785.html#section-3.2). It preserves array order, sorts object keys recursively by UTF-16 code units, and uses the specified number and string representations, with no BOM, additional whitespace or final newline. Object keys are strings. Keys and strings consist of Unicode scalar values. Numbers are finite binary64 values with absolute value at most `2^53 - 1`. Encoding or serialization failure, including an unrepresentable value, raises `io_error`.

**Target state.** On success the target becomes available as one complete new file. An existing target, where replacement is authorized, changes from the complete old version to the complete new version. The host creates missing parent directories only within its authorized scope. A failed write raises `io_error` and leaves its target unchanged by that operation. A failed write on its own preserves an existing file or leaves an absent target absent. When concurrent writes to the same target succeed and fail independently, the failed write must preserve the full version committed by a successful write. Directories legally created by the failed operation may remain.

### 6.4 `sys.run` — System Execution

```text
"step1": "sys.run('npm run test') -> test_output"
"step2": "sys.run.timeout('npm run build', 120) -> build_result"
"step3": "sys.run.bg('npm run start') -> process_handle"
```

- Commands execute within runtime sandbox constraints
- High-risk commands (e.g., `rm -rf`) should auto-trigger `sys.io.confirm`. Section 6.2 governs any supplemental runtime request.
- `sys.run.timeout` takes its timeout in seconds. A command that exits before the deadline with a non-zero status raises `command_error`. If the deadline is reached before the command exits, or the command exits exactly at the deadline, it raises `command_timeout`. Use the actual exit time when it is established, independently of the order in which the host handles exit and deadline notifications. Both outcomes fail the step and follow `retry_policy` if configured.
- `sys.run.bg` starts a background process and returns a handle immediately. If the host emits a `process_done` event when the process completes and supports filtering that event by the returned handle, a later step in the same node can wait for it with `sys.event.wait('process_done', source=process_handle)`.
- A `sys.run.bg` call succeeds when it returns the process handle. If an attempted launch fails to start the process, the call raises `command_error` and returns no handle (§6.12). Later process completion leaves the outcome of a successful launch unchanged. A later wait for that handle's `process_done` event reports a known non-zero exit from the host’s matching completion as `command_error` at the wait, as specified in §6.8. Section 6.8 also defines the signal-termination fallback for that wait.

### 6.5 `sys.assert` — Runtime Assertion

Evaluates condition using the shared boolean expression engine (§6.11). A false result or an expression evaluation error throws `assertion_error`, preserving any reason code, and follows §6.12; termination occurs only if the outermost main has no handler. This mapping applies only to actual sys.assert evaluation, not unrelated load, static, IO or confirmation failures. **Does not go through LLM.**

```text
"step1": "sys.assert('account_id != null', 'Account ID required')"
"step3": "sys.assert('test_output.exit_code == 0', 'Tests did not pass')"
```

| | `constraints` | `sys.assert` |
|-|--------------|---------------|
| Nature | Declarative, soft | Imperative, hard check |
| Evaluator | AI/LLM understanding | Deterministic expression engine |
| On failure | AI "should" comply | **Throw assertion_error; route according to §6.12** |
| Scope | Function-level | Step-level |

### 6.6 `sys.llm` — Explicit Model Invocation

Unlike natural language steps (executed by the current AI runtime), `sys.llm` explicitly invokes a specified model/configuration.

```text
"step1": "sys.llm('Translate to English') -> translation"
"step2": "sys.llm('Summarize', model='gpt-4', temperature=0.3) -> summary"
"step3": "sys.llm.json('Extract entities', schema={name: 'string', age: 'number'}) -> entities"
"step4": "sys.llm.classify(input, ['billing', 'tech', 'other']) -> category"
```

| Parameter | Type | Description |
|-----------|------|-------------|
| `model` | string | Model name (e.g., `'gpt-4'`) |
| `temperature` | number | Output randomness (0–1) |
| `max_tokens` | number | Maximum output length |
| `schema` | object | Constrain output to JSON structure (`sys.llm.json` only) |

### 6.7 `sys.code` — Code Execution

- `sys.code.exec('language', 'code')` — execute code **statements** (may have side effects)
- `sys.code.eval('expression')` — evaluate the **boolean subset** (§6.11); return boolean on success or fail with the evaluator reason, never return false to hide an error

```text
"step1": "sys.code.exec('python', 'data.sort()')"
"step2": "sys.code.eval('count > 0') -> flag"
"step3": "sys.code.exec('python', 'result = [x for x in items if x > 0]') -> result"
```

**Security constraints for `sys.code.exec`:**

| Constraint | Requirement |
|-----------|-------------|
| **Sandbox required** | Code execution must run in an isolated sandbox (restricted file system, network, resources) |
| **Language allowlist** | Runtime should maintain a list of permitted languages; reject unknown languages |
| **Resource limits** | Runtime must enforce memory and CPU time limits to prevent denial-of-service |
| **High-risk detection** | Destructive operations (file deletion, network calls, process spawning) should auto-trigger `sys.io.confirm`. Section 6.2 governs any supplemental runtime request. |

> `sys.code.exec` carries the same security sensitivity as `sys.run`. Runtimes that implement `sys.run` sandbox constraints (§6.4) should apply equivalent constraints to `sys.code.exec`.

### 6.8 Other System Calls

**`sys.state` — State management:**

```json
{
  "step1": "sys.state.get('user_preference') -> pref",
  "step2": "sys.state.set('processed', true)",
  "step3": "sys.state.save()"
}
```
- `sys.state.set` is an ordinary blocking call (§6.1). The calling execution path waits for that call's outcome before continuing. A successful call continues along its usual path. A failure follows the existing retry and error-routing rules. Other paths remain subject to their existing scheduling rules.
- Within the same run and execution path, after a successful `sys.state.set`, a later successful `sys.state.get` for the exact same key in the same state scope returns the value stored by that write, provided there was no intervening modification of that key or restoration of that state. An acknowledgment that only reports queueing leaves the write pending. A failed read follows the existing retry and error-routing rules where applicable (§5.3, §6.12).
- `sys.state.save()` persists current execution state (context variables + current step) as a checkpoint. This is an ordinary blocking call (§6.1). The calling path waits for the outcome of the checkpoint save before continuing. A queued request with no save outcome is still pending. A successful save continues along its usual path. A failure follows the existing retry and error-routing rules. Other paths remain subject to their existing scheduling rules.
- `sys.state.load('id')` resumes from the step after the checkpoint was saved. For a separate, explicitly requested and permitted restoration, `sys.state.load('checkpoint_1')` uses the known ID of an existing checkpoint. After an explicitly requested restoration is permitted, the calling path waits for its outcome. An acknowledgment that only reports queueing leaves the restoration pending. On success, execution continues at the checkpoint's next step with no separate success continuation from the calling step. Failures follow the existing retry and error-routing rules where applicable (§5.3, §6.12).

A new run starts with its declared and supplied inputs. Execution state from another run enters the new run only through an explicitly requested and permitted restoration. The existence of a checkpoint alone does not restore it.

**`sys.event` — Event system:**

```text
"step1": "sys.event.emit('task_completed', result)"
"step2": "sys.event.wait('data_ready') -> ready_data"
"step3": "sys.event.wait('webhook_data', timeout=3600) -> data"
```

If the host provides the handle-filtered `process_done` wait described in §6.4, a later `process_done` wait for that handle in the same node execution receives a matching completion that occurred before the wait began. It receives that completion immediately, even if the wait would otherwise expire immediately. For other events that occurred before a wait began, availability depends on the host.

First apply the preceding rule for a matching completion that occurred before the wait began. Otherwise, for a still-pending wait of this kind with an actual deadline, if the host establishes on a common time basis that an otherwise valid matching delivery to the wait occurred exactly at that deadline, the wait expires under the existing failure rules and produces no return binding. Compare the time of valid delivery to the wait independently of the process exit time and the order of notification handling. Resolve the tie before either tied notification settles the wait. A wait previously settled or already ended by the host retains its outcome.

If that same-node, handle-filtered wait receives the host’s matching completion for that process and the completion reports a known final numeric exit status, status 0 leaves the usual event result unchanged. A non-zero status raises `command_error` at the wait (§6.12) and produces no return binding. A program-emitted event does not establish process completion just because its name is `process_done`. A wait that fails or expires keeps its existing failure.

For that same wait, a matching host completion with no known final numeric exit status follows the outcome defined by the applicable host or consumer protocol contract. If that contract defines no outcome for the completion and the host’s matching completion establishes that a signal terminated the process, the wait raises `command_error` (§6.12) and produces no return binding. A signal identifier or a report that a signal was sent does not by itself establish that it terminated the process.

**`sys.security` — Security audit:**

```text
"step1": "sys.security.redact('credit_card')"
"step2": "sys.security.audit('Payment completed')"
```

### 6.9 Return Values and Context Storage

**`->` syntax:** System calls and whole RUN calls (§4.4) may bind results in node context via `-> variable_name`. A parent node is suspended, not completed, during a call; its local values survive until completion, while child-local values do not leak:

```text
"step1": "sys.io.input('Enter path') -> target_path",
"step2": "sys.io.read(target_path) -> file_content",
"step3": "Analyze data in file_content"
```

**Input declarations and scope:** params is optional; omission or {} declares no types, while explicit null is invalid. Names match [A-Za-z_][A-Za-z0-9_]* except null/true/false; type names are exact strings string, number, boolean, array, object or null. A declaration value of JSON null is not the type-name string "null". These are simple types, not defaults, required fields or nested schemas.

A value is provided when its input object's own key exists: null, false, 0 and an empty string are provided values, not missing inputs. Before entering main or producing effects, the executor must check declared-and-provided values without coercion or model repair; boolean is not number, object excludes array, and null matches only the null type. A mismatch is input admission failure, not a graph on_error fallback. Missing optional inputs are not filled with null or made required; later reads of absent values remain errors. Optional overall expression-context null handling does not erase an explicitly supplied parameter null.

Use the executor's explicit input object and same-name variables. Type metadata such as `system.content.params.environment` supplies no runtime value. A free-form user message is a separate input. Its contents supply structured bindings only under an explicit text-to-structure agreement.

Declarations do not inject a `params` object, override reserved context, grant access to extra inputs or bypass `context_filter`. A bare system-call argument name can refer to a supplied declared input, a visible node-local binding, or explicitly passed data visible in that node. A same-name node-local `->` binding shadows the input only in that node. The original input and other nodes' bindings remain unchanged. The reference checker validates declaration shape and does not verify runtime binding or filtering.

**Variable scope:**

| Rule | Description |
|------|-------------|
| **Scope: current node** | `->` variables are available only in subsequent steps of the current node |
| **Destroyed after node completes** | Step-level variables do not auto-propagate to the next node |
| **Cross-node transfer** | Use `output_mapping` (declarative) or `sys.state.set` (imperative) |

**`->` is optional.** Calls without return values (e.g., `sys.io.notify`, `sys.io.print`, `sys.assert`) do not need `->`. On success, `sys.io.confirm` with `options` returns the approved selection. A program can use `->` to bind that value (§6.2).

### 6.10 Parameter Syntax

System calls use Python-like function call syntax embedded in JSON string values:

| Type | Syntax | Example |
|------|--------|---------|
| String | Single or double quotes, with §6.11 string literal escapes | `sys.io.confirm('Confirm?')` |
| Number | Direct | `sys.run.timeout('cmd', 120)` |
| Boolean | `true` / `false` | `sys.state.set('done', true)` |
| Array | `['a', 'b']` | `sys.io.select('Pick', options=['a','b'])` |
| Object | `{key: 'val'}` | `sys.llm.json('Extract', schema={name: 'string'})` |
| Variable ref | Direct name | `sys.io.read(target_path)` |
| Named param | `key=value` | `sys.io.confirm('ok?', timeout=300)` |

Outer JSON and the inner string literal each decode their own escapes once. The same string-literal rule applies inside argument arrays and objects. The literal rule does not import the expression grammar into arguments. U+2028 and U+2029 inside a quoted argument remain string data.

For a clearly identified registered call, the gap between the closing parenthesis and `->` and the gap between `->` and the receiver may each contain only ASCII space or TAB (§4.2.2). Check each gap independently. If both gaps are invalid, report one `AISOP_E_SUBGRAPH_CALL_SYNTAX` error for that step and cause. Whole-step W padding and characters inside quoted arguments do not count as storage gaps.

A registered call is a step in system-call mode (§5.3) whose name, recognized under §6.1, is one of the 24 names listed there. A well-formed registered call consists of, after removal of whole-step W, that name, an adjacent `(`, an argument list closed by its matching outer `)`, and optionally `->` and one receiver under the gap rule above; the receiver runs from the first character after `->` that is neither W nor B to the end of the step. Brackets, commas and arrows inside quoted strings are string data. The following are static errors (`AISOP_E_SUBGRAPH_CALL_SYNTAX`): no `(` after the name (an invalid separator before `(` is reported under §6.1); an argument list that is not closed or whose brackets do not pair; text after the outer `)` other than this optional binding; `->` with no receiver; and a receiver that contains W, such as `-> result note`. These forms, §6.1 separator errors and invalid storage gaps count as one cause, so a step reports at most one such error. A registered call with a static error under §6.1 or this section is not dispatched and is not executed as a natural-language instruction. It produces no binding, execution does not continue past it, and `on_error` cannot downgrade the error (§4.4 rule 9). Unregistered names keep the rules of §6.1.

**Optional strict system-call profile.** An implementation MAY offer this profile. It applies only when explicitly enabled; otherwise acceptance follows the rules above. When it is enabled, a registered call with any of the following also has the static error above, still reported at most once per step:

1. A receiver that does not match `[A-Za-z_][A-Za-z0-9_]*`, such as `café`, `2result` or the member path `a.b`, or that is `null`, `true` or `false`.
2. U+2028 or U+2029 outside quoted strings anywhere in the argument list, including inside arrays and objects.
3. In the outermost argument list, a comma with nothing but optional ASCII space, TAB, CR or LF since `(` or the previous comma; or a checked slot that holds more than one unit or ends with `name=` and no value.
4. Two checked slots in one call that are each a single `name=value` unit with exactly the same name, compared case-sensitively, even when the values are equal.

A slot is the text of one outermost argument, delimited by the opening `(`, the commas of the outermost argument list and the matching outer `)`; ASCII space, TAB, CR or LF at the start or end of a slot is ignored. A unit is an identifier matching `[A-Za-z_][A-Za-z0-9_]*`, a JSON number token, a quoted string, an array, an object, or `name=` followed by one of the preceding forms, where `name` is such an identifier and ASCII space, TAB, CR or LF may surround `=`. Identifiers and numbers are read as maximal runs of ASCII letters, digits, `_`, `.`, `+` and `-`; a run that is neither one identifier nor one JSON number token is not a unit. Adjacent strings are separate units. A slot is checked when it consists only of units, optionally followed by one `name=` with no value, with nothing between them except optional ASCII space, TAB, CR or LF. Rules 3 and 4 do not apply to other slots, such as those containing `cfg.delay`, `delay + 1`, `timeout==1`, `=1`, `'x'=1`, `a=b=c` or `café=15`. The profile accepts an empty argument list and a comma after the last argument. Apart from rule 2 and the `timeout` check below, it does not check the contents of arrays and objects, argument types, values or call signatures.

As part of this profile, the following is also a static error (`AISOP_E_SYS_CONFIRM_TIMEOUT_VALUE`), reported at the step: a `sys.io.confirm` call that has no call-syntax error and exactly one slot that begins with the identifier `timeout` followed, after optional ASCII space, TAB, CR or LF, by `=`, when that slot is a single `name=` unit whose value is a quoted string, `true`, `false`, `null`, an array or an object, or a JSON number token (§6.11) whose value after binary64 parsing (§1) is not greater than 0 or exceeds 9007199254740991. It does not report an omitted `timeout`, a bare argument name (including `NaN`, `Infinity` and `True`), an argument written in another form such as `delay + 1`, `+5`, `.5` or `(5)`, or a `timeout` argument of any other call. A call-syntax error in the step, including a repeated `timeout=` under rule 4, is reported instead and suppresses this check. For such literals, this check applies the value domain that §6.2 requires at run time. Passing it does not establish runtime binding or timing.

### 6.11 Expression Engine

`sys.assert` and `sys.code.eval` share a deterministic expression engine. **Does not go through LLM.**

| Category | Operators |
|----------|-----------|
| Comparison | `==`, `!=`, `>`, `<`, `>=`, `<=` |
| Logic | `&&`, `\|\|`, `!` |
| Null check | `!= null`, `== null` |
| Member access | `.` (e.g., `result.exit_code`) |

The shared subset has the following grammar; precedence decreases from member paths and ! through comparison and && to ||. No source parentheses, arithmetic, calls, subscripts, assignment or chained comparisons are admitted.

~~~ebnf
expression := or_expr
or_expr := and_expr ("||" and_expr)*
and_expr := comparison ("&&" comparison)*
comparison := unary (("==" | "!=" | ">" | "<" | ">=" | "<=") unary)?
unary := "!" unary | atom
atom := NUMBER | STRING | true | false | null | path
path := IDENT ("." IDENT)*
IDENT := [A-Za-z_][A-Za-z0-9_]*
~~~

Outside STRING, W (§4.2.2) may surround an expression or separate adjacent tokens where the grammar allows it. W must not occur inside NUMBER, including between its leading `-` and digits, inside IDENT, inside any two-character operator (`==`, `!=`, `>=`, `<=`, `&&`, `||`), or anywhere within a path, including either side of `.`. Outside STRING, a character that is neither W nor admitted by the grammar, including B (§4.2.2), is SYNTAX.

NUMBER uses JSON number token syntax, followed by the finite absolute bound in §1; do not accept leading +, hex, underscores or incomplete fractions. Identifiers are ASCII; root null/true/false are whole-token literals and cannot be shadowed. Other names such as True, None and undefined are variables, not alternate literals; member names such as obj.true remain ordinary keys.

STRING uses matching single or double quotes, JSON escapes, and additionally \' in single-quoted strings. Inside an expression STRING, unescaped source characters U+0000–U+001F are invalid. Legally decoded control data can be compared. Reject lone source surrogate halves; valid pairs compare as their scalar character. Decode the enclosing JSON and expression string at their respective layers once, without case folding, Unicode normalization or an extra unescape pass.

Validate the complete grammar and source literals first, then evaluate left to right with short-circuit &&/||. Unreached variables and their payloads are not read. An omitted/null overall context means an empty object; other non-object roots are TYPE. This does not erase explicitly supplied parameter null (§6.9) or certify the unread context tree.

Read only an object's own data members. A missing root/member is UNDEFINED; a non-object member receiver is TYPE, including arrays and null. Do not read prototype members, array length or accessors. The input domain is JSON data views, not a sandbox for arbitrary proxies or host objects.

Values are null, boolean, number, string, array or object. !, &&, || and the final condition require boolean, without truthiness/coercion. Different JSON types compare unequal; same-type primitives compare by value. Containers may compare with null or a different type, but equality/inequality between two non-null arrays or between two non-null objects is TYPE, not deep or reference equality. Ordering is only between numbers.

The reference APIs return boolean on success and throw ValueError/Error on failure with stable code AISOP_E_EXPR_SYNTAX, AISOP_E_EXPR_UNDEFINED, AISOP_E_EXPR_TYPE or AISOP_E_EXPR_RANGE. Malformed source/escapes are SYNTAX; missing data is UNDEFINED; invalid read data, Unicode or operand types are TYPE; non-finite/out-of-bound numeric literals or read values are RANGE. Never return false to hide evaluation failure.

Only when actually executing sys.assert do its false result or these evaluator failures map to assertion_error, preserving the reason code where present. Do not remap confirmation/cancellation, IO/system faults, JSON loading or static-check failures into assertions. sys.code.eval fails with its evaluator reason instead of manufacturing assertion_error. Reference utilities evaluate the subset but do not implement either system-call dispatch or human gates.

### 6.12 Standard Error Types

The following standard errors can arise from system calls, subgraph calls and the execution phases of graph nodes or map iterators. The graph-node `on_error` rules are in §5.2.4. Other error types may be defined by the host or consumer protocol.

A standard error corresponds to an observable failure of the operation that produces it. An ordinary business result does not by itself throw an execution error. A determined violation of an explicit output contract is distinct from a returned business value. Keep the source of an observed timeout distinct when routing failures, and retain the existing node retry and propagation order.

Additional portable primitive result and failure contracts are specified individually when needed. They distinguish business results, output contract violations, transport failures and timeout sources under the existing retry, routing and propagation rules.

| Error Type | Trigger | Source |
|-----------|---------|--------|
| `confirm_rejected` | Human rejects confirmation | `sys.io.confirm` |
| `confirm_timeout` | Confirmation wait ended without a decision for one of the reasons in §6.2 | `sys.io.confirm` |
| `input_unavailable` | Input or selection wait failed as defined in §6.3 | `sys.io.input/select` |
| `assertion_error` | Assertion condition is false or its expression evaluation fails; preserve the reason | `sys.assert` |
| `command_error` | Command execution failure (non-zero exit, a failed background launch as specified in §6.4, or the signal-termination fallback in §6.8) | `sys.run` / `sys.run.timeout` (exit before deadline) / `sys.run.bg` (failed launch) / `sys.event.wait` (host’s matching `process_done` completion with a known non-zero final exit status or when the signal-termination fallback applies, §6.8) |
| `command_timeout` | Command execution timeout | `sys.run.timeout` |
| `io_error` | File operation failed. Use reason `not_found` for known missing target, `permission_denied` for known denial and `other` for other known failures. Omit the reason when unknown. | `sys.io.read/write` |
| `subgraph_not_found` | A valid call target cannot actually be located at runtime | Mermaid delegate, JSON delegate_to or whole RUN (including store) |
| `output_mapping_error` | Declared mapping lacks a unique explicit output, with reason `missing_output` or `ambiguous_output` | Graph-node or map-iterator output validation (§5.2.7) |
| `join_merge_conflict` | A top-level key conflicts during `merge`, or a business result to merge is not an object | Node join aggregation (§5.2.2) |

A map iterator's final item failure follows the enclosing map's `on_item_error` (§5.2.3). For an error routed by a graph node, including an unhandled error returned by a called graph, apply the first applicable rule below after any graph-node retries (§5.2.4 and §5.3).

```
Node or subgraph call throws an error (missing runtime target: subgraph_not_found)
  → on_error exact type match
  → on_error.default
  → current graph Mermaid -.-> or JSON error edge
  → unhandled child error returns unchanged to the parent call node
  → terminate only when outermost main has no handler
```
A failed call produces no return binding and does not resume the normal success path. Syntax errors, invalid local graph bodies and unreadable/unparseable targets are not all subgraph_not_found. Static ERRORs remain errors even with on_error. Handling does not imply rollback or automatic retry. An applicable `retry_policy` is scoped to the failed graph node (§5.3) or the current map item (§5.2.3).

A static ERROR remains an error whether or not the content containing it is loaded or reached (§2). Static ERRORs are judged under the mode in which the file is run (§4.4 rule 5): in a standalone file a missing target is a static ERROR, while for a program component whether a valid external target can be located is decided when it is called, and failure to locate it is `subgraph_not_found`. When it runs a program under this specification's rules, a conforming executor never uses content that static checking reports as an ERROR, or any part of a file whose input fails §1. Content is used as a whole in these units: in a file, everything except its graphs other than `main` and its individual function definitions, including its two-message structure, the `aisop` and `functions` objects themselves, its `system` metadata, top-level instruction and `main` graph, when execution first enters that file; another graph when execution enters it; and a function definition when execution first reaches a node that uses it (for a join, its first arrival) or when it is first dispatched by a `map` as its iterator. A function's target that is invalid only in one of the graphs using that function (§4.4 rule 9) is content of that graph. The resulting failure occurs no later than the first point at which execution would use such content. It may occur earlier: for content in the program file (the file whose `main` the top-level instruction enters), as early as before entering `main`; for content in a separate file used as a call target, not before a call enters that file. For content in the program file, the failure is outside the routing above: the run terminates as failed, with no standard error type and no return binding, and no `on_error` entry, error edge, retry or calling node handles it. For content in a separate file used as a call target, nothing in that file handles the failure; the call fails, produces no return binding, has an error type defined by the host or consumer protocol, and follows the routing above from the calling node. Effects already produced are not rolled back.

---

## 7. Variable Substitution

Only the documented placeholders below are substituted. params type declarations do not add $amount, {amount} or general input-string interpolation, and input data must not be spliced into instructions and reparsed:

| Variable | Replaced With |
|----------|---------------|
| `{system_prompt}` | System prompt configured by the runtime |
| `{user_input}` | User's message |

---

## 8. Control Flow Patterns

The table shows graph and function fragments. See §9 for a complete program.

| Pattern | Mermaid (§4.2) | JSON Flow (§4.3) | Functions (§5) / sys (§6) |
|---------|---------------|-----------------|----------------|
| Sequential | `A --> B` | `"next": ["B"]` | — |
| If/else | `A -->\|yes\| B`, `A -->\|no\| C` | `"branches": {"yes": "B", "no": "C"}` | — |
| Switch (N-way) | `A -->\|label\| B`, ... | `"branches": {"label": "B", ...}` | — |
| Parallel fork | `A --> B`, `A --> C` | `"next": ["B", "C"]` | — |
| Parallel join | `B --> D`, `C --> D` | Each of B and C has `"next": ["D"]`. D may include `"wait_for": ["B", "C"]`. | `"join": {"merge_strategy": "array"}` |
| Loop | Branch target → earlier node | Branch target → earlier node | — |
| Sub-task | `A[aisop.sub]` | `"delegate_to": "sub"` | — |
| Convergence | Multiple → same target | Multiple → same target | — |
| Error routing | `A -.-> E` | `"error": "E"` | `"on_error": {"command_timeout": "t"}` |
| Batch iterate | — | — | `"map": {"items_path": "state.items", "iterator": "process_item"}` |
| Retry | — | — | `"retry_policy": {"max_attempts": 3}` |
| Data isolation | — | — | `"context_filter": {"include": [...]}` |
| Step-level sub | — | — | step text: `RUN aisop.sub` |
| Agent dispatch | — | — | `"execute_mode": "agent"` |
| HITL confirmation | — | — | `sys.io.confirm('...')` (§6.2) |
| Runtime assertion | — | — | `sys.assert('...', '...')` (§6.5) |

---

## 9. Complete Example

For the billing branch, the host supplies `account_id` as a string in its explicit input object. The type declaration in `params` does not supply the value. The protected adjustment remains after the explicit confirmation step. The retry policy covers the entire billing node. Final failure routes to `escalate` through `on_error`. Each time the confirmation step is reached, it requires a new human response.

In this example, the bill, proposed adjustment, amount, and currency shown in `step3` are the scope of the same confirmation requested in `step4`. As described in [§6.2](#62-sysioconfirm--human-confirmation--inviolable), the host keeps a traceable link between what was presented and that decision. `step5` applies only the adjustment covered by that explicit approval. If relevant parameters change, the host presents the revised operation and its relevant parameters and obtains fresh explicit human approval before applying the adjustment.

```json
[
  {
    "role": "system",
    "content": {
      "protocol": "AISOP V1.0.0",
      "axiom_0": "Human_Sovereignty_and_Wellbeing",
      "id": "customer_support",
      "name": "Customer Support Bot",
      "version": "1.0.0",
      "summary": "Route customer inquiries to appropriate handlers",
      "flow_format": "hybrid",
      "loading_mode": "normal",
      "tools": [],
      "params": { "user_id": "string", "account_id": "string" },
      "system_prompt": "{system_prompt}"
    }
  },
  {
    "role": "user",
    "content": {
      "instruction": "RUN aisop.main",
      "user_input": "{user_input}",
      "aisop": {
        "main": "graph TD\n    greet[Greet] --> route{Route}\n    route -->|billing| billing[Billing]\n    route -->|technical| tech[aisop.tech_diagnose]\n    route -->|other| general[General]\n    billing --> end_node((End))\n    billing -.-> escalate[Escalate]\n    tech --> fork_check[Fork Check]\n    fork_check --> check_logs[Check Logs]\n    fork_check --> check_config[Check Config]\n    check_logs --> merge_results[Merge Results]\n    check_config --> merge_results\n    merge_results --> end_node\n    general --> end_node\n    escalate --> end_node\n    tech -.-> escalate",
        "tech_diagnose": "graph TD\n    gather_info[Gather Info] --> analyze[Analyze]\n    analyze --> diagnose_done((Done))",
        "extract_keywords": {
          "parse":        { "next": ["filter"] },
          "filter":       { "next": ["extract_done"] },
          "extract_done": {}
        }
      },
      "functions": {
        "greet":    { "step1": "Welcome the customer and identify their issue" },
        "route":    { "step1": "Classify the issue as billing, technical, or other" },
        "billing":  {
          "step1": "sys.assert('account_id != null', 'Account ID is required')",
          "step2": "Look up account details",
          "step3": "Before requesting confirmation, show the user the target bill, the specific proposed adjustment, the amount, and the currency",
          "step4": "sys.io.confirm('About to apply billing adjustment. Confirm?')",
          "step5": "After explicit approval, apply only the adjustment just shown to and approved by the user",
          "retry_policy": { "max_attempts": 2, "correction_prompt": "Retry the billing node using its declared steps." },
          "on_error": { "confirm_timeout": "escalate", "confirm_rejected": "escalate", "default": "escalate" },
          "constraints": "Account ID must be valid. Do not expose internal account numbers to user.",
          "execute_mode": "agent"
        },
        "tech":          { "step1": "Explicitly pass the permitted user_input to the tech_diagnose subgraph as user_input" },
        "gather_info":   {
          "step1": "Collect system details from user_input and explicitly pass that text to the extract_keywords subgraph as request_text",
          "step2": "RUN aisop.extract_keywords -> keywords",
          "step3": "Search the knowledge base using the node-local keywords and produce one evidence object as this node's output",
          "output_mapping": "gather_info_result"
        },
        "analyze":       {
          "step1": "Analyze gather_info_result using user_input and produce one diagnosis object as this node's output",
          "context_filter": { "include": ["gather_info_result", "user_input"] },
          "output_mapping": "diagnosis_result"
        },
        "diagnose_done": { "step1": "Return diagnosis_result as the tech_diagnose business completion output" },
        "fork_check":    { "step1": "Prepare parallel check tasks" },
        "check_logs":    { "step1": "Check system logs for errors and produce one result object for this branch" },
        "check_config":  { "step1": "Verify configuration settings and produce one result object for this branch" },
        "merge_results": {
          "step1": "Produce a final report from the array of check results returned by the join",
          "join": { "merge_strategy": "array", "timeout_seconds": 60 }
        },
        "parse": {
          "step1": "Extract candidate keywords from request_text and produce one list as this node's output",
          "output_mapping": "keyword_candidates"
        },
        "filter": {
          "step1": "Filter and rank keyword_candidates and produce one ordered list as this node's output",
          "output_mapping": "ranked_keywords"
        },
        "extract_done": { "step1": "Return the ordered ranked_keywords list as the extract_keywords business completion output" },
        "general":   { "step1": "Answer general inquiry" },
        "escalate":  { "step1": "Apologize for the issue", "step2": "Transfer to human agent" },
        "end_node":  { "step1": "Output final response to user" }
      }
    }
  }
]
```

The main flow as a Mermaid diagram:

```mermaid
graph TD
    greet[Greet] --> route{Route}
    route -->|billing| billing[Billing]
    route -->|technical| tech[aisop.tech_diagnose]
    route -->|other| general[General]
    billing --> end_node((End))
    billing -.-> escalate[Escalate]
    tech --> fork_check[Fork Check]
    fork_check --> check_logs[Check Logs]
    fork_check --> check_config[Check Config]
    check_logs --> merge_results[Merge Results]
    check_config --> merge_results
    merge_results --> end_node
    general --> end_node
    escalate --> end_node
    tech -.-> escalate
```

---

Align Axiom 0: Human Sovereignty and Wellbeing. Version: AISOP V1.0.0. www.aisop.dev
