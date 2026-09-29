---
name: remove-toolkit-skill
description: Remove a specifically named skill from the Project Engineering Toolkit when the user explicitly asks to delete, retire, or remove that toolkit skill. Do not choose skills to remove on the user's behalf and do not use for disabling a skill only for one project.
---

# Remove Toolkit Skill

Safely retire one explicitly named toolkit skill without leaving broken references, undocumented behavior loss, or accidental project-specific fallout.

## Required reference

Before editing, read `<toolkit-root>/docs/TOOLKIT-SKILL-MAINTENANCE.md`.

## Workflow

1. **Resolve source and explicit target.**
   - Locate the maintained toolkit source and verify `plugin.json.name == project-engineering-toolkit`.
   - The user must explicitly identify the skill to remove. Never select a skill merely because it seems redundant.
   - Read repository instructions and inspect branch/working-tree state.
2. **Inspect the complete target.**
   - Read its `SKILL.md`, references, scripts, assets, and relevant evals.
   - Search the entire toolkit for exact references to the skill name and its files.
3. **Build a removal impact record.**
   - Identify documentation entries, evals, examples, scripts, other skills, migration docs, or project-profile contracts that depend on it.
   - Determine whether capability is being removed entirely, replaced by another skill, or moved into project-specific configuration.
4. **Require a safe replacement decision when needed.**
   - If another skill explicitly invokes or depends on the target, do not delete it until that dependency is updated or the user accepts the break.
   - If projects may reference the removed skill through `.ai/skills.md`, document the migration or compatibility impact.
5. **Remove only the approved surface.**
   - Delete `skills/<target>/`.
   - Remove obsolete README and EVALS sections.
   - Update exact references elsewhere; do not opportunistically refactor unrelated skills.
6. **Update release metadata.**
   - Add a `CHANGELOG.md` entry explaining the removal and replacement/migration when applicable.
   - Propose a version bump based on compatibility impact. A breaking removal normally requires a major compatibility decision, even during `0.x` development.
   - Synchronize both plugin manifests.
7. **Validate.**
   - Run `python scripts/validate_toolkit.py <toolkit-root>` when allowed.
   - Search again for the removed skill name and ensure any remaining mentions are intentional historical/migration references.
8. **Report the result.**
   - State removed files, references updated, replacement/migration path, version impact, and validation result.
   - Do not commit, push, publish, update marketplaces, or replace installed copies unless requested.

## Stop conditions

Stop before deletion when:

- the skill name is ambiguous or not explicitly user-approved;
- another skill depends on it and no replacement/breaking-change decision exists;
- removal would invalidate a project/profile schema without a migration path;
- the maintained source checkout is unresolved.
