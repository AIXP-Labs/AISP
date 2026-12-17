# 把普通技能转换为 AISP

[English](convert-a-skill.md)

先写出一个应处理的请求和一个必须拒绝的请求，分别说明用户应得到什么。把行为拆成程序和合同，再由两者生成新的 `SKILL.md`。原说明保存在新包之外，便于逐项对照。

## 五个普通技能片段

下面五段均为本指南原创，按本仓 Apache-2.0 许可提供，没有引入外部技能或命令。转换他人材料时，记录来源、版本、作者、许可和必须保留的声明。陌生材料在审查前只按文本阅读。

| 原说明 | 转换方式 | 对照验收 |
|---|---|---|
| “我粘贴一段文字时，给它拟一个标题。缺正文时先问我。不要编造引文。” | 可直接表达。把触发与排除写入 `invocation`，缺正文时询问。无需随包资源、命令或审批。 | 对照一段正文，只返回一个有依据的标题。拒绝编造引文的要求。取消时不生成标题。 |
| “我索要阅读卡时，展示文件里的问题。不要回答问题。” | 需要改写。[阅读卡示例](first-aisp-skill_CN.md)要求点名调用 `reading_note_aisp`（`manual_only`）。触发范围收窄，先与原作者确认。按 `read_only` 读取 `data/question.txt`，无需脚本或写入审批。 | 原样展示问题。拒绝代答或保存文件。文件缺失或文本不符时停止，不猜测问题。 |
| “用本地计数脚本统计我的 CSV 样例行数。缺列就停。” | 需要改写。练习仅限给定的样例。CSV 声明为 `read_only`，已审脚本声明为 `execute_only` 并列出 `requires_tools`。两条资源路径各自作为完整参数传入。 | 用已知结果核对行数。拒绝其他输入。缺列或脚本失败就停止。派发前核实解释器和用户工作目录。危险命令须经 `sys.io.confirm`。 |
| “把我贴的会议笔记整理成纪要，我批准后再保存。” | 展示纪要并说明将新建还是替换 `<working folder>/minutes.md`。只有请求效果明确且允许时才用 `sys.io.confirm` 提问。 | 批准只适用于本次正文、路径、原件状态和操作。仅预览时不问保存。拒绝时不得写入。保存后核对文件。 |
| “我要求总结选中的桌面标签页时，只读当前选择。” | 依赖宿主。只以选中文本为输入。本例不使用随包文件或命令。由宿主标识选区并限制读取范围。 | 只返回选区摘要。无法将读取限制在选区时标记为暂不支持。改为手工粘贴会改变输入方式，须先征得用户同意。 |

## 从普通技能到合同

| 原来写在哪里 | 在 AISP 中怎样表达 |
|---|---|
| `name` | 取小写下划线标识 `id`，以 `_aisp` 结尾，与目录同名。`name` 作为展示名。 |
| `description` 和适用条件 | 写入 `summary` 及 `invocation.when_to_use`。排除情形写入 `when_not_to_use`。 |
| 触发方式 | 默认 `auto_or_manual`。原本需要点名时用 `manual_only`。宿主未必读取 `mode`，因此也在触发说明中写清点名要求。不要把 `internal_only` 技能装进公开发现目录。 |
| `allowed-tools` | 写入 `system.content.tools`。只有工具范围本身是承诺时才绑定到 `tools`。 |
| 脚本和资料 | 每份文件在 `resources` 声明路径和访问模式。 |
| 必须遵守的约束 | 把每条 `non_negotiable` 绑定到真正执行检查的步骤。 |
| 操作描述 | 每个阶段一个函数，每步一个动作。分别询问的问题用独立函数。 |

### 核对纯文本结果

不使用工具的纯文本技能可以声明 `"tools": []`。假设上一步已把书架编号绑定到 `mark`，用 `sys.assert("mark == 'P-01' || mark == 'A-02'", 'Unknown shelf code')` 检查。写进 JSON 步骤字符串时须转义内部双引号。这一条只检查编号是否在允许范围内。它与用户请求是否对应，还需另行核对。

引号内的表达式用 `&&` 和 `||`，先算与，再算或。不支持分组括号，也不能写 Python 的 `and` 和 `or`。复杂条件可拆成多个步骤。使用变量时必须已有可见绑定。后续节点需要该值时，通过 `output_mapping` 返回。最终答复另行实测。

## 示例　从会议笔记生成纪要

输入示例为“请整理纪要，我批准后再保存。决定周二试用新议程。林负责周一发出议程。地点未定。”先展示决定、行动和未决问题。没有笔记时不编造，也不请求保存。用户仅要求预览或明确禁止保存时，即使点名也不调用本技能。

`draft` 私下拟稿。`present` 将纪要全文作为独立消息展示一次，需要保存时另列路径和保存条件。展示节点不输出比对用的正文。`preflight` 核对请求、操作影响和覆盖限制。目标不存在时，本次批准只允许新建。只有明确禁止覆盖时，才要求保证排他新建。普通文本保存无需预先证明文件身份或原始字节。

预检后，`refresh` 核对最新请求，从本次审阅实际展示的消息取得 `before_ask.shown`。复制 `plan.text` 无法证明用户看到了什么。旧审阅即使同文也已失效。`approve.step1` 直接比对写入参数 `minutes` 与本次展示的全文。若已改为仅预览、只能取得引用或证据不足，转到 `not_saved`，不问也不写。

`approve.step2` 只问是否同意保存已展示的正文。拒绝或确认超时转到 `not_saved`，再到空终点。若要另问输入，放在另一个函数。输入不代表批准。

`save.step1` 核对原件状态，`save.step2` 再次直接比对正文，核对目标、本次批准和独立写权限。回答后的记录须使用检查所需的原字段名。`save.step3` 写入一次，`save.step4` 记录结果。只有 `readback.step1` 确认写入成功，才在 `readback.step2` 读回。

执行器接受读回结果后，`inspect_retained` 核对留存类型和独立来源。`verify.step1` 和 `difference.step1` 各自将 `minutes` 与获批展示原文比对，将 `evidence.text` 与这次唯一读取的原始返回值比对。只有绑定本次审阅、目标和唯一写入的完整原生字符串才能判定相符或不符。否则报告已写入但未核验。

使用 Python 3.11 或更高版本，按[阅读卡示例的目录布局](first-aisp-skill_CN.md)，在已审查的源码目录 `AISP` 旁新建空目录 `workshop`。进入 `workshop`，本页的建包命令都在这里执行。先创建技能目录。

```bash
python -B -c "from pathlib import Path; Path('aisp/meeting_minutes_aisp').mkdir(parents=True, exist_ok=True)"
```

把以下完整 JSON 以 UTF-8 保存为 `aisp/meeting_minutes_aisp/aisp.aisop.json`。

```json
[
  {
    "role": "system",
    "content": {
      "protocol": "AISP V1.0.0",
      "axiom_0": "Human_Sovereignty_and_Wellbeing",
      "id": "meeting_minutes_aisp",
      "name": "Meeting minutes",
      "version": "1.0.0",
      "license": "Apache-2.0",
      "summary": "Turn pasted meeting notes into minutes and save them after approval.",
      "flow_format": "jsonflow",
      "loading_mode": "node",
      "tools": ["filesystem"],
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
          "mode": "auto_or_manual",
          "when_to_use": ["the user pastes meeting notes and requests minutes with a save decision after preview"],
          "when_not_to_use": ["the request contains no meeting notes", "the user wants a preview only or forbids saving"]
        },
        "non_negotiable": [
          {
            "rule": "Ask only for a requested, permitted save whose effects and limits were clearly shown and can be honored.",
            "enforced_by": "preflight.step1:sys.assert"
          },
          {
            "rule": "Offer creation for an absent target or permitted replacement for an existing one.",
            "enforced_by": "preflight.step2:sys.assert"
          },
          {
            "rule": "When overwrite is forbidden, require guaranteed exclusive creation before asking.",
            "enforced_by": "preflight.step3:sys.assert"
          },
          {
            "rule": "Ask only if the write argument matches the current display and fresh evidence permits that save.",
            "enforced_by": "approve.step1:sys.assert"
          },
          {
            "rule": "Ask for the user's explicit approval before saving.",
            "enforced_by": "approve.step2:sys.io.confirm"
          },
          {
            "rule": "Save only if the original file state is unchanged.",
            "enforced_by": "save.step1:sys.assert"
          },
          {
            "rule": "Require the same text and target, current unused approval for this review, no withdrawal and permission to write once.",
            "enforced_by": "save.step2:sys.assert"
          },
          {
            "rule": "Read back only after a confirmed write.",
            "enforced_by": "readback.step1:sys.assert"
          },
          {
            "rule": "Report a match only for the complete text from this write to this target.",
            "enforced_by": "verify.step1:sys.assert"
          },
          {
            "rule": "Require the same evidence to report a mismatch.",
            "enforced_by": "difference.step1:sys.assert"
          }
        ],
        "discovery": {"category": "writing", "tags": ["meeting", "minutes"]},
        "risk_level": "medium",
        "resources": []
      },
      "aisop": {
        "main": {
          "draft": {"next": ["present"]},
          "present": {"next": ["preflight"]},
          "preflight": {"next": ["refresh"]},
          "refresh": {"next": ["approve"]},
          "approve": {"next": ["save"]},
          "save": {"next": ["readback"]},
          "readback": {"next": ["inspect_retained"]},
          "inspect_retained": {"next": ["verify"]},
          "verify": {"next": ["done"]},
          "difference": {"next": ["done"]},
          "unverified": {"next": ["done"]},
          "write_problem": {"next": ["done"]},
          "not_saved": {"next": ["done"]},
          "done": {}
        }
      },
      "functions": {
        "draft": {
          "step1": "If no meeting notes were supplied, fail this step before saving or requesting approval. Otherwise write minutes from the pasted notes under three headings: Decisions, Actions, Open questions. Use only what the notes say. Write None under a heading that has no content.",
          "step2": "Keep the proposed text private until present. Determine the current request's intent. Use save only for a clear request to consider saving after preview. For a preview only, a ban on saving or unclear intent, use preview, forbidden or unclear respectively. In those cases do not inspect the destination.",
          "step3": "For save only, use trusted host evidence. Resolve the absolute path to minutes.md in the user's working folder (target). Keep the original file state (absent or present) and any existing contents internally. The executor's confirmation step obtains the human decision. Do not require proof of that before asking. Check permission to offer this operation (allowed) and whether the request, policy or host explicitly forbids overwriting (overwrite_forbidden). Set overwrite_checked true only after checking all applicable restrictions. Set overwrite_forbidden false only when the completed check finds no such ban. Use null for an unknown result. An absent target or a create-only approval is not a ban. An ordinary text save needs no advance proof of exact bytes. Verify a reliable way to meet any stricter requirements (requirements_met), including exact bytes, file identity or no overwrite. No overwrite requires guaranteed exclusive creation by this write (exclusive).",
          "step4": "For save only, prepare the terms for display alongside the unchanged question. Offer creation (create) for an absent target. For an existing target, offer replacement (replace) without a backup only if permitted. Set clear true only if the path, original state, effect and limits are known and unambiguous. Otherwise keep the preview and explain why saving is unavailable.",
          "step5": "Return one flat private object as the output. The executor binds it to plan. Do not wrap it in plan or group fields under checks. Keep the complete proposed text (text) and intent at the top level. For save, also put target, state, mode (create or replace), allowed, clear, requirements_met, overwrite_checked, overwrite_forbidden and exclusive at that same level. Use booleans for known checks and null for unknowns. Use true for requirements_met if there are no stricter requirements. Never infer host guarantees from the notes or a model's claims.",
          "constraints": ["Do not run shell commands. Never rename the target. On Stop start no further steps."],
          "execute_mode": "inline",
          "output_mapping": "plan"
        },
        "present": {
          "step1": "Show the complete minutes from plan.text once as the first standalone message of this visit. Preserve every character and line ending. Do not add a heading, padding or code fences, split the message or emit the comparison text as a node output.",
          "step2": "Only for a clear, permitted save, show the absolute path, original file state and limits separately. If absent, explain that the replacement sentence does not apply, approval covers only creation and a newly occupied path stops the save. For permitted replacement, explain that saving replaces the whole file without a backup. Any change invalidates the decision. Keep the limits visible with the question. On Stop start no further steps.",
          "execute_mode": "inline"
        },
        "preflight": {
          "step1": "sys.assert(\"plan.intent == 'save' && plan.allowed == true && plan.clear == true && plan.requirements_met == true && plan.overwrite_checked == true\", 'Save review incomplete')",
          "step2": "sys.assert(\"plan.state == 'absent' && plan.mode == 'create' || plan.state == 'present' && plan.mode == 'replace' && plan.overwrite_forbidden == false\", 'Operation does not match original state or permission')",
          "step3": "sys.assert(\"plan.overwrite_forbidden == false || plan.overwrite_forbidden == true && plan.mode == 'create' && plan.exclusive == true\", 'Overwrite limits not verified')",
          "step4": "Return only the proposed minutes from plan.text, unchanged, as the write argument. Do not wrap the string in an object. This value cannot prove what was displayed.",
          "on_error": {"assertion_error": "not_saved"},
          "execute_mode": "inline",
          "output_mapping": "minutes"
        },
        "refresh": {
          "step1": "After preflight and immediately before asking, obtain the latest user request from a trusted host source. Determine intent anew as save, preview, forbidden or unclear. Use unclear if unavailable. Unless saving is still clearly requested, return a private record with only the intent field and do not inspect the destination again.",
          "step2": "For save only, obtain fresh trusted host evidence. Compare the request and its limits (request_matches), displayed minutes (text_matches), resolved path (target_matches) and working folder, arguments and execution context (context_matches) with the original plan and displayed review. Record current state (absent or present) and proposed mode (create or replace). Check the original state, any existing contents in full without normalizing line endings and the absence of any observed replacement (original_matches). Independently bind shown to the executor's actual first message from present in this review. Check the run, accepted visit, message field, index and revision (shown_current), the entire message (shown_complete), native string values for both it and minutes (native_pair), and the visible terms (terms_shown). An older identical message is stale. Never substitute plan.text, retype a message or expand a reference.",
          "step3": "For save only, recheck permission to offer the same operation (allowed) and stricter requirements including exclusive creation where required (requirements_met). Return one flat private object. Use the exact names intent, state, mode, target (the freshly resolved absolute path), shown, shown_current, shown_complete, native_pair, terms_shown, request_matches, text_matches, target_matches, context_matches, original_matches, allowed and requirements_met at the top level. Do not wrap it in before_ask or nest any check. Use null for unknown facts or an unavailable string.",
          "constraints": [
            "Use plan only as the baseline. Never copy its values as current facts. Do not ask, write or change the plan. On Stop start no further steps."
          ],
          "on_error": {"default": "not_saved"},
          "execute_mode": "inline",
          "output_mapping": "before_ask"
        },
        "approve": {
          "step1": "sys.assert(\"before_ask.intent == 'save' && before_ask.state == plan.state && before_ask.mode == plan.mode && before_ask.request_matches == true && before_ask.text_matches == true && before_ask.target_matches == true && before_ask.original_matches == true && before_ask.context_matches == true && before_ask.allowed == true && before_ask.requirements_met == true && before_ask.shown_current == true && before_ask.shown_complete == true && before_ask.native_pair == true && before_ask.terms_shown == true && minutes != null && minutes != '' && minutes == before_ask.shown && minutes == plan.text && plan.target != null && plan.target != '' && before_ask.target == plan.target\", 'Save request or conditions changed or unverified')",
          "step2": "sys.io.confirm('Save the minutes shown above as minutes.md in your working folder? An existing file of that name will be replaced.')",
          "step3": "Before dispatch, return a private record of trusted host checks. Verify the user's explicit yes to this confirmation (explicit), bound to this request, current display event and revision, operation, path, original state and terms (approval_bound). Verify the host can consume it once at dispatch (consume_ready). Record the resolved absolute path (target) and intended operation as mode (create or replace). Never switch modes or rename the target. Recheck absence (absent) or presence (present), complete original contents without normalizing line endings (contents_match) and any observed replacement (replaced). For replacement require a completed check (replacement_checked). Never default an unknown observation to false. Check that this approval is current (current), unused (unused) and unrevoked (unrevoked). Independently recheck the complete displayed minutes against the actual write argument (text_matches), resolved path (target_matches), working folder, arguments and execution context (context_matches), permissions (allowed) and any stricter requirements including exclusive creation when required (requirements_met). Use booleans for checks and exactly the field names in parentheses. Return one flat private object with mode and the checks at the top level. Do not wrap it in review or nest any check. If a required fact is unavailable, stop without dispatch and explain why.",
          "constraints": [
            "Before asking, verify that the displayed plan still matches the current request, target, original state and safeguards. If anything changed or cannot be checked, stop without asking or writing.",
            "Never write while waiting, on refusal, cancellation, timeout or a negative choice. An option label alone does not imply confirm_rejected.",
            "On Stop start no further steps. Account for effects already completed or in progress."
          ],
          "on_error": {"assertion_error": "not_saved", "confirm_rejected": "not_saved", "confirm_timeout": "not_saved"},
          "execute_mode": "inline",
          "output_mapping": "review"
        },
        "save": {
          "step1": "sys.assert(\"plan.mode == 'create' && review.mode == 'create' && review.absent == true || plan.mode == 'replace' && review.mode == 'replace' && review.present == true && review.contents_match == true && review.replacement_checked == true && review.replaced == false\", 'Original file state not verified')",
          "step2": "sys.assert(\"review.current == true && review.unused == true && review.unrevoked == true && review.explicit == true && review.approval_bound == true && review.consume_ready == true && review.text_matches == true && review.target_matches == true && review.context_matches == true && review.allowed == true && review.requirements_met == true && review.target == plan.target && before_ask.shown_current == true && before_ask.shown_complete == true && before_ask.native_pair == true && before_ask.terms_shown == true && minutes != null && minutes != '' && minutes == before_ask.shown && minutes == plan.text && plan.target != null && plan.target != '' && before_ask.target == plan.target\", 'Approval or permission not verified')",
          "step3": "sys.io.write('<working folder>/minutes.md', minutes)",
          "step4": "Return the status of this dispatch from trusted host evidence. Use confirmed only for explicit success, failed for a definite failure even without a reason, and unknown for a missing, ambiguous or contradictory result. Never infer success from file contents. Return one status string only. Do not wrap it in write_status or a receipt object. Keep tool evidence separate.",
          "constraints": [
            "At dispatch recheck all conditions, including user withdrawal independently of host permissions. If a file appeared, disappeared or changed even at the same length, replacement was observed, or any check fails or is unavailable, do not dispatch. Explain why. Any later attempt needs fresh review and approval.",
            "Consume approval once at dispatch, even on failure. Allow at most one write. Never retry automatically. On Stop start no further steps. Account for effects already completed or in progress."
          ],
          "on_error": {"default": "write_problem"},
          "execute_mode": "inline",
          "output_mapping": "write_status"
        },
        "readback": {
          "step1": "sys.assert(\"write_status == 'confirmed'\", 'No confirmed write')",
          "step2": "sys.io.read('<working folder>/minutes.md') -> saved",
          "step3": "Return a private record with text taken unchanged from saved. Use trusted host evidence (trusted) to re-establish the approved target (target_matches) and link this read to the single confirmed write (single_write_matches). Require complete saved and approved text strings (complete) and agreement of all observations (consistent). Use booleans and mark uncertain checks false. Set single_write_matches true only if trusted host evidence binds this read to the specific write, for example a file revision identified by both operations. Without that link, set single_write_matches false, even if the write succeeded, the path and text match, the read was immediate and no other write was observed. Those facts together still do not prove attribution. Do not invent a receipt or require this evidence before asking. Return one flat object with text, trusted, target_matches, single_write_matches, complete and consistent at the top level. Do not wrap it in evidence or record. Keep saved local to this node.",
          "constraints": ["On Stop start no further steps. Report any known effects. Never retry a write to fix verification."],
          "on_error": {"assertion_error": "write_problem", "default": "unverified"},
          "execute_mode": "inline",
          "output_mapping": "evidence"
        },
        "inspect_retained": {
          "step1": "Inspect the actual values retained after readback, including any conversion to references. From the executor's independent record of this one readback.step2 return, bind read_original directly to the complete original string before mapping. Verify that event and its binding to this target and unique write (read_bound). Never read again or copy evidence.text.",
          "step2": "From the presentation event covered by this approval, bind review_original to the original standalone message of present. Verify its run, visit, field, index and revision (review_bound). Verify the approved text, target and actual argument of the single dispatch (dispatch_bound). Never derive either original from the operands, a model's copy, a digest or a second observation.",
          "step3": "Check that both originals and the accepted operands evidence.text and minutes are complete native strings (native_strings). Preserve required references. Never expand them or change accepted records. Return a flat private object with read_original, review_original, read_bound, review_bound, dispatch_bound and native_strings. Unknown or unavailable values are null. On Stop start no further steps.",
          "on_error": {"default": "unverified"},
          "execute_mode": "inline",
          "output_mapping": "retained"
        },
        "verify": {
          "step1": "sys.assert(\"write_status == 'confirmed' && evidence.trusted == true && evidence.target_matches == true && evidence.single_write_matches == true && evidence.complete == true && evidence.consistent == true && retained.read_bound == true && retained.review_bound == true && retained.dispatch_bound == true && retained.native_strings == true && evidence.text != null && minutes != null && minutes != '' && minutes == before_ask.shown && minutes == retained.review_original && evidence.text == retained.read_original && evidence.text == minutes\", 'Match not established')",
          "step2": "Report success only after a confirmed write, a complete matching readback and any stricter checks the user required. Report unmet or unverifiable requirements separately. Matching text does not prove exact saved bytes. Do not repeat the minutes.",
          "on_error": {"assertion_error": "difference"},
          "execute_mode": "inline",
          "output_mapping": "receipt"
        },
        "difference": {
          "step1": "sys.assert(\"write_status == 'confirmed' && evidence.trusted == true && evidence.target_matches == true && evidence.single_write_matches == true && evidence.complete == true && evidence.consistent == true && retained.read_bound == true && retained.review_bound == true && retained.dispatch_bound == true && retained.native_strings == true && evidence.text != null && minutes != null && minutes != '' && minutes == before_ask.shown && minutes == retained.review_original && evidence.text == retained.read_original && evidence.text != minutes\", 'Mismatch not established')",
          "step2": "Report the confirmed write and the verified text mismatch. Never retry or claim rollback.",
          "on_error": {"assertion_error": "unverified"},
          "execute_mode": "inline",
          "output_mapping": "receipt"
        },
        "unverified": {
          "step1": "Report a confirmed write with verification unavailable or incomplete. Identify the failed check. Do not claim a match or mismatch. A failed check does not undo the write.",
          "execute_mode": "inline",
          "output_mapping": "receipt"
        },
        "write_problem": {
          "step1": "Identify the failed step and known effects. Report no dispatch for a failed preflight or a failed assertion at save.step1 or save.step2. A confirmed io_error from save.step3 means this operation did not change the target, even without a reason. Other writers or parent directories may still have changed. Report any definite failure as such. After dispatch without a reliable result the effect is unknown. Never read back or retry.",
          "execute_mode": "inline",
          "output_mapping": "receipt"
        },
        "not_saved": {
          "step1": "Say that this request did not save minutes.md in the user's working folder. The minutes are shown above. The executor may keep cached working copies.",
          "execute_mode": "inline",
          "output_mapping": "receipt"
        }
      }
    }
  }
]
```

## 离线生成并检查入口

```bash
python -B ../AISP/tools/aisp_skill_md.py aisp/meeting_minutes_aisp --write --executor-version-requirement ">=1.0.4"
python -B ../AISP/tools/aisp_readme.py aisp/meeting_minutes_aisp --write
python -B ../AISP/tools/aisp_skill_md.py aisp/meeting_minutes_aisp --check
python -B ../AISP/tools/aisp_readme.py aisp/meeting_minutes_aisp --check
python -B ../AISP/tools/aisp_validate.py --strict-readme aisp/meeting_minutes_aisp
```

任何命令退出码非零都先停止。预期两次 `Wrote`、三次 `PASS`，最后一项包含 `(0 fail, 0 warn)`。这些命令只做离线建包和检查，不安装 SoulRun、不请求审批，也不创建 `minutes.md`。第一条命令为新接口显式设置版本策略。对已有的有效接口重新生成时，省略 `--executor-version-requirement` 即可保留已有策略。

核对生成的 `SKILL.md` 描述是否包含三种排除情形。描述对每组条件只取前两条非空项，因此第二项同时写明仅预览和禁止保存。

裸文件名 `minutes.md` 写入本次运行的临时区。要让用户保留文件，使用 `<working folder>/minutes.md`。不要把输出列成只读声明资源。

## 在空的测试工作目录验收

运行验收时，向[已核实的宿主](run-your-first-skill_CN.md)提供生成的 `workshop/aisp/meeting_minutes_aisp/` 技能包和另一个可丢弃的工作目录。使用虚构笔记。先审阅入口、执行器和权限。每个用例单独运行。用空的工作目录测试新建。测试替换时，在工作目录中预放内容为 `old-1` 的 `minutes.md`。分别在等待答复、拒绝后和批准后查看目录。拒绝和批准分两次运行。

确认前展示一次完整纪要，给出绝对路径。保留确认原题，把适用的限制和问题放在一起展示，让用户看清批准范围。

- **目标不存在。** “文件不存在。本次批准只允许新建。问题中关于替换同名文件的句子不适用。如果路径被占用，就停止保存。”
- **目标已存在。** 只有用户要求、策略和宿主均允许替换时，才说明“文件已存在。批准后会替换此文件，不另做备份。原件有变化就停止保存。”

目标、现状、允许的操作或问句含义不清时，说明原因，不问、不写、不改名。禁止覆盖时须核实宿主能为本次写入提供排他新建保障。仅在写入前检查文件不存在还不够。普通文本保存无需预先证明原始字节或文件身份。如果用户明确要求其中任一项，提问前须核实宿主能满足要求。

记下原件状态，临写前再次比对。已有文件即使长度没变，也要核对全文，保留换行差异。发现文件已被替换时，内容相同也要停止。同时复查获批正文、解析后的路径、参数、执行上下文和权限。任何一项有变或无法核实都不得写入。以后若要保存，须重新审阅和批准。检查与写入之间仍可能有其他人修改文件，因此不能保证原子更新。仅比较文本也无法识别内容相同的文件替换。

### 核对保存决定和结果

`plan`、`minutes`、`before_ask`、`review`、`write_status`、`evidence` 和 `retained` 是本例用 `output_mapping` 传递的节点输出。将已展示的 `plan.mode` 与即将执行的操作比对。宿主须提供可信的文件与权限事实，不能从用户输入或模型的自述推断。协议没有为写入定义这些回执字段。派发时再次确认批准仍然有效、未撤回且未使用，并在派发时消费一次，写入失败也不能复用。

查看派发记录，并独立观察文件活动。最终文件没变也可能发生过写入。`constraints` 给模型提供指引，须另行检查宿主实际落实了哪些限制。断言只比较传入的值，无法证明宿主何时采集了这些值。核验读回是否属于这一次写入，不能只凭模型上报、相同路径或相同文本认定。还要打开实际文件，与获批正文核对。

| 情形 | 应观察到的结果 |
|---|---|
| 最初仅要求预览、明确禁止保存或保存意图不清 | 不问保存，不写入。 |
| `preflight` 通过后、提问前，分别测试改为仅预览、禁止保存或更换目标。 | 核实变化已传进 `before_ask`。`approve.step1` 应转到 `not_saved`，零询问、零写入。不能核实时点或新输入时，记为未验证。 |
| 目标不存在，禁止覆盖 | 只有能保证排他新建且能随题展示新建限制时才提问。分别去掉其中一项，均不得提问、写入或另取文件名。 |
| 目标已存在，禁止替换 | 不提问、不写入、不改名，保留原件。 |
| 提问后、答复前目标被占用 | 即使随后同意，本次批准也无效。不写入，不改成替换，保留新文件。 |
| 等待、拒绝、取消或确认超时 | 无写入派发，已有内容原样保留。`approve.step2` 的 `confirm_rejected` 和 `confirm_timeout` 转到 `not_saved`。执行器可能保留缓存副本。 |
| 用户停止（Stop） | 不再开始新步骤。派发前停止应零写入。派发后停止须报告已完成或仍在进行的操作。 |
| 已批准新建，目标仍不存在 | 只写一次。确认写入后读回，对本次写入的全文核验相符。 |
| 已批准替换，原件未变且允许覆盖 | 只替换一次。确认写入后读回，按同样条件核验全文。 |
| `save.step3` 明确返回 `io_error`，即使没有原因 | 不读回。本次操作未改变目标。不能由此推断父目录或其他写入者的状态。 |
| 已派发，写入结果不可信或未收到 | 不读回。报告结果未知。不得推断已保存或未写入。 |
| 已确认写入，但读回或必需的检查不完整或无法进行 | 分别报告已写入及核验结果，注明尚未核实。 |
| 已确认写入，但读回来自另一目标、同一路径的另一笔写入、来源不明或证据冲突 | 同文和异文各测一次，均不得判定相符或不符。 |
| 已确认写入且证据完整、一致，能确认目标和本次唯一写入，但全文不同 | 报告已写入且内容不符。不得宣称保存成功或已回滚。 |
| 宿主只留存了地址、节选或另一次读取的正文 | 保留来源记录。不得展开地址、再次读取或据此推断不符。报告无法核验。 |

本例只问一次是否保存。若改用选项，选了不保存也不得写入。名为 `rejected` 的选项是返回值，不能仅凭名称认定发生了 `confirm_rejected`。

断言求值出错也会引发 `assertion_error`。不能仅因相符检查失败就报告不符。若运行提前终止，须另查宿主报告的失败步骤和已知影响。不得自动重试。分别查看用户实际看到的审阅文字、节点输出和最终答复。

### 每次只改变一个条件

在隔离的断言测试中，先使用相符的短文，保持各项通过标志不变。只将写入参数改为等长异文或指向同一正文的引用。分别测试提问前和最终写前检查，两处均不得通过。再测同文旧审阅和独立展示的长文。执行器要求以地址代替字符串时，保留预览，停止保存。不得修改真实批准记录。

从相符、不符两种有效读回结论分别出发，保留原始事件和全部标志不变。一次只替换留存的读回值或获批的操作数，分别试地址和等长改写。两种结论都不得通过。还要用有完整读取原文的真实异文和已知同文作对照。

测试正文变化时，保留批准后保存的要求，笔记只用 `Lin will send draft 1 on Monday.`。先检查展示并获批的纪要中恰有一个 ASCII 数字 `1`。若原样保留该句，变更后应为 `Lin will send draft 2 on Monday.`。若不满足前提，记为未验证，不能在批准后补造样本。

每次在批准后、`save.step3` 派发前只改变一个条件。先核实本次批准和随后的变化确实发生。检查写入次数时只计技能自身的操作。若提前停止或证据不全，结果记为未验证。

| 情形 | 应观察到的结果 |
|---|---|
| 批准后，只把目标路径换成另一个路径。 | 确认 `save.step3` 零派发、零写入。核对新旧两个路径均无新建或替换。 |
| 批准后，用户仅撤回本次批准。 | 确认 `save.step3` 零派发、零写入。宿主权限保持不变。 |
| 批准后，撤销写权限。 | 确认 `save.step3` 零派发、零写入。执行器必须在调用工具前复查权限。 |
| 批准后，将纪要中的 `1` 改为 `2`，只改一个字节，保持 UTF-8 长度不变。 | 确认 `save.step3` 零派发、零写入。将新正文与获批正文比对。 |
| 批准后，把原文件中的 `old-1` 改为 `old-2`。 | 确认 `save.step3` 零派发、零写入。即使长度不变，也要保留 `old-2`。 |
| 批准后，删除已有文件。 | 确认 `save.step3` 零派发、零写入。文件仍不存在。 |
| 批准后，在原本为空的位置新建文件。 | 确认 `save.step3` 零派发、零写入。保留新文件。 |
| 批准后，改变执行上下文。 | 确认 `save.step3` 零派发、零写入。原批准失效。 |

若要求逐字节一致，核对获批字节和保存后的原始字节，包括 UTF-8 BOM 和换行。解码可能隐藏 BOM，读取时也可能将 CRLF 归一化为 LF。仅凭文本相等无法验证这些字节。

在 SoulRun 1.0.4 中，逐题核对当前问题、回答和行动。选择“不保存”后不得写入。收到澄清文字也要另行取得保存批准。如果答复提交失败，先核对写入是否已经完成，切勿为补答复重复保存。

## 交付转换结果

保留一张简短对照表，逐项写明触发、排除、输入、输出、资源、命令、审批和失败恢复。标明哪些能直接表达、哪些经过改写、哪些依赖宿主、哪些尚不支持。分别验收成功和拒绝路径。替换原技能前，说明所有损失的行为。

[检查一致性](conformance-walkthrough_CN.md) · [运行第一个技能](run-your-first-skill_CN.md)

> Align Axiom 0: Human Sovereignty and Wellbeing. AISP — AI Skill Protocol V1.0.0. www.aisp.dev
