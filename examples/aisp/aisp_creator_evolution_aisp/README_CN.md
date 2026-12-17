# aisp_creator_evolution_aisp

**Creator 1.1.0** 是一个 AISP 原生技能：创建新的 conformant AISP 技能、进化现有 AISP 技能，并将现有 Agent Skills 适配/转换为原生 AISP 技能包。严格遵循 AISP V1.0.0 spec 与规则（仅建在 AISOP 上、独立于其它协议）。

`README.md` 是由 `aisp.aisop.json` 确定性生成的英文自举投影；本 `README_CN.md` 是人工维护的中文深度说明，面向审查、进化和运行排障。两者分工不同，不要求章节一一同构；若事实字段冲突，以 `aisp.aisop.json` 与生成式 `README.md` 为准。

改写现有技能时，先对照原技能的触发条件、资源、权限和输出，再设计合同与步骤。原说明不能直接当作新引导程序。

转换指南在同版 AISP 源码的 `docs/guides/convert-a-skill_CN.md`。单独复制本技能包时不包含该指南。在线阅读可选[中文](https://github.com/AIXP-Labs/AISP/blob/main/docs/guides/convert-a-skill_CN.md)或[英文](https://github.com/AIXP-Labs/AISP/blob/main/docs/guides/convert-a-skill.md)。

## 是什么

- **每个技能有独立的 `<id>/` 目录**（M2/M7）。`<id>` 表示已含 `_aisp` 后缀的完整标识，例如 `minutes_aisp`。固定业务入口是 `aisp.aisop.json`，同目录还必须有生成式 `SKILL.md`。主图 `main` 按意图选择新建或演进，两路共用研究子图 `research`。
- **合同在 user 消息**（M3）：`user.content.aisp_contract`（真 object），`profile: "aisp.skill.v1"`。
- **约束与证据**（M4）。7 条约束分别绑定到图、步骤或工具。绑定本身只说明检查位置。执行器须真正执行相应步骤或限制工具，才能证明当次约束生效。
  - `aisop.main`（按图执行、不跳研究/校验/人审）
  - `run_research.step2:sys.assert`（子图必须返回完整或未完成状态）
  - `assert_research_complete.step1:sys.assert`（研究完成前不得进入设计）
  - `validate_candidate.step11:sys.assert`（轻量 M1–M6、安全检查、包含 M7 的候选发布门和三项动作审查均须通过）
  - `review_candidate.step2:sys.io.confirm`（批准展示的候选和目的地）
  - `approve_replacement.step2:sys.io.confirm`（仅演进时，明确批准这一份替换）
  - `tools`（宿主和执行器还须落实实际写入范围）
- **execute_mode**：`design_skill` / `design_evolution` / `generate_candidate` / `validate_candidate` / `gather_sources` 因隔离、生成、来源收集、复杂校验或高影响决策需要标 `agent`（R7）；短路由、分类、确认和简单整理节点显式 `inline`。step 数不是选择 `agent` 的唯一标准；超过 10 个 `step*` 且仍为非 `agent` 时只是触发审查建议。若省略 `execute_mode`，runtime 回退 inline，validator 发 warning；执行器记录本候选的实际派发轨迹，检查工具据此生成报告。未走到的分支缺记录时仍有覆盖缺口，不能推断为内联执行。记录明确显示模式不符才算冲突。静态校验、合成轨迹、自报跳过或跨次拼接都不能证明真实派发。
- **错误路由**。按 AISOP §5.2.4，先匹配 `functions.<node>.on_error` 中的精确类型，再查 `default`，再走该节点已声明的图级 `error` 边。仍未处理时向上抛出。`capture_target` 与 `validate_candidate` 的错误进入 `skill_error`。`review_candidate` 和 `approve_replacement` 的确认拒绝或超时进入 `preserve`，其他错误进入 `skill_error`。`ask_revision` 出现可处理的输入错误时进入 `preserve`。用户明确 Stop 时立即停止，不能再派发任何节点。`gather_sources` 的错误进入 `research_error`。正常流程仍按 `next` 或 `branches` 运行。
- **产物**：必须是 conformant AISP 技能（M1–M7：`<id>/aisp.aisop.json` + 合同 + enforced_by + 同目录 `SKILL.md` 执行器接口），不提供缺接口豁免。接口固定为 `bridge_mode: agent_skills_bridge`，由工具派生头部及引导程序；业务逻辑只在 `aisp.aisop.json`。仍须独立拒绝旧 external / nested 桥目录，不能仅凭某一个工具 exit 0 放行。
- **草稿与交付**。每份草稿在本轮独立工作区生成。新建时，`output_path` 只指定交付的父目录，缺省或空串时只提议用户工作文件夹。父目录可以存在。审阅时显示最终的 `<id>` 目录，若已占用，先停下，保留私稿。新建时可另选空闲目标重新发起并重新审阅。批准后仅独占创建。演进只处理用户指定的原技能，不能借此换目录、改 ID 或发布。
- **执行器与工具**　运行技能须使用符合 AISP 和 AISOP 运行要求的执行器，默认使用 SoulRun。创建、演进和分发技能时可自行选择符合规范的工具。

## 结构

```
aisp_creator_evolution_aisp/
├── aisp.aisop.json                 # 技能本体（create + evolve + research 子图）
├── README.md                       # 生成式英文介绍，不是业务或信任来源
├── SKILL.md                        # M7 必需的同目录执行器接口
├── aisop_specification/            # 完整 AISOP specification 快照（只读参考）
├── aisp_specification/             # 完整 AISP specification 快照（只读参考）
├── aisp_protocol_schemas/          # AISP 协议级 JSON Schema 快照（只读参考）
├── aisp_reference_tools/           # AISP 参考工具快照（本地辅助，不是信任根）
├── schemas/                        # 本技能内部 schema：skill-design / research-request / research-result / evolution-evidence
├── references/binding-rules.md     # enforced_by 绑定规则
├── templates/skill-template.md     # 生成技能的脚手架模板
├── scripts/validate_aisp_skill.py  # 轻量 bootstrap M1–M6 校验器（stdlib）
├── scripts/check_research_result.py # 研究输入合并、结果外壳与引用标识检查
├── scripts/simulate_aisp_flow.py   # 静态 + 控制流模拟回归（stdlib，只读）
├── scripts/check_generated_candidate.py # 静态预检 + 可执行回归发布门（stdlib，非沙箱）
├── evals/evals.json                # 触发 + 行为测试
└── README_CN.md
```

## 内置规范快照

- [AISOP 规范快照](aisop_specification/MANIFEST.sha256.json)取自 v1.0.0 发布版。指向快照外参考目录的相对链接已改为同一版本的地址。
- [AISP 规范快照](aisp_specification/MANIFEST.sha256.json)收录制作时工作树的协议、合同、一致性规则、protobuf 与标准 profile。
- [AISP 模式快照](aisp_protocol_schemas/MANIFEST.sha256.json)记录制作时工作树中合同、运行轨迹、工具能力和注册清单的机器可校验结构。
- `aisp_reference_tools/`：源自 [AISP 工具](https://github.com/AIXP-Labs/AISP/tree/main/tools)，实际工作树来源及 SHA 以随包清单为准；覆盖静态 M1–M7、hash、README、执行器接口、runtime trace 形状等检查，不是外部信任根。其中 `check_doc_sync.py` 只作仓库文档同步参考。候选发布门保留旧 EC7 关键 WARN 拒绝规则以防陈旧工具混入，并拒绝 external 目录布局。
- 每个快照目录都有 `MANIFEST.sha256.json`，hash 只证明本地快照完整性，不证明来源可信、最新或安全。
- **接口版本策略**
    - **新建接口**　优先采用用户明确指定的版本要求。如果用户未指定版本，且 Creator 和新技能都使用默认执行器 SoulRun，就从本 Creator 的 `SKILL.md` 读取已冻结的版本要求，并在审阅时说明来源。
    - **新建时传参**　把选定的版本要求原样传给生成工具。只有选定的要求是 `>=1.0.4` 时，才使用 `--executor-version-requirement ">=1.0.4"`。若要求固定为 `==1.0.4`，则使用 `--executor-version-requirement "==1.0.4"`。版本参数只设置约束，不会安装执行器。
    - **保留已有配置**　对有效的 `SKILL.md` 做普通重生成时，预览和写入都省略版本参数。检查也不带版本参数。离线时不查询索引，不按已安装版本推测要求。刷新时保留显式版本策略。
    - **更换执行器**　按 [§20.1](aisp_specification/AISP_Protocol.md) 更新 `SKILL.md` 里的五个启动字段及显式版本策略，保留生成格式，运行 `--check`，并单独记录接口文件的 SHA-256。第三方执行器缺少显式版本策略或配置无效时，保留原文件并说明问题，不得擅自改用 SoulRun。
    - **安装与验证**　安装、升级和降级须经真人同意。完成后复查版本，确认符合要求才能执行。
- 这些规范文件是 read-only reference snapshot，不是信任根；外部发布/注册/签名 provenance 仍应由消费方或 registry 独立核验。
- 参考工具通过只表示输入满足该工具已实现的规则；运行时强制、工具硬度、签名、registry provenance、发布可信度仍需要外部独立证据。

## 静态验证与表达式边界

`validate_candidate` 从轻量检查的实际 JSON 取得 `validation_report.m1_to_m6_pass`
和 `validation_report.safety_pass`，从独立的候选发布门取得 `candidate_release_report.pass`。
验证人员还要核对本稿，在 `validation_report.action_review` 下逐项记录判断和依据。
这三项由验证人员给出，不能归到任一工具名下。

| 字段 | 何时可记为真 |
| --- | --- |
| `paths_checked` | 已沿本稿实际节点和分支核实每个要求的路径。若需保存，须查到确认、批准后写入、确认已写后的读回和拒绝后零写入等路径。 |
| `cases_pass` | 已逐项检查所需正反例，记录输入、所在步骤和观察结果，且全部符合预期。只列出预期结果不算检查。 |
| `aligned` | 动作、对象、条件与当前要求和约束相符。若用户已改成仅预览，仍能写入结果的旧路径就不合格。 |

`step11` 要求六项均为真。缺少证据或指令冲突时停止送审，即使标记全真也须复核。
例如，曾有一份 Claude Code 生成的草稿，通则要求未知事实一律填 `false`，
特例又要求无法判断原件是否被替换时把 `replacement_observed` 填为 `true`。
这会让同一组观察得出相反的写入判断。复核时排除了该稿。
无法确定时应停止写入，不给未知事实补默认值。

研究断言只使用 AISOP
支持的比较、点路径及 `&&` / `||`，不嵌入 Python 的 `isinstance`、
`.get()` 或生成器表达式。

`scripts/check_research_result.py` 从 stdin 接收本次真实 research_result，
输出 `valid/errors` JSON，退出码为 0 或 1。Creator 以固定参数 `--check-citations`
额外获取 `citation_issues`，核对标识唯一性以及发现和冲突立场的精确引用。只要有问题，
研究结果就记为 `incomplete`，并按路径和代码记入 gaps。无参数时仍只检查外壳。
只有真实进程结果和可解析的 JSON 才可作证。引用可解析只是结构条件，完整 Schema、
所引来源实际支持的主张和必答问题仍需分别核对。

### 各轮研究如何接收更正

新建与演进只在首次研究前进入 `initialize_research`。该节点给同一脚本传入固定参数
`--prepare-research initial`。脚本从标准输入读取 UTF-8 JSON，输出完整的
`research_input` 对象。对象含原请求、当前要求、权限限制、研究模式、可用本地材料或目标，
以及初始为空的更正记录和缺口。未明确授权时 `allow_web_research` 为假。

重试时，`revision_gate` 使用 `--prepare-research retry`，将上次完整输出作为
`previous`，另附本次研究的 `status` 和 `gaps`。研究不足时只传这三项。
审阅退修时还传当次回答原文 `revision_request` 和从中明确读出的变更 `changes`。
例如，先要求保留日期，再改为仅预览，两次变更可分别写作
`{"dates":"保留"}` 和 `{"result_action":"preview"}`。第三次研究仍要求保留日期，
并要求移除结果写入路径。该要求不改变 Creator 的草稿、交付或联网权限。

两个节点都把脚本成功返回的完整对象映射到 `research_input`。新值替换旧值。
`run_research` 只把此对象显式传给子图。研究、设计、生成、验证和审阅都使用
`current_requirements`。更正原文已按次序记在 `accepted_corrections`，
不能把 `revision_request` 再应用一次。仅因研究缺口重试时该字段为 `null`。
两类重试共用 `retries_used`，从零开始，每次加一，最多研究三次。
脚本检查格式、状态一致性和重试上限，拒绝在本次重试的顶层或 `changes` 中改写权限字段。
调用方须将最近一次成功返回的完整对象原样传入 `previous`，并核实权限仍然有效。
脚本无法独立鉴别 `previous` 的来源和新旧。缺少可信输出时停止，不能重置计数。
旧稿批准不得沿用，`prior_approvals_valid=false` 也不能代替宿主实际撤销旧批准。
模型负责辨明文字含义。测试把实际进程输出逐轮传下去，能核对结构化变更的合并，
无法验证模型理解或宿主实际执行情况。

## 模拟回归（防进化退化）

`scripts/simulate_aisp_flow.py` 是一个 **stdlib-only、只读、不联网** 的回归脚本，把当前已验证过的控制流固化下来，防止后续进化再次引入不可达分支、错误的 retry 边、README drift 或隐藏缓存残留。它可读取 creator 自身或普通候选技能的 `aisp.aisop.json`：

- **静态检查**。检查 JSON 流图和内置 AISOP 参考解析器可完整解析的 Mermaid 图，核对边、错误路由、数字步骤的绑定和生成件。Mermaid 部分解析或路由冲突时停止图遍历，不能据此认定整个程序无效。工作节点缺函数会列出供复查，终点可没有函数，迭代器可没有独立图节点。轻量检查不能替代完整校验。
- **正常路径**。逐个核对决策标签及目标，交换批准与拒绝的连线会失败。研究未完成与审阅要求修改共用两次回跳额度，每次回跳前加一。首轮加两次重试最多三轮。连续、混合及提前停止分别回放。新建撞名、目标已变、缺少恢复能力或未取得替换批准时，模拟结果均为保留草稿。确认被拒绝或超时的错误处理必须导向保留草稿。模拟不执行真实替换，也不验证宿主能否恢复历史文件。
- **creator 专用异常路径（必须被拒绝）**：bad intent、bad research status、validation fail、bad review label、bad revision_gate label、retry bound overflow。
- **普通候选技能通用图遍历**：当图形不是 creator 控制流时，执行 `generic_graph_walk`，验证 `aisop.main` 的非错误分支能终止且不引用缺失节点。该模式只证明图形结构与分支终止性，不证明模型语义正确、安全或可信。

退出码：全部通过 `0`，任一失败 `1`；并在 stdout 输出 JSON 报告。运行：

```powershell
python -B scripts\simulate_aisp_flow.py .
python -B scripts\simulate_aisp_flow.py <candidate_root>
```

> 用 `python -B` 运行可避免生成 `__pycache__/`。

## 候选包发布闸

`scripts/check_generated_candidate.py` 是生成后使用的 **静态预检 + 可执行回归发布门**，调用权威静态 M1–M7 检查并补足交付约束。轻量 `validate_aisp_skill.py` 仅作 M1–M6 子集预检，报告 `m7_checked: false`，不能独自作合规结论。发布门不主动改写候选或联网，但脚本用例会使用调用者权限执行；它不提供只读、禁网或沙箱保证。
运行前须信任工具、候选脚本与 argv，并使用适当隔离环境。发布门会先完成静态检查和全部脚本用例形状预检，
预检失败不进入回放。回放使用临时副本。每次尝试后都核对原稿和副本的目录、文件与内容，包括脚本启动失败或超时的情况。若一侧无法读取，仍检查另一侧并保留运行错误。发生非预期失败或检测到改动就停止。回放后复查缓存残留。汇总保留参考校验的警告，包括 R6。即使退出码为 0 且声明合规，缺少结果、报告失败或失败计数矛盾时也拒绝交付。
共享 schema 读取也先检查 `_shared/` 根仍在所属 `aisp/` 目录内，不能借根链接读包外文件。
轻量预检对入口/资源越界和非字符串 enforced_by 返回失败报告，不以异常崩溃替代检查；它仍不是完整 M7 或运行期验证。
桥报告同样拒绝顶层成功与失败摘要/子结果矛盾、空结果及畸形条目；合法 warning 保留。
候选 JSON（含 schema、评测产物和工具输出）拒绝重复键与 NaN/Infinity；一致性不认证工具来源或声明真实性。
研究结果检查器只从标准输入读取，拒绝重复键与 NaN/Infinity。默认仅检查外层结构。加 `--check-citations` 后还要单独看 `citation_issues`，外层无效时该值为 `null`。`valid` 和退出码仍只反映外层检查。两种模式都不能证明完整模式合规、来源真实或论据充分。

发布门检查：

- **草稿位置**。用 `--workspace` 指定本轮暂存区的绝对路径。候选必须是其直接子目录，并与 Creator 本身分离。这个检查不批准交付。
- **草稿隐私**。清点文件和执行回放前，检查器发现已知私密文件名会停止，原件保持不变。请另备干净草稿，逐件复核后再试。检查器和模拟器限制传给子进程的环境变量，但脚本仍能访问当前系统账户有权使用的文件和网络。请在没有凭据的隔离环境中运行。原始报告可能含本机路径和文件名，只分享另行标注的脱敏副本。
- **回放位置**。有可执行脚本时，宿主须另行授权并提供一个空的私有目录，用 `--replay-workspace` 传入绝对路径。该目录须与草稿暂存区、Creator、交付位置相互独立。发布门只在其中创建本次临时副本，成功或失败都清理副本。无法确认授权、目录或清理结果时停止。无脚本时省略此参数。
- **派生投影一致性**：根 `README.md` 必须仍是 `aisp.aisop.json` 的确定性投影；候选包内部不得创建 `aisp/` discovery 包裹。
- **脚本行为证据**：只要候选包声明 `execute_only` 或 `read_and_execute` 脚本资源，就必须声明并提供 `evals/script-behavior.json`，且每个脚本至少有 positive / boundary / failure 三类可重放用例。用例名称、分类、argv、stdin、退出码、超时及输出匹配字段须类型正确；重复路径或畸形用例在执行前失败。此示例仅回放 Python 脚本。命令数组采用 `python -B <声明路径>` 后接脚本参数，也接受 `python3` 和 `py`，允许省略 `-B`。回放时使用检查器自身的解释器、`-B` 及解析后的脚本绝对路径。回放的工作目录是临时副本的技能根目录。实际业务命令仍从用户工作目录启动。
- **schema 资源形状**：声明为 `kind: "schema"` 的资源必须存在、能解析为 JSON object、声明 `$schema`，并包含 `type` / `properties` / `oneOf` / `anyOf` / `allOf` / `$ref` 等 JSON Schema 约束关键字之一。
- **无脚本行为用例**　对没有可执行脚本的候选，Creator 必须生成 `evals/behavior-cases.json` 并将它声明为只读的 `eval` 资源。顶层对象中的 `cases` 数组要覆盖 `positive`、`boundary`、`failure` 三类。每项的 `name` 不能为空白，`kind` 取上述一类，`input_params` 对象只能使用 `system.content.params` 已声明的键，没有参数就写 `{}`。`expected_behavior` 至少含一条非空白字符串，`forbidden_behavior` 可选，若提供也须使用非空白字符串数组。[模板示例](templates/skill-template.md)给出了完整格式。这些用例用于审阅预期，实际交付效果仍需运行验证。
- **区分两次批准**　交付技能包由 Creator 单独询问。要求“我同意以后再存”业务结果时，生成的技能应先展示、再询问，只有获准才保存。只生成对话预览无法满足这个要求。明确要求只预览时不应添加写入能力。确实无法判断保存对象时先澄清。
- **询问是否保存之前**　展示全文、用户工作文件夹中的完整路径、原件状态、替换后果和备份安排，保留原问句。核实本次操作有可靠机制取得真人答复、检查撤回、独立核实写权限并一次性消费批准。调用者或模型自报不够。普通文本无需预先证明文件身份和原始字节，不自行增加只新建条件，不擅自改名。若用户、策略或宿主要求保护原始字节、文件身份或保证不覆盖，须核实相应能力。任一必要保障缺失或存疑时，在提问前停止。
- **从答复到读回**　已有文件只有在允许替换且用户本次明确同意替换时才可写。写前分别检查批准仍然有效、未撤回、未消费以及宿主仍允许写入。复核路径、正文和旧内容。文件新出现、消失、同长改写、已发现原件被替换或检查失败时都不写。相同文本不能证明文件身份。派发时消费批准，失败也不复用。只有确认已写入才读回。执行器须证明读回对应实际目标和本次唯一写入。核验证据齐全、互不矛盾且已比较原始字节时，才能报告一致或不符。路径或文本相同、写后立即读取都不能单独证明归属。区分写入失败、结果未知、已写但未核实和已核实不符，不自动重试。验证阶段的真实试写需要独立批准和相应宿主能力，否则只做不写入的检查，并在审阅时说明未验证项。
- **交付检查**　每份候选都须在隔离环境中运行发布门。若会回放脚本，先审查脚本。通用检查器对缺少无脚本行为用例只给 WARN，Creator 交付前仍须补齐。原生报告须与通过状态自洽，脚本证据只可对应已声明的可执行资源。
- **第三方来源命名中性化**：转换外部 Agent Skill 时，第三方来源/平台身份词（当前发布闸强制 `anthropic` / `claude`）不得进入候选目录名、`system.content.id` 或同目录 `SKILL.md` 的 `name` 字段；来源归属只能放在声明资源、reference 或 provenance 元数据中。
- **M7 必需接口**：缺 `SKILL.md`、旧 `native_sidecar`、坏配置、固定正文漂移均失败；旧 `--allow-missing-sidecar` 参数已移除，不能绕过。在用户工作文件夹中启动检查，工具从 Creator 目录解析，工具和原技能文件夹各以单独的绝对路径参数传入。退出码 1 不能单独授权修复。仅在能独立确认派生字段过期或可恢复的默认接口正文差异时，在私有草稿中修复。配置错误、证据不全或其他故障均停止。用 `aisp_skill_md.py --check` 和 bridge validator 共用的 M7 逻辑检查派生 name/description/license、固定引导程序、五个命令字符串和冻结版本策略，不另加“summary 必须完整原样出现”的冲突规则。合法执行器配置与版本策略保留，损坏报错；旧版或被改过的接口先保全并说明问题，禁止在原目录删除或重建。固定 bootstrap 可以有 functions，但不复制业务函数。
- **运行与信任边界**：SoulRun 是默认执行器，执行器配置与版本策略格式合格不等于执行器认证。不得绕过执行器自行执行或续跑业务程序；准备完成、等待确认和执行完成必须分开。默认会话作用域同时只支持一个活动会话，停门也占用作用域。静态检查不证明真实派发、工具硬门控或外部信任。
- **手工迁移回归边界**：本轮以 Creator 为协议消费者和测试样例，手工适配并在隔离目录实际运行工具，不启动 Creator/模型管线。工程回归不等于真实模型创建或进化成功。
- **分发范围**。用独立副本检查交付包。普通目录仍支持共享资源。单独交付前，把依赖的共享文件复制到草稿内互不冲突的路径，改用 `skill` 作用域，更新所有引用和脚本用例并重算摘要。仍依赖 `_shared/` 时不通过交付检查。副本排除草稿、运行缓存、私有历史与快照。本地演进时保留原技能内的 `.version_history/` 和 `.evolution_snapshot/`。不得为通过检查删除原目录的历史。

含脚本的候选可从用户工作文件夹运行以下命令。先将各占位符替换为已确认的绝对路径。

```powershell
python -B "<creator_root>\scripts\check_generated_candidate.py" "<candidate_root>" --creator-root "<creator_root>" --workspace "<absolute_run_workspace>" --replay-workspace "<private_replay_directory>"
```

## 审阅、修订与恢复

1. 演进前只读核对用户选定原件的身份、完整清单和入口。在新的私有工作区先复制再改，保留未声明用户文件。除用户明确要求变更外，保留五个启动字符串及版本策略。排除两棵历史树、`__pycache__/`、`.execution_cache/`、`.soulrun_cache/`、`*.pyc` 和 `*.pyo`。每次修订另建草稿，保留前稿。保留私有文件不授权对外分发。
   默认 SoulRun 入口仅固定正文过期或被编辑，且五个启动字符串和冻结策略完整有效时，可在私稿中备份并重建。回填原设置，单独复检，向用户并排展示新旧值、来源和将被替换的手动编辑。仅按用户明确要求改变合法配置。遇到损坏、来源或设置含混、回填失败时停止并保留原件，不能改用默认值。
2. `step11` 通过后，把本稿 `candidate_release_report.artifacts.review_inventory` 原样复制到 `validation_report.review_inventory`。审阅提问前，从本轮输出读取清单，逐件用当前文件的相对路径和原始字节 SHA-256 复查，再对照同一份草稿复核动作路径和正反例。清单不符、证据缺失、过期或相互矛盾时不提问。无脚本草稿若只有 `aisp.aisop.json`、`SKILL.md`、`README.md`、`evals/behavior-cases.json`，就逐一核对并展示这四件。其他资源及未声明文件也须全部列入，目录与链接另列。单独的包摘要不能代替这份清单。核实最终目标，展示动作、路径、差异、风险、研究依据、验证缺口和执行器配置来源。演进还要展示原件、版本、逐项删除理由、两处历史位置和恢复方法。
3. 提问前先说明修订还需要单独输入文字。若客户端不能收取文字，需要修改的用户可以选择 `rejected`，再带草稿位置和具体要求重新发起。不得代选或自动重开。选择 `needs_revision` 后，旧批准失效，`ask_revision` 单独询问 “What should be changed in this draft?”。禁止从聊天记录、未识别消息或菜单选项推测修改内容。
   只替换用户明确改掉的要求，其他条件继续有效。改成同意后保存时须补上确认、写入、读回和不写入路径。意见含糊或仍有矛盾时停止并保留草稿。每份新稿重新验证和审阅。模拟器仅回放给定的选择。
4. 输入不可用、为空、取消或出现可处理错误时保全草稿，说明未交付原因、位置、保留期限和重启方法。在 SoulRun 1.0.4 上，宿主要展示当前修订问题并登记送达，再向待答步骤提交原文。核对该步骤已接收答复，不能只看退出码。修订文字不授予交付权限。等待时不得猜测回答或宣称已取消。可以取消后带上草稿位置和具体改动重新开始。用户明确 Stop 时立即停止，不再启动保全或其他步骤。
5. 业务合同按可能删除文件标为高风险（`high`）。演进通过 `delivery_scope` 后，须在 `approve_replacement` 单独批准替换及列明的删除项。写前重核两次真实决定、原件、草稿、目标身份和实际能力，任何变化都使旧批准失效。每项批准只消费一次，失败后也不能重用。
6. 先在原技能内的 `.version_history/` 和 `.evolution_snapshot/` 各建本次新条目并核验，不嵌套历史。只能删除已列出、获明确删除批准且写前仍与原始摘要一致的文件。保留未审文件、历史及并发编辑。中途失败时，只恢复本次可确认且仍保持本次写后状态的改动。保留草稿，报告恢复结果和未决差异，不能宣称交付成功。

## 运行

本版默认接口要求 [SoulRun 1.0.4](https://pypi.org/project/soulrun/1.0.4/) 或更高版本。自行安装时，在宿主实际使用的独立 Python 3.11+ 环境中运行 `python -m pip install --upgrade "soulrun>=1.0.4"`。用 `soulrun --version` 核对包版本，再用 `soulrun --verify-engine` 检查本地引擎。若有未完成的运行，保留原构建与缓存。安装不授予交付或替换权限。

从同目录 `SKILL.md` 启动。用户消息作为未显式提供的 `user_request`，两者冲突时先澄清。`intent`、`source_material`、`target_skill_path` 和 `output_path` 都是可省略的字符串。未提供时省略键，显式 `null` 或其他类型在主图前拒绝。空串不授权操作。缺少明确的演进目标时先澄清。网络研究仅在明确允许时进行。

## 流程

```
classify_intent ──create──▶ capture_request ─▶ define_goal ─┐
                └─evolve──▶ capture_target ─▶ gather_evidence ┴─▶ initialize_research
initialize_research ─▶ run_research(RUN aisop.research)
run_research ──complete──▶ assert_research_complete ──create──▶ design_skill ──┐
             └─incomplete──▶ revision_gate                   └─evolve──▶ design_evolution ┴─▶ generate_candidate ─▶ validate_candidate
validate_candidate ─▶ review_candidate ──approved──▶ delivery_scope
                                                      ├─create──▶ deliver
                                                      ├─evolve──▶ approve_replacement ──approved──▶ deliver
                                                      │                                 └─rejected──▶ preserve
                                                      └─blocked─▶ preserve
                                          ──needs_revision──▶ ask_revision ─▶ revision_gate
                                          ──rejected──▶ preserve
revision_gate ──retry──▶ run_research
              └─stop──▶ preserve
```

---

Align Axiom 0: Human Sovereignty and Wellbeing. AISP — AI Skill Protocol V1.0.0. www.aisp.dev
