---
name: refresh-process-documentation
description: Refresh an existing indexed project process document against the current repository when the user explicitly asks to update, verify, or refresh process/workflow documentation. Prefer targeted validation of changed sources over rediscovering the full process.
---

# Refresh Process Documentation

Update existing process knowledge with the smallest source inspection needed to establish current behavior.


## Project context resolution

Before detailed work:

1. Identify the repository root(s) without changing branches or files.
2. Read applicable `AGENTS.md`, `AGENTS.override.md`, nested agent instructions, and contribution guidance.
3. Look for `.ai/project.json`. If present, read it first and use its `paths` entries as the authoritative locations for project guardrails, workflows, documentation policy, skill overrides, and process knowledge. This allows existing projects to keep legacy folders instead of migrating them immediately. If absent, use generic mode and note that the repository has no standard project profile; do not invent project-specific policy.
4. Load the configured guardrails file (default `.ai/guardrails.md`) before any action that might be approval-gated or mutating.
5. Determine which task workflows apply and load only those files from the configured workflow directory (default `.ai/workflows/`). Do not load every workflow by default.
6. Read the configured documentation-policy file (default `.ai/documentation.md`) when artifacts, plans, investigations, or documentation updates may be required.
7. Read the configured skill-overrides file (default `.ai/skills.md`) only for the section matching the active skill, unless it explicitly declares global rules.
8. When more than one repository participates, resolve this context separately for each repository and honor each repository's own instructions.

Use this precedence unless higher-priority runtime instructions override it: current user request -> repository governing instructions -> project profile/guardrails -> applicable project workflow -> documentation/skill overrides -> this skill's generic rules.


## Workflow

1. Locate the process in the process index and read its `process.json` plus referenced documents.
2. Resolve all listed source paths/symbols. Mark missing sources immediately; do not silently substitute another implementation.
3. If `last_verified.commit` is available and git history is accessible, identify which referenced source files changed since that commit. Use this as a targeting hint, not proof that unchanged files are semantically unaffected.
4. Inspect changed/missing/uncertain boundaries first. Expand only when current evidence shows the process topology changed.
5. Preserve factual history only when still useful; authoritative process sections must describe current behavior, not a mixture of old and new behavior.
6. Update aliases/domains/roles/layers/keywords/relationships/sources/documents when the process surface changed.
7. Set `status` to `current` only when material referenced boundaries were validated; otherwise use `stale` or `unverified` and state what remains unchecked.
8. Follow repository approval rules before modifying documentation.
9. After approved updates, rebuild and validate the process index using the scripts in `document-current-process` when available and command policy permits.
10. Report exactly which parts were revalidated, which were unchanged by evidence, and which remain unresolved.
