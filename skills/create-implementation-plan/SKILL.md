---
name: create-implementation-plan
description: Create a repository-grounded implementation plan when the user explicitly requests a plan, implementation specification, executor plan, or change plan for an existing issue, feature, bug, refactor, migration, or integration. Do not use for ordinary coding, brainstorming, debugging-only investigations, or immediate implementation.
---

# Create Implementation Plan

Produce a plan another coding model or engineer can execute without re-planning architecture, guessing paths, silently expanding scope, or bypassing repository rules.

## Operating mode

- Work in planning-only mode until the user explicitly authorizes implementation.
- Prefer non-mutating repository discovery.
- Follow project guardrails for commands, database access, tests, builds, generated files, documentation, branches, and approvals.
- Preserve uncommitted work.
- Repository evidence is the source of truth. Never invent paths, symbols, commands, schemas, conventions, or capabilities.
- A plan is not implementation approval.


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

### 1. Normalize the request

Capture:
- objective and user-visible/operational outcome;
- current and desired behavior;
- explicit and directly necessary acceptance criteria;
- non-goals and scope boundaries;
- compatibility, security, data-integrity, performance, deployment, and operational constraints;
- task type.

Assign stable requirement IDs (`REQ-01`, `REQ-02`, ...). Separate explicit requirements from inference and unresolved decisions.

### 2. Establish current behavior with evidence

Use process documents first, then inspect only enough current source to validate and fill gaps. Trace affected read and write/adoption paths separately when relevant. Find analogous accepted implementations and nearby tests.

Maintain an evidence ledger:
- **Confirmed**: directly supported by current repository evidence or supplied specification.
- **Probable**: strongly suggested but not fully established.
- **Unresolved**: materially uncertain after allowed discovery.

Do not convert an assumption into a confirmed fact.

### 3. Determine the exact change surface

Create a file map. For each file include:
- repository;
- existing/new/generated/conditional status;
- exact repository-relative path;
- exact symbols/routes/tables/sections;
- required behavior change;
- reason/dependency;
- requirement IDs.

Prefer symbol anchors over fragile line numbers.

### 4. Design implementation tasks

Use `STEP-01`, `STEP-02`, ... . A step/task should be the smallest independently testable deliverable a reviewer could meaningfully approve or reject separately.

Each step must include:
- purpose and requirement IDs;
- preconditions/approvals/dependencies;
- repository and exact `path::symbol` targets;
- **Interfaces — Consumes / Produces** when neighboring steps depend on a contract;
- concrete ordered actions;
- invariants and behavior that must not change;
- expected result;
- assigned tests and planned commands;
- stop/deviation conditions;
- documentation updates when required.

For agent-orchestrated execution, make dependencies and expected write sets explicit when they cannot safely be derived from the file map/actions. Optional fields are `depends_on` (STEP-* IDs), `can_parallelize_with` (candidate hints, not permission), and `shared_targets` / expected write set (paths/symbols). Declare consumed/produced contracts at task boundaries. Group tightly coupled steps when appropriate; avoid adding orchestration fields that provide no useful information. The executor/orchestrator must validate actual dependency readiness and write conflicts before parallel work.

Do not prescribe full function bodies when an exact interface, behavior, and test already constrain the implementation. A plan should contain decisions the executor cannot safely make alone, not a transcript of the future code.

### 5. Specify verification

Use `TEST-01`, `TEST-02`, ... . Each meaningful test/check must identify:
- repository, test level, target, and exact test file when applicable;
- mapped requirement and step;
- setup/fixture/precondition;
- action/input;
- exact assertions and side effects;
- relevant negative/boundary/permission/concurrency/retry/offline/failure cases;
- why it protects the requested change.

For reproducible bugs, prefer regression coverage that preserves the actual failure-producing boundary rather than mocking it away.

### 6. Command approval inventory

List exact planned commands derived from repository scripts, CI, or documented workflows. For each record:
- repository and working directory;
- command;
- source proving validity;
- purpose and expected result;
- mutation/data-access classification;
- required approval;
- environment/isolation prerequisite.

Do not run commands that project policy classifies as approval-required while merely creating the plan.

### 7. Safeguards and focused risk review

Use project capabilities to avoid irrelevant checklist work. Evaluate only applicable areas such as compatibility, schema/data, authorization, validation, transactions, concurrency, retries, cache/offline sync, time/locale, UI states/accessibility, observability, rollout/rollback, and performance.

Then add a short **Review Focus** section containing the highest-risk uncovered inputs/failure modes that deserve explicit reviewer attention or tests. Do not manufacture five items if fewer are materially relevant.

### 8. Execution contract

Require the executor to:
- confirm branch scope, governing instructions, and plan review status before editing;
- execute approved steps in order;
- stay within approved file maps and commands;
- preserve architecture/public behavior unless the plan explicitly changes it;
- stop and report deviations when evidence contradicts the plan, a target is missing, or risk changes;
- never silently fix unrelated issues.

If project policy requires human/higher-model review, record status as `Pending`, `Approved`, or `Changes requested`. A pending plan is not executable.

### 9. Structural self-review

Before presenting the plan verify:
- every `REQ-*` maps to concrete `STEP-*` entries and meaningful verification;
- every planned path/symbol exists or is clearly marked new/conditional;
- interfaces are internally consistent;
- commands come from repository evidence;
- unresolved material decisions are explicit;
- the plan is proportionate to the work and contains no filler or pseudo-code that does not constrain implementation.

## Output

Follow `.ai/documentation.md` for plan location and required metadata. If no policy exists, default to `docs/ai/plans/YYYY-MM-DD-<task-name>.md` when repository writes are authorized. If file creation requires approval, ask before writing; do not silently bypass a required file artifact with a chat-only substitute.

In chat, summarize scope, readiness, unresolved items, highest risks, and the plan location. Stop after presenting the plan unless implementation is explicitly authorized.
