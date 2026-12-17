# 一致性检查指南

[English](conformance-walkthrough.md)

在经过审查的 AISP 源码仓根目录开始，使用 Python 3.11 或更高版本。新技能请先[生成引导和说明](first-aisp-skill_CN.md)。参考检查器核对技能规则 M1～M7 和部分安全、生态规则。运行要求 R1～R8 另取证。

## 先读懂一份结果

```bash
python -B tools/aisp_validate.py --json examples/aisp/yijing_aisp
```

本例预期 `reports[0].id` 为 `yijing_aisp`，同一份报告中的 `conformant` 为 `true`，`fail_count` 和 `warning_count` 均为零。`results` 数组仍会包含提示信息。`FAIL` 使技能不合格，`WARN` 提醒作者复核。有警告但仍合格时，`--warnings-fail` 会使命令退出 1，报告中的判定保持原样。`--strict-readme` 会把技能说明缺失或偏离生成结果视为错误。

同一检查器可接收 JSON 文件、单个技能目录或父目录 `aisp/`。检查父目录时还会查看父目录说明、发现脚本和索引缓存，不会替你执行该脚本。

## 根据诊断找到要改的源头

| 规则 | 检查范围 | 修复方式 |
|---|---|---|
| M1 | 原始字节、身份、精确入口、图与步骤 | 使用 `AISP V1.0.0`、`Human_Sovereignty_and_Wellbeing`、`loading_mode: "node"` 和[原入口句](first-aisp-skill_CN.md)。多一个空格也有影响。同时排查语言诊断。 |
| M2 | 目录与文件 | 目录名与小写 `id` 一致，以 `_aisp` 结尾，文件名为 `aisp.aisop.json`。 |
| M3 | `user.content.aisp_contract` | 提供对象，`profile` 精确等于 `aisp.skill.v1`，触发与排除数组均非空，有明确红线。即使点名，排除条件也优先。 |
| M4 | 每条 `enforced_by` | 查机制、可达性、表达式或确认问题本身。检查每条能导致操作的路径。 |
| M5 | 每个声明资源 | 对照拼写、文件类型、作用域、模式和已声明的原始字节 SHA-256。共享路径相对 `_shared/`。不得把远程地址当作包内资源。 |
| M6 | 信任声明 | 去掉自称 `trusted`、`verified` 或 `safe` 的字段，从外部核实来源。 |
| M7 | 必需的 `SKILL.md` | 核对派生头部、固定正文与键序、五个命令字符串和冻结版本策略。旧版或被改动的文件应保留原件，审查后再重建。 |

检查器默认先查 AISP 身份。验证 AISOP 语言时，只在内存副本中把入口换成 `RUN aisop.main`。保留原 AISP 错误和语言检查器的代码、级别及位置。不得保存或执行这份适配副本。所有图目标必须在本文件内解析。

## 实例——红线绑定在何处

易经示例的 `interpret.step4:sys.assert` 指向一条完整调用，对照规定原文检查 `reading.disclaimer`。步骤绑定必须指向可达函数和实际存在的数字步骤，例如 `step4`。只能绑定整句 `sys.assert` 或 `sys.io.confirm`。绑定断言的第一个参数必须是带引号、可解析且包含变量引用的表达式。单有字面量不合格。能到达不表示每条路径都执行了这一步。最后排版后，仍须核对用户真正看到的解读正文结尾。若宿主附加了运行记录，请单独核对该记录与解读正文。用默认执行器复验时，先按[首次运行指南](run-your-first-skill_CN.md)核实 SoulRun `>=1.0.4`。

绑定 `aisop.main` 能确认主图存在，是否落实规则还需审阅流程。绑定 `tools` 要求非空的受限清单，例如 `filesystem` 覆盖文件读写。另行检查执行器实际赋予的权限。静态检查可能出现 `AISP_W_R6_TOOLS_CONDITIONAL`。启用 `--strict-tools` 且只用运行轨迹作证时，轨迹顶层须声明 `tool_enforcement: "hard"`，同一次运行中的强制限权事件还须覆盖每个声明的工具。下面的示例轨迹用于检查证据格式和内容，检查器不认证事件来源。

## 只换执行器，业务包保持原样

在 `tests/conformance/cases.json` 里对照 `valid_package` 与 `adapter_explicit`。每个用例的 `files` 把文件路径映射到 SHA-256 键。用这些键查顶层 `texts` 对象，就能找到文件内容。两份 `aisp.aisop.json` 和两份 README 各自逐字节一致。只有 `SKILL.md` 不同。下面是第二份引导的 `system.content.params`。这些名称和命令只供离线比对，请勿安装或运行。

```json
{
  "executor": "local-adapter",
  "executor_version": "adapter --version",
  "executor_command": "adapter --program \"<the folder of this SKILL.md>/aisp.aisop.json\"",
  "executor_install": "adapter-install --local",
  "executor_help": "adapter --help",
  "executor_version_policy": {
    "requirement": ">=1.2.3",
    "source": "explicit"
  }
}
```

替换时在副本中只改五个字符串和显式版本策略，保留键序、占位符、固定正文与业务合同。使用真实适配器前先审查命令和来源。对副本运行 `aisp_skill_md.py --check`，再用 `--write` 重建并核对差异。合法的第三方配置应出现 `AISP_W_M7_SKILL_MD_EXECUTOR` 警告。

第三方版本来源保留 `explicit`。在此策略下，`--write --refresh-executor-version` 会保留原要求，不查询默认提供者。`adapter_policy` 保持同一版本下限，只把来源改成 `latest_stable`。由于第三方执行器必须显式指定版本策略，检查会报 `AISP_E_M7_SKILL_MD_VERSION`。混用默认帮助命令、头部转义不规范或改动固定正文也应失败。失败时保留原件，不改用默认执行器。

下文的离线比较只检查文件与诊断。实际验收还要对同一请求逐项比较最终输出、无答复、拒绝、停止、缺能力和安装不可用时的行为与写入次数。

## 安装后再核对目录名

安装器可能按 `SKILL.md` 的 `name` 命名目录。AISP 要求技能目录名与程序的 `system.content.id` 完全一致，包括 `_aisp` 后缀。按后缀发现技能可能漏掉改名后的包。校验父目录时，参考工具会报告直接子目录里有 AISP 入口却缺少后缀的情况，不把它加入索引。这项补查略过共享目录、点号开头的目录和符号链接。请再直接检查各个已安装目录，逐个比对程序声明的 ID 与目录名。

在 Windows 临时项目的离线测试中，Gemini CLI 0.51.0 工作区安装器保留了全部 64 份文件，发现功能也找到了三个技能。安装器改了三个目录名，导致目录名与程序 ID 不符，三个包均未通过 M2。检查器也无法根据这组目录名和 ID 派生预期接口，因此 M7 报错（`AISP_E_M7_SKILL_MD_INPUT`）。各包的 `SKILL.md` 文件均未改动。

| 包目录与程序 ID | 安装后目录 | 字节相同的文件 |
|---|---|---:|
| `yijing_aisp` | `yijing` | 5 |
| `stock_analysis_aisp` | `stock-analysis` | 7 |
| `aisp_creator_evolution_aisp` | `aisp-creator-evolution` | 52 |

若目录已被改名，将完整包复制到按原 ID 新建的目录，目标已存在时就停止。保留原 ID 和 `SKILL.md`，对照相对路径和文件摘要，再用 `python -B tools/aisp_validate.py --strict-readme <技能目录>` 逐包检查。本次测试中三个副本均通过检查，未验证模型执行、其他安装模式或其他版本。

## 离线比较两种检查结果

在仓库或解压后的工具源码分发包根目录运行以下参考测试。通过 wheel 安装的工具不包含这些测试用例。

```shell
python -B -m unittest discover -s tests -p test_conformance.py
```

预期输出包含 `Ran 4 tests` 和 `OK`。四项测试覆盖 84 份包输入和 23 组轨迹。其他实现可按 `tests/conformance/README.md` 重做对照。`duplicate_scope` 里一个工具出现两次，另一个缺失。轨迹检查给出警告，严格工具检查失败。`separate_complete` 使用同样的轨迹，警告仍在，另附的能力文件覆盖两个工具，因此严格检查通过。检查过程不执行技能。

## 单独核验一次实际运行

| 运行规则 | 应取得的证据 |
|---|---|
| R1～R2 | 必经节点、真实断言与审批结果，以及失败时按声明走的错误路径。 |
| R3～R4 | 每个实际工作的模型上下文在第一步前拿到原入口句和完整、未改动的合同，合成最终交付时仍可用。无效 AISP 入口必须明确失败。 |
| R5～R6 | 陌生材料的信任决定和工具实际受限情况。执行发现脚本前优先读取索引。 |
| R7 | 按函数的 `execute_mode` 派发。省略时默认为 `inline` 并提示警告。`agent` 必须独立派发子智能体。写在图节点上的字段不能改变派发方式。 |
| R8 | 分开记录终态与交付。Stop 后不再开始新步骤。区分未处理的拒绝、超时、错误和额度耗尽。说明已发起操作的影响。 |

## 仓库检查

在已审查的源码仓中操作。跑完整测试前，准备好供模式检查使用的 `jsonschema>=4` 和供制品检查使用的 `setuptools>=84.1.0`。逐项查看跳过的测试。静态检查命令不安装依赖，也不执行技能。运行发现脚本前须单独审查。

父目录预期为 `0 fail, 4 warn`。股票示例与 Creator 各有一条工具权限过宽警告和一条强制执行取决于运行环境的警告。使用各自的严格轨迹夹具检查后，每例仅保留工具权限过宽警告。各项检查的证据范围见[发布证据矩阵](../reference/release-evidence-matrix_CN.md)。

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
git status --porcelain=v1 --untracked-files=all
python -B -m unittest discover -s tests
```

测试完成后再查一次仓库状态。`git diff --exit-code` 检查已跟踪文件中未暂存的改动。工作区干净还要求 `git status --porcelain=v1 --untracked-files=all` 无输出。

下列命令**会写入文件**。仅在有意修订源文件并审查易经程序及冻结配置后执行。检查改动并复验。

```bash
python -B examples/aisp/aisp_list.py --json
python -B tools/aisp_readme.py examples/aisp/yijing_aisp --write
python -B tools/aisp_skill_md.py examples/aisp/yijing_aisp --write
```

摘要记录内容，轨迹描述事件。采信前还须核实来源、真实强制执行和交付结果。

> Align Axiom 0: Human Sovereignty and Wellbeing. AISP — AI Skill Protocol V1.0.0. www.aisp.dev
