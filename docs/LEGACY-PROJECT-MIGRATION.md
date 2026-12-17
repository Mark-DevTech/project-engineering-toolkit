# Adopting an Existing Project Without Moving Its Documentation

The toolkit does not require an established repository to relocate existing AI/project documentation into `.ai/` immediately.

Create only `.ai/project.json` first, and point its `paths` fields at the repository's current locations.

Example:

```json
{
  "schema_version": 1,
  "project_id": "existing-project",
  "project_name": "Existing Project",
  "profile_version": 1,
  "description": "Existing project using legacy AI documentation paths",
  "stack": {},
  "capabilities": {},
  "paths": {
    "guardrails": "AI_CONFIG/project-guardrails.md",
    "documentation": "AI_CONFIG/documentation.md",
    "skill_overrides": "AI_CONFIG/skills.md",
    "workflow_dir": "AI_CONFIG/workflows",
    "process_library_root": "claudeDocumentation/Processes",
    "process_index": "claudeDocumentation/Processes/index.json"
  },
  "related_repositories": []
}
```

Then add `process.json` metadata files to existing process folders gradually and generate the index. The Markdown process documents themselves can remain where they are.

This staged approach avoids a large migration and lets planning/debugging skills start retrieving existing knowledge immediately.

## Suggested migration order

1. Add `.ai/project.json` only.
2. Point it at existing guardrails/workflows/documentation/process folders.
3. Create `index.json` for the existing process library.
4. Add `process.json` metadata to the highest-value process documents first.
5. Validate the profile.
6. Move files into the canonical `.ai/` structure later only if the project benefits from the cleanup.

The profile is a resolver, not a requirement to reorganize working documentation.

For Markdown-only libraries, select a narrow root and use focused search for ordinary lookup. Omit `--compact` when previewing metadata for selected documents. Keep the original Markdown in place. After approval, create metadata for the appropriate overview, using its path relative to `process.json` in `documents.overview`. Keep new records unverified until their material source boundaries have been checked. Preview the index with `--dry-run`, then use `--replace` only if replacing the existing index is authorized. A standalone Markdown file can use its containing directory for metadata when that directory represents one process. Otherwise keep it as a navigation reference until a suitable metadata location is agreed.

Index rebuilds read structured metadata only. For a small set of changed records, validate those records first and rebuild the index without rescanning application source. The utility currently rebuilds the complete metadata index.

For immediate search without metadata migration, use `--query <terms> --limit 5 --compact` with the discovery utility. A full discovery snapshot can be compared with `--compare <snapshot.json>`. Keep snapshots inside the repository and use the same roots and limits. Discovered IDs follow paths, so a rename is reported through matching content fingerprints when unambiguous.

After upgrading, validate existing indexes before replacing them. Use `--replace --allow-removals` only when the preview shows authorized removals. Invalid or ambiguous legacy indexes require review and migration to a new path.

Version 0.8.2 retains schema version 1. Records without a schema version or with invalid fields need correction before indexing. Current records with incomplete verification remain discoverable with warnings. Record genuine verification evidence when available. No automatic metadata migration is performed.
