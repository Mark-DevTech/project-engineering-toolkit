<!-- Generated from docs/PROJECT-CONTEXT.md; update the canonical source and run scripts/sync_skill_resources.py. -->

# Shared Project Context

Read once per repository/context change. Reuse the result across stages; recheck target-scoped instructions when targets change. This guide owns toolkit context discovery. The host owns instruction authority and permissions.

1. Identify roots and active host/global instructions. Honor host-managed precedence, sandbox and organizational policy; this toolkit cannot relax them. Read applicable repository instructions using host conventions (for example AGENTS/overrides or CLAUDE files/rules). Do not assume every host loads the same filenames or order. Packaging details are in `docs/HOST-ADAPTERS.md` in a full toolkit checkout; they are not required for standalone use.
2. Read `.ai/project.json` if present. Its `paths` locate guardrails, workflows, documentation policy, skill overrides and process knowledge, including legacy locations. Without a profile, use conventional `.ai/` locations that exist, report gaps and proceed generically; do not scaffold or invent policy.
3. Load guardrails before mutations/gated operations. Load only workflows needed now, documentation policy when artifacts are involved, and matching skill override sections (plus explicitly global rules). Resolve each repository separately.
4. Record effective command/test/data/artifact permissions, required approvals and unresolved conflicts. Approval comes from instructions or the user; missing policy is not permission. Stop affected work for conflicts that cannot safely be resolved.
5. Pass a compact context record: roots, instruction provenance, configured paths, active rules, permissions/approvals, validated process references and gaps. Avoid repeating broad discovery.

Within host authority, retain existing toolkit ordering: explicit user request -> applicable repository instructions -> profile/guardrails -> applicable project workflow -> documentation/skill overrides -> active skill -> defaults. This never overrides higher-level host instructions.

## Adaptive execution

Choose the level during ordinary reasoning. No separate classification request, file or skill is needed.

| Level | Use when | Work |
|---|---|---|
| Light | Questions, explanations, documented lookups, bounded corrections | Inspect only relevant files, act within scope and check proportionately. Skip formal plans, brainstorming and delegation. |
| Standard | Localized bugs, component changes, ordinary API adjustments | Establish relevant context, investigate causes where applicable, use a concise plan if useful and run targeted checks. Prefer one executor. |
| Full | Material shared-contract, security, schema, distributed or cross-process changes | Analyze requirements and dependencies, retrieve relevant processes, resolve material decisions, plan, obtain required approvals and verify integrated behavior. |

Escalate or reduce the level when evidence changes. File count and elapsed time alone do not determine risk. User scope and project gates apply at every level. Planning never grants implementation permission.

## Reuse and handoff

Reuse resolved context within the same repository and instruction scope. Check scoped instructions when entering a new directory or repository. Batch related reads when supported and search narrowly before reading large files. Recognize equivalent generated references by their canonical source. Recheck evidence when relevant source, environment, permissions or assumptions change. Reuse unchanged verification only for the scope and revision it covered.

Load specialized references only when the current decision needs them. Resume an approved plan from its established evidence. Recheck branch and environment when the workspace changes or an operation depends on their current state. Keep routine reports brief and avoid repeating inventory or verification without a material change.

For a long task or handoff, carry only relevant fields from this format. Keep it in the session unless an artifact is requested or project policy requires one.

```text
Objective and scope:
Repository, branch and instruction sources:
Permissions and approvals:
Decisions and process references:
Validated paths, symbols and causal evidence:
Changed files:
Verification and covered revision:
Risks and next action:
```

Mark superseded plans inactive. Preserve unresolved assumptions and evidence limits. Host caching and compaction are outside the toolkit's control.

Optional read-only helper: `python <skill-root>/scripts/resolve_project_context.py <repo-root> --workflow bug --skill debug-root-cause --target src/example.py`. It outputs paths, missing files and instruction **candidates**, not contents or effective authority. It does not evaluate rule globs, global config, approvals or runtime behavior. Read applicable files yourself; a path inventory is not permission or a semantic resolver.
