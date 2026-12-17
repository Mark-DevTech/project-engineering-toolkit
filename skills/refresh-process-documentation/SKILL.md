---
name: refresh-process-documentation
description: Refresh an existing indexed project process document against the current repository when the user explicitly asks to update, verify, or refresh process/workflow documentation. Prefer targeted validation of changed sources over rediscovering the full process.
---

# Refresh Process Documentation

Update existing process knowledge with the smallest source inspection needed to establish current behavior.


## Project context

Follow [shared project context](references/project-context.md) before substantial work. Load only current-stage rules and relevant skill overrides.

## Workflow

1. Reuse valid evidence and locate the process in the index. Read its `process.json` and the affected document sections. If the index is incomplete, inspect a relevant map or use focused legacy discovery.
2. Resolve all listed source paths/symbols. Mark missing sources immediately; do not silently substitute another implementation.
3. If `last_verified.commit` is available and git history is accessible, identify which referenced source files changed since that commit. Use this as a targeting hint, not proof that unchanged files are semantically unaffected.
4. Inspect changed/missing/uncertain boundaries first. Expand only when current evidence shows the process topology changed.
5. Preserve factual history only when still useful; authoritative process sections must describe current behavior, not a mixture of old and new behavior.
6. Update aliases/domains/roles/layers/keywords/relationships/sources/documents when the process surface changed.
7. Set `status` to `current` only when material referenced boundaries were validated; otherwise use `stale` or `unverified` and state what remains unchecked. Record the date and revision or describe actual alternative checks in `last_verified.evidence`.
8. Follow repository approval rules before modifying documentation.
9. After approved updates, preview the index rebuild and validate using the scripts in `document-current-process` when available and command policy permits. Use `--replace` only for an authorized replacement of an existing index.
10. Report exactly which parts were revalidated, which were unchanged by evidence, and which remain unresolved.
