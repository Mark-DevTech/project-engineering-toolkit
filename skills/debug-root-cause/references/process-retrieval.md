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

## Focused legacy search

Use `python scripts/discover_process_docs.py <repo-root> <relative-doc-root> --query "dispatch" --limit 5 --compact` to return ranked paths, titles, status and scores. Standalone `find-project-process` and `document-current-process` include the utility. Other skills can inspect a narrow Markdown map directly. Omit `--compact` for detailed proposals. Select narrow roots and bound depth and file count. Discovery reads the selected Markdown each time.

Results identify structured records separately from discovered documents. Structured status comes from existing metadata. Discovery proposals remain unverified. Discovered IDs follow repository-relative paths and stay stable when titles change. A rename changes the ID.

For change detection, save a complete unfiltered discovery response inside the repository and pass its path with `--compare`. The tool reports added, removed and changed paths, plus possible renames with unique matching content fingerprints. Comparisons require identical scope and complete snapshots. No persistent cache is maintained.

## Index replacement

Preview with `build_process_index.py <process-root> --dry-run` and check with `--check`. Existing indexes require `--replace`. If IDs would disappear, review the preview and obtain authorization for `--allow-removals`, including intentional clearing. Discovery or validation failures stop the write. Unrecognized files must be preserved and migrated to a new index path.

Both validators treat invalid, missing or stale indexed document paths as errors. Missing source files and unresolved related IDs remain warnings. Index paths are relative to the process library.
