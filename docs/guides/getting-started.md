# Getting started

AISP turns prose instructions into a checkable skill package. The JSON program describes the work and holds the contract. A generated `SKILL.md` gives a host a standard way to ask an executor to run that program.

| Your goal | Where to start |
|---|---|
| Build and check a package offline | [First AISP skill](first-aisp-skill.md) · [中文](first-aisp-skill_CN.md) |
| Adapt an existing skill | [Convert a skill](convert-a-skill.md) · [中文](convert-a-skill_CN.md) |
| Review a package or diagnose a failure | [Conformance walkthrough](conformance-walkthrough.md) · [中文](conformance-walkthrough_CN.md) |
| Prepare a first run | [Run your first skill](run-your-first-skill.md) · [中文](run-your-first-skill_CN.md) |

## Read a package

Use the full source checkout for these guides. The standalone tools distribution omits the bundled skills. Most examples start in the repository root. The reading card and conversion exercises instead build a new package in an empty `workshop/` beside the source directory.

The reading card in the tutorial has four files. The parent catalog can hold many such skills.

```text
aisp/
└── reading_note_aisp/
    ├── aisp.aisop.json
    ├── SKILL.md
    ├── README.md
    └── data/question.txt
```

1. Open `aisp.aisop.json` as text. Its first message names `reading_note_aisp`, declares the AISP version, tools and loading mode. The second holds the entry instruction, `aisp_contract`, `aisop.main` and `functions`.
2. Read the contract's invocation and exclusions. The reading card requires an explicit request by name. Asking to save a file or answer the question rules it out, even by name. Review each `non_negotiable` rule and the step or mechanism named by `enforced_by`.
3. Follow the flow. In the reading card, `read.step1` reads `data/question.txt`, `read.step2` checks its exact text and `read.step3` returns it unchanged. The package checks do not run that assertion.
4. Inspect the generated `SKILL.md` and the per-skill `README.md`. The interface is required. The README is recommended and required by the strict release profile. For discovery across several folders, see [Discovering skills](discovering-skills.md).

## Choose the right tool

Reading a package or its index only requires a text reader. The reference tools use Python 3.11 or later. Generating the interface with an explicit version requirement avoids a network lookup. No executor is needed for the package exercise.

To run a skill, use an executor that handles both AISP contracts and AISOP execution. For the default launcher, follow [Run your first skill](run-your-first-skill.md) to set up `soulrun>=1.0.4` in the host environment. You can also install the optional dependency alongside the tools with `python -m pip install ".[soulrun]"` from the repository root. Check the actual launcher and environment before probing it. An uncertain probe stops. Only a known absence or mismatch can prompt for a specific installation plan. Declining that plan ends the attempt. After installation verify the approved version and the stored condition. Never carry out the business steps directly as a fallback.

See [the contract](../topics/skill-contract.md) and [the generated interface](../topics/interoperability-with-agent-skills.md) for details.

> Align Axiom 0: Human Sovereignty and Wellbeing. AISP — AI Skill Protocol V1.0.0. www.aisp.dev
