---
name: update-toolkit-skill
description: Update an existing Project Engineering Toolkit skill when the user explicitly asks to change that skill's activation behavior, workflow, references, scripts, templates, or maintenance rules. Do not use for updating project-specific `.ai/` workflows or application code.
---

# Update Toolkit Skill

Modify an existing toolkit skill while preserving its intended responsibility, compatibility, and activation boundaries unless the user explicitly requests a redesign.

## Required reference

Before editing, read `<toolkit-root>/docs/TOOLKIT-SKILL-MAINTENANCE.md`.

## Workflow

1. **Resolve the source and target.**
   - Locate the maintained toolkit source and verify `plugin.json.name == project-engineering-toolkit`.
   - Require one unambiguous target skill. If the requested name does not match exactly, inspect candidates and ask when multiple matches are plausible.
   - Read repository instructions and inspect branch/working-tree state.
2. **Read the complete current skill surface.**
   - Read the target `SKILL.md` and every referenced file needed to understand the behavior being changed.
   - Search the whole toolkit for references to the skill name, including README, EVALS, other skills, docs, examples, and scripts.
3. **Classify the requested change.**
   - Activation-only, workflow behavior, reference/template/script change, rename, schema/contract change, or mixed.
   - Separate generic toolkit behavior from project-specific rules that belong in `.ai/`.
4. **Preserve non-requested behavior.**
   - Do not rewrite the entire skill merely to change one rule.
   - Do not broaden activation unless explicitly required.
   - When renaming, update every exact reference and evaluate whether backwards-compatible aliases/documentation are needed.
5. **Update tests before finalizing.**
   - Preserve existing should-not-activate cases unless the user intentionally changes the boundary.
   - Add or modify `EVALS.md` cases that demonstrate the requested behavior and protect against regression.
6. **Handle compatibility.**
   - If the change affects project/profile/process schemas, determine backward compatibility and update validators, examples, and migration guidance.
   - If another skill depends on the changed contract, update it in the same change or mark the update blocked.
7. **Update release metadata.**
   - Update README when capability or usage changed.
   - Add a concise `CHANGELOG.md` entry.
   - Propose patch/minor/major bump according to `docs/TOOLKIT-SKILL-MAINTENANCE.md` and synchronize all three manifests.
8. **Validate.**
   - Run `python scripts/validate_toolkit.py <toolkit-root>` when allowed.
   - Inspect the diff for unrelated changes.
   - Review the target skill's activation cases and nearby overlapping skills.
9. **Report the result.**
   - Summarize behavior changed, compatibility impact, files changed, version impact, validation, and remaining risks.
   - Do not commit, push, publish, update marketplaces, or replace installed copies unless requested.

## Stop conditions

Stop when:

- the requested update would silently change another skill's contract;
- a rename/removal compatibility decision is unresolved;
- the request is actually project-specific and the user has not chosen toolkit-vs-project-profile placement;
- the target skill cannot be uniquely identified.
