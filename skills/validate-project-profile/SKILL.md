---
name: validate-project-profile
description: Validate a repository's `.ai/` project profile, referenced guardrails/workflows/documentation paths, and process-library structure when the user explicitly asks to check, validate, audit, or troubleshoot the project profile.
---

# Validate Project Profile

Perform structural validation without modifying the repository.

1. Resolve repository root and applicable `AGENTS.md` instructions.
2. Read `.ai/project.json` and verify required identity/path fields.
3. Verify every configured local path stays inside the repository and exists where required.
4. Check that configured workflow directory contains the workflows the project claims to use. Empty workflow files are warnings, not proof of correctness.
5. Check process index JSON and process-library structure.
6. Detect duplicate process IDs, broken related-process links, missing overview documents, orphan index entries, and optionally missing source paths.
7. Report conflicting or duplicated governance files as review items; structural validation cannot decide semantic precedence beyond explicit project rules.
8. Never claim structural validation proves business correctness, root-cause correctness, authorization completeness, command safety, or semantic compatibility.

When shell/Python execution is permitted, run `scripts/validate_project_profile.py <repo-root>`. Use `--check-process-sources` only when source-path existence checking is desired.
