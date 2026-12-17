<!-- Generated from docs/PROJECT-CONTEXT.md; update the canonical source and run scripts/sync_skill_resources.py. -->

# Shared Project Context

Read once per repository/context change. Reuse the result across stages; recheck target-scoped instructions when targets change. This guide owns toolkit context discovery. The host owns instruction authority and permissions.

1. Identify roots and active host/global instructions. Honor host-managed precedence, sandbox and organizational policy; this toolkit cannot relax them. Read applicable repository instructions using host conventions (for example AGENTS/overrides or CLAUDE files/rules). Do not assume every host loads the same filenames or order. Packaging details are in `docs/HOST-ADAPTERS.md` in a full toolkit checkout; they are not required for standalone use.
2. Read `.ai/project.json` if present. Its `paths` locate guardrails, workflows, documentation policy, skill overrides and process knowledge, including legacy locations. Without a profile, use conventional `.ai/` locations that exist, report gaps and proceed generically; do not scaffold or invent policy.
3. Load guardrails before mutations/gated operations. Load only workflows needed now, documentation policy when artifacts are involved, and matching skill override sections (plus explicitly global rules). Resolve each repository separately.
4. Record effective command/test/data/artifact permissions, required approvals and unresolved conflicts. Approval comes from instructions or the user; missing policy is not permission. Stop affected work for conflicts that cannot safely be resolved.
5. Pass a compact context record: roots, instruction provenance, configured paths, active rules, permissions/approvals, validated process references and gaps. Avoid repeating broad discovery.

Within host authority, retain existing toolkit ordering: explicit user request -> applicable repository instructions -> profile/guardrails -> applicable project workflow -> documentation/skill overrides -> active skill -> defaults. This never overrides higher-level host instructions.

Optional read-only helper: `python <skill-root>/scripts/resolve_project_context.py <repo-root> --workflow bug --skill debug-root-cause --target src/example.py`. It outputs paths, missing files and instruction **candidates**, not contents or effective authority. It does not evaluate rule globs, global config, approvals or runtime behavior. Read applicable files yourself; a path inventory is not permission or a semantic resolver.
