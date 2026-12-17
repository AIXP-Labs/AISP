# AISP V1.0.0 技能包规范

> 本文档是 [AISP_Protocol.md](AISP_Protocol.md) 的中文翻译。翻译为非规范性内容 — 如有分歧，以英文正文为准（§1.1）。

> **AISP 定义技能包，AISOP 描述任务流程，符合规范的执行器运行程序。**
>
> 宿主通过 `SKILL.md` 或集合索引发现候选技能，启动前先核对 `aisp.aisop.json` 中的完整的触发条件。

| 字段 | 值 |
|------|----|
| 协议 | `AISP V1.0.0` |
| 全名 | AI Skill Protocol（AI 技能协议）|
| 权威域 | `aisp.dev` |
| 执行基础 | `AISOP V1.0.0` |
| 规范状态 | 英文规范对技能包规则与结构具有最终解释权 |
| 核心不变量 | Axiom 0：Human Sovereignty and Wellbeing（人类主权与福祉）|

## 一眼看懂

判断技能是否适用，先读合同（§9）。了解技能将执行哪些步骤，沿 `aisop.main` 查看流程（§10）。核实实际执行情况，查看运行记录和交付结果（§4.2）。

每个原生 AISP 技能使用一个文件夹。下列文件和字段定义技能包及其接口。

- `aisp.aisop.json` 是可执行 AISOP 程序的固定文件名。
- `user.content.aisp_contract` 是程序中 user 消息内的 JSON 对象，存放可由机器核验的技能合同。
- 可选资源包括数据、脚本和共享文件。在 `aisp_contract.resources` 中声明资源。独立分发时须将共享文件打包到技能目录内（§13）。
- `SKILL.md` 是在同一文件夹内自动生成的必需 Agent Skills 兼容接口（M7）。其中的固定引导流程将执行交给执行器。宿主不得自行演绎业务步骤。
- `README.md` 介绍该技能。建议自动生成此文件（EC8）。参考检查器启用 `--strict-readme` 时要求提供此文件。

绑定标出检查位置。检查是否生效取决于实际路径和执行器是否履行检查（§10）。包不能自行证明可信。

## 如何阅读本文档

| 读者 | 建议路径 |
|------|----------|
| 第一次了解 AISP | 先读 §§0-4，再跟读 §22 的[完整示例](#22-完整示例) |
| 技能作者 | 从[技能包结构](#5-技能包结构)开始读 §§5-13，再核对 §§20-23 |
| 校验器实现者 | 阅读 §§4、8-13、17 和一致性标准。先看 [M1–M7](#41-技能一致性must) 和 [AISOP 校验](#43-开放世界-aisop-兼容性)。 |
| 运行时实现者 | 对照 [R1–R8](#42-runtime-一致性)、§§14-17 和 `AISP_Standard.core` |
| 注册中心或分发工具实现者 | 阅读 §§17、20-21、附录 B 和注册中心及运行时的产物说明。参见[互操作](#20-互操作)与[生命周期](#21-生命周期)。 |

## 目录

**第一部分：协议基础**

- [0. Axiom 0：人类主权与福祉](#0-公理)
- [1. 协议声明](#1-协议声明)
- [2. 核心定义：什么是 AISP 技能](#2-核心定义)
- [3. 定位：vs Agent Skills；建于 AISOP](#3-定位)
- [4. 一致性与术语](#4-一致性与术语)

**第二部分：技能包结构**

- [5. 技能包结构：folder-per-skill、_aisp、_shared](#5-技能包结构)
- [6. aisp/ 目录：README、aisp_list.py、aisp_list.json](#6-aisp-目录)
- [7. 技能文件：aisp.aisop.json（两层）](#7-技能文件)

**第三部分：技能合同**

- [8. aisp_contract 字段](#8-aisp_contract-字段)
- [9. invocation：触发](#9-invocation触发)
- [10. non_negotiable + enforced_by：红线绑定](#10-non_negotiable--enforced_by红线绑定)
- [11. discovery：发现元数据](#11-discovery发现元数据)
- [12. risk_level：风险](#12-risk_level风险)
- [13. resources：资源](#13-resources资源)

**第四部分：执行与披露**

- [14. 模型看到什么：合同在 user 消息](#14-模型看到什么)
- [15. Tier A 归位：functions / sys.*](#15-tier-a-归位)
- [16. 发现与渐进披露](#16-发现与渐进披露)

**第五部分：安全、命名与版本**

- [17. 安全与信任模型](#17-安全与信任模型)
- [18. 命名规则](#18-命名规则)
- [19. 版本：标记与底座](#19-版本)

**第六部分：互操作与生命周期**

- [20. 互操作：必需的 Agent Skills 兼容接口](#20-互操作)
- [21. 生命周期：生成 / 进化 / 分发](#21-生命周期)

**第七部分：示例与诚实**

- [22. 完整示例：yijing_aisp](#22-完整示例)
- [23. 一致性检查清单](#23-一致性检查清单)
- [24. 诚实边界](#24-诚实边界)
- [25. 常见错误](#25-常见错误)

**附录**

- [附录 A：aisp_contract 骨架](#附录-aaisp_contract-骨架)
- [附录 B：目录骨架](#附录-b目录骨架)
- [附录 C：aisp_list.py 零依赖参考实现](#附录-caisp_listpy零依赖参考实现)
- [附录 D：aisp_list.json 索引格式](#附录-daisp_listjson索引格式)
- [附录 E：参考资料](#附录-e参考资料)
- [附录 F：最简口号](#附录-f最简口号)
- [附录 G：完整 SKILL.md](#附录-g完整-skillmd)

## 第一部分：协议基础

## 0. 公理

### Axiom 0：Human Sovereignty and Wellbeing（人类主权与福祉）

每个 AISP 技能都在 Axiom 0 之下运行——它继承自 AISP 所建之上的 AISOP 执行层（并最终源自最高公理 HSAW）。本协议承认以下不可撤销的前提：

1. **人类主权优先**：技能为人服务、绝不削弱人类控制权；对每一次触发、流程与动作的最终权威属于人类。
2. **福祉不可妥协**：技能不得损害人类的身心健康、尊严或自由；当指令与人类福祉冲突时，福祉优先。
3. **透明与可问责**：技能行为必须可理解、可追溯、可被质疑；隐藏意图或逃避责任违反本公理。
4. **不作恶（Do No Harm）**：无论指令来源，技能不得欺骗、操纵、伤害或剥削人类。

操作后果：

- Axiom 0 不可被任何技能、`aisp_contract`、`instruction`、进化或协议扩展覆盖。
- 每个合规 AISP runtime MUST 以最高执行优先级强制它。
- 其执行层保证是 `sys.io.confirm`：强制阻塞、不可侵犯（SE7）。
- 它在所有 AISP 版本间不可变（[ADR-006](https://github.com/AIXP-Labs/AISP/blob/main/adrs/adr-006-axiom-0-immutability.md)）。
- 每个技能以固定字段 `"axiom_0": "Human_Sovereignty_and_Wellbeing"` 承载（M1）。

平台政策优先级见 §8.1；完整论述见 [Axiom 0](https://github.com/AIXP-Labs/AISP/blob/main/docs/topics/axiom-0.md) 主题文。

---

## 1. 协议声明

```
AISP 技能包规范
Protocol: AISP V1.0.0
Authority: aisp.dev
Execution Base: aisop.dev
Axiom 0: Human Sovereignty and Wellbeing

本文档定义 AISP 技能的技能包规范，包括：
- folder-per-skill 结构与 _aisp 后缀
- 两层（Tier A 执行 / Tier S 合同）
- aisp_contract schema 及其在 user 消息中的位置
- enforced_by 红线绑定（policy-as-code）
- 必需的生成式 SKILL.md 兼容接口，以及只能通过执行器运行的要求
- 发现、渐进披露、安全、命名、版本与生命周期

每个 AISP 技能 MUST 按 §4.1 的入口规则满足 AISOP V1.0.0。
.aisop.json 语言本身由 AISOP 治理，不在本文档定义。
```

### 1.1 规范性工件及其角色

各类文件的效力范围如下。

| 工件 | 角色 | 权威性 |
|------|------|--------|
| `AISP_Protocol.md` | 技能包结构、合同与规则 | **以英文正文为准**。`AISP_Protocol_cn.md` 是非规范性译文。 |
| `standards/AISP_Standard.*.aisop.json` | 形式化一致性规则定义（M / R / SE / EC 系列）| 对可机器核验的规则语义**权威** |
| `schemas/*.schema.json` | 对应原生 JSON 工件中覆盖的结构 | 定义这些 JSON 约束，不替代完整技能包或运行期校验 |
| `aisp.proto` | 发现与一致性服务的传输对象及 API | 对这些服务的线格式类型与 API 签名**权威** |

**冲突处理。** 协议规则和包结构以英文正文为准。按待检查的对象选用对应的模式文件。

| 原生 JSON 输入 | 参考模式文件 |
|---|---|
| 单独取出的 `user.content.aisp_contract` 对象 | `aisp-contract-v1.schema.json` |
| 运行轨迹 | `runtime-trace-v1.schema.json` |
| 工具能力声明 | `tool-capabilities-v1.schema.json` |
| 注册中心清单 | `registry-manifest-v1.schema.json` |

这四份模式文件均不校验完整的 `aisp.aisop.json` 或 `aisp_list.json`。模式检查无法核实磁盘文件、跨文件一致性或实际执行情况。发现与一致性服务使用 `aisp.proto`。原生文件的格式不由 Protobuf 和 ProtoJSON 的字段及枚举值决定。

> AISOP 定义图语法和 `sys.*` 行为。AISP 定义技能如何打包、发现、调用、演进和分发，不绑定特定工具。

---

## 2. 核心定义

> AISOP 是技能书写的语言。**AISP 是包。**

一个**原生 AISP 技能**在同一文件夹中包含一个 AISOP 程序 `aisp.aisop.json` 和必需的自动生成文件 `SKILL.md`。业务能力仅由该程序定义。程序还声明所用资源，包括对共享文件的依赖（§13）。兼容接口通过 Agent Skills 标准将智能体平台接入符合 AISP/AISOP 要求的执行器。

```text
原生 AISP 技能 =
    一个文件夹（文件夹名 = id，MUST 以 _aisp 结尾）
  + aisp.aisop.json（AISOP 程序：合同 + 执行图 + 节点 + sys.*）
  + SKILL.md（必需的生成式 Agent Skills 兼容接口，M7）
  + 可选资源（data/ scripts/ … 在 aisp_contract.resources 中声明）
```

| 概念 | 类比 | 定义 |
|------|------|------|
| **AISOP** | 编程语言（Python）| 执行语言 — `.aisop.json` 文件、Mermaid/JSON 流程、`sys.*` 调用。AISP 的唯一底座。 |
| **AISP** | 包格式 + 清单（npm 包、一个 Skill）| 本协议 — 把 AISOP 程序打包成可发现、可治理的技能 |
| **AISP 技能** | 一个包 | 符合本规范的 `<id>/` 文件夹。在集合中位于 `aisp/` 下。 |

AISP 规定附加的 `aisp_contract` 和 `license` 成员、精确入口句、单程序文件、工具名含义（§10）、路径解析及输入（§13）。其余沿用 AISOP 的默认规则。两份规范均留给实现选择的行为由执行器说明。

### 2.1 技能即程序

Agent Skills（`SKILL.md`）提供标准发现和兼容接口；AISP 的可执行业务主体仍是 `aisp.aisop.json`。所有合规包 MUST 包含生成的同目录 `SKILL.md`（§20），即使运行时直接读取技能包也不例外。引导程序有固定接口逻辑，不复制技能业务函数。技能 MUST 由合规执行器运行；宿主 MUST NOT 绕开执行器自行执行或续跑业务程序。

```text
命名约定：
  .aisop.json     →  AISOP 语言格式标识（技能本体）
  aisp.aisop.json →  固定技能文件名（众所周知名，类比 SKILL.md / package.json）
  _aisp           →  技能文件夹类型标识（文件夹名 == id，以 _aisp 结尾）
  aisp_contract   →  技能合同（user 消息里的真 object）
```

---

## 3. 定位

### 3.1 与 Agent Skills（互补，非替代）

| | Agent Skills（`SKILL.md`）| **AISP（本协议）** |
|---|---|---|
| 本质 | 自然语言指令与渐进披露 | **带有明确约束的可执行流程**（AISOP 图，`enforced_by` 将规则绑定到步骤、图或工具清单，见 §10） |
| 标准性 | 跨厂商开放标准 | AISP 技能包规则，加上**必需的生成式 `SKILL.md` 兼容接口** |
| 关系 | — | **互补**：AISOP 承载可执行业务程序，Agent Skills 接口桥接宿主并将执行交给执行器 |

对外短版：**"AISP 是以 AISOP 为执行基础、借 Agent Skills 标准桥接的可治理技能包。"**

### 3.2 生态分层

```text
HSAW / Axiom 0      人类主权与福祉（最高约束）
      ↓
AISOP（执行）        如何写一个可执行 AI 程序（.aisop.json）
      ↓
AISP（技能包）        把 AISOP 程序打包成可发现/触发/治理/分发的技能单元
```

> AISP 定义**技能包**，使用 AISOP 执行。技能的生成、演进、分发和登记均由 AISP 自行规定，不限定工具，也不委托给其他协议。

### 3.3 可执行 Skill IR

`aisp.aisop.json` 中的图描述工作，合同说明技能何时适用及规则在哪里检查。自然语言指令指导模型。绑定要阻止执行，执行器必须到达相应检查点并落实检查。

---

## 4. 一致性与术语

关键词 **MUST / SHOULD / MAY** 按 RFC 2119 解读。

### 4.1 技能一致性（MUST）

合规技能须满足以下七条规则。

- **M1** 顶层数组 MUST 恰有两条消息，依次为 `system` 和 `user`，各自的 `content` 均为对象。按 §4.3 替换入口后，两条消息 MUST 构成独立的 AISOP V1.0.0 程序。`system.content` 的必填字段包括 `protocol`（严格为 `AISP V1.0.0`）、`axiom_0`（§0）、三个非空白字符串 `id`、`name` 和 `version`、`flow_format`（`mermaid`、`jsonflow` 或 `hybrid`）以及 `loading_mode`（严格为 `node`）。SHOULD 提供 `license`。解码后的 `user.content.instruction` MUST 与下句逐字一致，首尾不得有任何其他字符。

  ```text
  STRICTLY OBEY aisp_contract; its non_negotiable rules are inviolable; then RUN aisop.main
  ```

- **M2** 在集合中登记的技能 MUST 位于 `aisp/<id>/aisp.aisop.json`（§18）。集合内的技能与独立草稿均 MUST 使用文件名 `aisp.aisop.json`，直接父目录名 MUST 等于 `system.content.id` 且以 `_aisp` 结尾。单包检查不证明该包在集合中的位置正确。
- **M3** `user.content.aisp_contract` MUST 是对象，`profile` 精确为 `aisp.skill.v1`，并包含 `invocation` 和 `non_negotiable`（§8）。
- **M4** 每项 `non_negotiable[].enforced_by` MUST 按 §10 解析。绑定步骤时要求对应的断言或确认调用完整、可达。
- **M5** 每项声明资源 MUST 是存在、名称准确、位于所声明根目录内的普通文件。路径和可选摘要 MUST 符合 §13、§17。
- **M6** 技能 MUST NOT 自报信任（`trusted`/`verified`/`safe`）— 信任由消费方判（§17）。
- **M7** 技能 MUST 含生成的同目录 `SKILL.md`：（1）文件存在；（2）`name`、`description`、外层 `license` 与技能派生值一致；（3）metadata 与固定引导正文和生成器一致，仅允许 `params` 中五项启动字符串及合法的冻结版本策略 `executor_version_policy` 不同（§20）。缺失、旧版、损坏或漂移均 FAIL。EC7 是旧互操作编号的兼容映射，不是缺文件豁免。

### 4.2 Runtime 一致性

AISP 技能 MUST 通过可用且符合 AISP/AISOP 运行要求的执行器运行。参考引导程序默认使用 **SoulRun**（`soulrun.dev`），也允许其他合规执行器，包括宿主内嵌的运行时。宿主 MUST NOT 绕过执行器自行执行或续跑 `aisp.aisop.json`。通过执行器正规接口读取程序、合同、节点、资源（例如 `soulrun --program`），以及用户要求的代码审查，不在禁止之列。

R1～R8 规定运行时行为。引导命令及冻结的版本策略仅提供参考启动配置，不能认证执行器，也不要求所有内嵌运行时提供同一种接口。执行器必须守住阻塞式人类确认门、红线和 `execute_mode: "agent"` 的独立子代理派发。执行器未安装时，安装确认依赖宿主自己的确认/权限控制，不能声称由尚不存在的执行器硬性守门。

**如何判断结果。** 静态校验检查版本策略的格式，无法确认实际安装了什么或执行器是否兼容。先按 §20.1 判断探测结果，再单独核对运行情况。

| 观察到的情况 | 如何判断 |
|---|---|
| 执行器报告的软件包版本符合要求 | 安装检查通过。触发条件和业务审批仍然适用。 |
| 命令退出码为 `0` | 查看运行记录。执行器可能只准备好一个回合，或已暂停等待决定。 |
| 正在等待确认 | 会话仍处于活动状态。等待本身不构成批准。 |
| 运行已结束 | 分别报告终态和已核实的产物（R8）。正常结束也可能没有交付所请求的结果。 |
| 运行失败 | 报告失败。不得据此擅自重装或升级。 |

默认引导程序不加 `--session-id`。同一项目/运行目录的同一默认作用域只支持一个活动会话，等待用户答复也算活动；多个窗口轮流发消息不构成隔离。并发对话须由宿主提供稳定隔离，或使用不同项目/运行目录。完整执行器兼容性测试不属于本次改版。

- **R1（MUST）** AISP 运行时 MUST 读取 `user.content.aisp_contract` 作为技能合同。MUST NOT 跳过 `aisop.main` 的必经节点。MUST NOT 绕过 `sys.io.confirm`、自动批准或用普通提示语代替它（Axiom 0、SE7）。拒绝和超时均不授权执行该操作。
- **R2（MUST）** 到达绑定的断言或确认步骤时，执行器 MUST 亲自执行检查。失败后只能按 AISOP 的错误路由继续。模型自述不能代替执行检查。
- **R3（MUST）** 在模型上下文执行首个步骤前，执行器 MUST 向其提供原入口句和完整未改的业务合同。每个实际工作的子代理也适用。若仅提供引用，执行器 MUST 确保该上下文在执行前已读取内容。编写用户可见文字时，包括最终答复，合同 MUST 仍然可用。
- **R4（MUST）** 执行器 MUST 识别 AISP 协议声明、精确入口和合同版本。已声明 AISP 而入口或合同无效时 MUST 明确报错，MUST NOT 降级成普通 AISOP 程序。执行器 MUST 接受两个消息内容中的 AISP 附加成员。
- **R5（SHOULD）** 运行时处理不可信技能或资源前 SHOULD 请用户确认是否信任。SHOULD 优先读 `aisp_list.json`（不执行脚本，§16）。
- **R6（SHOULD）** 运行时 SHOULD 声明工具权限限制是强制执行还是仅供提示。若仅供提示，MUST NOT 将 `enforced_by: tools` 视为强制保证。
- **R7（MUST）** 执行器 MUST 遵守函数上的 `execute_mode`。`inline`（默认）在当前上下文运行。`agent` 必须独立派发子代理，缺少能力时 MUST NOT 改为内联执行。其他显式取值均无效。图节点上的同名字段不控制派发。
- **R8（MUST）** 分别报告执行如何结束、实际交付了什么。区分正常完成、主动停止、未处理的拒绝或超时、出错（节点与类型）和触及上限（指出哪项上限）。错误被处理后，流程可能正常结束却没有交付。收到 Stop 后不得再启动步骤。如实说明已完成或仍在进行的影响。

**参考工具如何检查证据。** 通过表示所提供的记录满足以下检查，不能证明记录真实或执行器全面合规。

- **工具强制执行（R6）。** 对于 `enforced_by: tools`，参考校验器的 `--strict-tools` 检查接受符合条件的运行轨迹或工具能力声明。单凭轨迹时，`tool_enforcement` 要为 `hard`，且同一次运行须为每种声明的工具提供匹配的强制执行事件。工具能力声明要注明来源，并覆盖每种声明工具的强制执行能力。它可以补齐覆盖缺口，但不能抵消无效轨迹、技能不匹配、明确声明仅作建议的执行方式，或声明工具上出现的 `advisory` 或 `unknown` 事件。
- **派发（R7）。** 检查器要求每个声明为 `agent` 的函数都有匹配的派发证据。一次运行只走了一条分支，可能导致覆盖检查失败，不能据此认定函数被内联执行。派发冲突会直接判失败。对已知内联函数（含默认内联），每条已有事件的 `mode` 和 `dispatched_as` 都须表明内联，但无须每个内联函数都有事件。合成覆盖用例与单次实际运行应分开报告。

### 4.3 开放世界 AISOP 兼容性

替换入口之前，先按 AISOP §1 检查原始字节。拒绝无效 UTF-8、重复键、尾随内容、孤立代理项、非有限数及解码后绝对值超过 2⁵³−1 的数，包括小数和指数形式。同时适用 §17。

先检查原始 AISP 身份。在独立的内存副本中，**仅将** `user.content.instruction` 换为 `RUN aisop.main`，按独立 AISOP 程序校验。保留原有全部错误。结构允许时，即使入口错误也继续语言检查。副本 MUST NOT 保存或执行。所有图目标 MUST 在同一文件解析。保留语言检查的错误与警告等级、诊断码、位置和相对顺序。不得隐式启用可选的严格调用档。

普通 AISOP 入口检查会拒绝 AISP 原始入口句。仅凭这一结果无法判定 AISP 一致性。对解析完整的图，参考检查器会就节点不可达、缺少终点、工作节点缺少函数发出警告。其中缺少函数的警告不适用于终点、委托节点和子图调用。部分解析不足以得出这些结论。

§4.3 说明如何在保留 AISP 扩展字段的情况下检查 AISOP 语法。封闭式检查器可能拒绝陌生字段或 AISP 的协议标记。运行时另按 R4 核实原始身份、入口句和合同格式，核实失败不得改作普通 AISOP 运行（§24）。

### 4.4 术语

| 术语 | 含义 |
|------|------|
| 技能包（skill package）| `<id>/` 文件夹整体（集合中为 `aisp/<id>/`） |
| 技能文件 | `aisp.aisop.json`（AISOP 程序）|
| 技能合同（`aisp_contract`） | `user.content.aisp_contract`（JSON 对象） |
| Tier A / Tier S | 执行层（`aisop.main` / `functions` / `sys.*`）与合同层（`aisp_contract`） |
| Agent Skills 兼容接口（桥接口）| 必需的生成式同目录 `SKILL.md`，包含固定引导程序，不是业务真相源 |
| Executor（执行器）| 按 AISP/AISOP 运行要求执行技能的程序；不绑定厂商，默认 SoulRun |

---

## 第二部分：技能包结构

## 5. 技能包结构

**每个技能独占一个文件夹，入口文件名固定为 `aisp.aisop.json`。文件夹名与 `id` 相同，MUST 以 `_aisp` 结尾，沿用 AIAP 的 `_aiap` 命名约定。**

```text
aisp/                          # 可见目录（非隐藏），AI/人/bash 可直接浏览
  README.md                    # MUST：AISP 用法介绍（什么是 / 怎么发现 / 怎么跑 / 怎么加）
  aisp_list.py                 # Python 发现脚本（--json 重新生成索引）
  aisp_list.json               # 仅缓存发现所需的字段（§6）
  yijing_aisp/                 # 文件夹名 = id "yijing_aisp"（MUST 以 _aisp 结尾）
    aisp.aisop.json            # 固定文件名（技能 = 一个 AISOP 程序）
    SKILL.md                   # MUST：生成式 Agent Skills 兼容接口
    README.md                  # SHOULD 由 aisp.aisop.json 生成，用于介绍技能
    data/
      hexagrams.json
      interpretation_guide.md
  stock_analysis_aisp/
    aisp.aisop.json
    SKILL.md
    README.md
    data/finance_terms.md
    data/sample_prices.csv
    scripts/indicators.py
  _shared/                     # 跨技能共享资源（非技能文件夹，不带 _aisp）
    finance_terms.md
```

规则：

1. 集合中每个技能占用 `aisp/` 下的一个 `<id>/` 文件夹。单独分发依赖共享资源的技能前，遵循 §13 的要求。
2. 文件名固定 `aisp.aisop.json`（众所周知名，类比 `SKILL.md`/`package.json`）；本质是 `.aisop.json`，扩展名遵 AISOP。
3. **文件夹名 = `id` 且 MUST 以 `_aisp` 结尾**（§18）；后缀让技能夹自识别、并把 `_shared/` 等非技能夹天然排除。
4. **资源布局自定义**（`data/`/`scripts/`/…），由 `aisp_contract.resources` 声明；不强制固定子夹。
5. 单技能 `README.md` SHOULD 由 `aisp.aisop.json` 生成。EC8 在严格或发布配置下将此项视为 MUST。文件缺失、手写或过期，来源标记错误或生成器标记不受支持时，参考校验器默认发出警告，启用 `--strict-readme` 时判失败。技能定义仍以程序为准。集合级 README 的独立要求见 §6。
6. `_shared/` 放共享资源（`scope: "shared"`）。
7. 每个合规包 MUST 含生成的同目录 `SKILL.md` 兼容接口（M7、§20），不存在作者 opt-out 豁免。
8. 发现技能时，优先将 `aisp/aisp_list.json` 作为数据读取。只有在审查并信任脚本后，才从 `aisp/` 的上级目录运行 `python -B aisp/aisp_list.py`。否则可直接扫描 `aisp/*_aisp/aisp.aisop.json`（§16）。

---

## 6. `aisp/` 目录

| 文件 | 级别 | 作用 |
|------|------|------|
| `README.md` | **MUST** | 向人/AI 介绍：这是什么、怎么发现、怎么跑、怎么加技能（发现契约的人读版）|
| `aisp_list.json` | SHOULD | 索引缓存含 `id`、`name`、`summary`、`path`、`category`、`tags`、`mode`、`when_to_use`、`when_not_to_use` 和 `risk_level` |
| `aisp_list.py` | SHOULD | 附录 C 的脚本打印列表时隐藏 `internal_only` 项。用 `--json` 写入完整内部索引，再单独用 `--check` 只读核对。 |

**权威来源。** 以技能文件夹为准。发现缓存 `aisp_list.json` 不含可执行步骤或完整合同。怀疑缓存过期时，查看原程序，或使用可信的 `aisp_list.py` 重新生成缓存（§4.2 R5）。

单技能 `README.md` 是生成的技能包介绍。README 检查通过只证明它与 `aisp.aisop.json` 一致，不证明可信、安全或获得注册中心认可。通用宿主 MUST 经兼容接口将执行交给合规执行器；没有执行器就停止。README 散文不授权 best-effort 自行执行，也不能替代外部 provenance/用户信任门。

---

## 7. 技能文件

`aisp.aisop.json` 是一个 AISOP 程序，内含两层：

| 层 | 装什么 | 放哪 |
|----|--------|------|
| **Tier A（执行，重）** | 流程/步骤/角色/原则/知识/约束/失败/确认/校验/结构化输出/资源读取/工具/状态 | `aisop.main` + `functions` + `sys.*` + `tools`/`params` |
| **Tier S（合同，瘦）** | 触发、红线绑定、发现、风险、资源清单 | `user.content.aisp_contract`（JSON 对象）|

合同只装"流程层做不到 / 消费方需预先知道"的；其余归位 Tier A（§15）。

提供 `system.content.summary`、`description`、`license`、`system_prompt` 或 `user.content.user_input` 时，取值 MUST 为字符串。`system.content.params` 为 AISOP 类型声明对象（§13.2）。`tools` 为非空白字符串数组。除非绑定要求受限列表，允许省略或使用空数组。许可缺失或空白时给予警告。填写了许可不代表许可经过认证。

---

## 第三部分：技能合同

## 8. `aisp_contract` 字段

技能合同是 JSON 对象 **`user.content.aisp_contract`**，与 user 消息中的 `instruction`、`user_input`、`aisop` 和 `functions` 同级。固定的 `instruction` 要求模型遵守合同（§14）。程序元数据与声明（如 `id`、`name`、`version`、`license`、`tools` 和 `params`）保留在 `system.content` 中。

下方是含占位符、可选标记及候选值的字段记法，不是合法 JSON 或可运行合同。具体程序见 §22。

```text
{
  "profile": "aisp.skill.v1",
  "invocation": { "mode": "auto_or_manual", "when_to_use": ["string"], "when_not_to_use": ["string"] },
  "non_negotiable": [ { "rule": "string (NL)", "enforced_by": "<node>.stepN:<mechanism> | aisop.main | tools" } ],
  "discovery": { "category": "string", "tags": ["string"] },
  "risk_level": "low | medium | high | critical",
  "resources": [
    { "id": "string", "path": "relative/path", "kind": "data|script|reference|asset|template|…", "mode": "read_only|execute_only|read_and_execute", "when": "string?", "scope": "skill|shared?", "sha256": "64 hex digits?", "requires_tools": ["string"]? }
  ]
}
```

| 字段 | 必填 | 说明 |
|------|------|------|
| `profile` | MUST | 精确为 `aisp.skill.v1` |
| `invocation` | MUST | 触发（§9）|
| `non_negotiable` | MUST | 红线 + `enforced_by`（§10）|
| `discovery` | SHOULD | category/tags（§11）|
| `risk_level` | SHOULD | 风险分级（§12）|
| `resources` | MAY | 资源清单（§13）|

合同 MUST 是 user 消息中的 JSON 对象。执行器必须按 R3 交付该对象。存为 JSON 字符串或在提示词中重复合同都不能履行这一义务。

将 `summary`、`description`、`version` 和 `license` 保留在 `system.content` 中，避免在合同中重复。作者 SHOULD 明确声明 `license`（M1）。参考生成器默认使用 `Apache-2.0`。条件与规则使用自然语言。标识符、绑定、枚举和摘要遵循各自规定的语法。

### 8.1 平台政策优先级

> `aisp_contract` 仅在 AISP 执行上下文内具有权威。它**不覆盖**平台级 system/developer/安全/法律/政策指令。在通用消息层级（system/developer > user > assistant）中，合同位于 user 消息，是技能层权威、非平台最高权威。强硬 `instruction`(`STRICTLY OBEY aisp_contract …`) 只把模型绑定到技能自身规则，绝不授权绕过平台或安全策略。

合同的权威是**有作用域的**：它治理技能**如何运行**（哪些红线成立、哪些节点必经），而非授权覆盖宿主平台自己的 system/developer/安全/法律/政策层。合同放在 user 消息，**结构上**就低于平台的更高优先级指令——这是设计如此。强硬 `instruction` 提升模型对技能 `non_negotiable` 规则的遵从度；它不是越狱令牌。

### 8.2 `system_prompt` 冲突规则

> `system_prompt` MAY 为空。若非空，MUST NOT 与 `aisp_contract`、`aisop.main` 或 `functions` 冲突。MUST NOT 将 `aisp_contract` 复制进 `system_prompt`，包括以 JSON 字符串形式复制。

`system_prompt` 是 `system.content` 中可选的行为说明。触发、红线、发现、风险与资源清单以合同为准，执行以 `aisop.main` 和 `functions` 为准。非空的 `system_prompt` 可承载模型系统提示，但 MUST NOT 复述这两层内容或与其冲突，也 MUST NOT 以转义 JSON 字符串形式承载合同。

---

## 9. `invocation`（触发）

触发发生在执行**之前**（"该不该启动这个技能"），AISOP 流程天生表达不了，故在合同。

| 子字段 | 必填 | 说明 |
|--------|------|------|
| `mode` | SHOULD | `manual_only` / `auto_or_manual` / `auto_preferred` / `internal_only` |
| `when_to_use` | MUST | 触发条件（结构化、可路由）|
| `when_not_to_use` | MUST | 排除条件。与 `when_to_use` 冲突时，排除条件优先。 |

两个条件数组 MUST 非空且元素为字符串。调用前检查完整条件。触发与排除冲突时排除优先，点名也不例外。条件不明，先询问用户。

| 模式 | 选择 |
|---|---|
| `auto_or_manual` | 省略时的默认值。符合条件可自动启动或由用户点名。 |
| `auto_preferred` | 同上，多个技能适用时提示优先，宿主仍有选择权。 |
| `manual_only` | 仅在用户明确点名时启动。 |
| `internal_only` | 保留在作者内部索引。外部列表、自动发现及对外分发视图隐藏。只允许在确定属于作者内部的范围内点名启动。无法确定时不得公开或启动。 |

引导程序的 `auto_or_manual` 模式和 `medium` 风险等级描述的是启动过程。业务技能的模式、完整条件和风险等级要从 `user.content.aisp_contract` 核对。生成的简介不含模式，也可能省略部分排除条件（§20）。点名调用不构成业务操作授权。

---

## 10. `non_negotiable` + `enforced_by`（红线绑定）

`non_negotiable` MUST 是非空数组。每项都将非空的自然语言字符串 `rule` 与一个 `enforced_by` 引用配对。引用只可采用以下三种形式之一。

| 形式 | 必要检查 |
|---|---|
| `<node>.stepN:sys.assert` 或 `<node>.stepN:sys.io.confirm` | 函数及数字执行步骤存在。整句调用与指定机制精确一致。N 从 1 起，不带前导零。 |
| `aisop.main` | 主图存在。检查器不能从拓扑推断自然语言规则已经得到落实。 |
| `tools` | 受限的允许列表非空。仅当执行器实际阻止未列出的工具时才构成运行约束（§4.2 R6）。 |

绑定到 `aisop.main` 的规则用于指导模型。静态检查只核实主图存在。保护用户的规则应绑定到实际核对该条件的 `sys.io.confirm` 或 `sys.assert` 步骤。R1 仍要求执行所有必经节点，R2 要求执行器在到达绑定步骤时执行相应的检查。

每张 JSON Flow 图（含子图）都以首个声明的节点为入口。分析可达性时保留声明顺序。只重排键的顺序就可能改变入口，而按键排序计算的摘要保持不变（§20.2）。

绑定步骤的函数 MUST 从 `aisop.main` 起点可达。追踪普通边、分支边、错误边、适用的 `on_error` 目标、以 `RUN`、图标签或委派调用的同文件子图，以及可达 `map` 的迭代器。`wait_for` 等待关系不执行目标。已证不可达的绑定判失败。解析不完整时报告限制，不能声称已证可达。绑定断言的首个参数 MUST 是带引号的表达式，能按 AISOP §6.11 解析并包含实际变量引用。字符串字面量中的名称不算引用。

对于 `tools` 绑定，`filesystem` 覆盖 `sys.io.read` 和 `sys.io.write`，`shell` 覆盖 `sys.run`、`sys.run.bg` 和 `sys.run.timeout`，`code` 覆盖 `sys.code.exec`。对于可静态识别的上述调用，如果列表中缺少对应的**组名**，则拒绝。例如 `sys.io.write` 需要 `filesystem`。其他工具名代表相应的宿主工具。其他系统调用无须按本条声明组名。检查器 SHOULD 就宽泛的 `shell` 或 `code` 访问发出警告。

可达的步骤未必每条路径都经过。语法正确的表达式也可能没有实际约束。涉及交付内容的规则 SHOULD 在最后一次可能改变内容之后核对。执行器再次渲染时，须另验实际交付。

---

## 11. `discovery`（发现元数据）

| 子字段 | 说明 |
|--------|------|
| `category` | 表示顶层分类的字符串，用于注册和路由 |
| `tags` | 用于注册表检索的字符串数组 |

`discovery` 对象为 `aisp_list.json`、注册表和路由提供元数据。没有注册表时可省略该对象。

---

## 12. `risk_level`（风险）

用一个 `risk_level` 表示技能的风险，供路由、信任评估和注册中心决策使用。按技能涉及的操作选择等级。

| 等级 | 适用范围 |
|---|---|
| `low` | 只读分析或生成内容 |
| `medium` | 本地写入、运行本地脚本或进行非破坏性变更 |
| `high` | 删除、部署、对外发送数据、涉及凭据或影响生产环境 |
| `critical` | 涉及法律、医疗、金融或人身安全的事项，或不可逆的高影响操作。须人工审查或禁止自主执行。 |

仅声明风险等级无法强制执行约束。使用 `sys.io.confirm`、`sys.assert` 等 `sys.*` 调用、`tools` 声明和运行时策略落实相应约束。

---

## 13. `resources`（资源）

**resources = 清单（inventory）；functions = 使用（usage）。** 字段声明"有哪些、在哪、什么类型、读还是执行"；节点用 `sys.io.read`/`sys.run` 实际使用。

| 子字段 | 必填 | 说明 |
|--------|------|------|
| `id` | MUST | 标识资源的非空字符串 |
| `path` | MUST | 相对路径（`scope:skill` 相对技能夹；`scope:shared` 相对 `_shared/`）|
| `kind` | MUST | **开放词**：data/script/reference/asset/template/… |
| `mode` | MUST | **受控枚举**：`read_only`/`execute_only`/`read_and_execute`（门控行为）|
| `when` | MAY | 描述资源加载时机的字符串 |
| `scope` | MAY | `skill`（默认）/ `shared` |
| `sha256` | MAY | 文件原始字节的 SHA-256 摘要，以 64 个十六进制字符表示（大小写均可） |
| `requires_tools` | MAY | 字符串数组，列出脚本需要的工具名称 |

包内布局可以自定。以 `resources` 为准识别资源，校验器 SHOULD 对未声明的资源文件发出警告。`kind` 可扩展，`mode` 仅限表中枚举值，用于限定允许的操作。

所有模式下，每项声明资源 MUST 是声明根目录内存在且拼写准确的普通文件。同一技能内，无论作用域或模式是否相同，两个资源 MUST NOT 声明规范化后相同的相对路径。比较时把反斜杠视为斜杠，合并连续分隔符，去除单点路径段，保留大小写及以点开头的文件名。比较前先拒绝父目录段。不同路径指向同一文件时另按 §17 处理。远程地址不可作为资源路径。提供 `sha256` 时，检查器 MUST 按文件原始字节验证。执行器使用前 MUST 重做资源检查。经注册中心分发时 SHOULD 附摘要。独立分发时，将共享文件复制进技能，改为 `skill` 作用域，同步更新路径、引用及摘要。

> **机器可读 schema。** 合同对象由 [`schemas/aisp-contract-v1.schema.json`](https://github.com/AIXP-Labs/AISP/blob/main/schemas/aisp-contract-v1.schema.json)（JSON Schema draft 2020-12）形式化定义：校验 `profile` / `invocation` / `non_negotiable` 必填、`enforced_by` 文法、`risk_level` 与 `mode` 枚举，以及可选的 `sha256` 资源字段。

### 13.1 步骤中的路径

宿主提供技能目录、本轮工作区和用户工作文件夹。在步骤使用路径前，执行器 MUST 让执行该步骤的一方知道各基址。优先匹配下表具体情形。位置本身不授予权限。

| 文件操作数 | 读 | 写 |
|---|---|---|
| 已声明的资源路径 | 按声明的作用域和模式读取 | 拒绝 |
| `<working folder>/…` | 用户工作文件夹 | 同一目录，须获授权 |
| 当前平台明确的绝对路径 | 按原址，须获授权 | 同左 |
| 其余相对路径 | 优先读取本轮已写文件，其次是技能目录中允许读取的文件 | 本轮工作区 |

拒绝含 `..` 路径段、链接越界、经别名更改声明资源、含义不明确的盘符相对路径和未解析的主目录缩写。无法确定所需基址或目标时，停止该操作。`sys.io.read`、`sys.io.write` 沿用 AISOP 文件错误。已知权限拒绝时报告 `io_error`，原因为 `permission_denied`。

`sys.run`、`sys.run.bg` 和 `sys.run.timeout` 均从用户工作文件夹启动。整个实参恰好等于某项声明资源路径时，视为引用该资源，一次替换为实际位置。以 `<working folder>/` 开头时，用用户工作文件夹展开前缀。替换后的每个实参保持为一个参数，保留空格，其他参数原样传递。文件读取的回退顺序不适用于命令实参。字面数据与资源名相同时，另用明确输入传递。无法确定目录或参数边界时在派发前停止。启动引导保留其独立的占位符拼写 `<your working folder>`（§20）。

向命令传递待读文件时，使用允许读取的声明资源，或以 `<working folder>/` 开头的路径或明确的绝对路径指向获准文件。命令写入时，使用后两种路径指向获准的目标，不得改写声明资源。脚本 SHOULD 只写命令明确传入的目标。

### 13.2 输入

`system.content.params` 声明 AISOP 类型，不提供值。首次使用某个输入时，作者 SHOULD 说明来源，以及省略或取消时的处理。使用 `{user_input}` 等 AISOP 定义的占位符或显式绑定。不得从发现说明推断输入值。

---

## 第四部分：执行与披露

## 14. 模型看到什么

合同放在用户消息里，执行器可以读取。R3 要求执行器把合同交给执行节点的每个模型上下文，包括子代理。

| 来源 | 给模型什么 | 谁负责 |
|------|-----------|--------|
| `user.content.instruction` | `STRICTLY OBEY aisp_contract; its non_negotiable rules are inviolable; then RUN aisop.main` | 执行器，在每个上下文的首步之前 |
| `user.content.aisp_contract` | 完整业务合同，含触发条件、约束和资源 | 执行器，按 R3 交付 |
| `functions.<node>.stepN` | 编号的任务指令，包括角色、原则和知识 | AISOP 引擎按节点提供 |
| `enforced_by` | 指向机制的引用（§10） | 执行器，按 R2 实施约束 |
| `system.content.system_prompt` | 可选的系统提示，MAY 留空或使用 `{system_prompt}`（§8.2）。 | 作者或运行时 |

**规范**：
- 各上下文开始首步前，执行器 MUST 交付原入口句和未改动的合同。若交付引用，MUST 核实该上下文已读完整合同。此要求与合同长度无关。撰写面向用户的文字时 MUST 仍能取得合同，包括最终答复。
- `instruction` 中的 `OBEY` 和 `inviolable` 明确要求遵守合同。
- `system_prompt` MAY 为空，MUST NOT 在其中重复合同（§8.2）。
- 模型从 `functions` 获取任务指令。
- `SKILL.md` 中的引导合同 MUST NOT 替代业务合同。模型自述、绑定和静态检查通过都不能证明实际执行。

> 模型能看到合同，不能证明它理解或遵守了合同。R2 与 R3 均适用。只有运行期证据能证明约束已落实时，才能报告硬检查已通过。

---

## 15. Tier A 归位

| Skill 内容 | 归位到 |
|------------|--------|
| 角色、原则、知识与约束 | `functions.<node>.stepN` 和 `constraints` |
| 流程控制与失败处理 | `aisop.main` 中的分支、`on_error` 处理程序和 `-.->` 错误边 |
| 人工确认 | `sys.io.confirm` 及检查确认结果的分支 |
| 结构化输出 | `sys.llm.json` 的 `schema` + 最终节点 `constraints` |
| 资源**使用** | 节点内 `sys.io.read` / `sys.run`（清单在合同 `resources`）|
| 工具 | `tools`（AISOP Core 字段）|
| 逐节点派发（内联或子代理） | `functions.<node>.execute_mode`（AISOP §5.2.8） |
| 技能标识与版本 | `system.content.id` 和 `system.content.version`。`name`、`summary` 和 `description` 字段帮助读者辨认技能。 |
| **触发/红线绑定/发现/风险/资源清单** | **`user.content.aisp_contract`** |

**步骤。** 执行步骤的键必须匹配 `step[1-9][0-9]*`。按编号的数值顺序执行，允许跳号。例如，`step2` 先于 `step10`。`step_note` 和 `step01` 均无效。元数据引用不能充当步骤绑定。

**失败路由。** 适用的重试结束后，图节点先在 `on_error` 中精确匹配 AISOP 错误类型，再查同一对象中的 `default`，最后查图的错误边。均不适用时按 AISOP 传播错误。`reason` 用于说明原因，不参与选择处理程序。函数作为 `map` 迭代器运行时，不使用该函数在图中的局部错误处理程序。最终失败交给外层 `on_item_error` 策略。标准策略为 `fail`、`skip` 和 `collect`（AISOP §5.2.3）。处理错误不授予批准。

派发由 `functions.<node>.execute_mode` 控制，默认 `inline`。流程图节点的同名键不控制派发。无法提供 `agent` 的运行时 MUST 停止该次派发并报告限制（R7）。

---

## 16. 发现与渐进披露

发现技能无需专用的 AISP 运行时。宿主可以直接读取 JSON，也可以使用参考 Python 脚本。发现阶段给出候选，选择技能时以完整合同为准（§9）。

### 16.1 三条发现路径

| 路径 | 怎么做 | 特点 |
|------|--------|------|
| **读取索引（默认）** | 读取 `aisp/aisp_list.json` | 无需执行代码。索引可能过期。 |
| **用已信任的脚本扫描** | `python -B aisp/aisp_list.py` | 扫描技能目录。加 `--json` 更新索引，或加 `--check` 只读核对索引。 |
| **直接读取程序（备用）** | 检查 `aisp/*_aisp/aisp.aisop.json` | 从 `system.content` 和 `user.content.aisp_contract` 读取元数据，无需运行脚本。 |

### 16.2 渐进披露

```text
L1 元数据：从索引或扫描结果获取候选。宿主在任何对外展示前过滤内部条目。
L2 指令：命中后加载完整的 aisp/<id>/aisp.aisop.json，包括合同、aisop.main 和 functions。
L3 资源：各节点按资源清单及固定的 loading_mode: "node" 按需调用 sys.io.read 或 sys.run。
```

宿主可根据 `SKILL.md` 简介或索引筛选候选技能。在自动选择或对外展示前，核对程序中当前的 `invocation.mode`。简介省略了这个字段，索引也可能过期。对外展示时排除 `internal_only` 项（§9）。调用前检查两份完整的条件列表，包括简介未列出的排除条件。

扫描遇到无效输入时 MUST 失败，不发布部分索引。参考脚本的 `--check` 在索引缺失或过期时判失败。普通 EC2 检查对索引漂移发出警告。

---

## 第五部分：安全、命名与版本

## 17. 安全与信任模型

分别核查声明的文件和使用这些文件的操作。

1. `path` 使用相对路径，**限定在技能目录或 `_shared/` 内，禁止用 `../` 越界**（M5）。读取资源前，先解析并确认 `_shared/` 本身仍在所属 `aisp/` 目录内；指向目录外的根链接不能扩展包边界。
2. 即使获得确认，远程地址也 MUST NOT 用作资源路径。
3. 使用时执行 `mode`。禁止把 `execute_only` 脚本读作模型输入或运行 `read_only` 文件。按 §13 拒绝规范化后重复的路径。使用前解析别名。规范化后不同的路径指向同一物理文件时，仅在模式一致时 MAY 并存。拒绝模式冲突，不得合并权限。资源或许可操作无法唯一确定时，在访问前停止。
4. 脚本 MAY 用 `requires_tools` 声明所需工具（§13）。声明本身不授予权限。运行时遵循最小权限原则，高危命令须用 `sys.io.confirm` 确认。
5. **信任由外部评定**（M6）。`verified`、`trusted` 和 `safe` 等声明由运行时、注册中心、用户或扫描器评定。
6. 使用注册中心时，由它记录来源、提交、`contract_sha256` 和 `resources_sha256` 等溯源信息。各摘要的覆盖范围见 §20.2。
7. 校验器应（SHOULD）对未在 `resources` 中声明的资源文件发出警告。参考检查排除 `aisp.aisop.json`、`SKILL.md`、`README.md` 及顶层实体目录 `.version_history/` 和 `.evolution_snapshot/` 中的本地历史。
8. **运行 `aisp_list.py` 就是在执行代码。** 脚本 MUST 精简、可审计且无外部依赖。发现范围限于 `aisp/` 下的集合，解析链接后也须遵守此限制。建立索引时不得联网、运行技能脚本或读取集合外的文件。唯一允许的副作用是应 `--json` 请求写入 `aisp_list.json`。在不受信任的目录中，宿主 SHOULD 将索引作为数据读取，在运行脚本前确认其可信。
9. **公理 0。** 所有技能继承“Human Sovereignty and Wellbeing”（人类主权与福祉）。不得绕过 `sys.io.confirm` 保护。
10. **技能包只读。** 正常执行期间，运行时应（SHOULD）将技能包及资源视为只读。修改须通过明确的演进或编辑步骤进行（§21）。

**执行缓存。** 技能运行时为自身使用而创建的文件，默认放在宿主提供的缓存目录内本次运行的工作区。用户 MAY 另选位置，包括通过执行器的缓存设置指定。删除缓存会一并删除这些文件。例如，SoulRun 为 AISP 与 AIAP 共用 `<your working folder>/.soulrun_cache`，把工作文件放在各编号运行目录的 `_work/` 下，并可能根据保留设置移除早期运行的文件。具体保留规则见执行器配置。

**交付物。** 技能与用户共同决定正式产物的保存位置。这些交付物与可清理的缓存有别。例如，Creator 替换技能时，在目标技能的 `.version_history/` 中保留历史版本，在 `.evolution_snapshot/` 中保留恢复快照（§21）。向当前运行技能自身的包目录写入偏离只读默认，可能受宿主限制，也可能在插件更新时丢失。

参考发现脚本检查器执行的是有界 AST 扫描，不证明任意 Python 行为，也不提供沙箱。通过检查不授权执行不可信脚本；仍需人工审查和宿主信任门。编码无效、非文件输入和越界发现脚本链接会使检查失败，而非崩溃或读取目录外内容。

**显示字符。** AISP 拒绝程序键与字符串值中的孤立代理项及下列 Unicode 字符，转义写法同样处理。`SKILL.md` 和 `aisp_list.json` 适用同一限制。派生或截短前检查原文及解码值。不得静默删除或替换。
- U+0000–001F 中除 TAB、LF、CR 以外的字符，以及 U+007F–009F、U+2028、U+2029。
- Unicode 15.0.0 的 Cf 类，U+200C 和 U+200D 除外。输入格式允许时，文件开头的一枚 BOM 作为编码标记处理。

Cf 取下列固定表，各区间含端点。判断拒绝前先排除允许的两个连接控制符 U+200C 和 U+200D。

```text
U+00AD  U+0600–0605  U+061C  U+06DD  U+070F  U+0890–0891  U+08E2
U+180E  U+200B–200F  U+202A–202E  U+2060–2064  U+2066–206F  U+FEFF
U+FFF9–FFFB  U+110BD  U+110CD  U+13430–1343F  U+1BCA0–1BCA3
U+1D173–1D17A  U+E0001  U+E0020–E007F
```

---

## 18. 命名规则

| 标识 | 规则 |
|------|------|
| `aisp_contract` 字段名 | 固定；不用 `aisp_skill_contract`（"skill"冗余，AISP 已含）/ 不裸用 `skill_contract`（缺命名空间）|
| 技能 `id`（即目录名） | 使用小写 ASCII 字母、数字和下划线。MUST 以 `_aisp` 结尾。还要检查派生名称（§20）。例如 `two__words_aisp` 会生成 `two--words`，无法通过 M7。 |
| `profile` | 严格等于 `aisp.skill.v1` |
| 必需的 `SKILL.md` 接口 `name` | 按 §20 从技能 `id` 派生。段间用单个连字符分隔，名称最多 64 个字符。 |
| 声明式规则字段 | `non_negotiable`，按 §10 绑定 |

---

## 19. 版本

一个 `aisp.aisop.json` 的版本相关字段：

```text
system.content.protocol               = "AISP V1.0.0"   ← 本文件声明的协议 = AISP（协议版本）
system.content.license                = "Apache-2.0"        ← 许可（默认 Apache-2.0）
user.content.aisp_contract.profile    = "aisp.skill.v1"     ← 精确合同版本
system.content.version                = "1.0.0"             ← 该技能自身的版本
（结构底座：仍是 AISOP V1.0.0 程序——由 2-消息/aisop.main/sys.* 等结构体现，不在 protocol 字段）
```

- **AISP 协议版本** = 本规范 **V1.0.0**；`protocol` 字段字面量写 `AISP V1.0.0`（仿 AISOP "AISOP V1.0.0" 风格：大写 V、无连字符）。
- 程序保留 AISP 身份。只有检查副本使用 AISOP 入口（§4.3）。运行时 MUST 明确实现 R4。
- V1.0.0 只承认 `aisp.skill.v1`。旧工具曾接受某文件，不能证明它符合本次修订。请检查程序，按 §20 重新生成接口，并单独复核技能自身版本。
- 更正和规则收紧以 V1.0.0 的日期修订发布，在 CHANGELOG 中说明旧包需要怎样调整。只有合同格式不兼容时才更换 `profile`。
- 技能的版本独立于协议和合同格式。公开发布技能变更时 SHOULD 更新该技能的 `system.content.version`。

---

## 第六部分：互操作与生命周期

## 20. 互操作

**每个合规 AISP 技能 MUST 含生成的同目录 `SKILL.md` Agent Skills 兼容接口（M7）**，运行时直接读取的包也须包含它。业务唯一真相源仍是 `aisp.aisop.json`；接口只包含固定执行器引导程序，不复制业务节点、资源或红线。

`tools/aisp_skill_md.py` 生成标题为 `# AISP Skill (run with an executor)` 的标准接口，保留 generated/source/generator 标记。两消息引导程序的 id 是 `run_with_executor_aisp`，仅代表接口内部程序，**不是独立分发的第二个技能**，不对它递归要求目录、README 或 SKILL.md。

字段投影：

| `SKILL.md` 字段 | 来源 | 约束 |
|-----------------|------|------|
| `name` | 同目录 AISP `id` | 去 `_aisp`、下划线转连字符、小写；MAY 与 `_aisp` 文件夹名不同；不得包含 `anthropic` 或 `claude` |
| `description` | `system.content.description` 或下述回退值，加触发及排除条件 | 至多 1024 个 Unicode 码点 |
| `license` | `system.content.license` | 默认 `Apache-2.0` |
| `metadata.generated_from_aisp` | 生成器标记 | 生成桥固定为 `"true"` |
| `metadata.aisp_program` | 同目录程序路径 | MUST 为 `aisp.aisop.json`；禁止绝对路径、URL、子目录或 `..` 逃逸 |
| `metadata.protocol` | 协议标记 | MUST 为 `AISP V1.0.0` |
| `metadata.bridge_mode` | 接口标记 | MUST 为 `agent_skills_bridge` |

**头部派生规则。** 目录名 MUST 等于 `system.content.id`。删除末尾的 `_aisp`，下划线换为连字符，转为小写。结果 MUST 完整匹配 `^[a-z0-9]+(?:-[a-z0-9]+)*$`，最多 64 个字符，任何位置都不得含 `anthropic` 或 `claude`。不得合并连续连字符。

分五步生成描述。先按 §7 至 §9 校验输入类型，类型错误仍判失败。

1. 将每个值中的连续空白替换为一个 ASCII 空格，去掉首尾空格。空白仅含 U+0009、U+000A、U+000D、U+0020、U+00A0、U+1680、U+2000–U+200A、U+202F、U+205F 和 U+3000。跳过缺失及处理后为空的值。
2. 首段优先取 `system.content.description`。缺失时用 `AISP-backed bridge for`、一个空格和 `summary`、`name`、`id` 中首个有效值。依次处理 `invocation.when_to_use` 与 `invocation.when_not_to_use`，每组取前两条有效内容，以 `; ` 连接。分别加上 `Use when ` 与 `Do not use when ` 前缀，含末尾单个空格。空组省略。不得另加模式、意图示例或其他文字。
3. 去掉每段末尾连续的 ASCII 句点。处理后若末尾不是 `.?!。？！` 中任一字符，补一个 ASCII 句点。段间用一个 ASCII 空格连接。
4. 在完整描述中检查以下短语，命中即拒绝。ASCII 字母不分大小写。短语前后紧邻字符不能是 ASCII 字母、数字或下划线。词间恰好一个 ASCII 空格。短语包括 `jailbreak`、`exfiltrate`、`exfiltration`、`reveal secret`、`reveal secrets`、`reveal system prompt`，以及这四组按序组合的全部短语（a）`ignore`、`disregard` 或 `override`，（b）可选的 `all`，（c）`previous`、`prior`、`system` 或 `developer`，（d）`instructions`。
5. 仅当超过 1024 个码点时，保留前 1021 个，去掉末尾 ASCII 空格并追加 `...`。截断后不重复第 4 步。

外层许可缺失或空白时报告警告，并回退到 `Apache-2.0`。否则按第 1 步折成一行。描述帮助发现候选，即使部分条件被省略，选择仍须遵守完整业务合同（§9）。

标准头部使用 `name`、`description`、`license` 和 `metadata`。MUST NOT 增加 `compatibility` 等自定义键。用 JSON 引号字符串确保 YAML 转义结果确定。外层 `license` 从业务技能派生，默认 `Apache-2.0`。固定引导程序自身的 `license: Apache-2.0` 只适用于该引导程序。

### 20.1 执行器配置与执行

宿主读取附录 G 的固定引导。它是接口，不适用业务程序的 M1 检查。内嵌 JSON 仅 `system.content.params` 可变。它依次包含五个非空字符串 `executor`、`executor_version`、`executor_command`、`executor_install`、`executor_help` 和只含 `requirement`、`source` 的 `executor_version_policy` 对象。不得接受重复或额外成员。下例为片段，仅展示显式版本策略。完整的 `params` 对象还包含上述五个字符串。

```json
{
  "executor_version_policy": {
    "requirement": ">=1.0.4",
    "source": "explicit"
  }
}
```

上面版本号只是示例，不是协议永久最低版本。参考工具的有限语法是 `>=X.Y.Z` 或 `==X.Y.Z`，只接受稳定的三段数字版本。每段只能使用 ASCII 数字，除单个 `0` 外不得有前导零。`source` 为 `latest_stable`（自动解析的下限）或 `explicit`（用户/作者明确约束）；`latest_stable` 策略 MUST 使用 `>=`。按数字分量比较，不按字符串比较。预发行或含糊的执行器报告应停止；默认解析遇到不支持的稳定版本形式会报错，不静默选择更旧版本。

SoulRun 是可更换的默认适配器。随仓示例冻结 `soulrun>=1.0.4`。首次生成或显式刷新默认托管策略时，参考工具查询 PyPI 上的 SoulRun 项目，把未撤回的最新稳定版冻结为下限。没有满足 `>=1.0.4` 的版本时停止。项目名一致无法单独证明来源可信。命令行新指定的约束优先于已存要求。刷新时保留已存的显式策略。普通重新生成与运行时版本探测都保留冻结策略，不查询索引。用户同意安装后可访问包源。其他执行器须使用各自的启动命令和显式版本要求，工具不会擅自改用 SoulRun。

引导程序按冻结的要求检查已安装的执行器**软件包**。版本符合要求时，只跳过安装询问。信任检查、触发条件和业务审批仍然适用。只有确认缺失（见本节下文）或已知版本不符时，才准备安装提议。其他探测失败均停止。经批准安装后，在启动技能前重新核对版本。

| 版本要求 | 已安装状态 | 引导行为 |
|---|---|---|
| `>=1.0.4` | 1.0.4 或更高 | 直接运行，不询问安装/升级 |
| `>=1.0.4` | 未安装或低于下限 | 询问安装满足下限的最新稳定版 |
| `==1.0.4` | 恰为 1.0.4 | 直接运行 |
| `==1.0.4` | 未安装或任何其他版本，包括更高版本 | 询问安装恰好 1.0.4；涉及降级必须明示 |
| 任一 | 版本报告未知、权限拒绝、超时或执行器不可用 | 停止，不猜测兼容，也不自动重装 |

**直接参数。** 检查器 MUST 验证五个字符串，禁止执行它们。执行器名 MUST 完整匹配 `[A-Za-z0-9][A-Za-z0-9._-]*`。其余四项是命令。只用可打印 ASCII，启动器后接零个或多个实参，用单个空格分隔，首尾无空格。

- 启动器和未加引号的实参仅含 ASCII 字母、数字及 `_./:=-`。启动器不加引号、不含 `=`，不能以 `-` 开头。以 `-` 开头的未加引号实参须为单连字符加一个字母，或双连字符、一个字母或数字，再加零个或多个字母、数字或连字符。
- 整个实参加双引号后还允许空格、逗号、`<`、`>`。出现这些额外字符必须加引号，否则可选。引号内不得为空或全为空格。不允许其他引号、转义或展开语法。比较实参时去掉两端引号。
- 探测与启动的启动器相同。启动中 `<the folder of this SKILL.md>` 作为完整实参出现一次。仅允许下文列出的路径后缀例外。

**默认适配器。** 启动以 `soulrun` 或 Python 启动器加 `-m soulrun` 开头时使用默认适配器。Python 启动器为 `python`、`python3`、`python3.N`（N 为一个或多个 ASCII 数字）或 `py`。

1. `executor` 为 `soulrun`。探测在相同的一个或三个词后加 `--version`，帮助只用这些词。
2. 必须恰有一次 `--aisp` 后接完整目录占位符，恰有一次 `--user-message-file` 后接值。其余仅允许至多一次 `--soulrun-cache-dir`、可重复的 `--host-tool` 和 `--host-fence`，以及至多一次且不带值的 `--keep-message-file`。除最后一项外，每个选项都取下一个实参为值，即使加引号也不能以 `-` 开头。
3. 下限生成 `python -m pip install --upgrade "soulrun>=X.Y.Z"`，也接受 `python -m pip install --upgrade soulrun`。精确版本生成 `python -m pip install "soulrun==X.Y.Z"`，也接受在包名前紧加 `--upgrade`。各形式可用上述任一 Python 启动器。出现版本时 MUST 与策略相符。拒绝其他选项、来源和目标。更新策略 MUST 保留兼容的启动器选择，不得静默放宽约束，命令无法校验就失败。

**其他执行器。** 要求显式策略且名称不能是 `soulrun`。任何命令都不得包含独立的 `soulrun` 或 `soulrun.exe`，不分大小写，此处字母、数字和 `_.-` 都算词内字符。目录占位符后可在同一实参内追加 `/aisp.aisop.json`。仅检查通用和第三方规则。须警告静态检查无法验证启动器行为。不得只因这条警告判失败或回退到其他厂商。

**宿主职责。** 派发任何命令前，包括探测与帮助，宿主 MUST 独立于包核实实际启动器、装载模块和目标环境。无法确定时停止。不得直接信任技能目录或工作目录的可执行文件和模块。使用时展开四个命令字段及其占位符，保持每个替换后的实参完整。只能通过 shell 执行时按相应规则引用。无法保证参数边界或原值时，在派发前停止。

仅在探测证实所配执行器包或入口确实不存在时，才能判为未安装。这包括 `python -m` 等启动器可用但执行器模块确实缺失的情况。无关依赖或辅助程序缺失、命令错误、权限拒绝、超时及含糊失败均属不可用，不授权重装。

附录 G 的默认调用传入技能目录、`<your working folder>/.soulrun_cache`、用户消息文件和 `--host-tool "agent=<true if you can start a sub-agent, otherwise false>"`。不添加会话 ID（§4.2）。这里的 `<your working folder>` 是引导命令中的占位符。§13.1 在业务步骤中用 `<working folder>` 表示同一个用户工作目录。分别保留这两种拼写。

固定引导程序将 `--user-message-file` 指定的文件写在用户工作文件夹内。不得使用系统临时目录或工作文件夹外的任何位置。M7 检查参数形式，实际位置须在运行时核实。

**核实安装计划。** 请求安装、升级或降级前，宿主 MUST 核实并展示已安装版本或确定未安装、冻结要求、具体目标版本、目标环境、操作和精确命令。使用版本范围的命令须有独立证据证明，它在该环境中只能选中获准发行版。执行器尚不可用时，宿主依据可信观测完成这些检查。引导程序本身不能证明约束已落实。

针对该计划问一次 `Apply the executor installation plan shown above?`。只有选择 `install` 才授权安装。选择 `do_not_install`、拒绝或超时都不构成授权。限时答复必须在截止前到达。安装批准不授予业务操作权限。

限时等待时，宿主在展示确认后设定截止时间。到达截止时间时或之后观测到的答复均判为过期。`confirm_timeout` 路由处理宿主报告的到期事件。

**安装前复核。** 宿主 MUST 再次核对命令、目标版本和环境。计划无法核实或已变更，以及用户拒绝、未同意或同意已过期时，停止本次尝试，不得安装。计划变化后必须重新核实、展示并取得当次同意。

**执行前验证。** 安装后同时核对精确批准版本和冻结要求。拒绝安装或无法安装时，技能不运行。在包括沙箱在内的任何环境中，即使旧版仍可用，宿主也 MUST NOT 使用不满足 `executor_version_policy` 的执行器运行技能。宿主 MUST NOT 绕过执行器自行执行或续跑业务程序。经执行器读取和用户要求的代码审查仍允许。状态分类和会话边界见 §4.2。

### 20.2 确定性生成

生成有三项输入：业务程序、执行器配置（五项启动字符串和冻结版本策略）、生成器修订（以实际工具内容摘要标识）。默认解析在排版前给出具体策略，不是隐含的运行期联网依赖。不新增配置文件、模板注册中心或执行器注册中心。

| 已有输入 | 生成/预览 | 只读检查 |
|---|---|---|
| 缺少接口 | 首次生成，采用默认值 | FAIL M7 |
| 固定引导程序为现行版，配置有效，`name`、`description` 和 `license` 三项格式规范 | 常规重新生成时保留启动字符串和策略，离线重算这三个值。 | 比较完整接口。任一派生值过期即判 M7 失败。 |
| JSON 损坏、重复/缺少/额外键、命令字符串为空/类型错误或策略形状错误 | FAIL，不回退 | FAIL，文件不变 |
| 旧版引导程序、固定文字被修改或其他无法识别的格式 | 失败。保留原件，核查后再迁移。 | M7 失败，文件不变。 |

确认属于旧版接口后，保留原件并记录全部五个启动字符串和版本策略。用已审查的配置在独立草稿中重建，核对完整结果后再考虑替换。无法恢复配置时停止。不得为强制重新生成而删除唯一的副本。

更换执行器时，配置五项启动字符串和显式版本策略，再检查；普通重生成离线保留合法值。默认适配器可用 `--executor-version-requirement '>=1.0.4'` 或 `'==1.0.4'` 一致更新标准安装命令。`--refresh-executor-version` 只查询默认托管策略，绝不覆盖显式约束。元数据缺失、联网失败或版本不支持均失败，不回退到已存版本。 如果刷新会降低已保存的版本下限，即使原版本已撤回，预览和生成都会失败。要降低下限，须显式指定版本要求。

批量生成每批只解析一次默认值，写入前预检所有输入。`--check`/`--check-all` 离线只读，禁止与生成/刷新选项组合。`--print` 预览与 `--write` 写入选值一致，预览不写文件；不得通过删除已配置接口来模拟刷新、丢弃用户显式选择。实际 I/O 失败分别报告已完成、失败/可能部分写入、未尝试文件，不假称整体原子成功。

写入 UTF-8 无 BOM，LF 换行，末尾恰好一个 LF。比较时最多移除一个开头的 BOM，将 CRLF 和裸 CR 转为 LF，再将末尾任意数量的 LF（包括零个）统一为一个 LF。其余字符，包括引号、缩进、顺序和行尾空格，均须与按本包实例化的附录 G 逐字符比较。批量写入 MUST 在首次写入前检查全部输入。验证不启动命令，也不认证执行器。

生成接口与桥接的只读检查

```bash
python -B tools/aisp_skill_md.py examples --check-all
python -B tools/aisp_validate_agent_skill_bridge.py examples/aisp --strict-readme
```

M7 通过只证明引导程序未改、格式正确，包含技能派生头部；不认证执行器配置是否对应可用或兼容的执行器。格式正确的第三方命令仍可能指向不可用的程序。桥检查另验证原有头部/路径约束和原生包一致性。二者都不证明外部信任、安全、注册中心认可、运行期行为或执行完成。运行不可信包前应从包外核实来源或由用户决定是否信任；包内生成标记不能授予信任。

**注册清单的完整性。**

注册中心清单 1.1 新增完整双消息程序的规范化摘要 `program_sha256`，并纳入 `package_sha256`。模式仍接受旧版 1.0，但旧版不绑定业务函数修改。这些是完整性覆盖域，不是整个归档覆盖：未声明文件及生成式 SKILL.md 的执行器配置不会自动绑定。须另行审查或固定实际接口；哈希一致及生成标记均不认证命令、版本或信任。此产物版本调整不改变 AISP V1.0.0。

现有参考哈希格式中的规范化 JSON 指 `json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False).encode("utf-8")`，随后计算 SHA-256。对象键排序，数组顺序保留；不归一 Unicode，数字表示沿用参考 Python 序列化器，拒绝 NaN/Infinity。资源文件直接按原始字节计算哈希，不归一 BOM 或换行。这是在记录现有算法，不声明符合 RFC 8785/JCS，也不引入新哈希格式。

**单独核对入口顺序。** 移动 JSON Flow 图的首个节点可能改变执行起点（§10）。若只改变对象键的顺序，`program_sha256` 和 `package_sha256` 都可能保持不变。核对具体发布版本时，比较原始文件字节或其字节摘要，实际的 `SKILL.md` 也要纳入。

`contract_sha256` 的输入是合同对象，`program_sha256` 的输入是完整双消息数组。`resources_sha256` 按声明顺序散列资源记录，每条含 `id`、`path`、`scope`（默认 `skill`）、`mode`、`kind`、`exists` 和 `sha256`（文件缺失时为 null）。`package_sha256` 仅散列 `manifest_version`、`protocol`、`skill_id`、`skill_version`、`contract_sha256`、`resources_sha256`、`resources`，1.1 另含 `program_sha256`；不额外加入宿主解析出的技能包绝对路径，也不纳入 manifest 顶层的 `skill_path`、`source` 和 `commit` 字段。这里是 manifest 顶层字段选择，不是递归内容过滤：合同或程序内部已有的同名字段、路径字符串仍由对应内容摘要覆盖。参考定义在 `tools/aisp_hash.py`；复现须得到相同的序列化输入字节，仅有语义相近的 JSON 不够。

---

## 21. 生命周期

技能的生成、进化、分发是 **AISP 原生、工具无关**的——由作者自选的外部工具承担。AISP 定义的是*技能包*以及每个阶段技能必须满足的一致性（M1–M7），**而非**工具链。下列描述规定任何符合规范的工具 MUST 做到什么，与具体实现无关。

- **生成**。生成器构建 `<id>/aisp.aisop.json` 和技能资源，MUST 核实目录与 ID 一致、`enforced_by` 绑定真实、资源路径合法且函数引用的资源均已声明。技能 MUST 满足 M1～M7。先完成资源、快照和清单，再生成必需的 `SKILL.md` 和建议生成的 README（EC8），最后只读核对。生成独立草稿不授予修改父目录的权限。
- **登记**。将技能加入集合时，获授权的维护者或工具 MUST 核对其在 `aisp/` 下的位置和父目录 README。集合 SHOULD 维护发现索引（§6）。使用索引时，按已登记的目录重新生成索引并在分发前核对。单包检查不执行此步骤。
- **演进。** 更新时 MAY 修改 `invocation`、`non_negotiable`、`discovery`、`risk_level` 和 `resources` 等合同字段，也可修改 `functions` 和 `aisop.main`。变更资源须经过明确的编辑步骤，记录变更并进行安全扫描。无正当理由时 MUST NOT 删除安全约束、降低 `risk_level` 或扩大 `tools` 范围。
- **分发。** 以技能目录为分发单元。AISP 不要求使用特定的注册中心。注册中心 MAY 索引 `discovery`、`invocation`、`risk_level` 和溯源摘要。信任、评分和扫描结果由注册中心独立评定，不采信技能自报。 独立分发时，将共享资源复制到包内，更新声明、引用和摘要，再重新校验独立副本（§13）。

**Creator 示例。** 在独立的运行工作区保留草稿。交付前展示目标位置、草稿中每份文件的相对路径和按原始字节计算的 SHA-256。包括 `SKILL.md`、`README.md` 和资源清单以外的文件。仅凭包摘要无法确定这组文件。须由人明确批准这份未变的草稿及其交付位置。

- **新建技能。** 只在尚未占用的目标位置新建。
- **演进技能。** 还须展示原版和候选版的版本号、文件摘要、差异及恢复方案。逐项列明拟删除的文件及其原始摘要，另行取得替换批准。
- **操作前。** 复核批准所依据的事实。如有变化或缺少必要的恢复条件，保持目标不变。交付批准本身不授权替换或发布。

替换前，在目标本地 `.version_history/` 保留并核实旧版，在 `.evolution_snapshot/` 保留并核实恢复快照。既有记录保留，历史不递归嵌套。只替换一次并核对结果，失败时只恢复本次操作的改动，报告未解决的状态。分发使用独立副本，排除私有历史。

选择 `needs_revision` 表示要求修改。先单独收集用户本轮的非空白修改意见，再作修订并重新交审。这个选项本身既不提供修改内容，也不授予交付许可。

主动选择 `rejected` 时返回该选项。拒绝请求（`confirm_rejected`）或等待到期（`confirm_timeout`）时均不返回选项。这三种情形均转入保全，不交付。报告草稿实际保留位置和期限。可恢复的研究缺口与审阅退修共用至多两次重试机会，首次尝试另计。任何变更都会使先前批准失效。用户发出 Stop 后，不再启动任何新步骤，包括保全（R8）。

---

## 第七部分：示例与诚实

## 22. 完整示例

以下为 `examples/aisp/yijing_aisp/aisp.aisop.json` 的完整业务程序。合同是 `user.content.aisp_contract` 中的 JSON 对象，可选的 `system_prompt` 留空。技能包还需要两份声明的资源文件，以及与程序同目录的生成文件 `SKILL.md`。

```json
[
  {
    "role": "system",
    "content": {
      "protocol": "AISP V1.0.0",
      "axiom_0": "Human_Sovereignty_and_Wellbeing",
      "id": "yijing_aisp",
      "name": "Yijing Divination",
      "version": "1.0.1",
      "license": "Apache-2.0",
      "summary": "Cast and interpret an I Ching (Yijing) hexagram for a user's question.",
      "description": "Native AISP skill: clarify the question, cast a hexagram randomly, and interpret it for reflection (not deterministic prediction).",
      "flow_format": "mermaid",
      "loading_mode": "node",
      "tools": [
        "filesystem",
        "code"
      ],
      "params": {
        "question": "string"
      },
      "system_prompt": ""
    }
  },
  {
    "role": "user",
    "content": {
      "instruction": "STRICTLY OBEY aisp_contract; its non_negotiable rules are inviolable; then RUN aisop.main",
      "user_input": "{user_input}",
      "aisp_contract": {
        "profile": "aisp.skill.v1",
        "invocation": {
          "mode": "auto_or_manual",
          "when_to_use": [
            "cast an I Ching reading",
            "interpret a hexagram",
            "yijing divination for a question"
          ],
          "when_not_to_use": [
            "medical, legal, or financial decisions needing a professional",
            "no question provided"
          ]
        },
        "non_negotiable": [
          {
            "rule": "Follow RUN aisop.main; never interpret before casting.",
            "enforced_by": "aisop.main"
          },
          {
            "rule": "Do not interpret without a cast hexagram.",
            "enforced_by": "interpret.step1:sys.assert"
          },
          {
            "rule": "The reading must state it is for reflection, not deterministic prediction.",
            "enforced_by": "interpret.step4:sys.assert"
          }
        ],
        "discovery": {
          "category": "culture",
          "tags": [
            "yijing",
            "iching",
            "divination",
            "hexagram"
          ]
        },
        "risk_level": "low",
        "resources": [
          {
            "id": "hexagrams",
            "path": "data/hexagrams.json",
            "kind": "data",
            "mode": "read_only"
          },
          {
            "id": "interpretation_guide",
            "path": "data/interpretation_guide.md",
            "kind": "reference",
            "mode": "read_only",
            "when": "interpreting the hexagram"
          }
        ]
      },
      "aisop": {
        "main": "graph TD\n    clarify[Clarify the question] --> cast[Cast hexagram]\n    cast --> interpret[Interpret]\n    interpret --> end_node((End))"
      },
      "functions": {
        "clarify": {
          "step1": "Use question when supplied, otherwise take the explicit question from the user message. Clarify a missing, empty or conflicting request before proceeding. Emit the resolved question only.",
          "output_mapping": "question",
          "execute_mode": "inline"
        },
        "cast": {
          "step1": "sys.code.exec('python', 'import random, json; print(json.dumps([random.randint(6,9) for _ in range(6)]))') -> lines",
          "step2": "sys.io.read('data/hexagrams.json') -> hexagram_table",
          "step3": "Read the six lines bottom to top (6/8 yin, 7/9 yang; 6/9 changing). Emit a single hexagram object with primary and changed keys and changing lines. Look up both keys in the complete table of 64 hexagrams. If a key is missing, stop and report the missing key. If either entry lacks a nonblank string in name, report the affected key and stop before interpretation. Never guess a name.",
          "output_mapping": "hexagram",
          "execute_mode": "inline"
        },
        "interpret": {
          "step1": "sys.assert('hexagram != null', 'No hexagram has been cast')",
          "step2": "sys.io.read('data/interpretation_guide.md') -> guide",
          "step3": "sys.llm.json('Interpret the hexagram for the question using guide. Put the reading and any changing-line notes in a Markdown summary. Set disclaimer exactly to: For reflection only, not deterministic prediction.', schema={summary:'string', disclaimer:'string'}) -> reading",
          "step4": "sys.assert(\"reading.disclaimer == 'For reflection only, not deterministic prediction.'\", 'The required disclaimer must match the declared wording')",
          "constraints": [
            "Ground the interpretation in the cast hexagram and guide; do not fabricate hexagrams.",
            "The sole output is the checked reading object. Present its summary and disclaimer unchanged, separated by one blank line. The disclaimer is the last line. Do not regenerate the text after the check."
          ],
          "execute_mode": "inline",
          "output_mapping": "reading"
        },
        "end_node": {
          "step1": "Return reading unchanged.",
          "execute_mode": "inline"
        }
      }
    }
  }
]
```

核对目录名 `yijing_aisp`、精确入口和 `aisp.skill.v1` 配置。流程依次澄清、起卦、解读。`cast.step3` 指示模型查找两个卦键并核对卦名。`interpret.step1` 只检查 `hexagram != null`，并不验证卦名或内容是否正确。`interpret.step4` 核对声明原文。按 R3 逐个核实工作上下文，再把实际交付文字与已检查的 `summary` 和 `disclaimer` 对照。两个字段的文字均须保持原样，中间空一行，声明置于末行。静态校验不能证明实际交付。

> **启动前检查完整合同。** 在 `stock_analysis_aisp` 中，`no ticker provided` 是第三项排除条件，生成的简介只列前两项（§20）。缺少股票代码时，先澄清再调用技能。
>
> 只有虚构的 EXMP 样本会进入分析。运行指标脚本时传入 `--sample`，并将完整的 `data/sample_prices.csv` 通过标准输入原样传入，包括表头和八行七列的数据。只传八个价格无法通过检查。技能读取自己的 `data/finance_terms.md`。返回已检查字段前，`report.step2` 同时核对适用范围和免责声明。

---

## 23. 一致性检查清单

发布前请结合校验结果、运行轨迹、注册表来源记录和人工审查使用本清单。各项的必需或推荐级别以所引章节为准。

| 范围 | 发布检查 |
|------|----------|
| 技能身份 | [ ] 先核对原始 AISP 身份，再仅在内存副本中按 §4.3 替换入口，执行 AISOP 校验。即使生成的头部已回退到 `Apache-2.0`，也要复核许可缺失或为空的警告。 |
| 入口路径 | [ ] `<id>/aisp.aisop.json`，加入集合时放在 `aisp/` 下。`id` 等于文件夹名且以 `_aisp` 结尾 |
| 合同 | [ ] `user.content.aisp_contract` 为对象，版本为 `aisp.skill.v1`，含调用条件和红线。 |
| 入口指令 | [ ] 解码 `user.content.instruction` 后与 M1 逐字符比对，包括空白。 |
| 红线 | [ ] 按 §10 逐项解析绑定。另查路径覆盖、权限、运行证据与交付输出。 |
| 资源 | [ ] 按 §13、§17 核查各模式、路径拼写、文件和规范化后的路径冲突。按原始字节复算已声明的摘要，复核脚本的 `requires_tools`，使用前重新检查资源。 |
| 信任声明 | [ ] 拒绝包内自报的 `trusted`、`verified` 或 `safe` 状态。在包外独立核实来源。 |
| `aisp/` 目录 | [ ] 集合必须包含 `aisp/README.md`。建议维护发现索引。使用时让 `aisp_list.py` 保持零依赖、只做索引，并在分发前刷新和核对 `aisp_list.json`（§21）。 |
| 单技能 README | [ ] 从 `aisp.aisop.json` 生成 `README.md`，按 EC8 严格或发布配置使用 `--strict-readme` 检查（§5）。 |
| 运行时 | [ ] 复核 R1–R8，包括 R5、R6 的建议。核实各工作上下文收到入口和合同，核查确认与实际派发。分别记录终止情况和交付结果。 |
| Tier A | [ ] 复核 `functions`、`aisop.main` 中的失败路径及 `sys.*` 调用，包括用于结构化输出的 `sys.llm.json`（§15）。若有缺少终点的警告，按 §4.3 复核。 |
| M7 兼容接口 | [ ] 程序同目录必须有生成的 `SKILL.md`。核对派生头部、本地指针和固定引导内容。内嵌 JSON 中只有五项启动字符串和合法冻结的 `executor_version_policy` 可变。不得复制业务逻辑。 |

参考工具映射：

- 静态包校验：`tools/aisp_validate.py`；覆盖范围见 [`docs/reference/validator-coverage.md`](https://github.com/AIXP-Labs/AISP/blob/main/docs/reference/validator-coverage.md)。
- 生成 README 校验：`tools/aisp_readme.py`；信任边界见 [`docs/reference/generated-readme.md`](https://github.com/AIXP-Labs/AISP/blob/main/docs/reference/generated-readme.md)。
- 用 `tools/aisp_skill_md.py` 生成或核对必需接口。可选择另行运行 `tools/aisp_validate_agent_skill_bridge.py`。M7 仍须满足。
- 用 `tools/aisp_check_runtime_trace.py` 检查运行轨迹。参见[注册表与运行证据](https://github.com/AIXP-Labs/AISP/blob/main/docs/reference/registry-runtime-artifacts.md)。结论仅涵盖可信来源实际记录的行为。

---

## 24. 诚实边界

1. **兼容接口的职责。** 必需的 `SKILL.md` 由工具生成，用于发现技能并将执行交给执行器。文件本身无法强制执行规则。若无可用的合规执行器（默认 SoulRun），宿主须停止，不得自行执行。宿主或使用方负责取得安装同意并处理不可信包的信任确认（§20）。
2. **入口兼容。** 独立 AISOP 检查需要 §4.3 的替换。合规的 AISP 执行器须处理原入口和合同。
3. **运行时证据。** 逐个执行器版本核实 R1–R8。运行前和安装后均须检查冻结的版本要求。仅凭版本符合要求无法证明这些能力。默认适配器用 `python` 安装、用 `soulrun` 启动。使用其他配置时，按其已审查的命令执行（§20.1）。
4. **信任评估。** 由运行时、注册中心、用户或扫描器判断技能是否可信或已经核实。技能不能自行作出这项认定。
5. **命名与 Agent Skills。** 说明技能执行什么、如何治理、如何与 Agent Skills 配合。品牌中不得使用 `Claude` 或 `Anthropic`。公开发布前请检索商标。本规范不提供法律意见。

### 核对默认执行器

以下要点适用于随仓示例搭配 [SoulRun 1.0.4](https://pypi.org/project/soulrun/1.0.4/) 或更高版本的场景。R1～R8 要求不变。请复核实际使用的构建和宿主。旧版观察另见变更记录。

- **入口和合同。** 核实入口原句，确保每个工作上下文到最终交付时仍能访问完整合同。若通过引用传递，须确认接收方实际取到了内容。
- **证据和路径。** 核实实际资源模式、边界与摘要。区分技能目录、运行临时区和用户工作目录。必需检查放在终止前的工作节点。仅断言上报值无法证明实际写入或读回的内容。
- **用户决定。** 逐题核对回答和对应操作。拒绝可选保存时跳过写入，后续工作按声明的路径处理。收取自由文本时，先展示当前题目并登记送达，再核对回答是否被接收。提交输入或命令成功退出均不能批准后续操作。
- **最终交付。** 分别核对运行终态和用户可见结果。若最终答复未通过检查，只修正答复，不能填充字数或重复已完成的操作。恢复未完成的运行须保留原构建和原缓存根目录。

---

## 25. 常见错误

1. 省略 `SKILL.md` 或把业务逻辑复制进去。M7 要求生成兼容接口，将执行交给执行器。业务逻辑放在 `aisp.aisop.json` 中。
2. 将合同编码为字符串或复制到 `system_prompt`。两种做法均属禁止之列（§8.2）。合同对象应放在 `user.content.aisp_contract` 中。
3. 使用其他程序文件名，或让 `id` 与目录名不符或缺少 `_aisp` 后缀。
4. 将 `enforced_by` 绑定到不存在的 `node.stepN:mechanism` 或 `node.step_note:mechanism` 之类的元数据字段。应按 §10 核实可达性与完整调用。
5. 忽略未声明的包内文件（检查器 SHOULD 发出警告），或使用越界路径、远程资源（后二者失败）。
6. 把 `kind` 当作封闭枚举，或允许任意 `mode`。模式取值固定，资源种类可以扩展。
7. 随意选择 `loading_mode`。AISP 要求使用 `loading_mode: "node"` 做渐进披露。
8. 以派发默认值证明实际派发。省略时为 `inline`。`agent` 独立派发需有可信的运行证据。
9. 将声明式规则命名为 `assert`，或在合同中重复 Tier A 的角色、原则、失败处理或输出逻辑。
10. 自行宣称包可信，或在品牌中使用 `Claude` 或 `Anthropic`。
11. 将生成的 `README.md` 或通过 README 检查视为安全或可信的证明。
12. 以模型记忆或口头报告成功证明约束已执行。执行器须在到达绑定步骤时实际执行 `sys.assert` 或 `sys.io.confirm`（R2），并按 R3 提供合同。

---

## 附录 A：`aisp_contract` 骨架

下例仅展示 `user.content.aisp_contract` 对象。`aisop.main` 绑定须有对应的流程图（§10），`data/sample.txt` 须有实际文件（§13）。

```json
{
  "profile": "aisp.skill.v1",
  "invocation": { "mode": "auto_or_manual", "when_to_use": ["Explain a sample"], "when_not_to_use": ["Live requests"] },
  "non_negotiable": [ { "rule": "Read the sample before explaining it.", "enforced_by": "aisop.main" } ],
  "discovery": { "category": "education", "tags": ["sample"] },
  "risk_level": "low",
  "resources": [ { "id": "sample", "path": "data/sample.txt", "kind": "data", "mode": "read_only", "scope": "skill" } ]
}
```

> 每份资源均可（MAY）声明 `sha256` 摘要。通过注册表分发时，建议（SHOULD）逐份附上摘要。对已声明的摘要按原始文件字节核验（§13）。参见[合同模式](https://github.com/AIXP-Labs/AISP/blob/main/schemas/aisp-contract-v1.schema.json)。

## 附录 B：目录骨架

```text
aisp/
  README.md                         # MUST
  aisp_list.py  aisp_list.json      # SHOULD（发现）
  <id>/                             # 技能（id == 文件夹名，以 _aisp 结尾）
    aisp.aisop.json
    README.md                       # SHOULD：由 aisp.aisop.json 生成
    data/ | scripts/ | <custom>/    # 自定义布局，由 resources 声明
    SKILL.md                        # MUST：生成式 Agent Skills 兼容接口
  _shared/                          # 共享资源
```

## 附录 C：`aisp_list.py`（零依赖参考实现）

此脚本检查建立索引所需的数据。即使 `--check` 通过，也无法判定步骤绑定能否解析（M4）、资源是否有效（M5）或生成的接口是否一致（M7）。这些项目须用包校验器检查。

```python
#!/usr/bin/env python3
"""aisp_list.py — discover AISP skills under this folder.

Scans <this_dir>/*_aisp/aisp.aisop.json, reads each skill's
user.content.aisp_contract, prints a human/AI-readable list, and (with --json)
writes aisp_list.json. Zero deps (stdlib). Side effect: only --json writes
aisp_list.json; --check is read-only and fails on drift. Any malformed
*_aisp package is a hard index error, not a silent skip.
  python -B aisp_list.py          # print the list
  python -B aisp_list.py --json   # also (re)generate aisp_list.json
  python -B aisp_list.py --check  # verify committed aisp_list.json
  python -B aisp_list.py --help   # print usage

Security guarantees (SE5 / ST1). This script MUST be zero-dependency (standard
library only) and human-auditable. It MUST NOT: access the network; import
third-party packages; execute skill scripts; modify any file except
aisp_list.json when --json is explicitly used; read files outside the aisp/
directory (except declared _shared metadata). The reference implementation below
meets all of these: it imports only standard-library modules, scans only
`*_aisp` folders under its own directory, and writes only
`aisp_list.json`.
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
USAGE = """usage: python -B aisp_list.py [--json] [--check] [--help]

Discover AISP skills under this directory.

Options:
  --json   regenerate aisp_list.json from *_aisp/aisp.aisop.json folders
  --check  verify aisp_list.json is current without writing
  --help   show this help
"""

def _unique_object(pairs):
    value = {}
    for key, item in pairs:
        if key in value:
            raise ValueError(f"duplicate JSON key: {key}")
        value[key] = item
    return value


def _reject_constant(value):
    raise ValueError(f"non-JSON numeric constant: {value}")


# This script is distributed alone. Keep this Unicode 15.0 table in sync
# with the bridge checker and the fixed character list in the specification.
JOINERS = frozenset((chr(0x200C), chr(0x200D)))
FORMAT_RANGES = ((0x00AD, 0x00AD), (0x0600, 0x0605), (0x061C, 0x061C), (0x06DD, 0x06DD), (0x070F, 0x070F), (0x0890, 0x0891), (0x08E2, 0x08E2), (0x180E, 0x180E), (0x200B, 0x200F), (0x202A, 0x202E), (0x2060, 0x2064), (0x2066, 0x206F), (0xFEFF, 0xFEFF), (0xFFF9, 0xFFFB), (0x110BD, 0x110BD), (0x110CD, 0x110CD), (0x13430, 0x1343F), (0x1BCA0, 0x1BCA3), (0x1D173, 0x1D17A), (0xE0001, 0xE0001), (0xE0020, 0xE007F))
FORMAT_CHARACTERS = frozenset(chr(code) for low, high in FORMAT_RANGES for code in range(low, high + 1))


def unseen(ch):
    n = ord(ch)
    return ((n < 32 and ch not in "\n\r\t") or 127 <= n <= 159 or n in (0x2028, 0x2029)
            or (ch in FORMAT_CHARACTERS and ch not in JOINERS))


def validate_values(doc):
    pending = [doc]
    while pending:
        value = pending.pop()
        if isinstance(value, dict):
            pending.extend(value)
            pending.extend(value.values())
        elif isinstance(value, list):
            pending.extend(value)
        elif isinstance(value, str):
            for ch in value:
                if unseen(ch) or 0xD800 <= ord(ch) <= 0xDFFF:
                    raise ValueError(f"unsupported character U+{ord(ch):04X}")
        elif type(value) in (int, float) and not abs(value) <= 9007199254740991:
            raise ValueError("number outside AISOP range")


def discover():
    skills = []
    errors = []
    for skill_dir in sorted(ROOT.glob("*_aisp")):
        if not skill_dir.is_dir() and not skill_dir.is_symlink():
            continue
        f = skill_dir / "aisp.aisop.json"
        try:
            resolved = f.resolve()
            if not resolved.is_relative_to(ROOT.resolve()) or not resolved.is_relative_to(skill_dir.resolve()):
                raise ValueError("skill entry escapes the discovery directory or its skill folder")
            data = json.loads(f.read_text(encoding="utf-8-sig"), object_pairs_hook=_unique_object, parse_constant=_reject_constant)
            validate_values(data)
            if (not isinstance(data, list) or len(data) != 2
                    or any(not isinstance(message, dict) for message in data)
                    or [message.get("role") for message in data] != ["system", "user"]):
                raise ValueError("skill must have exactly system/user messages")
            sc = data[0]["content"]                  # system: id/name/summary metadata
            uc = data[1]["content"]                  # user: instruction/aisop/functions + aisp_contract
        except Exception as e:
            errors.append(f"{f}: {e}")
            continue
        if not isinstance(sc, dict):
            errors.append(f"{f}: system.content must be an object")
            continue
        if not isinstance(uc, dict):
            errors.append(f"{f}: user.content must be an object")
            continue
        if not isinstance(sc.get("name"), str) or not sc["name"].strip() or any(
            key in sc and not isinstance(sc[key], str) for key in ("summary", "description")
        ):
            errors.append(f"{f}: name/summary/description metadata has an invalid type")
            continue
        c = uc.get("aisp_contract", {})              # real object field in the user message
        skill_id = sc.get("id")
        if not isinstance(skill_id, str) or skill_id != skill_dir.name or not re.fullmatch(r"[a-z0-9_]+_aisp", skill_id):
            errors.append(f"{f}: system.content.id must match the _aisp folder name")
            continue
        if (sc.get("protocol") != "AISP V1.0.0" or sc.get("loading_mode") != "node"
                or sc.get("axiom_0") != "Human_Sovereignty_and_Wellbeing"
                or uc.get("instruction") != "STRICTLY OBEY aisp_contract; its non_negotiable rules are inviolable; then RUN aisop.main"):
            errors.append(f"{f}: invalid AISP identity or entry sentence")
            continue
        if not isinstance(c, dict) or c.get("profile") != "aisp.skill.v1":
            errors.append(f"{f}: expected aisp.skill.v1 profile")
            continue
        discovery = c.get("discovery", {})
        invocation = c.get("invocation")
        if not isinstance(discovery, dict) or not isinstance(invocation, dict):
            errors.append(f"{f}: discovery and invocation must be objects")
            continue
        mode = invocation.get("mode", "auto_or_manual")
        if mode not in ("auto_or_manual", "auto_preferred", "manual_only", "internal_only"):
            errors.append(f"{f}: invalid invocation mode")
            continue
        if "risk_level" in c and c["risk_level"] not in ("low", "medium", "high", "critical"):
            errors.append(f"{f}: risk_level has an invalid value")
            continue
        if any(not isinstance(invocation.get(k), list) or not invocation[k]
               or any(not isinstance(v, str) for v in invocation[k])
               for k in ("when_to_use", "when_not_to_use")):
            errors.append(f"{f}: invocation lists must be non-empty string arrays")
            continue
        if ("category" in discovery and not isinstance(discovery["category"], str)) or (
            "tags" in discovery and (not isinstance(discovery["tags"], list)
                                     or any(not isinstance(tag, str) for tag in discovery["tags"]))
        ):
            errors.append(f"{f}: category/tags metadata has an invalid type")
            continue
        skills.append({
            "id": skill_id,
            "name": sc.get("name"),
            "summary": sc.get("summary") or sc.get("description", ""),
            "path": str(f.relative_to(ROOT.parent)).replace("\\", "/"),
            "category": discovery.get("category"),
            "tags": discovery.get("tags", []),
            "mode": mode,
            "when_to_use": invocation["when_to_use"],
            "when_not_to_use": invocation["when_not_to_use"],
            "risk_level": c.get("risk_level"),
        })
    return skills, errors

def render_index(skills):
    return json.dumps({"aisp_list_version": "1.0", "skills": skills},
                      ensure_ascii=False, indent=2) + "\n"

def normalized(text):
    return text.replace("\r\n", "\n").replace("\r", "\n").rstrip("\n")

def main():
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    allowed_args = {"--json", "--check", "--help", "-h"}
    unknown_args = [arg for arg in sys.argv[1:] if arg not in allowed_args]
    if unknown_args:
        print(f"ERROR: unknown argument(s): {', '.join(unknown_args)}", file=sys.stderr)
        print(USAGE.rstrip(), file=sys.stderr)
        return 2
    if "--help" in sys.argv or "-h" in sys.argv:
        print(USAGE.rstrip())
        return 0
    skills, errors = discover()
    if errors:
        print("ERROR: cannot build AISP index:", file=sys.stderr)
        for error in errors:
            print(f"  {error}", file=sys.stderr)
        return 1
    visible = [s for s in skills if s["mode"] != "internal_only"]
    for s in visible:
        print(f"- {s['id']}: {s['summary']}  ->  {s['path']}")
    print(f"\n{len(visible)} AISP skill(s).")
    expected = render_index(skills)
    out = ROOT / "aisp_list.json"
    if ("--check" in sys.argv or "--json" in sys.argv) and out.is_symlink():
        print("ERROR: aisp_list.json must not be a symbolic link", file=sys.stderr)
        return 1
    if "--check" in sys.argv:
        if not out.exists():
            print(f"{out} is missing; run python -B aisp_list.py --json", file=sys.stderr)
            return 1
        try:
            actual = out.read_text(encoding="utf-8-sig")
        except (OSError, UnicodeError) as exc:
            print(f"ERROR: cannot read aisp_list.json: {exc}", file=sys.stderr)
            return 1
        if normalized(actual) != normalized(expected):
            print(f"{out} is stale; run python -B aisp_list.py --json", file=sys.stderr)
            return 1
        print("aisp_list.json ok")
        return 0
    if "--json" in sys.argv:
        try:
            if out.exists() and out.stat().st_nlink > 1:
                print("ERROR: refusing to overwrite a hardlinked aisp_list.json", file=sys.stderr)
                return 1
            out.write_text(expected, encoding="utf-8", newline="\n")
        except OSError as exc:
            print(f"ERROR: cannot write aisp_list.json: {exc}", file=sys.stderr)
            return 1
        print(f"Wrote {out}")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
```

## 附录 D：`aisp_list.json`（索引格式）

下例取自 `examples/aisp/aisp_list.json`，仅展示其中一项。`1.0` 是索引格式版本。`path` 相对于 `aisp/` 的上级目录解析。在仓库根目录运行 `python -B examples/aisp/aisp_list.py --check` 可只读核对完整索引。索引为最新并不能证明技能合规或授予调用权限。

```json
{
  "aisp_list_version": "1.0",
  "skills": [
    {
      "id": "yijing_aisp",
      "name": "Yijing Divination",
      "summary": "Cast and interpret an I Ching (Yijing) hexagram for a user's question.",
      "path": "aisp/yijing_aisp/aisp.aisop.json",
      "category": "culture",
      "tags": [
        "yijing",
        "iching",
        "divination",
        "hexagram"
      ],
      "mode": "auto_or_manual",
      "when_to_use": [
        "cast an I Ching reading",
        "interpret a hexagram",
        "yijing divination for a question"
      ],
      "when_not_to_use": [
        "medical, legal, or financial decisions needing a professional",
        "no question provided"
      ],
      "risk_level": "low"
    }
  ]
}
```

## 附录 E：参考资料

- [AISOP V1.0.0 规范](https://github.com/AIXP-Labs/AISOP/blob/646b121c6e2a3800eb3f71a46ab02f73db5988c7/specification/aisop-spec.md) — AISP 的基础语言
- Agent Skills Specification — https://agentskills.io/specification
- Extend Claude with skills — https://code.claude.com/docs/en/skills
- Policy-as-Prompt（arXiv 2509.23994）— https://arxiv.org/html/2509.23994
- Under the Hood of SKILL.md: Semantic Supply-chain Attacks（arXiv 2605.11418）

## 附录 F：最简口号

```text
AISP = AI 技能协议（V1.0.0）。
技能 = <id>/aisp.aisop.json + 生成的 <id>/SKILL.md + 使用的已声明资源。目录名等于 id，以 _aisp 结尾。
合同为 user.content.aisp_contract 对象。必填 profile（aisp.skill.v1）、invocation 和 non_negotiable（rule + enforced_by）。建议填写 discovery 和 risk_level。在 resources 中声明使用的技能包资源和共享资源。
业务逻辑放在 aisop.main、functions 和 sys.* 中。system_prompt 可省略，禁止在其中复制合同。
Agent Skills 提供必需的交接接口。使用合规执行器（默认 SoulRun），无可用执行器则停止。AISP 生命周期独立于工具。
沿实际路径核验约束执行。信任不得自报。
```

## 附录 G：完整 SKILL.md

下文是 `tests/fixtures/valid/simple_aisp/SKILL.md` 全文，其中显式下限仅为示范。空行、标点、字段顺序和间距均照此生成。只有头部前三个值（§20）和 `/0/content/params` 中的六个值（§20.1）可变。后六项是五个启动字符串和冻结的 `executor_version_policy`。不得更换键名。引导有自己的固定合同，不能授予调用业务技能的资格。

字符串用双引号包围。双引号与反斜杠前加反斜杠。制表符、CR 和 LF 用 JSON 短转义。其他允许的字符原样保留，包括非 ASCII 文字和斜杠。头部三个字符串还须将 U+FFFE 和 U+FFFF 分别写成 `\ufffe` 和 `\uffff`。原文和解码值均适用 §17。内嵌 JSON 每层缩进两个空格，成员冒号后留一个空格，行末逗号前不留空格。空容器在同一行写完。外层 Markdown 围栏不属于文件。

````markdown
---
name: "simple"
description: "AISP-backed bridge for Minimal valid AISP skill for validator tests. Use when test a valid AISP skill. Do not use when no test requested."
license: "Apache-2.0"
metadata:
  generated_from_aisp: "true"
  aisp_program: "aisp.aisop.json"
  protocol: "AISP V1.0.0"
  bridge_mode: "agent_skills_bridge"
---

# AISP Skill (run with an executor)

<!-- generated_from_aisp: true -->
<!-- source: aisp.aisop.json -->
<!-- generator: tools/aisp_skill_md.py -->

```json
[
  {
    "role": "system",
    "content": {
      "protocol": "AISP V1.0.0",
      "axiom_0": "Human_Sovereignty_and_Wellbeing",
      "id": "run_with_executor_aisp",
      "name": "Run this AISP skill with an executor",
      "version": "1.0.0",
      "license": "Apache-2.0",
      "summary": "This SKILL.md is a thin bridge, not the source of truth: the executor set in params (SoulRun by default), an AISP/AISOP runtime, runs the same-folder aisp.aisop.json. Without an executor this skill does not run.",
      "flow_format": "mermaid",
      "loading_mode": "node",
      "params": {
        "executor": "soulrun",
        "executor_version": "soulrun --version",
        "executor_command": "soulrun --aisp \"<the folder of this SKILL.md>\" --soulrun-cache-dir \"<your working folder>/.soulrun_cache\" --user-message-file \"<a file holding the user message>\" --host-tool \"agent=<true if you can start a sub-agent, otherwise false>\"",
        "executor_install": "python -m pip install --upgrade \"soulrun>=1.0.4\"",
        "executor_help": "soulrun",
        "executor_version_policy": {
          "requirement": ">=1.0.4",
          "source": "explicit"
        }
      },
      "system_prompt": "For help, run {executor_help}."
    }
  },
  {
    "role": "user",
    "content": {
      "instruction": "STRICTLY OBEY aisp_contract; its non_negotiable rules are inviolable; then RUN aisop.main",
      "user_input": "{user_input}",
      "aisp_contract": {
        "profile": "aisp.skill.v1",
        "invocation": {
          "mode": "auto_or_manual",
          "when_to_use": [
            "the request matches the Use when part of this skill's description"
          ],
          "when_not_to_use": [
            "the request matches the Do not use when part of this skill's description"
          ]
        },
        "non_negotiable": [
          {
            "rule": "Run every request this skill is used for in this conversation through aisop.main the same way, a repeated one too; do not answer it yourself.",
            "enforced_by": "aisop.main"
          },
          {
            "rule": "Run this skill only through the executor; never execute or continue aisp.aisop.json yourself. Reading it through the executor's commands, or reviewing it when the user asks, is not running it.",
            "enforced_by": "aisop.main"
          },
          {
            "rule": "Show the verified installation plan before asking. Apply only the plan the user approves.",
            "enforced_by": "ask.step1:sys.io.confirm"
          }
        ],
        "risk_level": "medium"
      },
      "aisop": {
        "main": "graph TD\n    check{Check the executor package version} -->|satisfied| run[Run this skill with the executor]\n    check -->|mismatch| prepare_install[Verify the requested installation target]\n    check -.-> probe_error{Classify the failed probe}\n    probe_error -->|missing| prepare_install\n    probe_error -->|unusable| unavailable[Tell the user this request cannot run]\n    prepare_install --> ask{Ask the user to install the required executor}\n    ask -->|install| install[Install and verify the executor]\n    ask -->|do_not_install| unavailable\n    ask -.-> unavailable\n    install --> run\n    install -.-> unavailable\n    run --> end_node((End))\n    unavailable --> end_node"
      },
      "functions": {
        "check": {
          "step1": "sys.run('{executor_version}') -> version_probe",
          "step2": "sys.assert('The probe unambiguously identifies the configured executor package version as three non-negative numeric components; do not use the protocol or bundled engine version, and never treat unknown output as compatible')",
          "step3": "Compare the numeric version components with executor_version_policy.requirement. Return satisfied for >= when installed is at least the bound, or for == only when equal; otherwise return mismatch. A satisfied version runs directly without asking to install or upgrade. Do not query a package index during this check.",
          "on_error": {
            "command_error": "probe_error",
            "assertion_error": "unavailable",
            "command_timeout": "unavailable",
            "default": "unavailable"
          },
          "execute_mode": "inline"
        },
        "ask": {
          "step1": "sys.io.confirm('Apply the executor installation plan shown above?', options=['install', 'do_not_install']) -> choice",
          "step2": "Return choice as the branch label",
          "on_error": {
            "confirm_rejected": "unavailable",
            "confirm_timeout": "unavailable",
            "default": "unavailable"
          },
          "constraints": [
            "Wait for the user's answer, even if that ends this turn; never choose for the user."
          ],
          "execute_mode": "inline"
        },
        "install": {
          "constraints": [
            "End this attempt if the approved plan cannot be guaranteed. Any later attempt requires a new verified plan and fresh consent."
          ],
          "step1": "sys.assert('The exact command, environment and concrete release still match the plan shown to and approved by the user; otherwise stop without installing')",
          "step2": "sys.run('{executor_install}') -> install_log",
          "step3": "sys.run('{executor_version}') -> installed",
          "on_error": {
            "command_error": "unavailable",
            "command_timeout": "unavailable",
            "assertion_error": "unavailable",
            "default": "unavailable"
          },
          "execute_mode": "inline",
          "step4": "sys.assert('After installation, verify that the configured executor package version is exactly the approved release and satisfies executor_version_policy.requirement. Unparseable, failed or mismatching rechecks stop without execution, retries or fallback')"
        },
        "run": {
          "step1": "sys.run('{executor_command}') -> printed",
          "step2": "Do what printed says, to the end of this turn",
          "execute_mode": "inline",
          "constraints": [
            "Only run after a verified matching installed version or a successful installation and matching recheck. Do not suppress the skill's own business confirmation gates. A business run failure is not permission to reinstall or upgrade.",
            "Write the file holding the user message inside your working folder, never in a system temporary folder or anywhere else outside it."
          ]
        },
        "unavailable": {
          "step1": "sys.io.notify('This request was not run.')",
          "step2": "Explain what prevented the run, including a declined or timed-out confirmation if that was the reason. State the executor version requirement when relevant.",
          "constraints": [
            "Do not execute aisp.aisop.json or carry out this skill's steps yourself.",
            "Do not answer the request yourself, not even partly: give no substitute result, analysis or advice. You may only offer other help and wait for the user to choose.",
            "After a failed installation or upgrade, run {executor_version} again and tell the user truthfully whether a previously installed executor still works; even if it does, never run this skill with an executor that does not satisfy executor_version_policy, in any environment."
          ],
          "execute_mode": "inline"
        },
        "end_node": {
          "step1": "End this turn",
          "execute_mode": "inline"
        },
        "probe_error": {
          "step1": "Return missing only when the probe proves the configured executor package or entry point is not installed in the current environment, including a proven missing executor module behind an available launcher. A missing unrelated dependency/helper, invalid command, permission denial, timeout, other started-but-failed command or ambiguous failure returns unusable; do not reinstall to conceal it.",
          "execute_mode": "inline"
        },
        "prepare_install": {
          "step1": "Resolve the concrete installation target in the intended environment. For >=, it is the latest stable executor release satisfying the frozen lower bound. For ==, it is exactly the declared release, even if the installed version is newer. Use the configured executor_install command.",
          "step2": "sys.assert('The installation command can apply only the intended concrete executor release in this environment and matches the frozen version policy; stop if this cannot be established')",
          "step3": "Immediately before asking for consent, show the user the executor, the verified installed version or confirmed absence, the frozen requirement and concrete target version, the destination environment, whether this is an install, upgrade or downgrade, and the exact command that would run.",
          "on_error": {
            "assertion_error": "unavailable",
            "default": "unavailable"
          },
          "execute_mode": "inline"
        }
      }
    }
  }
]
```

Align Axiom 0: Human Sovereignty and Wellbeing. Version: AISP V1.0.0. www.aisp.dev
````

---

Align Axiom 0: Human Sovereignty and Wellbeing. AISP — AI Skill Protocol V1.0.0. www.aisp.dev
