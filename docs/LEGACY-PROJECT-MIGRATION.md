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
