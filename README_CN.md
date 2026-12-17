# AISP — AI 技能协议

[English README](README.md)

[![Validate](https://github.com/AIXP-Labs/AISP/actions/workflows/validate.yml/badge.svg)](https://github.com/AIXP-Labs/AISP/actions/workflows/validate.yml)
[![License](https://img.shields.io/badge/License-Apache_2.0-blue.svg)](LICENSE)
[![Protocol](https://img.shields.io/badge/Protocol-AISP_V1.0.0-brightgreen.svg)](https://aisp.dev)
[![Python](https://img.shields.io/badge/Python-%3E%3D3.11-blue.svg)](pyproject.toml)
[![Axiom 0](https://img.shields.io/badge/Axiom_0-Human_Sovereignty_and_Wellbeing-orange.svg)](GOVERNANCE.md)

**AISP 规定了 AI 技能的打包方式。** 每个技能都有一个可以检查和分发的目录。 `aisp.aisop.json` 里有 [AISOP V1.0.0](https://aisop.dev) 程序和技能合同。合同说明何时调用技能、必须遵守哪些规则、需要哪些文件。支持 [Agent Skills](https://agentskills.io/specification) 的宿主通过生成的 `SKILL.md` 发现技能，再把程序交给执行器。

**上手指南** · [制作阅读卡](docs/guides/first-aisp-skill_CN.md) · [将会议纪要流程转成技能](docs/guides/convert-a-skill_CN.md) · [运行易经技能并核对结果](docs/guides/run-your-first-skill_CN.md)

[快速开始](#快速开始) · [示例](#示例) · [技能包结构](#aisp-是什么) · [运行技能](#技能如何运行) · [仓库检查](#仓库检查) · [英文规范](specification/AISP_Protocol.md) · [中文译本](specification/AISP_Protocol_cn.md) · [AIXP Labs](#aixp-labs-aixpdev)

## 快速开始

在可信的仓库副本根目录，用 **Python 3.11 或更高版本** 检查[易经技能](examples/aisp/yijing_aisp/)。校验器只用标准库，可离线运行，无需安装本项目、执行器或模型，也不需要 API 密钥。

```bash
python -B tools/aisp_validate.py --strict-readme examples/aisp/yijing_aisp
```

预期输出为 `PASS`、技能包路径和 `(0 fail, 0 warn)`。校验器检查程序、声明的资源及生成的接口。加上 `--strict-readme` 还要求技能 README 与生成结果一致。这条命令不改文件，也不会起卦。

**零警告的技能也可能执行代码。** 易经技能运行到 `cast.step1` 时会执行 Python。可以先[查看这一步](examples/aisp/yijing_aisp/aisp.aisop.json)，再决定是否运行。

检查失败时，可按[错误代码](docs/reference/error-codes.md)定位问题。检查通过后，请对照[验证边界](#验证边界)确认还需核实什么。

## 示例

| 技能 | 技能版本 | 风险 | 用途和审查重点 |
|---|---|---|---|
| [易经](examples/aisp/yijing_aisp/) | 1.0.1 | **low** | 随机起卦，在 64 卦表中查本卦和变卦。所有函数均在当前上下文执行。 |
| [股票分析](examples/aisp/stock_analysis_aisp/) | 2.0.0 | **medium** | Python 脚本用 `--sample` 从标准输入读取 CSV，只分析虚构代码 EXMP 的八条收盘价。`analyze` 函数需要子代理。 |
| [Creator](examples/aisp/aisp_creator_evolution_aisp/) | 1.1.0 | **high** | 创建、转换或修订技能。使用子代理，验证私有草稿，交付前征求批准。 |

三个示例都使用 AISP V1.0.0。技能版本、执行器版本要求和协议版本各自独立。

### 检查整个集合

```bash
python -B tools/aisp_validate.py examples/aisp
```

本版预期为 `(0 fail, 4 warn)`。股票分析和 Creator 的合同都把一条规则绑定到 `tools`，各产生下列两条警告。易经也声明了工具，但没有规则采用这种绑定。

| 警告 | 需要核对的内容 |
|---|---|
| `AISP_W_M4_BROAD_TOOL` | 命令行或代码执行工具的能力可能超出名称所示的范围。请检查实际操作。 |
| `AISP_W_R6_TOOLS_CONDITIONAL` | 只有运行时确实禁用清单外的工具，工具清单才能限制执行。 |

警告变化时，先查明是哪一个技能产生了警告。遇到生成文件不一致时，先核对程序、声明的文件和原有启动配置，再决定是否[重新生成](#仓库检查)。

默认情况下，只有警告时退出码仍为 `0`。加上 `--warnings-fail` 后，有警告就返回 `1`，报告仍可能显示 `PASS`。

<details>
<summary>Creator · 审查草稿、回放用例与批准交付</summary>

先审阅内置工具、用例命令及[候选检查脚本](examples/aisp/aisp_creator_evolution_aisp/scripts/check_generated_candidate.py)。位置参数传草稿目录，`--workspace` 传草稿直接父目录的绝对路径，`--creator-root` 传 Creator 技能目录。

- **回放。** 草稿包含可执行脚本时，给 `--replay-workspace` 指定一个宿主已授权、现有且为空的私有目录，使用绝对路径。该目录须与草稿工作区、Creator 和交付位置分离。无脚本的草稿省略此参数。请使用隔离环境，`shell=False` 不隔离文件系统或网络。静态检查或证据检查失败时不回放，回放遇到意外失败时停止。
- **交付。** 新建技能须先取得批准，且目标路径尚未占用。替换已有技能须另行批准具体变更并核验备份。只能删除已列明、已获准删除且原始摘要仍一致的文件。发布需单独决定。

参见 [Creator 审查说明](examples/aisp/aisp_creator_evolution_aisp/README_CN.md)和[快照更新流程](docs/guides/snapshot-release-workflow.md)。内置快照的来源和版本仍需另行核实。

</details>

## AISP 是什么？

一个原生技能占用一个文件夹。以[易经](examples/aisp/yijing_aisp/)为例，目录名 `yijing_aisp` 与 `system.content.id` 一致。即使 `SKILL.md` 声明了 `name: "yijing"`，目录名仍须保留 `_aisp` 后缀。若宿主要求两者同名，请在安装前[核对兼容性](docs/topics/interoperability-with-agent-skills.md#required-interface)。只改目录名会导致 AISP 身份检查失败。

```text
yijing_aisp/
├── aisp.aisop.json
├── SKILL.md
├── README.md
└── data/
    ├── hexagrams.json
    └── interpretation_guide.md
```

| 文件 | 作用 |
|---|---|
| [`aisp.aisop.json`](examples/aisp/yijing_aisp/aisp.aisop.json) | 必需的程序文件。执行层（Tier A）定义流程、函数和操作。合同层（Tier S）位于 `user.content.aisp_contract`。 |
| [`SKILL.md`](examples/aisp/yijing_aisp/SKILL.md) | 同目录下必需的生成接口（M7），用于发现技能并交给执行器。业务步骤保留在程序中。 |
| [`README.md`](examples/aisp/yijing_aisp/README.md) | 建议生成的技能介绍。参考检查器启用 `--strict-readme` 时要求提供此文件。 |
| [`data/`](examples/aisp/yijing_aisp/data/) | 两份声明为 `read_only` 的文件。每个技能可以自行安排资源目录。 |

集合在 `aisp/<id>/` 下登记技能，也可在 `aisp/_shared/` 提供共享文件。单独分发技能前，先将它使用的共享资源复制到技能目录内，将作用域改为 `skill`，并更新路径、引用和摘要（§13）。

### 从合同规则追到交付结果

打开[程序](examples/aisp/yijing_aisp/aisp.aisop.json)的第二条消息。它的 `aisp_contract` 使用 `aisp.skill.v1`，下面摘录了 `non_negotiable` 中的一项。

```json
{
  "rule": "Do not interpret without a cast hexagram.",
  "enforced_by": "interpret.step1:sys.assert"
}
```

| 要核对什么 | 去哪里查 |
|---|---|
| 规则检查了什么？ | 校验器把 `interpret.step1:sys.assert` 定位到可达步骤。该断言只检查 `hexagram != null`。 |
| 查表成功了吗？ | 在 `cast.step3` 对照[卦表](examples/aisp/yijing_aisp/data/hexagrams.json)核对两个卦键和两个卦名。缺键、缺名或名称空白时必须停止解读。断言通过并不能证明查过表。 |
| 用户收到了什么？ | `interpret.step4` 核对免责声明原文。对照已检查的 `reading.summary` 和 `reading.disclaimer` 核实交付内容。两者都须原样保留，中间空一行，以下句子必须是解读的最后一行。 |

> For reflection only, not deterministic prediction.

[§10](specification/AISP_Protocol_cn.md#10-non_negotiable--enforced_by红线绑定) 允许 `non_negotiable[].enforced_by` 使用四种写法。绑定到步骤时使用 `<node>.stepN:sys.assert` 或 `<node>.stepN:sys.io.confirm`。绑定到 `aisop.main` 只检查流程图是否存在。绑定到 `tools` 要求提供受限的工具清单，实际限制取决于运行时是否落实。

## 技能如何运行

**启动前先判断请求是否适用。** 阅读程序中完整的[调用条件](specification/AISP_Protocol_cn.md#9-invocation触发)。即使用户点名调用，命中 `when_not_to_use` 也不能启动。条件不明确时先询问。易经技能需要具体问题，排除需要专业人士判断的医疗、法律或财务决策。

宿主读取 `SKILL.md` 后，须在执行任何命令前独立核实启动程序、模块和运行环境。随仓技能默认使用 [SoulRun](https://pypi.org/project/soulrun/1.0.4/)，该启动方式要求 `soulrun>=1.0.4`。其他合规执行器需要各自的启动命令和明确的版本策略。没有可用的合规执行器时须停止，宿主不得自行接管技能。

### 手动准备 SoulRun

使用宿主实际调用的 Python 3.11 或更高版本环境。仅在新环境中或明确要升级时执行安装命令。已安装的软件包版本满足要求时，直接从版本检查开始。未完成的运行要保留原环境和缓存。

```bash
python -m pip install --upgrade "soulrun>=1.0.4"
```

分别核对已安装的软件包和本地引擎。

```bash
soulrun --version
soulrun --verify-engine
```

| 检查命令 | SoulRun 1.0.4 的预期输出 |
|---|---|
| `soulrun --version` | `soulrun 1.0.4 (engine 1.0.4)` |
| `soulrun --verify-engine` | `engine 1.0.4: unchanged` |

请用**软件包版本**判断是否满足技能的执行器要求。新版输出可能不同。引擎核验只比较本地文件与清单。版本无法判定、引擎有变化或宿主使用了其他环境时，停止运行。

<details>
<summary>由宿主提议安装或升级时，如何确认</summary>

| 已安装版本与 `executor_version_policy.requirement` 的关系 | 宿主操作 |
|---|---|
| 满足 `>=X.Y.Z` 或 `==X.Y.Z` | 直接使用该执行器，无需询问安装。业务确认仍须逐项执行。 |
| 已确认未安装或版本不符 | `>=` 提议安装满足下限的最新稳定版。`==` 提议安装指定的精确版本，若涉及降级须明确告知用户。 |
| 执行器不可用、输出无法识别、超时、权限被拒或其他探测错误 | 停止。不能因探测失败或运行失败就自行重装。 |

**安装确认** · [§20.1](specification/AISP_Protocol_cn.md#201-执行器配置与执行)

1. 征求同意前，核实并展示当前版本或已确认的未安装状态、冻结的版本要求、精确目标版本、目标环境、操作和完整命令。若使用版本范围，须取得独立证据，确认该命令在目标环境中只能选中该版本。
2. 确认原句为 `Apply the executor installation plan shown above?` 仅对本次计划选择 `install` 才允许安装。选择 `do_not_install`、拒绝、未同意或超时都要停止。安装批准不授权业务操作。
3. 安装前再次核对命令、目标版本和环境。若有变化，停止原计划，核实并展示新计划，重新征求同意。
4. 安装成功后，确认所装版本与获准版本完全一致且满足冻结要求，才能运行技能。安装或升级失败时，不得运行技能。重新探测版本，并如实说明原先安装的执行器是否仍可用。

</details>

### 在已核实的宿主上试运行易经技能

向宿主提供[易经目录](examples/aisp/yijing_aisp/)的绝对路径，并在仓库外新建私有工作目录。先审阅程序、起卦代码、数据文件和启动配置。练习时可用以下虚构请求。

> 请运行 yijing_aisp，为这个问题起一卦。筹备读书会时我可以思考什么？

依次核实起卦、查表和[实际交付的解读](#从合同规则追到交付结果)。分别记录运行如何结束、用户收到了什么。仅凭退出码 `0` 或仍在等待回答，无法判断用户已批准或任务已完成。详见[首次运行指南](docs/guides/run-your-first-skill_CN.md)。

<details>
<summary>宿主不能启动子代理时的示例命令 · 会启动运行，可能写入本地文件</summary>

请从仓库旁的私有工作目录开始，本例假设仓库目录名为 `AISP-Protocol`。把上方请求的一次性 UTF-8 副本保存为工作目录中的 `message.txt`。同一项目和运行目录的默认作用域内只保留一个活跃会话，等待回答期间也算活跃（[§4.2](specification/AISP_Protocol_cn.md#42-runtime-一致性)）。

```bash
soulrun --aisp ../AISP-Protocol/examples/aisp/yijing_aisp --soulrun-cache-dir .soulrun_cache --user-message-file message.txt --host-tool "agent=false"
```

- 按实际目录调整路径，如实申报宿主能力。能启动子代理时使用 `agent=true`。易经在当前上下文运行。标注 `execute_mode: "agent"` 的函数须独立派发给子代理，无法派发时不得改在当前上下文执行。
- SoulRun 可能移动消息文件，并在缓存中保存请求和答复。仓库忽略规则不保护此目录。若请求禁止写入运行记录，启动前必须确认宿主能遵守此限制。
- 命令行可能只返回下一轮指令。按宿主流程继续处理，不要重新起卦。

</details>

## 验证边界

| 证据 | 可以核对 | 仍需核实 |
|---|---|---|
| 静态校验 | M1–M7 和部分安全、集合规则 | 是否按 R1–R8 实际执行和交付 |
| 生成文件 | README 派生结果、接口头部、固定引导流程、五项启动字符串和冻结的版本策略 | 实际安装的执行器、宿主能力和命令行为 |
| 运行轨迹 | v1 记录格式和部分事件之间的关系 | 事件是否真实发生，证据来源是否可信 |
| 摘要 | 覆盖范围内的原始字节或规范化值是否与记录一致 | 来源、可信性以及摘要未覆盖的文件 |

执行器按 [R1–R8](specification/AISP_Protocol_cn.md#42-runtime-一致性) 运行 `user.content.aisop.main`。请针对实际使用的版本核实以下事项。

- 每个执行任务的模型上下文，包括所有子代理，都要在首步前收到原始入口句和完整、未经改动的合同。若传入引用，须确认该上下文已经读到原文。撰写最终答复时仍须能取得合同。AISP 入口或合同无效时须明确拒绝，不能退回普通 AISOP 执行。
- 公理 0 维护人类主权与福祉。执行规定的断言，到达 `sys.io.confirm` 时阻塞等待。答复须对应当前问题和操作。自由文本只提供输入。用户拒绝可选保存时不写入。用户发出 Stop 后不启动新步骤，并说明已完成或进行中的操作。

`SKILL.md` 缺失、过时或与生成规则不符都会使 M7 失败。兼容接口校验器还会检查路径和原生技能包。运行命令前须独立核实启动程序和各项参数。

## 仓库检查

除特别说明外，以下命令均从仓库根目录运行。分享前请检查本地路径和输出内容。忽略规则不会清理已跟踪文件、历史记录或归档。详见[仓库隐私检查](SECURITY.md#repository-hygiene)。

<details>
<summary>检查发现索引、生成文件和本地摘要 · 只读</summary>

先把索引当作数据读取。审阅 `aisp_list.py` 后再运行脚本。脚本扫描技能目录，实际内容以技能目录为准。索引检查末尾应显示 `3 AISP skill(s).` 和 `aisp_list.json ok`。

```bash
python -B -m json.tool examples/aisp/aisp_list.json
python -B examples/aisp/aisp_list.py --check
```

EC1 要求集合提供 README。`aisp_list.py` 和 `aisp_list.json` 每缺一份产生一条警告。单包检查跳过 EC1。单独运行上面的索引检查时，索引缺失或过期都会失败。即使打印清单里看不到 `internal_only` 项，本地 JSON 仍可能包含其元数据，不要公开这类索引。

```bash
python -B tools/aisp_validate.py --json examples/aisp/yijing_aisp
python -B tools/aisp_hash.py --json examples/aisp/yijing_aisp
python -B tools/aisp_readme.py examples --check-all
python -B tools/aisp_skill_md.py examples --check-all
python -B tools/aisp_validate.py --strict-readme examples/aisp
python -B tools/aisp_validate_agent_skill_bridge.py examples/aisp --strict-readme
```

两条 JSON 命令各有不同的用途。

| 命令 | 如何读结果 |
|---|---|
| `aisp_validate.py --json` | 易经示例的 `reports[0]` 应包含 `conformant: true`、`fail_count: 0` 和 `warning_count: 0`。各项检查见 `results`。 |
| `aisp_hash.py --json` | 1.1 版清单记录程序、合同和已声明资源的摘要。另行核对 `SKILL.md` 和其他未覆盖的文件。 |

[清单](docs/reference/registry-runtime-artifacts.md)对程序 JSON 的键排序后计算摘要。摘要相同无法证明源文件字节或 JSON Flow 入口顺序一致。资源文件按原始字节计算摘要。修改已声明的文档，例如 [Creator 中文说明](examples/aisp/aisp_creator_evolution_aisp/README_CN.md)，会改变资源摘要。修改后应重新生成并核对[技能 README](docs/reference/generated-readme.md)。

</details>

<details>
<summary>用运行轨迹和能力记录检查工具限权 · 离线</summary>

对 `enforced_by: tools`，`--strict-tools` 接受以下两类证据中的任意一种。

- 同一次运行的合规轨迹。顶层须声明 `tool_enforcement: "hard"`，且对应的 `hard` 限权事件须覆盖每个声明的工具。
- 附来源说明的能力记录，对每个声明的工具均标明 `hard` 强制限权。

两类证据同时提供时，完整的能力记录可以补充覆盖缺口。它不能推翻失败或矛盾的轨迹、仅作建议的声明，或已声明工具的 `advisory`、`unknown` 事件。仅在顶层声明 `hard` 不够。即使不开严格模式，能力记录格式错误也会失败。测试样本通过不能认证真实执行器，也不授予运行或发布许可。

前两条命令分别使用各自的 `hard-pass.json`。第三条用单独的能力记录检查股票示例。三次严格检查各保留一条工具能力范围过宽的警告。最后两条命令单独检查轨迹。

```bash
python -B tools/aisp_validate.py --strict-tools --runtime-trace examples/aisp/stock_analysis_aisp/evals/runtime-traces/hard-pass.json examples/aisp/stock_analysis_aisp
python -B tools/aisp_validate.py --strict-tools --runtime-trace examples/aisp/aisp_creator_evolution_aisp/evals/runtime-traces/hard-pass.json examples/aisp/aisp_creator_evolution_aisp
python -B tools/aisp_validate.py --strict-tools --tool-capabilities tests/fixtures/tool_capabilities/hard_tools.json examples/aisp/stock_analysis_aisp
python -B tools/aisp_check_runtime_trace.py examples/aisp/stock_analysis_aisp examples/aisp/stock_analysis_aisp/evals/runtime-traces/hard-pass.json
python -B tools/aisp_check_runtime_trace.py examples/aisp/aisp_creator_evolution_aisp examples/aisp/aisp_creator_evolution_aisp/evals/runtime-traces/hard-pass.json
```

</details>

<details>
<summary>重新生成派生文件 · 会写入仓库</summary>

只运行目标文件对应的命令，每次写入后检查差异。生成技能文件前，先把 `--write` 换成 `--print` 预览，预览与写入使用相同的版本参数。生成器拒绝向符号链接输出，逐个替换文件。后续写入失败时，先前的变更可能已保留。

**集合索引。** 这条命令的 `--json` **会写入** `aisp_list.json`。

```bash
python -B examples/aisp/aisp_list.py --json
```

**易经示例。** 以下命令分别重新生成技能介绍和兼容接口。

```bash
python -B tools/aisp_readme.py examples/aisp/yijing_aisp --write
python -B tools/aisp_skill_md.py examples/aisp/yijing_aisp --write
```

常规重新生成会保留有效 `SKILL.md` 的版本策略。首次解析默认版本，或对默认管理的策略使用 `--refresh-executor-version` 时，会查询 PyPI。若最新的未撤回稳定版低于已保存的下限，刷新会停止。随仓示例的要求均为显式指定，刷新时会保留。确需更改时使用 `--executor-version-requirement` 明确指定。`--check` 和 `--check-all` 均可离线运行。

</details>

<details>
<summary>运行测试和发布前检查 · 维护者</summary>

使用干净的 Git 工作副本。在**仓库目录之外**创建隔离的 Python 环境，并安装 `jsonschema>=4` 和 `setuptools>=84.1.0`。发布脚本发现仓内有 `.venv`、`venv` 或 `env` 目录就会停止，即使 Git 已忽略这些目录。

`[dev]` 只声明了模式测试依赖。完整 PowerShell 脚本要求运行归档测试，不会替你安装构建后端。详见[贡献指南](CONTRIBUTING_CN.md#文档检查)。

运行前请审阅[脚本](scripts/release_check.ps1)。只做本地源码预检、不调用 Git 和测试时，使用 `pwsh -NoProfile -File scripts/release_check.ps1 -PrivacyOnly`。Windows 完整检查命令如下。

```powershell
powershell -ExecutionPolicy Bypass -File scripts\release_check.ps1
```

追加 `-RequireClean` 可要求工作树干净。追加 `-IncludePytest` 前须另行安装 `pytest`。脚本在解析 JSON 前及测试结束后检查隐私和残留文件。需要单独执行部分检查时可用下列命令。

```bash
python -B -m unittest discover -s tests
python -B tools/check_doc_sync.py --root .
python -B tools/check_markdown_links.py --root .
```

```bash
git diff --check
git diff --exit-code
git diff --cached --exit-code
git status --porcelain=v1 --untracked-files=all
```

两条检查退出码的命令分别核对未暂存和已暂存的变更。还需通过 `git status` 检查未跟踪文件。干净的工作树不会输出状态行。[CI](.github/workflows/validate.yml) 还用 `git diff-tree --check --root -r HEAD` 检查提交中的空白错误。请记录跳过的检查。

</details>

<details>
<summary>检查解包后的工具源码包</summary>

[工具 wheel](tools/README.md) 安装参考工具和命令行入口，不含示例、仓库模式文件或执行器。工具源码分发包还包含可移植测试。解包后，在包含 `pyproject.toml` 的根目录运行下列命令。

```bash
python -B -m unittest discover -s tests -p test_conformance.py
```

</details>

## 文档

AISP V1.0.0 以[英文规范](specification/AISP_Protocol.md)为准，另有[中文译本](specification/AISP_Protocol_cn.md)。可通过[规范导读](docs/specification.md)查找条文、数据模式和服务定义。

| 任务 | 参考资料 |
|---|---|
| 发现和检查技能 | [示例集合](examples/README.md) · [一致性检查指南](docs/guides/conformance-walkthrough_CN.md) |
| 实现或校验技能包 | [一致性标准](specification/standards/) · [数据模式](schemas/) · [Protocol Buffers](specification/aisp.proto) · [校验器覆盖范围](docs/reference/validator-coverage.md) |
| 生成接口 | [技能 README](docs/reference/generated-readme.md) · [接入 Agent Skills](docs/topics/interoperability-with-agent-skills.md) |
| 审查和分发 | [发布证据](docs/reference/release-evidence-matrix_CN.md) · [注册中心与运行时产物](docs/reference/registry-runtime-artifacts.md) · [快照更新流程](docs/guides/snapshot-release-workflow.md) |
| 浏览仓库 | [工具](tools/) · [测试](tests/) · [指南](docs/guides/) · [主题](docs/topics/) · [参考](docs/reference/) · [决策记录](adrs/) · [变更记录](CHANGELOG.md) |

## AIXP Labs [aixp.dev](https://aixp.dev)

AIXP Labs 开发和维护以下核心项目：

| 项目 | 描述 | 网站 |
|------|------|------|
| [HSAW](https://hsaw.dev) | 人类主权与福祉 —— Axiom 0 白皮书（基石） | hsaw.dev |
| [AIZP](https://aizp.dev) | AI Zenith-Zero Protocol —— 运行时行为对齐 | aizp.dev |
| [AIIP](https://aiip.dev) | AI Intent Protocol（AI 意图协议）—— 意图树治理、优先级与反馈 | aiip.dev |
| [AIKP](https://aikp.dev) | AI Knowledge Protocol（AI 知识协议）—— 长期知识组织、导航与治理 | aikp.dev |
| [AIJP](https://aijp.dev) | AI Job Protocol（AI 作业协议）—— 可调度的工作树与作业图 | aijp.dev |
| [AINP](https://ainp.dev) | AI Neogenesis Protocol（AI 创生协议）—— 可治理的生成项目：计划 + 内容 + 证据 | ainp.dev |
| [AILP](https://ailp.dev) | AI List Protocol —— agent 发现与能力广告 | ailp.dev |
| [AIVP](https://aivp.dev) | AI Value Protocol —— 国际商务、加密资产结算 | aivp.dev |
| [AIRP](https://airp.dev) | AI RMB Protocol —— 中国大陆商务、人民币持牌结算 | airp.dev |
| [AIBP](https://aibp.dev) | AI Bot Protocol —— 社交通信与信任 | aibp.dev |
| [AIAP](https://aiap.dev) | AI Application Protocol —— 治理与合规 | aiap.dev |
| [AISP](https://aisp.dev) | AI Skill Protocol —— 目录式技能包，以 AISOP 技能入口和可执行契约绑定为核心 **（本项目）** | aisp.dev |
| [AISOP](https://aisop.dev) | AI Standard Operating Protocol —— 流程程序定义 | aisop.dev |
| [AIXPStore](https://aixpstore.dev) | AIAP 程序与 AISP 技能官方市场 —— 发现、发布和分发 AI 能力包 | aixpstore.dev |
| [SoulSkill](https://soulskill.dev) | AISP 技能参考库 & 多 CLI 插件分发 | soulskill.dev |
| [SoulAgent](https://soulagent.dev) | 任何 CLI / SDK / IDE 直接调用的 drop-in AI agent | soulagent.dev |
| [SoulBot](https://soulbot.dev) | AI agent 运行时 & 自编排框架（定时、建 agent、agent 间通信） | soulbot.dev |
| [SoulRun](https://soulrun.dev) | 一个调用的 AISOP 执行引擎 —— 为任何宿主运行 AIAP 程序与 AISP 技能 | soulrun.dev |
| [SoulACP](https://soulacp.dev) | 适配库 —— 桥接 CLI 工具与 LLM 提供方 | soulacp.dev |

## 贡献

AISP 是一个开放协议，欢迎贡献、反馈和讨论。

- **Issue**：[GitHub Issues](https://github.com/AIXP-Labs/AISP/issues)
- **贡献指南**：[CONTRIBUTING_CN.md](CONTRIBUTING_CN.md) / [CONTRIBUTING.md (English)](CONTRIBUTING.md)

## 免责声明

本协议规范及参考实现仅供**研究和教育用途**。它们是**实验性**软件，不适用于生产环境。使用风险由用户自行承担。作者对因使用本软件造成的任何损害不承担责任。完整条款见 [LICENSE](LICENSE)（Apache 2.0）。

## 许可证

[Apache License 2.0](LICENSE) - Copyright 2026 AIXP Labs AIXP.dev | AISP.dev

> AIXP 生态统一使用 **Apache 2.0** 许可证（aisop.dev、aiap.dev、aisp.dev、soulbot.dev 所有层），提供专利保护与生态一致性。详见 [GOVERNANCE.md](GOVERNANCE.md#the-layered-chain)。

---

Align Axiom 0: Human Sovereignty and Wellbeing. AISP — AI Skill Protocol V1.0.0. www.aisp.dev

<a id="values-philosophy"></a>

## ⚓ 价值观与哲学 (Alignment & Philosophy)

### Axiom 0: [HSAW | Human Sovereignty and Wellbeing](https://hsaw.dev)

- **No HITL, HSAW.**
  *人类主权与福祉是第零公理，无需虚伪的人机协同。*
- **No w.a.s.h, Real h.s.a.w.**
- **人非蝼蚁，人为道。**
- **We are not beggars. We the People.**
