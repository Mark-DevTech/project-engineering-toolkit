---
name: add-toolkit-skill
description: Add a new reusable skill to the Project Engineering Toolkit when the user explicitly asks to create, add, or integrate a skill into this toolkit. Do not use for adding ordinary application features, project-specific workflows, or skills to another plugin.
---

# Add Toolkit Skill

Add one well-scoped skill to the maintained **Project Engineering Toolkit** source without broadening unrelated workflows.

## Required reference

Before editing, read `<toolkit-root>/docs/TOOLKIT-SKILL-MAINTENANCE.md`.

## Workflow

1. **Resolve the toolkit source.**
   - Locate a writable root containing `plugin.json` whose `name` is `project-engineering-toolkit`.
   - Read applicable repository instructions and check branch/working-tree state without changing them.
   - If the maintained source cannot be identified, stop and ask for it rather than modifying an arbitrary installed copy.
2. **Define the skill boundary before creating files.**
   - State the user goal the new skill owns.
   - List at least two nearby goals it must not own when overlap is plausible.
   - Check existing skills for duplicate or substantially overlapping responsibility. Prefer extending an existing skill when that produces a clearer activation boundary.
3. **Decide whether the capability is generic or project-specific.**
   - Generic reusable methodology belongs in the toolkit.
   - Project-only guardrails, workflows, process knowledge, or business rules normally belong in the project's `.ai/` profile.
4. **Design the smallest skill package.**
   - Create `skills/<skill-name>/SKILL.md`.
   - Add `references/`, `scripts/`, or `assets/` only when they materially improve reliability or keep `SKILL.md` concise.
   - Do not introduce MCP, dependencies, hooks, network services, or packages unless the requested skill requires them.
5. **Write narrow activation metadata.**
   - Use kebab-case `name` matching the skill directory.
   - Make `description` goal-oriented and explicit about important non-triggers.
6. **Write the workflow.**
   - Preserve repository/user approval rules.
   - Prefer progressive retrieval over broad scans.
   - Keep project-specific configuration discoverable through the project profile instead of hard-coding it.
7. **Add activation and workflow evals.**
   - Add a dedicated section to `EVALS.md` with should-activate, should-not-activate, and expected-behavior cases.
8. **Update toolkit documentation.**
   - Add the skill to `README.md`.
   - Add a `CHANGELOG.md` entry.
   - Propose the appropriate semantic version bump; adding a backward-compatible skill normally means a minor bump.
   - Keep `plugin.json`, `.codex-plugin/plugin.json`, and `.claude-plugin/plugin.json` synchronized.
9. **Validate.**
   - Run `python scripts/validate_toolkit.py <toolkit-root>` when command policy permits.
   - Inspect the diff and manually review activation overlap using `EVALS.md`.
10. **Report the result.**
   - Name created/changed files, version impact, validation result, and any unresolved activation overlap.
   - Do not commit, push, publish, update marketplaces, or replace installed copies unless requested.

## Stop conditions

Stop before mutation when:

- the requested skill substantially duplicates an existing skill and the user has not chosen add-vs-update;
- the toolkit source of truth is unresolved;
- a required project-specific rule would have to be invented;
- a requested schema break lacks a migration decision.
