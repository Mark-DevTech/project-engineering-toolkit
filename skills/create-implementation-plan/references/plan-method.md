# Implementation Planning Method

Load when performing this skill; project context and retrieval are shared references.

Scale the output to risk. For bounded work, a short scope, targets, invariants, checks and approval status can satisfy the plan. Use the detailed IDs and inventories below when complexity, handoff needs or project policy justify them. Reuse established evidence and decisions; resolve only material gaps.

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

Follow `.ai/documentation.md` for required plan locations and metadata. For a concise plan with no artifact requirement, respond in chat. For a formal plan, the fallback is `docs/ai/plans/YYYY-MM-DD-<task-name>.md` when writes are authorized. Ask before approval-gated writes and report any required artifact that remains blocked.

In chat, summarize scope, readiness, unresolved items, highest risks, and the plan location. Stop after presenting the plan unless implementation is explicitly authorized.
