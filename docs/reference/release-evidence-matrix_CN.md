# 发布证据矩阵

[English](release-evidence-matrix.md)

> AISP 仓库和技能包的发布检查清单。本页把每个发布门证明什么、不能证明什么分开说明。

发布门故意分层。静态校验、生成文档检查、runtime trace 检查、clean-tree 检查是不同类型的证据。仓库检查通过是发布的必要条件，不是充分条件：适用的真实宿主/运行时验收、已知限制审查及明确发布授权仍须分别满足。它们均不能让未签名来源的技能包自动可信。

### 随仓示例的执行器证据

离线检查逐项核对安装命令与显式版本要求 `soulrun>=1.0.4`。做运行验收时，另记宿主实际使用的软件包版本、引擎版本和构建标识。将 `soulrun --verify-engine` 的本地一致性结果与制品 SHA-256 分开记录。确认是否通过、写入次数及读回归属都需要独立证据。见[首次运行](../guides/run-your-first-skill_CN.md)。

---

## 读者路径

| 读者 | 起点 | 后续阅读 |
|------|------|----------|
| 技能作者 | [`docs/guides/first-aisp-skill_CN.md`](../guides/first-aisp-skill_CN.md) | [`docs/guides/conformance-walkthrough_CN.md`](../guides/conformance-walkthrough_CN.md), [`docs/reference/generated-readme.md`](generated-readme.md) |
| Runtime 实现者 | [`docs/reference/registry-runtime-artifacts.md`](registry-runtime-artifacts.md) | [`docs/reference/validator-coverage.md`](validator-coverage.md), [`specification/AISP_Protocol_cn.md`](https://github.com/AIXP-Labs/AISP/blob/main/specification/AISP_Protocol_cn.md) |
| 发布审查者 | 本页 | [`docs/reference/validator-coverage.md`](validator-coverage.md), [`docs/topics/security-model.md`](../topics/security-model.md) |
| Registry 维护者 | [`docs/reference/registry-runtime-artifacts.md`](registry-runtime-artifacts.md) | [`docs/reference/threat-taxonomy.md`](threat-taxonomy.md), [`docs/topics/discovery-and-registry.md`](../topics/discovery-and-registry.md) |

---

## 证据层级

| 证据层级 | 由谁产生 | 适合证明 | 不适合证明 |
|----------|----------|----------|------------|
| 静态包证据 | `aisp_validate.py`、schemas、index checks | 文件夹形状、合同形状、绑定、资源路径、静态安全规则 | runtime 行为 |
| 派生接口证据 | `aisp_readme.py`、`aisp_skill_md.py`、bridge validator | README 派生；SKILL.md 与业务程序、五项启动字符串及冻结版本策略、生成器修订一致 | 执行器认证、安全、信任或平台执行 |
| Runtime trace 证据 | `aisp_check_runtime_trace.py`、`--runtime-trace` | 核对所提供 trace 中部分 R 系列事件声明 | 独立证明事件真实发生，或 trace source 本身可信 |
| 完整性证据 | `aisp_hash.py`、清单 | 比对规范化后的程序数据和声明资源的摘要 | 证明程序原始字节、JSON Flow 节点顺序、背书、安全性或来源 |
| 仓库卫生证据 | 文档检查、测试、clean-tree 检查 | 文档、链接、测试和已提交产物一致 | 外部信任或 runtime 行为 |

---

## 发布门

在仓库根目录运行：

```powershell
powershell -ExecutionPolicy Bypass -File scripts\release_check.ps1
```

使用 `-IncludePytest` 可额外运行 pytest（须另行安装 pytest，`[dev]` 元数据仅声明
jsonschema）。`-RequireClean` 增加最终工作树检查。即使不加该参数，完整封装也会运行
`git diff --check`。禁止 Git 时只运行获准的非 Git 检查，注明未运行完整发布门。
`-PrivacyOnly` 模式不调用 Git，也不运行测试。

下表归纳共享命令。CI 和本地封装在解析 JSON 前执行同一项源码隐私预检。
可单独运行 `pwsh -NoProfile -File scripts/release_check.ps1 -PrivacyOnly`。
两者都在测试和生成步骤后复查，覆盖被忽略的输出。子命令输出不公开。
若有失败，私下重跑相应步骤。CI 检查提交中的空白，完整封装检查工作区差异。

预检跳过仓库根目录的 Git 元数据，检查选定的名称、用户目录路径、私钥标记、
含凭据的 HTTP(S) 网址、常见令牌和密码特征，以及生成残留。
报错只说明类别，不回显输入。遇到链接、不可读文件、二进制迹象或大小达到 5 MiB 的文件
会停止检查。可读空文件可通过内容检查。不按个人用户名设拒绝列表。预检无法识别所有敏感内容。

被忽略的运行/进化缓存仍会使残留门失败。忽略规则不会清理已跟踪文件、历史或
分发归档；分享前须另行检查实际 wheel/sdist 内容和脱敏证据。凭据轮换及任何
历史清理均须另行授权维护。

归档回归核对两种包只将 `LICENSE` 和 `NOTICE` 声明为许可文件。测试放入名称
近似的合成备份，检查构建工具会不会在常规源码过滤后又将备份自动加入。
这项回归需要已声明的构建后端，覆盖旧 `*.egg-info/SOURCES.txt` 和真实 wheel/sdist
内容。`MANIFEST.in` 排除选定私密模式；仅关闭 wheel 包数据并不能过滤 sdist。
每个构建入口的实际输入均与重新注入的旧清单比较。两种格式均拒绝选定私密样本；
公开数据对照文件保留在 sdist 中，不进入仅分发工具的 wheel。必要模块和许可证
文件则在两种格式中与源码逐字节比较；公开数据对照也须保留预期字节。wheel 按
路径和内容双重排除公开对照。近似目录名和名为 `build`／`dist` 的普通文件仍保留；
真正匹配裁剪规则的目录仍排除，公开源码应放在这些目录之外。对照不保证全仓打包。
CI 安装所需后端并设置 `AISP_REQUIRE_ARCHIVE_TEST=1`，不允许因后端问题跳过。
本机未启用该配置且后端缺失或过旧时，此项测试跳过，不形成归档已验证的证据。
本地发布封装同样要求实际执行归档测试，结束时恢复调用方原配置；它不会安装依赖，
须事先准备合格的构建后端。
有 PowerShell 时，回归使用子进程内的 `python` 替身产生受控原生退出码 `0`、
`1`（常见单测失败）和 `7`（额外非零对照），验证
提取出的真实单测门。标签和清理路径按 AST 字面值读取，允许普通引号变化；
替身逐项核对固定命令的参数数量、顺序和值，不比较拼接字符串，也不是通用
Shell 等价性检查器。标签／获准路径采用忽略大小写的序数比较；命令参数必须是
标量字符串，采用区分大小写的序数比较。数组和对象参数形式不在这一固定命令
测试配置支持范围内，并非 AISP 禁止；测试不模拟原生命令的参数数组展开。
配置设置／清理取自原脚本并保留源码顺序；不同初值可检出
环境变量交叉恢复。恢复后的环境值也采用序数比较；合法原始 Unicode 值须原样
保留，不做清洗或归一化。两个设置均包含混合大小写的 NFC／NFD 原值及零宽字符
对照。缺失与空值按宿主实际可观察表示核验。
不递归运行单测发现，也不执行含 Git 的完整发布封装；
这一有界回归不等于完整发布验收。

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
git diff --check
git diff --exit-code
git diff --cached --exit-code
git status --porcelain=v1 --untracked-files=all
python -B -m unittest discover -s tests
```

`git diff --exit-code` 检查未暂存修改。另用 `git diff --cached --exit-code` 检查已暂存修改。最终检查要求 `git status --porcelain=v1 --untracked-files=all` 无输出，同时覆盖未跟踪文件。

只有明确更新派生产物时才运行写入命令：

```bash
python -B examples/aisp/aisp_list.py --json
python -B tools/aisp_readme.py examples/aisp/yijing_aisp --write
python -B tools/aisp_skill_md.py examples/aisp/yijing_aisp --write
```

---

## 命令矩阵

| 命令 | 产生的证据 | 预期发布结果 |
|------|------------|--------------|
| `powershell -ExecutionPolicy Bypass -File scripts\release_check.ps1` | 本地发布门封装，并额外执行残留、私密路径、禁用 AIAP 结构扫描 | 所有内置检查通过时 PASS；`-RequireClean` 仅在有意改动已提交后使用。 |
| `python -B tools/aisp_validate.py examples/aisp` | 所有示例的静态 M/SE/EC 包校验 | PASS，股票与 Creator 示例合计四条警告。详见下方的警告处理说明。 |
| `python -B tools/aisp_validate.py --json examples/aisp/yijing_aisp` | 低风险参考技能的机器可读静态校验输出 | 零 failure。 |
| `python -B tools/aisp_validate.py --strict-tools --runtime-trace ... stock_analysis_aisp` | 使用股票示例轨迹夹具严格检查 R6/R7 | PASS，保留一条 `AISP_W_M4_BROAD_TOOL` 警告。 |
| `python -B tools/aisp_validate.py --strict-tools --runtime-trace ... aisp_creator_evolution_aisp` | Creator 的 R6/R7 覆盖夹具同时列出两条设计分支，单次真实运行只选一条。 | PASS，保留一条 `AISP_W_M4_BROAD_TOOL` 警告。 |
| `python -B tools/aisp_check_runtime_trace.py examples/aisp/stock_analysis_aisp ... hard-pass.json` | 检查股票分析示例的 v1 轨迹结构和部分运行规则 | 通过只说明已实现的检查项满足要求，不能证明事件真实或执行器全面合规。 |
| `python -B tools/aisp_check_runtime_trace.py examples/aisp/aisp_creator_evolution_aisp ... hard-pass.json` | 检查 Creator 的 v1 轨迹结构和部分运行规则 | 通过只说明已实现的检查项满足要求，不能证明事件真实或执行器全面合规。 |
| `python -B tools/aisp_hash.py --json examples/aisp/yijing_aisp` | 可重算的包完整性 manifest | 输出确定性 hash；不是信任证明。 |
| `python -B examples/aisp/aisp_list.py --check` | 发现索引一致性 | `aisp_list.json` 与文件夹一致时 PASS。 |
| `python -B tools/aisp_readme.py examples --check-all` | 生成式单技能 README 一致性 | README 投影确定且最新时 PASS。 |
| `python -B tools/aisp_skill_md.py examples --check-all` | 必需接口 M7 一致性 | 固定引导、派生头部、执行器配置与版本策略合法且为当前形式才 PASS。 |
| `python -B tools/aisp_validate.py --strict-readme examples/aisp` | 发布时的 README 要求 | PASS，保留四条工具警告。技能 README 缺失、手写或与生成结果不符均会失败。 |
| `python -B tools/aisp_validate_agent_skill_bridge.py examples/aisp --strict-readme` | 共享 M7，加头部/路径与原生包校验 | PASS 不认证执行器，也不证明执行完成。 |
| `python -B tools/check_doc_sync.py --root .` | 命令引用同步、snapshot、workflow、ADR mirror 检查 | 文档和生成快照不漂移时 PASS。 |
| `python -B tools/check_markdown_links.py --root .` | 本地 Markdown 链接和 heading anchor 解析 | 仓库内文档链接可解析时 PASS。 |
| `git diff --check` | 空白和冲突标记卫生 | 无空白错误时 PASS。 |
| `git diff --exit-code` | 工作树与索引 | 已跟踪文件没有未暂存修改时 PASS。 |
| `git diff --cached --exit-code` | 索引与 HEAD | 没有已暂存修改时 PASS。 |
| `git status --porcelain=v1 --untracked-files=all` | 完整工作树干净，包含未跟踪文件 | 只有没有任何输出时才 PASS。 |
| `python -B -m unittest discover -s tests` | 回归测试套件 | 工具行为和 fixtures 仍匹配预期时 PASS。 |

---

## Warning 策略

对当前示例做静态校验，无论是否启用 `--strict-readme`，股票和 Creator 各有两条警告，易经无警告。每组包括 `AISP_W_M4_BROAD_TOOL` 和 `AISP_W_R6_TOOLS_CONDITIONAL`。启用 `--strict-tools --runtime-trace` 并提供各自的 `hard-pass.json` 夹具后，R6 证据检查通过，M4 警告仍在。夹具通过不能证明真实执行器落实了权限限制。

| Warning 类别 | 含义 | 发布处理 |
|--------------|------|----------|
| `AISP_W_M4_BROAD_TOOL` | 红线依赖的工具清单包含 `shell` 或 `code`，这类工具能执行清单所列工具之外的操作。 | 复核并尽量收窄实际权限，检查执行器能否阻止被禁止的操作。 |
| `AISP_W_R6_TOOLS_CONDITIONAL` | 技能使用 `enforced_by: tools`，但当前检查是纯静态或缺少 hard evidence。 | 静态审查中可预期。严格发布门需要用事件型 runtime trace 或带 provenance 的 hard tool capability evidence 消解。 |
| `AISP_W_R6_TOOLS_ATTESTED_NOT_VERIFIED` | hard-enforcement 声明缺少检查器所要求的事件/provenance 结构。 | 不得当作 proof；结构满足也不代表证据已获独立认证。 |
| `AISP_E_M5_DUPLICATE_PATH` | 同一或不同作用域内存在规范化后重复的相对路径。旧报告可能出现 `AISP_W_M5_AMBIGUOUS_USE`。 | 权限相同也失败。打包前改名并更新引用。 |
| M7 / 旧 EC7 接口失败 | 必需接口缺失、旧版、损坏或漂移。 | 核心失败，无 opt-out；旧版或被改过的接口须备份、删除后重新生成。执行器配置与版本策略格式通过不认证执行器。 |
| EC8 generated README warnings | 非 strict 模式下，单技能 README 缺失、手写或漂移。 | 重新生成；或使用 strict release profile 让漂移失败。 |
| Missing `execute_mode` warnings | 函数未显式声明 dispatch intent；runtime fallback inline。 | 兼容性 fallback 可接受，但发布级示例应显式声明 `inline` 或 `agent`。 |
| `AISP_W_M1_EXECUTE_MODE_AGENT_RECOMMENDED` | 非 agent 函数超过 10 个数字 `stepN` 执行步骤。 | 审查是否应使用 `agent`。该阈值是审查启发式，不是短高隔离节点使用 `agent` 的限制条件。 |

`--warnings-fail` 让仍有 warning 的 CLI 返回非零；它不改写 warning 的严重度或代码，
也不把仅有 warning 的报告中 `conformant: true` 改成合规失败。`--strict-tools` 检查
R6 证据，`--strict-readme` 将 EC8 README 问题升为失败。两者都不允许重复路径。
Creator 候选门保留非阻断的参考 warning，因此其通过本身不免除对这些 warning 的审查。
多目标检查中，任一目标出现合规或输入失败即返回 1；否则，启用 `--warnings-fail`
且任一目标有 warning 时返回 1。无论参数顺序如何，干净目标都不能抵消其它目标的
失败或 warning。

---

## 信任边界

该发布门证明仓库和包的一致性，不证明来自不可信来源的包可以安全运行。

- 仓内示例 trace 是回归夹具，不是独立采集的真实执行器记录或认证。事件和 provenance 字段本身也可能是自报，检查器接受其形状不等于认证来源。
- 一条版本条件引导可以通过多个场景验收。场景覆盖不代表多套引导实现、所有版本组合覆盖，也不能代替真实业务/运行期断言检查。
- 分清业务完成、断言未验证、预期拒绝/失败停止及委托代答。委托决策不证明“本人逐门确认”的验收要求已被实际覆盖。
- 生成式 README 检查通过，只证明派生一致性，不证明信任。
- M7/接口检查通过只证明引导未改、格式正确，不认证执行器或 Agent Skills 平台上的硬执行。
- [清单](registry-runtime-artifacts.md#registry-manifest)在计算摘要前会对 JSON 对象键排序。改变 JSON Flow 节点顺序可能改变入口，规范化摘要却保持相同。封存时另存 `aisp.aisop.json` 原始字节的 SHA-256，并核对预期入口。
- 为随包分发的每份 `SKILL.md` 和最终归档包分别记录 SHA-256。清单不会自动覆盖启动文本、固定的版本策略或归档包的全部字节。用待分发的实际文件复核这些摘要。
- 运行轨迹检查通过，结论仅限于记录中的声明。若只用轨迹做[严格工具检查](registry-runtime-artifacts.md#runtime-trace)，还要核对顶层的硬执行声明，以及同一次运行中覆盖整个工具许可清单的硬执行事件。
- 信任还取决于注册表策略、签名、来源证明、人工审查和运行时的实际执行情况。

---

Align Axiom 0: Human Sovereignty and Wellbeing. AISP — AI Skill Protocol V1.0.0. www.aisp.dev
