# 编写第一个 AISP 技能

[English](first-aisp-skill.md)

制作一张阅读卡。用户点名调用 `reading_note_aisp` 时，技能读取一个本地问题，核对原文后原样返回。它不回答问题，也不保存文件。本页离线建包和检查。如需体验执行器，可另看[运行易经技能](run-your-first-skill_CN.md)。

## 1. 准备空目录

使用 Python 3.11 或更高版本，准备一份已审查的本仓源码，放在名为 `AISP` 的目录下。在它旁边新建空目录 `workshop`。**在 workshop 内打开终端**，本页所有命令都在该目录执行。Windows 用 PowerShell，Linux 用 POSIX shell。若本机只有 `python3`，把各行开头的 `python` 换成 `python3`。

```text
parent/
├── AISP/
│   ├── tools/
│   └── examples/aisp/aisp_list.py
└── workshop/                       ← 从这里开始
```

创建技能目录和内容固定的 UTF-8 资源。只在这个临时练习目录中操作，重复下面的命令会覆盖样例文本。

```bash
python -B -c "from pathlib import Path; p=Path('aisp/reading_note_aisp/data'); p.mkdir(parents=True, exist_ok=True); (p/'question.txt').write_bytes(b'Which sentence changed your mind?')"
```

生成的文件是 `aisp/reading_note_aisp/data/question.txt`。全文是 `Which sentence changed your mind?`，末尾无换行。编辑器若自动补换行，断言读到的文本就会改变。

## 2. 保存完整程序

将下方整个数组以 UTF-8 保存为 `aisp/reading_note_aisp/aisp.aisop.json`。保留原入口句和目录名的精确拼写。

```json
[
  {
    "role": "system",
    "content": {
      "protocol": "AISP V1.0.0",
      "axiom_0": "Human_Sovereignty_and_Wellbeing",
      "id": "reading_note_aisp",
      "name": "Reading card",
      "version": "1.0.0",
      "license": "Apache-2.0",
      "summary": "Show one reading question from a local card.",
      "flow_format": "jsonflow",
      "loading_mode": "node",
      "tools": [
        "filesystem"
      ],
      "params": {},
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
          "mode": "manual_only",
          "when_to_use": [
            "the user names reading_note_aisp for a reading card"
          ],
          "when_not_to_use": [
            "the user asks to save a file or answer the question"
          ]
        },
        "non_negotiable": [
          {
            "rule": "Show only the specified question after checking its text.",
            "enforced_by": "read.step2:sys.assert"
          }
        ],
        "discovery": {
          "category": "reading",
          "tags": [
            "card"
          ]
        },
        "risk_level": "low",
        "resources": [
          {
            "id": "question",
            "path": "data/question.txt",
            "kind": "data",
            "mode": "read_only"
          }
        ]
      },
      "aisop": {
        "main": {
          "read": {
            "next": [
              "done"
            ]
          },
          "done": {}
        }
      },
      "functions": {
        "read": {
          "step1": "sys.io.read('data/question.txt') -> question",
          "step2": "sys.assert(\"question == 'Which sentence changed your mind?'\", 'Unexpected reading card')",
          "step3": "Return question unchanged.",
          "execute_mode": "inline",
          "output_mapping": "question"
        }
      }
    }
  }
]
```

第一条消息指定技能身份和文件系统工具。第二条给出入口、合同和流程。`read` 的第一步读取资源，第二步核对文本，第三步原样返回。合同把规则绑定到 `read.step2` 的断言。空节点 `done` 表示流程结束。

## 3. 生成并校验单个技能

```bash
python -B ../AISP/tools/aisp_skill_md.py aisp/reading_note_aisp --write --executor-version-requirement ">=1.0.4"
python -B ../AISP/tools/aisp_readme.py aisp/reading_note_aisp --write
python -B ../AISP/tools/aisp_skill_md.py aisp/reading_note_aisp --check
python -B ../AISP/tools/aisp_readme.py aisp/reading_note_aisp --check
python -B ../AISP/tools/aisp_validate.py --strict-readme aisp/reading_note_aisp
```

应先看到两行 `Wrote`，再看到三项 `PASS`，最后一项包含 `(0 fail, 0 warn)`。任何命令退出码非零都先停下。显式指定 `>=1.0.4` 可以离线冻结本例的 SoulRun 包版本要求，无需查询版本或安装软件。包版本相符不能证明执行器已支持所需行为。要试运行随仓示例，请先按[首次运行指南](run-your-first-skill_CN.md)核实环境。

检查 JSON 同目录的 `SKILL.md` 和 `README.md`。前者是必备的执行器引导，后者向读者介绍技能。此处的 `PASS` 不会执行技能或展示问题。改变技能时请改源 JSON，手写笔记另存。对已有的有效接口重新生成时，省略 `--executor-version-requirement` 即可保留已有版本策略。

## 4. 需要目录发现时再做这一步

第 3 步只检查单个技能包。检查集合时，缺少 `aisp/README.md` 会使 EC1 失败，`aisp_list.py` 和 `aisp_list.json` 每缺一份就报一条警告。请人工核对 README 是否说明了集合里有什么、如何发现技能、如何运行技能以及如何新增技能。

运行前先审查 `../AISP/examples/aisp/aisp_list.py`。第一条命令复制脚本并写入目录说明，重复执行会覆盖练习目录中的这两份文件。

```bash
python -B -c "from pathlib import Path; from shutil import copyfile; copyfile('../AISP/examples/aisp/aisp_list.py','aisp/aisp_list.py'); Path('aisp/README.md').write_bytes(b'# Reading workshop\n\nThis catalog contains local AISP reading skills. Run commands from workshop/.\n\n- Discover skills in aisp/aisp_list.json. Check the index with python -B aisp/aisp_list.py --check.\n- Ask for reading_note_aisp by name. Use aisp/reading_note_aisp/SKILL.md to hand execution to a conforming executor. Stop if none is available.\n- To add a skill, create a folder under aisp/ matching its ID ending in _aisp. Include aisp.aisop.json and its resources. Generate SKILL.md and README.md, validate the package, then run python -B aisp/aisp_list.py --json.\n')"
python -B aisp/aisp_list.py --json
python -B aisp/aisp_list.py --check
python -B ../AISP/tools/aisp_validate.py --strict-readme aisp
```

应看到 `1 AISP skill(s).`、`aisp_list.json ok` 和父目录 `PASS`。此时目录共七份文件。

```text
aisp/
├── README.md
├── aisp_list.py
├── aisp_list.json
└── reading_note_aisp/
    ├── aisp.aisop.json
    ├── data/question.txt
    ├── SKILL.md
    └── README.md
```

## 出错时如何恢复

| 现象 | 操作 |
|---|---|
| Python 找不到 `../AISP/tools/` | 确认两个目录同级，终端位于 `workshop`。 |
| 入口或合同版本报错 | 按第 2 步还原完整入口句和 `aisp.skill.v1`。 |
| 资源缺失或内容改变 | 先恢复预期文件名和内容，再考虑重新生成 README。它记录的摘要涵盖资源原始字节，多一个换行也可能使摘要失效。按改过的文本重新生成 README 可以消除这项差异，但运行时断言仍会失败。 |
| 已有其他版本的 `SKILL.md` | 保留原件到包外，审查配置后在干净副本明确重建。 |
| 索引过期 | 先检查技能目录，再重跑第 4 步最后三行。 |

[转换已有技能](convert-a-skill_CN.md) · [检查一致性](conformance-walkthrough_CN.md) · [运行第一个技能](run-your-first-skill_CN.md)

> Align Axiom 0: Human Sovereignty and Wellbeing. AISP — AI Skill Protocol V1.0.0. www.aisp.dev
