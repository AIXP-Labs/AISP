# Run your first skill

[简体中文](run-your-first-skill_CN.md)

Use the bundled `yijing_aisp` skill. It casts at random and uses a table of 64 hexagrams and an interpretation guide to write a reading for reflection. Start at the root of a reviewed source checkout with Python 3.11 or later. This first check is offline and needs no executor.

```bash
python -B tools/aisp_validate.py --strict-readme examples/aisp/yijing_aisp
```

Expect `PASS` with `0 fail, 0 warn`. If the check fails, inspect the program, resources and generated files first.

## Before you run

With the default launcher this example requires [SoulRun 1.0.4](https://pypi.org/project/soulrun/1.0.4/) or later. For offline practice use the [reading card](first-aisp-skill.md).

### Set up the executor manually

Use a separate Python 3.11+ environment that your host will use. Verify the commands before running them. Skip the first line if the installed release already meets the requirement. Keep the old environment and cache for unfinished runs.

```bash
python -m pip install --upgrade "soulrun>=1.0.4"
soulrun --version
soulrun --verify-engine
```

For 1.0.4 expect `soulrun 1.0.4 (engine 1.0.4)` and `engine 1.0.4: unchanged`. Compare `>=1.0.4` with the package version. Later versions can report different values. Stop if the version is unclear, the engine has changed or the host uses another environment. On `ENGINE_BUILD_MISMATCH`, return to the original environment to resume. Leave the records intact.

### Prepare the working folder

The skill reads local resources and runs Python code for the cast. Its launcher also uses a message file and a runtime cache. If the request prohibits host bookkeeping writes, stop before launch unless you can verify that requirement.

For practice, use a synthetic request. Keep the working folder and cache private and outside the checkout. If the launcher takes a file for the user message, give it a fresh copy in the working folder. Keep the user's original file separate. The executor may move or consume the copy at launch.

For later steps, use the request text supplied for this run, including any clarification. A missing launch file alone does not mean the request is missing. If the text is unavailable or conflicts with an explicit input, ask for clarification before continuing. Never treat a file read error as the request.

## Request a run only on a verified host

1. Review the JSON, both data files, the casting code and the generated `SKILL.md`. Give the host the absolute path to `examples/aisp/yijing_aisp/` and a separate disposable working folder. Use one active conversation in that execution scope.
2. Check that the host can identify the launcher and environment, pass each argument unchanged and limit file access. The generated entry contains placeholders that the host must resolve. Do not paste those strings into a terminal. If the executor or required capabilities cannot be verified, stop.
3. If installation is proposed, review the exact package version, environment and command separately. Decline to stay offline. A successful install still needs a version check. Installation consent never approves a skill action.
4. Ask the host **“Run yijing_aisp and cast an I Ching reading for this question. What could I reflect on when planning a reading group?”** Include a question and avoid medical, legal or financial decisions that need a professional. Both exclusions apply even when you name the skill. The host should use the executor, give the complete contract to the working context and preserve it through delivery. If the host can only simulate the answer, report that no execution was verified.

## Check the result

The cast varies. Verify casting, lookup and interpretation in order. Check that the host displays the checked `reading.summary` unchanged, followed by one blank line and the exact `reading.disclaimer` below. Review host records separately. If you see `FINAL_ANSWER_REQUIRED`, complete the answer as the engine requests without padding it or repeating the cast.

> For reflection only, not deterministic prediction.

A normal cast uses a complete 64-entry table, so handling a missing `name` remains unverified in this run. A user Stop permits no new steps. Record the terminal state separately from the actual delivery. An exit code or the disclaimer alone cannot prove success. See the [conformance walkthrough](conformance-walkthrough.md).

> Align Axiom 0: Human Sovereignty and Wellbeing. AISP — AI Skill Protocol V1.0.0. www.aisp.dev
