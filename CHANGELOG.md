# Changelog

All notable changes to the AISP protocol are documented in this file. The documentation site has a short changelog entry point at [`docs/changelog.md`](docs/changelog.md), but this root file is authoritative.

This file follows [Keep a Changelog](https://keepachangelog.com/). Corrections and tightened rules are published as dated revisions of AISP V1.0.0. Only an incompatible contract format gets a new `profile`. Axiom 0 takes precedence over all versioning rules.

---

## V1.0.0 — Released 2026-12-17

AISP V1.0.0 was officially released on December 17, 2026. This release incorporates the revisions to the [first public specification](#v100--initial-specification-2026-06-19) published on June 19, 2026.

AISP V1.0.0 于 2026 年 12 月 17 日正式发布，包含自 2026 年 6 月 19 日首次公开规范以来的各项修订。

### Privacy checks / 隐私检查

- Excluded Claude history and archived Codex sessions from source packages and Creator drafts. The release check now distinguishes common Python environment lookups from literal secrets containing punctuation. Each wheel build uses a fresh directory.
- 源码包和 Creator 草稿检查补齐 Claude 历史及 Codex 归档会话过滤。发布预检区分常见 Python 环境变量读取和含标点的明文敏感值。每次构建 wheel 使用新目录。
- Restricted automatic license selection to `LICENSE` and `NOTICE`. Extended source, archive and site filters for local credentials and private output. CI repeats the source check after tests. Release checks withhold child output. Creator checks for private draft files and limits the environment passed to subprocesses.
- 限定自动收录的许可文件为 `LICENSE` 和 `NOTICE`。补充源码、归档和站点对本地凭据及私有输出的过滤。CI 在测试后复查源码，发布检查不公开子命令输出。Creator 检查草稿中的私密文件，限制传给子进程的环境变量。

### SoulRun setup and example alignment

- The three examples, the starter interface and both editions of Appendix G now show `soulrun>=1.0.4`. Install [SoulRun](https://pypi.org/project/soulrun/1.0.4/) in the host environment or use `python -m pip install ".[soulrun]"` from the repository root. Static tools still require only Python 3.11+.
- A new or explicitly refreshed default-managed policy requires an eligible stable release at least as recent as 1.0.4. If none is available, generation stops. Existing explicit requirements and other executors retain their settings. To adopt the example policy, back up the interface, regenerate it with `--executor-version-requirement ">=1.0.4"` and verify the command and policy together.
- Updated the Creator template, local reference tools and specification snapshots. The [first run guide](docs/guides/run-your-first-skill.md) explains how to verify the package and engine separately. Keep the original build and cache for unfinished runs. The AISP contract remains `aisp.skill.v1`.

### SoulRun 安装与示例对齐

- 三个随仓示例、入门接口和中英文附录 G 统一使用 `soulrun>=1.0.4`。在宿主环境中安装 [SoulRun](https://pypi.org/project/soulrun/1.0.4/)，或从仓库根目录运行 `python -m pip install ".[soulrun]"`。静态工具仍只需要 Python 3.11 或更高版本。
- 首次自动生成或显式刷新默认托管策略时，须有满足下限 1.0.4 的可用稳定版，否则停止生成。已有显式要求和其他执行器配置保持原样。要采用示例下限，请先备份接口，再用 `--executor-version-requirement ">=1.0.4"` 重新生成，核对命令与策略。
- 同步 Creator 模板、内置参考工具和规范快照。[首次运行指南](docs/guides/run-your-first-skill_CN.md)说明如何分别核对软件包与引擎。未完成的运行须保留原构建和缓存。AISP 合同继续使用 `aisp.skill.v1`。

### Documentation corrections / 文档校订

- Clarified JSON Flow entry order, discovery filters, EC8 release checks and the evidence needed to distinguish approval, execution and delivery. Corrected the stock example’s CSV instructions and explained how to preserve executor settings when regenerating an interface. Updated the Creator specification snapshot and resource digest.
- 补明 JSON Flow 入口顺序、发现过滤规则、EC8 发布检查，以及核实批准、执行和交付所需的不同证据。更正股票样例的 CSV 输入说明，补充重新生成接口时保留执行器配置的做法。同步更新 Creator 规范快照和资源摘要。

- Clarified how to check a package offline, convert a task, preserve an existing executor policy and distinguish runtime evidence from static checks. Updated the Creator resource digest after revising its Chinese guide. The protocol, business programs and generated interfaces are unchanged by these documentation corrections.
- 补充离线检查、任务转换和保留现有执行器版本策略的操作说明，区分静态检查与真实运行证据。修订 Creator 中文说明后同步更新资源摘要。本次文档校订未改变协议、业务程序或生成的兼容接口。

## V1.0.0 — Revised 2026-12-14

AISP keeps the `aisp.skill.v1` contract. Existing packages may need repairs or regenerated files. [ADR-007](adrs/adr-007-v1-conformance-and-migration.md) records the decision. Under [AISP governance](GOVERNANCE.md#decision-process), the core maintainers decide when to publish a revision.

### Package and executor checks

- Validate the original AISP entry first. Apply standalone AISOP checks to a temporary in-memory copy with only the instruction changed. Keep the original bytes and the canonical digest when comparing JSON flows.
- Reject local subgraph call cycles, invalid targets in nested map iterators and complete copies of the contract embedded in prompt text. Ordinary graph loops remain valid.
- Check the entry filename, conditional resources, script operands and literal paths using AISOP string rules. Checkers cannot resolve every computed path. Do not pass any part of an `execute_only` script to the model.
- Check the collection before regenerating its index. Report misnamed folders and missing entry files even when other skills pass. A missing parent README fails registration (EC1). A missing list script or index produces a warning. Standalone folders must use the complete skill id.
- Reject conflicting tool evidence even when the top-level declaration is absent. A capability claim cannot override observed advisory or unknown enforcement. R7 distinguishes missing coverage from an observed mode mismatch. A single branch may not cover every declared agent. The [portable cases](tests/conformance/README.md) test the checker with synthetic traces. Actual dispatch requires executor records.
- Check the source of third-party version policies and report third-party launchers. A refresh cannot silently lower a saved minimum. Authors can set a different requirement explicitly.

### Creator and distribution

- Carry the initial request, revisions and unresolved findings into each research attempt. Stop on unresolved conflicts. Validate refusal and timeout routes, even when an incorrect target exists. A revised draft needs fresh approval.
- Run the Creator's existing-interface check from the user's working folder. For script replay, supply a separate host-authorized empty directory with `--replay-workspace`. After each attempt, check both the replay copy and the original draft, including when a script times out or fails to start. Drafts without scripts need no replay directory.
- Check native validation results and reject evidence for undeclared scripts before replay. The [conversion guide](docs/guides/convert-a-skill.md) separates preview, save and delivery. Check the current request, content, target and replacement effect before asking to save. Test withdrawn consent separately from lost write permission. Exclusive creation requires host support.
- In the meeting minutes example, recheck approval, content and destination before a single write attempt. If the outcome is unknown, do not retry or read back. A confirmed write with insufficient readback evidence remains unverified.
- Treat evolution as high risk because approved replacements can remove listed files. Leave private history out of distributions. Rebuild older launchers in a private copy.
- Align the two specification editions, the Creator snapshot, the machine standards and the collection index example. The source distribution includes the reference tool guide and self-contained conformance suite.
- Filter local settings, run data and private paths from source and site builds. Scan source files before parsing JSON and report findings without echoing the input. Review files of 5 MiB or more separately.

### Compatibility and migration

| Effect | Example | What to do |
|---|---|---|
| Newly rejected | Extra whitespace in the AISP entry, a profile such as `aisp.skill.v2` or a declaration such as `string\|null` | Copy the exact §4.1 entry, declare `aisp.skill.v1` and use AISOP parameter types. Entry checks are on by default. |
| Newly rejected | `sys.io.confrim`, a missing subgraph, a red line bound to output, an always-true literal assertion or a proven unreachable step | Fix the AISOP error at its reported location. Bind a real check under §10 and verify its effect on the relevant path. |
| Newly rejected | Missing file, case or digest mismatch, duplicate normalized paths within or across scopes, or an invisible character such as U+200B | Check original bytes, rename conflicting files and update references and digests. Review text against §17. No automatic cleanup. |
| Newly rejected | Adjacent hyphens in a generated name, a prohibited phrase beyond the visible cut, or an installation command inconsistent with its frozen policy | Review the source name, full description and adapter configuration before regenerating (§20). |
| Newly rejected | A `tools` binding with `sys.run`, `sys.run.bg` or `sys.run.timeout` but no `shell` | Remove unnecessary calls. If truly needed, review and authorize `shell` with appropriate restrictions. Neither `filesystem` nor `code` covers these calls. Preserve the promised restriction. |
| Newly rejected | A launcher containing `@acme/cli`, a marked package such as `soulrun[extra]`, extra install options such as `--pre` or third-party `latest_stable` | Use the direct syntax and explicit third-party policy below. Keep valid argument quotes. |
| Newly rejected | A decoded number whose absolute value exceeds 2⁵³−1 (9007199254740991), including negatives, decimals and exponents | Stay within range. Use a string only if the field permits it and the recipient agrees on its meaning. |
| Accepted again | A legal JSON Flow end node without a function, a valid empty function table or a valid labelled Mermaid edge | Keep valid AISOP syntax. The checker adapts only the entry in a separate checking copy. |
| Advisory | A valid third-party launcher, incomplete reachability evidence or broad `shell` or `code` access under a `tools` binding | Check the executor, actual paths and permissions separately. |
| Advisory | Missing index metadata, often generated by an old `aisp_list.py` | `AISP_W_EC2_INDEX_DRIFT` alone leaves default validation successful. `--warnings-fail` changes the exit code to 1 and keeps the warning severity. The current script's separate `--check` fails on drift. |
| Regeneration required | An earlier `SKILL.md` bootstrap or index missing `mode` and `when_not_to_use` | Preserve the package, all five launch strings and the version policy. Rebuild the interface in a copy (§20 and Appendix G), restore reviewed settings and check it. Review and update a copied `aisp_list.py` first, then run `python -B aisp_list.py --json` and `python -B aisp_list.py --check` in the collection. |

**Launcher example (§20).** These are strings to check offline. Suppose the verified CLI for `@acme/cli` is installed as `acme`. Replace `npx @acme/cli --program "<the folder of this SKILL.md>/aisp.aisop.json"` with `acme --program "<the folder of this SKILL.md>/aisp.aisop.json"`. Use `acme --version` for the probe and freeze the verified requirement, for example `{"requirement":"==1.2.3","source":"explicit"}`. Check the install and help commands for the same executor. For the default SoulRun lower bound, `python -m pip install --upgrade "soulrun>=1.0.4"` retains its valid quotes.

Filter `internal_only` before exposing the index. Ordinary relative file output goes to the run workspace. Commands start in the user's working folder and have no file-read fallback. Use a readable declared resource or an authorized working-folder or absolute path. Never write to a declared resource through another name.

A rule bound to `aisop.main` guides the model. M4 checks only graph presence for that binding. Bind user protections to specific assertions or confirmations and verify their execution (R1–R2). R3 covers contract delivery to every working context through final composition. R8 distinguishes termination from delivery.

### Examples and Creator

- The three published-layout examples declare `>=1.0.4` explicitly for SoulRun. This example setting does not certify an executor. The explicit `>=1.0.0` test fixture exercises a different retained policy.
- **Stock analysis 2.0.0** replaces general ticker input with eight fictional EXMP closing prices. Feed the bundled CSV to `python scripts/indicators.py --sample` on standard input. The skill includes a terminology file and checks the scope and disclaimer. Requests outside the example receive a scope notice without analysis.
- **I Ching 1.0.1** looks up both keys in the complete 64-hexagram table, stops if a key or name is missing and checks the disclaimer after composing the reading. Use this example for the first run. The reading card and temporary note are offline exercises.
- Creator changes from 1.0.1 to 1.1.0. Review every file's SHA-256, including `SKILL.md` and `README.md`. Evolution starts from a copy of the original business files and preserves valid third-party settings. Revisions require the user's actual change request and share two retries with research. Recheck the approved files, destination and recovery plan before delivery.
- Creator inputs `intent`, `source_material`, `target_skill_path` and `output_path` are optional strings. Omit absent inputs. Explicit JSON `null` and wrong types fail before graph execution. An empty string grants no replacement authority.
- In `check_generated_candidate.py` replace `--output-path` with `--workspace` and supply the absolute staging parent of the candidate. The business input `output_path` remains separate. New delivery requires human approval and an unused destination. Evolution also needs a separate approval for the exact replacement and verified recoverable history. Neither approval authorizes publication.

Keep the prior package, index and matching tools together for rollback. If migration fails, leave the original in place. Do not mix old generated interfaces with new validation results.

### SoulRun 1.0.3 observations (historical)

These Windows observations apply to the tested paths only. A frozen version match alone cannot establish runtime conformance. The AISP obligations remain unchanged.

- **Scripted entry and context checks.** A malformed AISP entry fell back to ordinary execution (R4). Contracts over 4,096 bytes were passed by reference without a verified read. The contract was not shown again during final composition. Its continued availability was unverified (R3). Verify the original entry and actual contract delivery to each working context.
- **Scripted checks and input.** Assertions used reported values without cross-checking stored results. End-node steps could be skipped. Put critical checks in a work node before the terminal and verify actual output. One answer covered two questions in one function. A menu rejected typed input. Ask each question in its own function, never reuse an answer as approval and preserve a draft for restart with the requested change if input is unavailable.
- **Scripted file checks.** The skill directory, run workspace and user's working folder were not clearly identified. Tests found gaps in blocking writes to declared files, refusing parent segments and detecting missing or changed non-`read_only` resources. Resolve bases, verify permissions, files and digests before dispatch (§13).
- **Live client observations.** Final submission required 500 non-whitespace characters on the tested path. The reading card failed on both clients. Claude Code's direct submission returned `FINAL_ANSWER_REQUIRED` and Codex's partial report returned `REPORT_PART_INVALID`. A common cause is unverified. In separate guide runs each client's final node submitted the 1,085-byte text once, yet both saved and visible replies contained it twice. Check the delivered answer independently. Do not pad short answers.
- **Command inspection.** A matching installation launches directly with `soulrun`. The default installation command uses `python`. Failure on a `python3`-only system is inferred from the command and has not been tested there.

### 中文迁移说明

2026-12-14 修订保留 AISP V1.0.0 与 `aisp.skill.v1`。只有合同格式不兼容时才更换 `profile`。[ADR-007](adrs/adr-007-v1-conformance-and-migration.md) 记录本次决定。核心维护者决定规范变更、版本和发布时点。公理 0 优先。

- 先核对原始入口，再在内存副本上只替换入口句，运行独立 AISOP 检查。对照 JSON 流程时同时保留原始字节和规范化摘要。拒绝本地子图循环调用、嵌套 map 中的无效目标和嵌入提示词的完整合同副本。普通图内循环仍有效。
- 核对入口文件名、条件资源、脚本参数与字面路径。静态检查无法解析所有动态路径。`execute_only` 脚本的任何内容都不得作为模型输入。
- 独立技能的目录名须与技能 id 相同。注册时先核对集合再更新索引，报告目录改名和入口缺失。缺父目录 README 判为错误，缺列表脚本或索引分别警告。检查第三方启动器及其版本策略来源。刷新不能自动降低已保存的最低版本。
- 工具证据相互矛盾时检查失败。能力声明不能覆盖实际观察到的建议性约束或未知状态。R7 区分缺少记录与执行模式不符，单次运行可能无法覆盖全部代理节点。合成轨迹只能验证检查器，实际派发须有执行器记录。
- Creator 每次研究都接收原始需求、修改意见与待解决的问题。冲突未解决时停止。复核拒绝与超时分支，旧批准不能授权新稿。会议纪要仅预览或要求不保存时不请求写入。询问保存前重新核对意图、内容、目标与替换影响。撤回同意和失去写权限分别验证。
- 会议纪要在写前复核当次批准、内容和目标，只尝试写入一次。写入结果未知时不重试、不读回。已确认写入但读回证据不足时，核验结果仍为未证实。
- 演进可能删除已列明的文件，按高风险处理。发行包排除私有历史。源码包和站点分别过滤私有路径。解析 JSON 前先检查源文件，不回显输入，大小达到 5 MiB 的文件另行复核。

| 结果 | 旧包示例 | 迁移方法 |
|---|---|---|
| 拒绝 | 入口多余空白、错误的协议或合同版本、`string\|null` 等非法参数类型 | 按 §4.1 逐字核对原入口，使用 `aisp.skill.v1` 和 AISOP 参数类型。按 §4.3 仅在内存副本中替换指令做语言检查。 |
| 拒绝 | 拼错的系统调用、缺失子图、无效或确定不可达的绑定、恒真字面量断言 | 按诊断修正。主图绑定只检查图是否存在。保护用户的规则应绑到具体确认或断言步骤，并查实际执行记录。 |
| 拒绝 | 资源缺失、大小写或摘要不符、同一或不同作用域内规范化后重复的路径、U+200B 等禁用字符 | 核对原始字节，修正文件、引用及摘要。 |
| 拒绝 | 生成名称中出现相邻连字符、截断范围外的描述包含禁用词、安装命令与冻结的版本策略不符 | 先检查名称、完整描述和启动配置，再按 §20 重新生成入口。 |
| 拒绝 | 绑定 `tools` 时使用 `sys.run`、`sys.run.bg` 或 `sys.run.timeout` 却未列 `shell` | 移除不必要的调用。确有需要时先审查再授权并限制 `shell`。`filesystem` 和 `code` 均不能替代。保留对用户的限制承诺。 |
| 拒绝 | `@acme/cli`、`soulrun[extra]`、额外安装选项 `--pre`、第三方使用 `latest_stable` | 按 §20 改用直接命令并明确冻结版本，见下例。 |
| 拒绝 | 解码后绝对值大于 2⁵³−1（9007199254740991）的数，包括负数、小数和指数形式 | 使用范围内的数。只有字段允许且接收方认可字符串含义时才可改写成字符串。 |
| 恢复接受 | 合法的无函数结束节点、空函数表、带标签的 Mermaid 边 | 保持合法 AISOP 写法。 |
| 提醒 | 合法第三方启动器、无法确定可达性、工具绑定涉及宽泛权限 | 单独核验执行器行为、路径和权限。 |
| 提醒 | 旧索引缺少新字段 | 仅有 `AISP_W_EC2_INDEX_DRIFT` 时默认校验成功。`--warnings-fail` 令退出码为 1，严重度仍为警告。现行目录脚本的独立 `--check` 会失败。 |
| 需重建 | 旧版 `SKILL.md` 或缺少 `mode`、`when_not_to_use` 的索引 | 保全旧包、索引、工具、五个启动字符串和版本策略。在副本按 §20、附录 G 重建接口，恢复配置并复核。先检查并更新旧版 `aisp_list.py`，再在集合目录依次执行 `python -B aisp_list.py --json` 和 `python -B aisp_list.py --check`。对外展示前排除 `internal_only`。迁移失败时保留旧版。 |

以下启动字符串仅作离线格式核对。若已确认 `@acme/cli` 对应的本地程序为 `acme`，将 `npx @acme/cli --program "<the folder of this SKILL.md>/aisp.aisop.json"` 改为 `acme --program "<the folder of this SKILL.md>/aisp.aisop.json"`，探测命令用 `acme --version`，明确冻结已核实的版本要求，例如 `{"requirement":"==1.2.3","source":"explicit"}`。另核对安装和帮助命令。默认示例 `python -m pip install --upgrade "soulrun>=1.0.4"` 中的引号合法，须保留。

普通相对路径写入本次运行工作区。命令从用户工作目录启动，参数不套用文件读取回退。读取限可读声明资源或获准位置，写入用获准的用户工作目录路径或绝对路径，不能借别名写声明资源。

三个示例显式要求 SoulRun `>=1.0.4`，测试夹具保留 `>=1.0.0`。股票示例 2.0.0 不再接受任意股票代码，仅用虚构 EXMP 的八条收盘价，脚本用 `--sample` 从标准输入读取 CSV，超出范围时说明限制且不分析股票。易经示例 1.0.1 对照完整 64 卦表查询两键，缺键或缺卦名时停止，解读后检查声明。阅读卡供离线练习，首次运行用易经，转换示例在保存会议纪要前单独请求批准。

Creator 从 1.0.1 升至 1.1.0。`intent`、`source_material`、`target_skill_path`、`output_path` 均为可省略的字符串。缺值时省略，显式 `null` 或类型错误会在主图前失败，空串不授权替换。候选检查改用 `--workspace` 指向本轮草稿的绝对父目录，取代 `--output-path`，业务输入 `output_path` 仍保留。脚本回放还需用 `--replay-workspace` 指定宿主另行授权的私有空目录。无脚本时可省略。演进从原包业务文件副本开始，保留有效第三方设置。按用户实际意见修订，与研究共用两次重试。审阅每个文件的 SHA-256，含 `SKILL.md` 和 `README.md`。交付前复核文件和目标。新建交付须经批准且目标未占用。演进还要单独批准本次替换并先保全旧版，确认可恢复。两种批准均不含发布。

#### SoulRun 1.0.3 的已测限制（历史记录）

下述观察限于已测 Windows 路径。满足版本要求不能证明运行合规，AISP 的要求不变。

- **固定脚本检查入口和上下文。** 错误入口曾降级为普通程序（R4）。超过 4,096 字节的合同只交引用，未核实是否读完。编写最终答复时未见再次呈现合同，无法确认合同是否仍可用（R3）。应核对原始入口和每个工作上下文实际收到的合同。
- **固定脚本检查断言和输入。** 断言采用模型自报值，未与存储结果交叉核对。终点步骤可能跳过。关键检查放在终点前的工作节点，并独立核验实际输出。同一函数的两问曾共用一次回答，菜单曾拒绝自由输入。逐问分函数，先前答复不能代批。无法输入时保全草稿，说明如何带修改意见重新开始。
- **固定脚本检查文件。** 技能目录、临时工作区和用户工作目录未清晰告知。声明文件写保护、含父目录段的路径拒绝、非 `read_only` 资源缺失或摘要变化的检查均有缺口。派发前核对基准目录、权限、文件和摘要（§13）。
- **真实客户端。** 所测最终提交要求至少 500 个非空白字符。阅读卡在 Claude Code 直接提交时收到 `FINAL_ANSWER_REQUIRED`，在 Codex 部分报告提交时收到 `REPORT_PART_INVALID`，不能据此认定原因相同。另两场导览中，两端最终节点各提交一次 1,085 字节原文，最终保存和用户可见答复却均含两份原文。独立核验交付结果，不要填充短答。
- **命令推断。** 已安装且版本匹配时直接用 `soulrun` 启动。默认安装命令需要 `python`，仅有 `python3` 的环境可能失败，尚未在这类环境实测。

## V1.0.0 — 2026-11-14 revision

### Changes

- Tighten the fixed executor bootstrap: when execution is unavailable, do not provide substitute results, analysis or advice, even partly. Write the user-message file inside the working folder. After failed installation or upgrade, recheck the configured executor and report truthfully whether the old installation is still available; a successful version probe alone is not a full health check.
- Accept only the current generated SKILL.md interface. Remove the three old-interface recognition/migration paths and stop emitting AISP_E_M7_SKILL_MD_LEGACY; old or edited interfaces fail without changes to their files. Valid current launch strings and frozen version policies remain configurable and preserved.
- Clarify specification §17 and security SE8: runtime self-use files are executor cache, not formal content; by default use the executor's per-run cache area rather than the skill package, with a user-selected location allowed. Skill and user decide formal output locations. Numbered run folders, _work/, shared AISP/AIAP cache and retention describe the default SoulRun adapter only.
- Require in specification §20 and the core standard that an executor not satisfying executor_version_policy MUST NOT execute the skill in any environment, sandboxed or not, even if an older installed version still works. SoulRun remains a replaceable default, not a protocol dependency.
- Clarify specification boundaries: §1.1 limits `aisp.proto` to its service transport objects and API signatures, while native JSON formats follow the Markdown specification and applicable JSON Schemas; §8 marks its field notation as non-JSON; §20 describes the SKILL.md description as a lossy discovery summary; §20.2 documents the existing reference hash serialization and the top-level manifest fields left out of package_sha256; §25 states that the reference trace checker checks claim shape and consistency, not event authenticity. No rule IDs, schemas, hash algorithm or proto definitions change. Contributor guidance now uses proposal issues with maintainer-applied labels; snapshot-release guidance now prohibits re-initializing the repository or force-pushing rewritten history.
- Update the native Creator's prescribed program sentence, template, embedded references and generated README. Content is updated while its package version remains 1.0.1; protocol/tools remain 1.0.0. No runtime, engine, schema or external-repository copy is updated by this revision.

### Migration

1. Any SKILL.md not matching the current generated interface fails checks and is not migrated by --print or --write; the existing file stays unchanged. Back it up and record all five launch strings and executor_version_policy before deleting it, especially when another executor is configured.
2. Delete the backed-up interface deliberately, regenerate it with the current tool, restore non-default launch strings and version policy, and recheck. Use an explicit --executor-version-requirement when preserving an author-specified constraint; do not silently replace it with a newly resolved default. First generation of the default adapter resolves and freezes the latest stable SoulRun release, while checks and ordinary valid regeneration stay offline.
3. Complete intended program/resource/snapshot changes and manifests before regenerating README.md, then run the interface, README, core, bridge and applicable index checks. Preserve failure records and review warnings; matching generated files, manifests or trace fixtures do not provide independent trust or runtime certification.

### Known Limitations

- The former lack of a user-message-file location rule is addressed by the bootstrap's working-folder constraint. The boundary is the task's chosen working folder: an isolated project under system Temp is allowed, but writing elsewhere outside that working folder is not. This instruction is not a new runtime path-enforcement check.
- The interface name intentionally differs from the _aisp directory name: Agent Skills expects a matching name, while AISP requires the directory suffix and derives a hyphenated name without underscores. The tested Claude Code and Codex hosts loaded this layout; that does not establish support on every host.
- In sandboxed hosts, an executor upgrade can be denied and pip can leave the previous installation partly uninstalled or unusable, as observed with Windows Codex. Upgrade outside the sandbox when needed. The bootstrap rechecks and reports the old version's availability, but never executes this skill with an executor outside the frozen constraint, in any environment; it does not repair a damaged installation.
- Format, version reports, generated markers, hashes and trace fixtures are not executor certification, safety, external trust or proof of completed execution. Hosts must not bypass the executor; installation consent remains a host responsibility before an executor exists. The default runtime scope supports one active session, including waits.
- In the tested Windows Codex sandbox, access to a newly created SoulRun runtime directory remains an executor/environment limitation. The documented 1.0.x workaround pre-creates an empty run directory. A successful run using that workaround does not establish that the default directory path works without it.
- Existing real-host evidence is scoped to the tested yijing package, hosts, versions and scenarios. Delegated installation consent is not user-per-gate participation, and a stand-in executor tests routing rather than actual skill execution. Other examples, sub-agent dispatch and untested scenarios are not certified by those runs. The yijing example's partial reference data and brief interpretation guide do not establish complete or authoritative source coverage.
- Copies of these examples and reference tools in other AIXP repositories are updated separately; until updated they may fail the current M7 check.
- Local validation, archive filtering and CI configuration are bounded checks. No hosted Actions success, complete runtime conformance, or cross-repository release qualification is implied.

### Reference Tool Content Digests

These SHA-256 values identify the reference tools in this revision, not a release signature or external trust proof. Only tools/aisp_skill_md.py changed among these tools; the older revision's table below is preserved unchanged.

| Tool | SHA-256 |
|---|---|
| `tools/aisp_skill_md.py` | `defc7da507bf607ae0f9ebc0fb608602fc42a2458b18f2555292ec6a94f724ff` |
| `tools/aisp_validate.py` | `4b783569076ed9c6f8c299fe4b1a2a7dd8d849069eb0b25c493364c0138a7eb8` |
| `tools/aisp_validate_agent_skill_bridge.py` | `c590b57bce975741fbf740889594feba53d34f95122dd301f91751a4dfa246d0` |
| `tools/aisp_readme.py` | `78d11506c7c2f4c216ab16e1c7e09e6472ddf760a664c11e93e79dfb56b63254` |
| `tools/aisp_hash.py` | `ba7f81e74a4801d765e31bdda694c8a45044d4a64ae047e4a56e5e2c99c17a2d` |
| `tools/aisp_check_runtime_trace.py` | `bc345527d264136fcbb3764e584e296116b1601cec044321a13f7f9fc2b2ad01` |
| `tools/check_doc_sync.py` | `640ff82017fea3f52dc7e377718edb7cf096e35e45453b861bfb104d06118a69` |
| `tools/check_markdown_links.py` | `353c3b214c4cb3c2b703b9b4822867621a42dd035a3924bca0f65036a6aa4aee` |

---

## V1.0.0 — 2026-11-13 revision

### Changes

- Require a generated same-folder SKILL.md compatibility interface (M7), including for runtime-native packages. The fixed bootstrap delegates business execution to a conforming AISP/AISOP executor; SoulRun is the replaceable default, not a protocol dependency. Missing, legacy, malformed or drifted interfaces fail conformance. This tightens earlier V1.0.0 behavior; old and new interfaces are not equivalent.
- Add a frozen executor version policy supporting stable numeric >=X.Y.Z floors and ==X.Y.Z pins. Compatible installations run without an installation question; proven absence or mismatch requires consent, installation and a successful recheck. Probe errors stop. Existing explicit constraints take precedence, and ordinary regeneration/checking preserves the frozen policy without querying latest.
- Reject non-program JSON values such as null instead of reporting a successful empty result. Tighten ambiguous JSON, field types, mechanism references, resource confinement and mode matching, discovery/index handling, and bounded runtime-evidence shape/consistency checks. Preserve conditional tool-enforcement warnings; checks do not independently authenticate runtime events or provenance.
- Registry manifest 1.1 adds canonical full-program program_sha256 and binds it into package_sha256, covering business-function edits that legacy 1.0 hashes did not bind. Legacy manifests remain readable. Neither version covers every archive file or automatically authenticates the SKILL.md executor configuration.
- Make generated-file writes individually atomic, reject unsafe output aliases/links, and report partial batch failures honestly. Update the examples to supported assertion expressions and align documentation and embedded references. The yijing and stock examples now require exact disclaimer wording; their package versions remain 1.0.0. The native Creator example is 1.0.1; protocol/tools remain 1.0.0 and no runtime or engine is upgraded by these changes.
- Keep installed reference tools standard-library-only. Packaging uses the declared build-only setuptools floor; source-archive filtering and wheel/sdist regressions cover selected stale-list/private-file cases. These are bounded safeguards, not complete secret detection. This release does not publish aisp-protocol-tools to PyPI.

### Migration

1. Back up the program, resources and existing interface. Inspect SKILL.md before migration. Preview recognized generated legacy interfaces with --print and explicitly migrate with --write or --write-all; do not treat every failed check as a recognized legacy file.
2. Preserve valid launch commands and stored version policies. First generation or a recognized policy-free default migration resolves the official latest stable SoulRun release into a concrete lower bound; an explicit --executor-version-requirement takes precedence. Other executors require their own explicit constraint. Failed resolution stops without a stored/default fallback. Checks never resolve or migrate.
3. Damaged JSON/configuration, unknown handwritten content and fixed-body drift require explicit review, not silent defaults or automatic deletion. Only after confirming a stale old generated projection has no handwritten content or configuration to preserve may its backed-up SKILL.md be removed and regenerated as first generation.
4. Complete program/resource/snapshot changes and manifests, then regenerate README.md and SKILL.md. Run interface, core, bridge, README and applicable index checks. Regenerate registry evidence as manifest 1.1; old package hashes are not interchangeable with the new domain. Preserve historical failure records and review warnings rather than presenting them as independent trust or publication approval.

### Known Limitations

- Format, version reports, generated markers, hashes and trace fixtures are not executor certification, safety, external trust or proof of completed execution. Hosts must not bypass the executor; installation consent remains a host responsibility before an executor exists. The default runtime scope supports one active session, including waits.
- The SKILL.md launch-command placeholder does not specify where the user-message file must be created. A host may write it outside the project. Use an appropriately private working location and review permissions and disposable inputs; this release does not add a message-file location rule or change the template.
- In the tested Windows Codex sandbox, access to a newly created SoulRun runtime directory remains an executor/environment limitation. The documented 1.0.x workaround pre-creates an empty run directory. A successful run using that workaround does not establish that the default directory path works without it.
- Existing real-host evidence is scoped to the tested yijing package, hosts, versions and scenarios. Delegated installation consent is not user-per-gate participation, and a stand-in executor tests routing rather than actual skill execution. Other examples, sub-agent dispatch and untested scenarios are not certified by those runs. The yijing example's partial reference data and brief interpretation guide do not establish complete or authoritative source coverage.
- Copies of these examples and reference tools in other AIXP repositories are updated separately; until updated they may fail the current M7 check.
- Local validation, archive filtering and CI configuration are bounded checks. No hosted Actions success, complete runtime conformance, or cross-repository release qualification is implied.

### Reference Tool Content Digests

These SHA-256 values identify the reference tools in this revision, not a release signature or external trust proof.

| Tool | SHA-256 |
|---|---|
| `tools/aisp_skill_md.py` | `e08af2119133d9a24e141032a15ede041146e3ed2549100931665dfaf1a496f6` |
| `tools/aisp_validate.py` | `4b783569076ed9c6f8c299fe4b1a2a7dd8d849069eb0b25c493364c0138a7eb8` |
| `tools/aisp_validate_agent_skill_bridge.py` | `c590b57bce975741fbf740889594feba53d34f95122dd301f91751a4dfa246d0` |
| `tools/aisp_readme.py` | `78d11506c7c2f4c216ab16e1c7e09e6472ddf760a664c11e93e79dfb56b63254` |
| `tools/aisp_hash.py` | `ba7f81e74a4801d765e31bdda694c8a45044d4a64ae047e4a56e5e2c99c17a2d` |
| `tools/aisp_check_runtime_trace.py` | `bc345527d264136fcbb3764e584e296116b1601cec044321a13f7f9fc2b2ad01` |
| `tools/check_doc_sync.py` | `640ff82017fea3f52dc7e377718edb7cf096e35e45453b861bfb104d06118a69` |
| `tools/check_markdown_links.py` | `353c3b214c4cb3c2b703b9b4822867621a42dd035a3924bca0f65036a6aa4aee` |

---

## V1.0.0 — Initial Specification 2026-06-19

The first public specification of AISP V1.0.0 defined how to package an AISOP program as a skill that hosts can discover, invoke, govern and distribute. AISP builds solely on AISOP and defines its own tool-independent lifecycle for generating, evolving and distributing skills. This specification superseded the exploratory documents `00`–`12`.

### Added — Core Specification

- **`AISP_Protocol.md` / `AISP_Protocol_cn.md`** — the full skill-package specification: folder-per-skill structure, the `_aisp` suffix, the two tiers (Tier A execution / Tier S contract), the `aisp_contract` schema, `invocation` / `non_negotiable` / `discovery` / `risk_level` / `resources`, the `enforced_by` grammar, discovery and progressive disclosure, the security/trust model, naming, versioning, the default-but-core-optional same-folder `SKILL.md` sidecar bridge, and the AISP-native, tool-agnostic lifecycle.
- **`## 0. Axiom`** — a dedicated Axiom 0 (Human Sovereignty and Wellbeing) foundation: the four irrevocable premises, immutability, the `sys.io.confirm` / SE7 execution-layer guarantee, and cross-links (mirrors AISOP's `## 0. Axiom`).
- **`aisp_contract` as a real object in the USER message** (no JSON-in-string), alongside `instruction` / `user_input` / `aisop` / `functions`. The `instruction` is the strong directive `"STRICTLY OBEY aisp_contract; its non_negotiable rules are inviolable; then RUN aisop.main"`.
- **`protocol` field literal `"AISP V1.0.0"`** declaring AISP authorship; the structural base remains an AISOP V1.0.0 program (relies on AISOP's open-world validation — tolerates extra keys; does not gate on the `protocol` value).
- **`license` field** in `system.content` (default `Apache-2.0`, SHOULD).
- **`enforced_by` grammar** — `<node>.<step>:<mechanism>` | `aisop.main` | `tools`. The declaration ↔ enforcement binding (policy-as-code) is AISP's core differentiator from prose Agent Skills.
- **Discovery toolkit** — `aisp/README.md` (MUST), generated per-skill `README.md` (SHOULD; strict/release gate), `aisp_list.py` (zero-dependency reference), and `aisp_list.json` (index).
- **Conformance standards** — `AISP_Standard.core` (M1–M6 skill / R1–R7 runtime), `AISP_Standard.security` (SE1–SE8 / ST1–ST6), `AISP_Standard.ecosystem` (EC1–EC8).
- **Reference tools** — `aisp_validate.py`, `aisp_check_runtime_trace.py`, `aisp_hash.py`, `aisp_readme.py`, `aisp_skill_md.py`, `aisp_validate_agent_skill_bridge.py`, `check_doc_sync.py`, and `check_markdown_links.py`.
- **Release evidence matrix** — a publication checklist separating static package evidence, derived projection evidence, runtime trace evidence, integrity evidence, repository hygiene, expected warnings, and trust boundaries.
- **`aisp.proto`** — proto3 schemas for skill discovery and conformance services.
- **`schemas/aisp-contract-v1.schema.json`** — JSON Schema (draft 2020-12) for `aisp_contract`: required `profile` / `invocation` / `non_negotiable`; `profile` `aisp.skill.` prefix; `enforced_by` grammar; `risk_level` / resource `mode` / `scope` enums; optional resource `sha256`.
- **ADR-001 … ADR-006** — key decisions: skill-package layer on AISOP (independent of any sibling protocol), `aisp_contract` in the user message, `_aisp` suffix & folder-per-skill, `enforced_by` policy-as-code, complementary to Agent Skills, and **ADR-006 Axiom 0 immutability** (as the sibling AIAP protocol's ADR-003 also does).
- **Examples** — native `examples/aisp/`: `yijing_aisp`, `stock_analysis_aisp`, and `aisp_creator_evolution_aisp`, each with a default same-folder Agent Skills `SKILL.md` sidecar while keeping core AISP conformance independent of it.

### Added — Normative Boundary Clauses

- **Platform policy precedence** — an `aisp_contract` is authoritative only within the AISP execution context; it does NOT override platform system / developer / safety / legal / policy instructions. The strong `instruction` never licenses bypassing platform or safety policy (spec §8.1).
- **`system_prompt` conflict rule** — MAY be empty; if non-empty MUST NOT conflict with `aisp_contract` / `aisop.main` / `functions`; the contract MUST NOT be duplicated into it (spec §8.2).
- **Tool enforcement hard vs advisory (R6)** — a runtime SHOULD declare whether tool enforcement is hard or advisory; if advisory, `enforced_by: tools` is not a hard guarantee.
- **`execute_mode` dispatch fidelity (R7)** — a runtime MUST honor each node's `execute_mode` (an inherited AISOP node field, AISOP §5.2.8): `agent` nodes MUST run in an independent sub-agent (never collapsed inline); `inline` / unset is the default. Documented in the field reference and §15; the `stock_analysis_aisp` `analyze` node demonstrates it. `execute_mode` is a dispatch attribute, not an `enforced_by` mechanism, and stays in `functions` (Tier A), not the contract.
- **Open-world AISOP compatibility** — closed-world validators that reject unknown keys or require `protocol == "AISOP V1.0.0"` are NOT AISP-compatible (spec §4.3).
- **AISOP / AISP division-of-labor + slogan** — "AISP defines the package. AISOP executes it."
- **`risk_level` semantic definitions** — low / medium / high / critical; routing/governance metadata, not a hard enforcement mechanism.
- **`aisp_list.py` security clause** — zero-dependency, human-auditable, no network / no third-party imports / no skill-script execution / writes only `aisp_list.json` / reads only within `aisp/`.
- **Read-only during execution (SE8)** — a runtime SHOULD treat skill packages as read-only during normal execution; modifications happen only through a deliberate evolution/edit step.
- **`SKILL.md` sidecar generation and validation** — `aisp_skill_md.py` generates/checks the deterministic same-folder sidecar projection; a generated sidecar declares its provenance (`metadata.generated_from_aisp`, `aisp_program`, `protocol`, `bridge_mode`) and is validated as a thin projection with a confined same-folder path to the native AISP program.
- **Resource `sha256` (optional)** — resource entries SHOULD include `sha256` when distributed through a registry (supply-chain integrity).

### Security

- `resources[].path` MUST be relative, confined to the skill folder or `_shared/`, with no `../` escape (M5 / SE1).
- A skill MUST NOT self-declare trust (`trusted` / `verified` / `safe`) — trust is judged by the consumer / registry / scanner (M6 / SE6).
- Every `non_negotiable.enforced_by` MUST point to a mechanism that actually exists in the skill (M4).
- `sys.io.confirm` is forced-blocking and cannot be bypassed (Axiom 0 invariant, SE7, inherited from AISOP).

### Honest Boundary

- Native-only skills require an AISP/AISOP runtime to run; the default same-folder `SKILL.md` sidecar bridge mitigates this for Agent Skills platforms, but remains core-optional.
- AISP depends on AISOP's open-world validation (extra keys tolerated; `protocol` value not gated). Closed-world validators that reject unknown keys, or that hard-check `protocol == "AISOP V1.0.0"`, will reject AISP files. This is a declared dependency, not a defect.

---

Align Axiom 0: Human Sovereignty and Wellbeing. AISP — AI Skill Protocol V1.0.0. www.aisp.dev
