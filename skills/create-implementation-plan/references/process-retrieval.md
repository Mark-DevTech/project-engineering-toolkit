<!-- Generated from docs/PROCESS-RETRIEVAL.md; update the canonical source and run scripts/sync_skill_resources.py. -->

# Shared Process Retrieval

Retrieve before rediscovering. Validate before trusting. Scan only unresolved boundaries.

1. Use configured process index (fallback `.ai/knowledge/processes/index.json`). Query request terms: titles/aliases, UI labels, roles, domains, routes, symbols, tables/data, errors and changed contracts.
2. Read closest 1-3 documents first. Use [canonical query utility](../scripts/query_process_index.py) when permitted: `python <skill-root>/scripts/query_process_index.py <index> "terms" --limit 3`.
3. Validate material paths/symbols and invariants against current source. Docs are navigation, not runtime proof. `last_verified` and relevant diffs help target revalidation; unchanged files alone do not establish semantic safety.
4. Follow related processes only for an evidenced crossed boundary or unresolved dependency. Retrieve relevant prior investigations as hypotheses, never current proof.
5. Missing/stale docs permit targeted discovery with gaps reported. Do not force documentation creation or broad scans as a prerequisite.

For a legacy Markdown library without usable metadata, select the configured documentation directory or specific files first. When permitted, run `python <skill-root>/scripts/discover_process_docs.py <repo-root> <repo-relative-doc-root>` from a skill that includes the utility. Limit traversal with `--max-depth` and `--max-files`. The tool prints proposals only. Treat titles, source links and shared-document classifications as leads. Validate against source before approving metadata. Existing records remain authoritative until deliberately updated. Do not assign verified status from discovery.

The index supports structured records in nested directories and nonstandard overview filenames. Preview a rebuild using `build_process_index.py <process-root> --dry-run` and check with `--check`. Replacing an existing index requires authorization and `--replace`. Rebuilds never create or update process metadata. Shared documents and README maps can guide targeted retrieval without becoming independent verified processes.

Skill-local query commands are self-contained copies synchronized from the canonical utility by `scripts/sync_skill_resources.py`. Copy the whole skill folder for standalone use; retain the full toolkit tree for plugin workflows.
