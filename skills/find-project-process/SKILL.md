---
name: find-project-process
description: Find existing project process or workflow documentation when the user asks which documented process handles a feature, route, symbol, domain, role, table, error, or user flow. Use for navigation and retrieval, not for debugging or implementing changes.
---

# Find Project Process

Locate the smallest set of existing process documents that best explains the requested area.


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


## Retrieval

1. Locate the configured process index, normally `.ai/knowledge/processes/index.json`.
2. Build query terms from the user's wording: titles, aliases, domain terms, roles, layers, entry points, routes, symbols, tables, errors, and keywords.
3. Prefer exact title/alias matches, then exact source/entry-point matches, then domain/keyword matches. Use relationship links as secondary expansion.
4. Read the highest-confidence process document first. Expand to related processes only if necessary.
5. Report process ID, title, status, last-verified metadata, key source paths/symbols, and related processes.
6. Warn when documentation is stale/unverified or when referenced sources no longer exist.
7. Do not treat the process document as proof of current runtime behavior without validation when the user is asking a factual debugging/change question.

If the index is large and shell/Python execution is permitted, use `scripts/query_process_index.py` for deterministic ranking.
