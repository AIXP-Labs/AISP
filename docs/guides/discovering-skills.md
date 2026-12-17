# Discovering skills

Start by reading the index as data. A catalog lives under `aisp/`. In this repository the sample catalog lives under `examples/aisp/`. All commands below start at the repository root and require Python 3.11 or later.

## Find a candidate

```bash
python -B -m json.tool examples/aisp/aisp_list.json
```

Look for the skill ID, path, name, summary, category, tags, risk level, mode and both condition lists. This example shows the Yijing row in a one-row index.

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
      "tags": ["yijing", "iching", "divination", "hexagram"],
      "mode": "auto_or_manual",
      "when_to_use": ["cast an I Ching reading", "interpret a hexagram", "yijing divination for a question"],
      "when_not_to_use": ["medical, legal, or financial decisions needing a professional", "no question provided"],
      "risk_level": "low"
    }
  ]
}
```

Resolve the row's path from the directory **containing** `aisp/`. In this checkout, start at `examples/`. The row above points to `examples/aisp/yijing_aisp/aisp.aisop.json`. Check that the path stays inside the catalog, that the folder matches the program ID, and that the routing conditions match `user.content.aisp_contract`. A cached row can be stale. Without an index, inspect `*_aisp/aisp.aisop.json` under the catalog. Skip `_shared/`. If you cannot establish the routing conditions, stop and ask.

## Apply the full contract

An exclusion overrides a trigger even if the user names the skill. The short description generated in `SKILL.md` can omit conditions. Compare the full lists in the contract.

| Invocation mode | How to route it |
|---|---|
| `auto_or_manual` | Default when omitted. Use automatically or by explicit request if the conditions fit. |
| `auto_preferred` | Prefer it over another suitable match. The host chooses. |
| `manual_only` | Require an explicit request by name. |
| `internal_only` | Require a named request in the author's established internal context. Omit from external lists, automatic discovery and public distribution views. |

The author's local JSON index retains internal rows. The script's printed list filters them out. A displayed count may therefore be smaller than the array length. Never publish the raw internal index without reviewing and filtering its contents. Discovering a skill or requesting it by name gives no permission to act.

## Check or refresh a reviewed catalog

Reading an index does not execute the discovery script. Running `aisp_list.py` in any mode does. Review the script and source before running it. The validator inspects selected patterns without executing the script and cannot prove the code harmless.

```bash
python -B tools/aisp_validate.py examples/aisp
python -B examples/aisp/aisp_list.py
python -B examples/aisp/aisp_list.py --check
```

For the bundled catalog, expect the following results in order.

1. The directory and package checks report `0 fail, 4 warn`. Review the [tool warnings](../reference/release-evidence-matrix.md).
2. The script prints the three visible skills and `3 AISP skill(s).`.
3. `--check` lists the skills again and prints `aisp_list.json ok` if the index matches. It tolerates a UTF-8 BOM, different line endings and trailing newlines. Use file digests for byte comparisons.

A discovery error calls for a source fix. After intentionally changing the catalog, refresh the index and recheck it. The `--json` command writes or replaces the stored index, including any internal rows. Use it only in a reviewed working copy.

```bash
python -B examples/aisp/aisp_list.py --json
python -B examples/aisp/aisp_list.py --check
```

The script's identity, invocation and metadata checks cover discovery. Use the [full validator](conformance-walkthrough.md) for package conformance. Read [the first tutorial](first-aisp-skill.md) for a self-contained catalog, and [Discovery and registry](../topics/discovery-and-registry.md) for provenance.

> Align Axiom 0: Human Sovereignty and Wellbeing. AISP — AI Skill Protocol V1.0.0. www.aisp.dev
