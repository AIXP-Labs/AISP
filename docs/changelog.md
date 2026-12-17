# Changelog

The authoritative changelog is maintained in the repository root: [CHANGELOG.md](https://github.com/AIXP-Labs/AISP/blob/main/CHANGELOG.md).

This documentation-site page is intentionally short. It points readers to the source of truth instead of duplicating release notes that can drift.

## V1.0.0 — Released 2026-12-17

AISP V1.0.0 was officially released on December 17, 2026. This release incorporates the revisions to the first public specification published on June 19, 2026.

The bundled interfaces and Appendix G use `soulrun>=1.0.4`. The protocol remains AISP V1.0.0 with profile `aisp.skill.v1`. The [specification map](specification.md) separates protocol rules from the native JSON schemas and service definitions. Static tools remain independent of the optional executor. Review [installation and verification](guides/run-your-first-skill.md) and [policy migration](topics/interoperability-with-agent-skills.md) before updating an existing skill. To preserve an existing valid requirement, use the same options for preview and write, omitting both version selection and refresh. Changes to declared documentation also affect the [generated README](reference/generated-readme.md).

## V1.0.0 — Revised 2026-12-14

This dated revision retains `aisp.skill.v1`. The [migration notes](https://github.com/AIXP-Labs/AISP/blob/main/CHANGELOG.md) distinguish rejected packages, warnings and files that need regeneration. The checker validates the original AISP entry and uses a separate in-memory copy for standalone AISOP checks. It also checks binding references, resources, discovery metadata and the generated `SKILL.md`.

Stock analysis 2.0.0 accepts only the fictional EXMP sample. I Ching 1.0.1 stops if a key or name is missing. Creator 1.1.0 adds file-by-file review and a separate revision request. Replacing an existing package still requires its own approval. Runtime support needs independent evidence for the tested version. [ADR-007](adrs/adr-007-v1-conformance-and-migration.md) records the decision. The [AISP maintainers](https://github.com/AIXP-Labs/AISP/blob/main/GOVERNANCE.md#decision-process) decide normative changes, versions and release timing.

The entries below describe earlier revisions. Their example versions and tool digests apply only to the revisions that recorded them.

## V1.0.0 — 2026-11-14 revision

The fixed SKILL.md bootstrap now prohibits substitute answers when execution is unavailable, requires user-message files to stay inside the working folder, and rechecks the executor after a failed installation or upgrade. In every environment, an executor that does not satisfy the frozen version policy must not run the skill, even if an older installation still works.

The generator accepts only the current interface. For older or edited interfaces, back up the file, record the five launch strings and version policy, delete it, regenerate, restore non-default values and recheck. The LEGACY-specific M7 code is retired; read-only checks never migrate or repair. Current valid configuration remains preserved without a latest-version query unless a default-managed policy is explicitly refreshed.

The specification and standards distinguish executor cache from formal content: cache defaults to the executor's per-run working area, users may choose another location, and formal output locations are decided by the skill and user. SoulRun-specific directory and retention behavior describes only the replaceable default executor. The native Creator's content and embedded references are updated; its version remains 1.0.1, while protocol/tools remain 1.0.0. Specification §1.1, §8, §20, §20.2 and §25 also clarify artifact authority, field notation, the lossy SKILL.md description, the existing hash serialization and trace-checker limits; rules, schemas, the hash algorithm and proto definitions are unchanged. See the root CHANGELOG for regeneration instructions, known limitations and current tool content digests. The 2026-11-13 entry below is retained as history, not current migration instructions.

## V1.0.0 — 2026-11-13 revision

M7 makes same-folder generated SKILL.md mandatory: derived name/description/license and the fixed executor-only bootstrap must match; only five valid launch strings plus the frozen version policy may vary. `agent_skills_bridge` replaces the old marker; missing/legacy/drifted interfaces fail, no opt-out. Default executor is SoulRun, not vendor-bound. There is no host self-execution fallback. Preview then explicitly migrate recognized old generated projections with the existing generator and recheck core/bridge/README. Damaged or unknown content is not silently repaired or reset to defaults.

The V1.0.0 protocol marker deliberately stays unchanged, but old/new conformance is not equivalent. The native Creator example is 1.0.1 after manual M7 migration. SoulRun is a replaceable default executor, not a versioned component of this protocol release; its frozen package requirement is separate from the bundled engine version. The interface uses one version decision: matching versions run directly; proven absence/mismatch requires consent, installation and a matching recheck. Unknown probes and failed/declined installations stop.

The root CHANGELOG records migration details and the reference tool digests for this revision; this page deliberately does not mirror those hashes or maintain another cross-repository status ledger. Format checks, replay fixtures and local engineering regressions do not certify runtime enforcement, all host workflows, or publication readiness. Apply the [release evidence requirements](reference/release-evidence-matrix.md).

## V1.0.0 — Initial Specification 2026-06-19

The [first public specification of AISP V1.0.0](https://github.com/AIXP-Labs/AISP/blob/main/CHANGELOG.md#v100--initial-specification-2026-06-19) defined the skill package structure, Axiom 0, the `aisp_contract` object, `enforced_by` bindings and conformance standards. It included schemas, reference tools, examples, generated per-skill README and `SKILL.md` files, runtime trace evidence and a [release evidence matrix](reference/release-evidence-matrix.md).

The June specification enabled bridge validation by default but allowed core-only packages to omit `SKILL.md`. The December release requires the generated `SKILL.md` under M7.

---

Align Axiom 0: Human Sovereignty and Wellbeing. AISP — AI Skill Protocol V1.0.0. www.aisp.dev
