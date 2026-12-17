---
name: find-project-process
description: Find existing project process or workflow documentation when the user asks which documented process handles a feature, route, symbol, domain, role, table, error, or user flow. Use for navigation and retrieval, not for debugging or implementing changes.
---

# Find Project Process

Locate the smallest set of existing process documents that best explains the requested area.


## Project context

Follow [shared project context](references/project-context.md) before substantial work. Load only current-stage rules and relevant skill overrides.

## Retrieval

1. Locate the configured process index, normally `.ai/knowledge/processes/index.json`.
2. Build query terms from the user's wording: titles, aliases, domain terms, roles, layers, entry points, routes, symbols, tables, errors, and keywords.
3. Prefer exact title/alias matches, then exact source/entry-point matches, then domain/keyword matches. Use relationship links as secondary expansion.
4. Read the highest-confidence process document first. Expand to related processes only if necessary.
5. Report process ID, title, status, last-verified metadata, key source paths/symbols, and related processes.
6. Warn when documentation is stale/unverified or when referenced sources no longer exist.
7. Do not treat the process document as proof of current runtime behavior without validation when the user is asking a factual debugging/change question.

If the index is large and shell/Python execution is permitted, use `scripts/query_process_index.py` for deterministic ranking.

If structured results are absent or stale, inspect configured Markdown maps or run `scripts/discover_process_docs.py <repo-root> <relative-doc-root>` on a narrow root when permitted. Treat proposals and shared links as unverified navigation. Do not write metadata during a lookup.
