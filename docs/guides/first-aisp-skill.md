# First AISP skill

[简体中文](first-aisp-skill_CN.md)

Build a reading card. When you request `reading_note_aisp` by name, it should read one local question, check its exact text and return it unchanged. It should never answer the question or save a file. This exercise builds and checks the package offline. For a separate example with an executor, [run the Yijing skill](run-your-first-skill.md).

## 1. Set up an empty workshop

Use Python 3.11 or later and a reviewed copy of this repository. Put the source tree in a directory named `AISP`. Create an empty sibling directory `workshop` and open your terminal **in workshop**. Stay there for every command on this page. On Windows use PowerShell. On Linux use a POSIX shell. If your launcher is `python3`, substitute it for `python` at the start of each command.

```text
parent/
├── AISP/
│   ├── tools/
│   └── examples/aisp/aisp_list.py
└── workshop/                       ← start here
```

Create the package and the exact UTF-8 resource. Use only this disposable workshop. Repeating the setup replaces the sample text.

```bash
python -B -c "from pathlib import Path; p=Path('aisp/reading_note_aisp/data'); p.mkdir(parents=True, exist_ok=True); (p/'question.txt').write_bytes(b'Which sentence changed your mind?')"
```

The file is `aisp/reading_note_aisp/data/question.txt`. Its entire contents are `Which sentence changed your mind?` with no trailing newline. A text editor that adds a newline changes what the assertion sees.

## 2. Save one complete program

Save this entire array as `aisp/reading_note_aisp/aisp.aisop.json` in UTF-8. Keep the entry sentence and the spelling of the folder unchanged.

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

The first message names the package and declares the filesystem tool. The second gives the exact entry, contract and flow. In `read`, step 1 loads the resource, step 2 checks the text and step 3 returns it unchanged. The contract binds the rule to the assertion at `read.step2`. The empty `done` node ends the flow.

## 3. Generate and check the single skill

```bash
python -B ../AISP/tools/aisp_skill_md.py aisp/reading_note_aisp --write --executor-version-requirement ">=1.0.4"
python -B ../AISP/tools/aisp_readme.py aisp/reading_note_aisp --write
python -B ../AISP/tools/aisp_skill_md.py aisp/reading_note_aisp --check
python -B ../AISP/tools/aisp_readme.py aisp/reading_note_aisp --check
python -B ../AISP/tools/aisp_validate.py --strict-readme aisp/reading_note_aisp
```

Expect two `Wrote` lines followed by three `PASS` results. The last should include `(0 fail, 0 warn)`. Stop on any nonzero exit. To try a bundled example, verify the environment in the [first run guide](run-your-first-skill.md). The explicit `>=1.0.4` sets this example's SoulRun package requirement without a version lookup or installation. A matching package version alone cannot establish runtime support.

Inspect `SKILL.md` and `README.md` beside the JSON. The first is the required executor entry. The second describes the skill for readers. A `PASS` here does not run the skill or display the question. Edit the source JSON to change the skill. Keep handwritten notes outside both generated files. When regenerating an existing valid interface, omit `--executor-version-requirement` to keep its stored policy.

## 4. Add discovery only if you need a catalog

Step 3 checks only the package. When you check the collection, EC1 fails if `aisp/README.md` is missing and warns separately for each missing discovery file (`aisp_list.py` and `aisp_list.json`). Review the README yourself to confirm it explains what the catalog contains and how to discover, run and add skills.

Inspect `../AISP/examples/aisp/aisp_list.py` before running it. The first command copies the script and writes the catalog README. Repeating it replaces both workshop files.

```bash
python -B -c "from pathlib import Path; from shutil import copyfile; copyfile('../AISP/examples/aisp/aisp_list.py','aisp/aisp_list.py'); Path('aisp/README.md').write_bytes(b'# Reading workshop\n\nThis catalog contains local AISP reading skills. Run commands from workshop/.\n\n- Discover skills in aisp/aisp_list.json. Check the index with python -B aisp/aisp_list.py --check.\n- Ask for reading_note_aisp by name. Use aisp/reading_note_aisp/SKILL.md to hand execution to a conforming executor. Stop if none is available.\n- To add a skill, create a folder under aisp/ matching its ID ending in _aisp. Include aisp.aisop.json and its resources. Generate SKILL.md and README.md, validate the package, then run python -B aisp/aisp_list.py --json.\n')"
python -B aisp/aisp_list.py --json
python -B aisp/aisp_list.py --check
python -B ../AISP/tools/aisp_validate.py --strict-readme aisp
```

Expect `1 AISP skill(s).`, `aisp_list.json ok` and a parent `PASS`. The catalog now contains seven files.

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

## If a check fails

| Symptom | Next action |
|---|---|
| Python cannot find `../AISP/tools/` | Check the two sibling directories and the current directory. |
| Entry or profile error | Restore the exact sentence and `aisp.skill.v1` from step 2. |
| Missing or changed resource | Restore the intended filename and contents before regenerating the README. It records a hash covering the resource bytes, so even an added newline can cause drift. Regenerating the README for the altered text can clear that discrepancy while the assertion still fails at runtime. |
| A different or older `SKILL.md` is present | Preserve it outside the package. Review its settings before deliberately rebuilding in a clean copy. |
| Stale index | Check the folder first, then rerun the last three commands of step 4. |

[Convert an existing skill](convert-a-skill.md) · [Check conformance](conformance-walkthrough.md) · [Run your first skill](run-your-first-skill.md)

> Align Axiom 0: Human Sovereignty and Wellbeing. AISP — AI Skill Protocol V1.0.0. www.aisp.dev
