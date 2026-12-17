---
name: document-current-process
description: Document, map, catalog, or trace the current implementation of an existing project process when the user explicitly asks to create process/workflow documentation. Do not activate merely because another skill needs context; other skills should retrieve the existing process library first.
---

# Document Current Process

Document factual current behavior so future AI sessions can locate the relevant files and workflow without rescanning the whole repository.

Do not debug, redesign, refactor, or judge code quality unless the user separately requests that work. Process documentation describes **what currently happens**.


## Project context

Follow [shared project context](references/project-context.md) before substantial work. Load only current-stage rules and relevant skill overrides.

## Workflow

1. Define the process boundary: trigger, actors/roles, starting state, success/end state, important failure exits, and directly related processes.
2. Search the existing process index first. If the process already exists, use `refresh-process-documentation` rather than creating a duplicate unless the user requests a split.
3. Trace only the relevant execution path. Identify actual entry points and implementation boundaries: UI/caller, application/service/API, persistence, events/jobs/integrations, offline/cache, and observability only when they participate.
4. Record stable source references as `path + symbol`. Treat line numbers as optional navigation hints only.
5. Separate factual behavior from unknowns. Do not put architecture recommendations or code-smell opinions into authoritative process behavior.
6. Create one process directory. `process.json` and `README.md` are mandatory. Additional layer documents are conditional; do not create empty frontend/database/etc. files for layers the process does not use.
7. Add aliases, domains, roles, layers, keywords, entry points, related process IDs, source paths/symbols, document paths, and verification commit/date to `process.json`.
8. Follow `.ai/documentation.md` for naming/location. Default process root is `.ai/knowledge/processes/`.
9. Before writing files, follow repository approval rules. Documentation writes are mutations.
10. After approved writes, preview `scripts/build_process_index.py <process-root> --dry-run`, then rebuild with `--replace` only if replacing an existing index is authorized. Run `scripts/validate_process_library.py` when permitted. Never claim validation passed if commands were not run.
11. For legacy Markdown, use `scripts/discover_process_docs.py` on selected roots to preview provisional metadata. Preserve existing documents and records. Confirm process boundaries and references before creating metadata.

## Required process.json fields

- `schema_version`
- `id` (stable kebab-case ID)
- `title`
- `status`: `current`, `stale`, `unverified`, or `deprecated`
- `aliases`
- `domains`
- `roles`
- `layers`
- `keywords`
- `entry_points`
- `related_processes`
- `sources`: objects containing `path` and optional `symbols`
- `documents`: at least `{ "overview": "README.md" }`
- `last_verified`: commit and date when available

## README content

Keep the overview useful for retrieval and fast orientation:
- purpose/outcome;
- actors/roles;
- trigger and preconditions;
- high-level flow;
- major boundaries and data/contracts;
- key source map;
- business rules/invariants;
- failure/error paths;
- related processes;
- known unknowns;
- verification metadata.

Use optional `frontend.md`, `backend.md`, `database.md`, `integration.md`, `scheduler.md`, or `offline.md` only when additional detail materially reduces future rediscovery.
