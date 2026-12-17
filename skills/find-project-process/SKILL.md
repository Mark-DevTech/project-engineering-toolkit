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

If shell/Python execution is permitted, query the index with `python <skill-root>/scripts/query_process_index.py <index> "<terms>" --limit 5`.

If structured results are absent or stale, inspect a relevant Markdown map or run `python <skill-root>/scripts/discover_process_docs.py <repo-root> <relative-doc-root> --query "<terms>" --limit 5 --compact`. Try a related alias or source symbol when no useful results appear. Expand only for unresolved evidence. Treat proposals and shared links as unverified navigation. Do not write metadata during a lookup.
