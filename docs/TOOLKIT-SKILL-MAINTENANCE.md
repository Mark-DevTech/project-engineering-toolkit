# Toolkit Skill Maintenance Rules

The inventory in `scripts/skill_resource_inventory.json` records generated resource ownership and content hashes. Review mapping changes and run `python scripts/sync_skill_resources.py --record-inventory` to record them. Remove obsolete generated files only after reviewing the reported paths. Then synchronize and check. Independently edited generated files require review before replacement.

Declare generated skill resources in `scripts/skill_resources.json`. Add or remove the mapping entries with the skill. The synchronizer requires an existing skill folder and rejects unsafe destinations. It reports orphan generated Markdown without deleting it. Run `--check` before release.

These rules govern changes to the **Project Engineering Toolkit** itself. They do not govern project-specific `.ai/` profiles.

## 1. Resolve the source of truth first

Before changing a skill, identify a writable toolkit source checkout whose root contains `plugin.json` with:

```json
"name": "project-engineering-toolkit"
```

Do not assume the currently installed plugin copy is the source of truth. If only an installed or packaged copy is available, ask the user to provide or open the maintained source checkout before mutating it unless the user explicitly wants that copy edited.

Read applicable `AGENTS.md`, repository contribution rules, and branch/working-tree state before edits. Preserve unrelated uncommitted work.

## 2. Keep skill activation narrow

Every skill requires a `skills/<skill-name>/SKILL.md` with frontmatter:

```yaml
---
name: <kebab-case-skill-name>
description: <goal-oriented activation description>
---
```

The description is an activation boundary, not a summary of every instruction. It must say what user goal should activate the skill and, when useful, what nearby goals should not activate it.

Avoid descriptions such as:

- "Use for software development."
- "Use whenever working on a repository."
- "Use for any coding task."

Prefer explicit goals such as:

- "Update an existing Project Engineering Toolkit skill when the user explicitly asks to change that skill's workflow, activation behavior, references, scripts, templates, or tests."

## 3. Keep `SKILL.md` concise

Put detailed background, schemas, policies, examples, or reusable guidance in `references/`. Put deterministic processing in `scripts/` only when code is more reliable than prose. Put copyable templates in `assets/`.

Do not add dependencies, MCP servers, hooks, or external services unless the requested capability actually requires them.

## 4. Preserve project/toolkit separation

A reusable engineering methodology belongs in the toolkit.

Project-specific facts normally belong in the project's repository profile:

- `.ai/project.json`
- `.ai/guardrails.md`
- `.ai/documentation.md`
- `.ai/skills.md`
- `.ai/workflows/`
- `.ai/knowledge/processes/`

Do not hard-code a single project's paths, names, business rules, approval rules, or technology assumptions into a generic toolkit skill unless the user explicitly requests a project-specific skill.

## 5. Update the complete maintenance surface

A skill change may require updates to:

- `skills/<skill-name>/`
- `README.md`
- `EVALS.md`
- `CHANGELOG.md`
- `plugin.json`
- `.codex-plugin/plugin.json`
- `.claude-plugin/plugin.json`
- shared docs, examples, scripts, or references
- other skills that explicitly refer to the changed skill

Search the entire toolkit for exact references to the skill name before finalizing an update, rename, or removal.

## 6. Activation tests are mandatory

Every user-facing skill must have representative activation cases in `EVALS.md`:

- direct requests that should activate it;
- nearby requests that should not activate it;
- expected workflow behavior;
- important edge cases when ambiguity or missing context matters.

When an activation description changes, treat existing should-not-activate cases as regression tests.

## 7. Versioning

Use semantic versioning for toolkit releases:

- **PATCH**: fixes or clarifications that do not materially change user-facing capability or compatibility.
- **MINOR**: new skills, new backward-compatible capabilities, or meaningful workflow expansion.
- **MAJOR**: intentionally incompatible plugin/profile/schema behavior.

For `0.x` development, still use the same intent: additions normally increment the minor version; fixes normally increment the patch version.

Keep the version synchronized across `plugin.json`, `.codex-plugin/plugin.json`, and `.claude-plugin/plugin.json`, and add a matching `CHANGELOG.md` entry. When changing shared docs/scripts, run `python scripts/sync_skill_resources.py` to refresh standalone skill resources; the structural validator rejects stale copies and links outside skill folders.

Do not publish, tag, push, or create a release unless the user explicitly requests it.

## 8. Schema changes require migration thinking

When changing `.ai/project.json`, process metadata, process-index, or other repository contract schemas:

1. identify the current schema version;
2. decide whether the old format remains readable;
3. update examples and validators;
4. provide migration guidance or a deterministic migration script when compatibility breaks;
5. bump the appropriate toolkit version.

Never silently reinterpret old project profiles.

## 9. Validate before presenting completion

Run, when allowed:

```text
python scripts/validate_toolkit.py <toolkit-root>
```

Also inspect the actual diff. Structural validation does not prove that activation behavior or workflow semantics are correct; apply the relevant `EVALS.md` cases as a review checklist.

## 10. Release packaging is a separate action

Editing the toolkit source does not automatically authorize:

- creating a release ZIP;
- committing;
- pushing;
- tagging;
- updating a marketplace;
- replacing an installed copy;
- publishing to a plugin directory.

Perform those only when requested or when the user's request clearly includes packaging the updated artifact.
