---
name: debug-root-cause
description: Investigate a reported software bug, regression, test failure, unexpected behavior, performance failure, build failure, or integration issue to establish the root cause before proposing or implementing a fix. Do not use for general feature planning or routine code review.
---

# Debug Root Cause

Core rule: **no fix without root-cause investigation first**.

Keep symptoms, mechanisms, hypotheses, and confirmed causes separate. A suspicious code path, exception, or passing unit test is not by itself proof of root cause.


## Project context resolution

Before detailed work:

1. Identify the repository root(s) without changing branches or files.
2. Read applicable `AGENTS.md`, `AGENTS.override.md`, nested agent instructions, and contribution guidance.
3. Look for `.ai/project.json`. If present, read it first and use its `paths` entries as the authoritative locations for project guardrails, workflows, documentation policy, skill overrides, and process knowledge. This allows existing projects to keep legacy folders instead of migrating them immediately. If absent, use generic mode and note that the repository has no standard project profile; do not invent project-specific policy.
4. Load the configured guardrails file (default `.ai/guardrails.md`) before any action that might be approval-gated or mutating.
5. Determine which task workflows apply and load only those files from the configured workflow directory (default `.ai/workflows/`). Do not load every workflow by default.
6. Read the configured documentation-policy file (default `.ai/documentation.md`) when artifacts, plans, investigations, or documentation updates may be required.
7. Read the configured skill-overrides file (default `.ai/skills.md`) only for the section matching the active skill, unless it explicitly declares global rules.
8. When more than one repository participates, resolve this context separately for each repository and honor each repository's own instructions.

Use this precedence unless higher-priority runtime instructions override it: current user request -> repository governing instructions -> project profile/guardrails -> applicable project workflow -> documentation/skill overrides -> this skill's generic rules.



## Process-library retrieval

Before broad source discovery, check the configured process index from `.ai/project.json` (`paths.process_index`), defaulting to `.ai/knowledge/processes/index.json`.

1. Build retrieval terms from the request: feature names, user-visible labels, domains, roles, routes, symbols, tables, error text, and aliases.
2. Rank likely process entries by title/aliases first, then domains/keywords, entry points/sources, and related-process links.
3. Read only the top relevant process documents initially (normally 1-3).
4. Treat process documentation as a navigation map, not authoritative runtime truth. Validate every material referenced path/symbol used for a conclusion against current repository evidence.
5. If a referenced source changed after `last_verified.commit`, focus source inspection on that changed surface instead of rescanning the whole repository.
6. Follow related-process links only when the issue/change crosses that relationship or current evidence leaves the boundary unresolved.
7. If no relevant process is documented, continue with targeted repository discovery. Do not automatically invoke process documentation as a prerequisite.
8. When investigation reveals a useful undocumented process, mention it as a documentation opportunity after the primary task; do not create it without authorization.


## Workflow

### 1. Frame the report

Identify the affected user/system behavior, expected behavior, actual behavior, reproducibility, environment, impact, and known recent changes. Ask only questions that unblock the next discriminating check.

### 2. Establish the execution path

Use process documentation first. Identify the last known successful boundary and first known failing boundary, or mark them unknown. Validate documented paths/symbols that matter to the current report.

### 3. Gather runtime-faithful evidence

Inspect available errors/logs before changing code. At each relevant boundary:
- state what the next check will distinguish;
- record command/action, result, environment/runtime/identity/config provenance without secrets;
- capture raw values/artifacts before interpretation;
- verify the component that actually handled the hop;
- keep conclusions scoped to the tested environment.

A failure in a sandbox, shell, user, runtime, container, or connection does not establish the same failure in another environment until equivalence is verified.

For producer-consumer boundaries, record:
`producer expression -> runtime value/type -> transformation/serialization/proxy/unwrap -> consumer expectation -> observed value/type`.

### 4. Compare working and failing patterns

When a known-good analogous path exists:
- inspect the relevant implementation completely enough to understand the contract;
- list differences that could distinguish the outcomes;
- do not dismiss small differences without evidence;
- identify shared dependencies/configuration/underlying state.

Do not propose replacing an accessor/helper/abstraction merely because it looks different. If old and proposed paths read the same underlying state, substitution is not a causal fix without more evidence.

### 5. Maintain explicit hypotheses

For each material hypothesis use:
- `HYP-##`;
- hypothesis statement;
- supporting evidence;
- disconfirming evidence/alternatives;
- prediction if the hypothesis is true;
- smallest faithful discriminating check.

Test one causal variable at a time when possible. If a hypothesis fails, mark it disproved or incomplete instead of stacking another patch on top.

### 6. Root-cause confirmation gate

Call a cause **confirmed** only when it:
- explains every material symptom and error transition;
- is directly observed or faithfully reproduced at the failing boundary;
- distinguishes cause from downstream symptom;
- predicts the proposed fix's effect;
- has a proportional verification plan using the original workflow when practical.

If a cross-component/API/serialization/proxy boundary can transform the value, static tracing alone is insufficient for confirmation. Keep the result as a hypothesis and identify the next discriminating check.

### 7. Present findings before changes

Present a compact evidence record:
- observed failure;
- environment/provenance;
- last successful and first failing boundary;
- confirmed cause or highest-confidence hypotheses;
- alternatives ruled out/unresolved and why;
- proposed fix direction and affected files;
- regression/original-workflow verification;
- documentation/process-library impact.

Follow project approval rules. Do not implement until required approval is explicit.

### 8. Implement and verify only when authorized

Keep edits focused on the confirmed cause. Avoid unrelated refactoring. Create regression coverage that preserves the failure-producing boundary whenever practical. Run only approved commands. Re-run the original failing workflow and verify downstream/user-visible outcome.

If the fix fails, stop. Reclassify the cause as disproved/incomplete, preserve the new evidence, and repeat the confirmation gate before another fix. Repeated disproven fixes trigger an **architecture-assumption review** (shared state, coupling, ownership boundaries, protocol assumptions) as a hypothesis—not an automatic conclusion that architecture is wrong.

## Documentation integration

Follow `.ai/documentation.md`. For non-trivial incidents, create/update investigation artifacts only when policy requires them and writes are authorized. If the investigation reveals a process missing from the index, mention it as a post-investigation documentation opportunity rather than automatically scanning/documenting the whole project.
