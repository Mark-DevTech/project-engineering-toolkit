<!-- Generated from docs/PROCESS-RETRIEVAL.md; update the canonical source and run scripts/sync_skill_resources.py. -->

# Shared Process Retrieval

Retrieve before rediscovering. Validate before trusting. Scan only unresolved boundaries.

1. Use configured process index (fallback `.ai/knowledge/processes/index.json`). Query request terms: titles/aliases, UI labels, roles, domains, routes, symbols, tables/data, errors and changed contracts.
2. Read closest 1-3 documents first. Use [canonical query utility](../scripts/query_process_index.py) when permitted: `python <skill-root>/scripts/query_process_index.py <index> "terms" --limit 3`.
3. Validate material paths/symbols and invariants against current source. Docs are navigation, not runtime proof. `last_verified` and relevant diffs help target revalidation; unchanged files alone do not establish semantic safety.
4. Follow related processes only for an evidenced crossed boundary or unresolved dependency. Retrieve relevant prior investigations as hypotheses, never current proof.
5. Missing/stale docs permit targeted discovery with gaps reported. Do not force documentation creation or broad scans as a prerequisite.

The skill-local query command is self-contained. Its implementation is synchronized from the canonical toolkit utility.
