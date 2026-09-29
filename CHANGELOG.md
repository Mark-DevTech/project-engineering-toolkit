# Changelog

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
