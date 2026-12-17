# 如何贡献 AISP

[English](CONTRIBUTING.md)

感谢您有兴趣为 AI 技能协议（AISP）做出贡献！本文档提供贡献指南。

> ⚠️ **当前阶段的贡献政策**
>
> 我们欢迎通过 **GitHub Issues 进行讨论**。
>
> **当前不接受外部 Pull Request。** 如果您有任何建议 — bug 报告、功能想法、规范澄清或一致性规则建议 — 请通过 Issue 描述。如果我们认为有价值，由维护者实现并在 commit/release notes 中署名感谢您。
>
> 此政策未来会重新审视。

> **阶段状态（V1.0.0）**
>
> AISP 当前为 V1.0.0。初期由 AIXP Labs 核心维护者按[治理流程](GOVERNANCE.md#decision-process)自行决定 AISP 的规范性变更。

## 如何贡献

### 报告 Issue

- 发现安全漏洞时，按[私下报告说明](SECURITY.md#reporting-a-vulnerability)提交，不在公开 Issue 里披露敏感细节。
- 其他缺陷、功能建议和规范提案请提交到 [GitHub Issues](https://github.com/AIXP-Labs/AISP/issues)。规范提案由维护者添加 `spec-change` 标签。
- 报告可复现的缺陷时，附上所用修订、相对仓库根目录的工作目录、命令、预期结果和实际规则代码。使用最小合成示例。分享输出前删除本机路径和私有输入。

### 提议如何处理

维护者可能在 Issue 中向您了解细节。若采纳建议，维护者会实现变更，并在提交记录或发行说明中署名感谢您。

### 规范变更

任何人都可以通过 GitHub Issues 提议修改 AISP 规范。维护者也可以直接发起修订，现阶段不设强制公开讨论期。

1. 维护者核查变更是否符合公理 0，评估技术可行性及对旧包的影响。
2. 维护者决定变更内容、版本、是否发布及发布时间。
3. 每项规范性变更都须同步更新规范、[CHANGELOG](CHANGELOG.md) 和相关文档，并在 `adrs/` 的架构决策记录（ADR）中说明受影响的旧包、迁移办法和版本选择。

### 文档变更

非规范性内容（topics、guides、reference）的建议通过 Issue 提交即可 — 错别字修正、澄清、补充示例尤其受欢迎。维护者将实现被采纳的建议。

## 写作规范

### RFC 2119 关键词

撰写规范性内容时，请使用 [RFC 2119](https://tools.ietf.org/html/rfc2119) 定义的关键词：

- **MUST** / **MUST NOT** — 绝对要求
- **SHOULD** / **SHOULD NOT** — 强烈建议（允许有据可循的例外）
- **MAY** — 真正可选

这些关键词在规范意义上**必须**大写。

### 术语规范

- 使用 "AISP 技能"（不要用 "AISP agent" 或 "AISP application"）指代受治理的技能包
- 用“技能文件夹”指代 `<id>/`（集合中为 `aisp/<id>/`），用“技能文件”指代其中的 `aisp.aisop.json`。`<id>` 是含 `_aisp` 后缀的完整标识。只有说明如何从词干构造标识时才写 `<stem>_aisp`。
- 使用 "技能合同" 指代 `user.content.aisp_contract`
- "Axiom 0" 大写（专有名词）
- 写作 "Tier A"（执行）与 "Tier S"（合同）
- 绝不用 "Claude" 或 "Anthropic" 作为品牌；后缀始终是 `_aisp`

### 文档结构

- 每个主题文档以一段简介开头
- 字段规范用表格
- 示例代码块标注语言
- 流程与架构示意用 Mermaid 图
- 文档站内部用相对链接；仅仓库内提供的规范/schema 使用公开源文件 URL，避免 MkDocs 生成越出输入目录的坏链接
- 现有中英文配对文档的要求、命令、示例和限制须同步；不得把仅英文参考页说成已有译本
- 说明一条版本条件引导，而非多套引导类型；保留显式约束、安装同意、安装后复查及执行器中立性
- 分开静态/夹具通过、真实宿主结果及发布授权；不能为通过检查而删红线或隐藏运行期 warning

### 文档检查

提交改动前，在干净源码副本的根目录运行 `pwsh -NoProfile -File scripts/release_check.ps1 -PrivacyOnly`。
这一步检查本地文件，不调用 Git 或测试套件。个人设置、对话输入和日志存放在仓外，
公开示例只用合成证据。分享前分别检查实际差异、站点、分发包和日志。

公开示例中不要放入智能体会话历史、浏览器抓包文件（`.har`）或本地认证文件。
即使文件名为 `.env.example`，仍要检查内容。CI 或发布检查失败时，在私有环境中
单独重跑对应命令。只分享已脱敏的复现材料，原始诊断保存在仓库外。

运行/进化缓存、日志、私钥和本地凭据配置不应进入分发包。`.gitignore` 用于减少
误加入，不是访问控制、秘密扫描器，也不会移除已跟踪或历史数据。公开的
`.env.example` 例外只用于经过审查的占位模板。不得用全局忽略 JSON/Markdown、
夹具或证据目录来掩盖问题。

在满足 `setuptools>=84.1.0` 的隔离环境中构建；参考工具仍无运行时第三方依赖。
测试单独使用 `jsonschema>=4` extra；pytest 和 MkDocs Material 仍为另行安装的
可选工具。检查 wheel/sdist 内容，而不只检查工作目录。CI 固定经过核验的完整
Action SHA，使用只读 contents 权限并禁用凭据持久化；更新 SHA 须重新核对上游。
这些配置不证明远程 CI 或完整漏洞审计已经通过。

使用干净的源码副本构建，客户端历史记录和归档会话应留在副本外。源码副本须保留
[setup.py](setup.py)。它为每次构建分配新的临时目录，防止 `build/lib/` 里的旧文件
进入 wheel。`MANIFEST.in` 从旧 `*.egg-info/SOURCES.txt` 清单中过滤已知私密路径。
回归测试同时提供旧清单和构建目录中的合成残留文件。
选定公开数据对照文件保留在 sdist 中，不进入仅分发工具的 wheel。必要 Python
模块和许可证文件则在两种格式中逐字节与源码比较，不仅检查文件名是否存在。
保留不意味着工具分发包包含整个仓库。
CI 安装已声明的构建后端并设置
`AISP_REQUIRE_ARCHIVE_TEST=1`，缺少合格后端时失败，不允许跳过。本地发布封装也
要求实际运行该测试；后端不合格时失败，不会代为安装。普通本机未启用该配置且
后端缺失或过旧时，此项测试为 skip，而非通过；应使用
隔离测试环境，不自动修改全局软件包。

按任务选择环境。在仓库外创建 Python 3.11 或更高版本的环境，从可信仓库根目录执行命令。

| 任务 | 准备工作 |
|---|---|
| 检查技能包或文档链接 | 直接运行源码脚本，只需标准库。 |
| 运行模式测试和必跑的归档测试 | 在测试环境执行 `python -m pip install "jsonschema>=4" "setuptools>=84.1.0"`。 |
| 开发已安装的工具 | 可选用 `python -m pip install -e ".[dev]"`。它包含 `jsonschema`，仍需单独核对当前环境中的归档测试构建后端。 |
| 实际运行示例 | 在独立环境执行 `python -m pip install -e ".[dev,soulrun]"`，额外安装 `soulrun>=1.0.4`。参阅[首次运行指南](docs/guides/run-your-first-skill_CN.md)。 |

离线测试无需执行器。使用 `pytest` 时请另行安装。可编辑安装可能在仓库中生成构建元数据，请使用干净副本做发布检查。

修改技能声明为资源的文档时，还要核对生成的 README。例如，修改 Creator 中文说明会改变资源摘要。写入前先预览结果。

```bash
python -B tools/aisp_readme.py examples/aisp/aisp_creator_evolution_aisp --print
python -B tools/aisp_readme.py examples/aisp/aisp_creator_evolution_aisp --check
```

摘要已变化时，检查会报告不一致。审阅差异后将 `--print` 换成 `--write`，再运行 `--check`。中英文指南应保持等义。修改已公布的决策记录时，同步更新 `adrs/` 和 `docs/adrs/` 中的副本。

构建文档站时，在所选环境中单独安装站点依赖。

```bash
python -m pip install mkdocs-material
```

在仓库根目录执行；输出目录须是仓外专用目录，不能含个人文件，MkDocs 会清理它：

```bash
python -B tools/check_doc_sync.py --root .
python -B tools/check_markdown_links.py --root .
python -B -m mkdocs build --strict --site-dir ../aisp-docs-site
```

这些检查不运行模型，也不授权发布。本地链接检查本身不检查 MkDocs 的 `docs/`
边界。完整 `release_check.ps1` 即使不加 `-RequireClean` 也会调用 Git；禁止 Git 时
不得运行该封装。

### 闭合签名

所有规范文档**必须**以下行结尾：

```
Align Axiom 0: Human Sovereignty and Wellbeing. AISP — AI Skill Protocol V1.0.0. www.aisp.dev
```

## 行为准则

所有贡献者必须遵守 [行为准则](CODE_OF_CONDUCT.md)。Axiom 0 承诺适用于所有贡献。

## 贡献的许可

提交 Issue 或任何其他内容（包括规范建议、Issue 中的代码片段或设计建议）即表示您同意维护者可以在 [Apache License 2.0](LICENSE) 条款下使用您提交的内容，与本项目使用相同的许可证。

---

Align Axiom 0: Human Sovereignty and Wellbeing. AISP — AI Skill Protocol V1.0.0. www.aisp.dev
