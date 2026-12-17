# Changelog

## 0.8.2 - 2026-12-17

- Default ordinary process lookup to focused compact discovery.
- Align metadata validation and scoped nested overview ownership with discovery and structured queries.
- Qualify incomplete verification evidence and preserve invalid documents as navigation.
- Permit justified review skill activation for received feedback and tighten bounded bug routing.
- Expand synthetic benchmarks and regression coverage without changing the process index schema.

## 0.8.1 - 2026-12-17

- Guard index replacement with schema validation, complete discovery, explicit removal authorization and atomic writes.
- Validate indexed document paths against metadata in both standalone validators.
- Restrict adaptive skill activation grading and validate approval, artifact and verification decisions.
- Support UTF-8 command output and focused, unverified legacy discovery with snapshot comparison.
- Track generated resource ownership across scripts, references and assets.
- Refine brainstorming and review guidance and add a local synthetic discovery benchmark.

## 0.8.0 - 2026-12-17

- Added risk-based execution guidance, reusable context and verification evidence, and narrowly activated solution brainstorming.
- Added read-only legacy Markdown discovery, identifier-aware retrieval, nested process indexing and index previews.
- Declared standalone resource ownership in a validated mapping and prevented synchronization from recreating removed skills.
- Expanded synthetic examples and evaluation coverage. Synchronized all three manifests.
- Existing index replacements now require `--replace` after authorization. Existing profile and process schemas remain at version 1.

## 0.7.0 - 2026-10-01

Added portable host adapters and shared context/retrieval utilities while preserving standalone skill installation.

- Added the Claude plugin manifest, host adapter guidance, legacy profile path support, and workflow routing evaluation utilities.
- Extracted shared project context, process retrieval, planning, and investigation references.
- Restored self-contained skill references and query utilities; `scripts/sync_skill_resources.py` maintains skill-local copies from canonical sources, and validation rejects drift and links outside skill folders.
- Synchronized all three manifests at `0.7.0`; validation now checks the Claude manifest and requires a changelog entry for the current version.
- Removed the one-off refactor and workflow code-generation scripts from the plugin root.

## 0.6.0 - 2026-09-30

Added generic bug resolution orchestration.

- Added `workflows/bug-fix.md` with scope-aware lifecycle entry, root-cause confidence gates, original-failure verification, failed-fix return to debugging, and conditional regression/documentation stages.
- Extracted shared parent implementation orchestration from New Feature into `docs/IMPLEMENTATION-ORCHESTRATION.md`; both workflows reuse the task handoff and execution skill.
- Clarified compact approved task definitions for bounded fixes and added bug-specific cause/invariant packet inputs without changing profile or plan schemas.
- Added bug workflow evals and extended structural workflow/reference checks; synchronized manifests at `0.6.0`.

## 0.5.0 - 2026-09-30

Added the first generic engineering workflow and bounded implementation execution.

- Added `workflows/new-feature.md` with scope-aware lifecycle entry, skill handoffs, parent integration, verification/review gates and conditional documentation updates.
- Added `execute-implementation-task` and a minimal task-packet/result contract for approved bounded work, cost-aware scheduling and blocked-plan escalation.
- Extended planning with optional dependency, parallel-candidate and write-set fields without changing the project profile or plan schema.
- Added workflow/executor evals and structural validation for workflow references and lifecycle states; synchronized both plugin manifests.

## 0.4.0 - 2026-09-29

Strengthened feature regression review evidence and scope controls.

- Added proposed/implemented review modes, changed-contract-first impact discovery, bounded impact classes, causal proof requirements, and explicit test/CI/runtime evidence reporting.
- Added reusable review criteria and a compact report format while preserving generic project-context handling.

## 0.3.0 - 2026-09-29

Added cross-feature regression review capability.

- Added `feature-regression-review` to compare documented processes with current code and identify evidence-backed compatibility risks in neighboring workflows.
- Added activation and workflow cases covering adjacent planning, debugging, and process-documentation boundaries.

## 0.2.0 - 2026-09-29

Added core toolkit self-maintenance workflows.

- Added `add-toolkit-skill` for creating narrowly scoped reusable skills with overlap checks and activation evals.
- Added `update-toolkit-skill` for modifying existing skills while preserving activation and compatibility contracts.
- Added `remove-toolkit-skill` for dependency-aware retirement of explicitly named skills.
- Added `docs/TOOLKIT-SKILL-MAINTENANCE.md` with source-of-truth, versioning, compatibility, and release-separation rules.
- Added `scripts/validate_toolkit.py` for deterministic manifest and skill-structure validation.
- Added maintenance activation/non-activation tests to `EVALS.md`.

## 0.1.0 - 2026-09-29

Initial skills-only release.

- Added project-profile discovery via `.ai/project.json`.
- Added progressive loading of guardrails, workflows, documentation policy, and skill overrides.
- Added indexed process-library retrieval before broad repository scanning.
- Added generic implementation planning and root-cause debugging skills.
- Added process documentation, refresh, retrieval, profile bootstrap, and profile validation skills.
- Added deterministic standard-library scripts for process indexing, querying, and validation.
