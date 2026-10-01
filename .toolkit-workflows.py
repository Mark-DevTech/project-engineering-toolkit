from pathlib import Path
root = Path(__file__).resolve().parent
(root / 'workflows/bug-fix.md').write_text('''# Bug Fix Workflow

Explicit orchestrator: workflow selects stages; skills own methods; evidence controls progression. Projects specialize through configured bug rules (default `.ai/workflows/bug.md`). Load only current-stage context and methods.

## Entry and stopping point

| User scope / existing evidence | Start | Stop |
|---|---|---|
| Investigate a symptom | Triage / debug-root-cause | Findings, even if unresolved; no fixes. |
| Fix a bug | Earliest missing evidence gate | COMPLETE only when all applicable gates pass. |
| Established cause; implement | Validate supplied evidence, then fix readiness | Authorized execution/verification scope. |
| Already fixed; verify | Original-failure verification | Evidence and follow-ups; no automatic edits. |
| Review before merge | Integrated change / verification / review | Findings; no fixes or remote submission. |
| Plan a fix | Established cause / planning | FIX_PLANNED; no implementation. |

Evidence milestones, not mandatory rituals:
`REPORTED -> TRIAGED -> REPRODUCED -> ROOT_CAUSE_CONFIRMED -> FIX_PLANNED -> FIX_APPROVED -> IMPLEMENTING -> IMPLEMENTED -> VERIFIED -> REGRESSION_REVIEWED -> COMPLETE`.
Resume valid work. Record skips, confidence exceptions and gaps. Requested-scope completion does not imply COMPLETE.

## Gates and handoffs

| Stage | Owner | Required result / gate |
|---|---|---|
| Context | Parent; [shared context](../docs/PROJECT-CONTEXT.md) | Effective host/project rules, paths, permissions and approvals. |
| Triage | Parent | Expected/actual behavior, user/process, environment, reproduction, errors and impact. Distinguish defect from unclear requirements, configuration/environment or unsupported use. Ask only blocking questions. |
| Retrieval | `find-project-process`; [retrieval rules](../docs/PROCESS-RETRIEVAL.md) | Closest processes/prior investigations validated; targeted discovery for gaps. |
| Cause | `debug-root-cause` | Failure, first failing boundary, violated invariant, causal evidence, alternatives and predicted fix effect. Use its confirmation criteria. |
| Readiness | Parent; `create-implementation-plan` when needed | Bounded: compact targets/scope/contracts/checks/stop conditions. Non-trivial/cross-cutting: STEP-* / TEST-* plan. |
| Approval | Parent | Current fix scope authorized and project gates satisfied. Existing authorization counts; investigation/review is not fix approval. |
| Implementation | `execute-implementation-task`; [shared orchestration](../docs/IMPLEMENTATION-ORCHESTRATION.md) | Bounded results; parent integration establishes IMPLEMENTED. |
| Original verification | Available testing skill, otherwise project policy | Exact original failing boundary now behaves correctly on integrated revision, before broader checks. |
| Regression | Project testing policy; `feature-regression-review` (IMPLEMENTED) when applicable | Required nearby/consumer checks and integrated review satisfied, or justified review skip. |
| Documentation | Policy; `refresh-process-documentation` when needed | Investigation records separate from process knowledge; refresh only actual behavior/description changes. |

## Decisions that block progression

- Cause CONFIRMED normally permits fixing. STRONGLY_SUPPORTED needs an explicit policy/user-approved uncertainty exception; general "fix this" is insufficient and does not establish ROOT_CAUSE_CONFIRMED. UNRESOLVED returns to investigation.
- One local conditional/mapping/null fix without shared impact may use a compact approved definition and one executor. Shared/public contracts, multiple layers/repos/processes, persisted data/schema, identity/auth, state, integrations/events/queues or concurrency/scheduling require proportional planning. Do not force a large plan for a local fix.
- False cause/fix assumptions return BLOCKED with expected/observed evidence. Parent returns to debugging or planning/re-approval; no silent redesign.
- Original scenario still fails after fix: mark cause/fix incomplete or disproved, preserve evidence, invalidate affected checks/review and return to `debug-root-cause`. Do not stack speculative patches.
- Record before-fix reproduction, after-fix result, equivalent regression coverage and runtime checks separately. Equivalent tests must preserve the failure-producing boundary. Builds, unrelated tests, different paths or mocked success alone do not establish VERIFIED. Do not destructively revert existing fixes to manufacture history.
- Shared contracts/services/state/data, identity, transitions, auth, queries/schema, integrations or multiple processes trigger integrated review. Isolated low-risk fixes may skip it with reason unless policy requires it. Required changes/missing checks prevent REGRESSION_REVIEWED/COMPLETE.
- Restoring a correctly documented invariant needs no process rewrite. Investigation artifacts follow policy and write authorization; review-only reports documentation needs without edits.

Use [minimal task packets](../docs/IMPLEMENTATION-TASK-CONTRACT.md), adding cause/confidence, broken invariant, correct/preserved behavior and original checks. Shared orchestration owns grouping, agents, dependency/write-set safety and integration.

## Completion and safety

Label evidence TEST_CODE_INSPECTED, LOCAL_TEST_EXECUTED, CI_RESULT_OBSERVED, RUNTIME_VERIFIED or NOT_VERIFIED, with command/result/environment/change identity. Missing original verification prevents VERIFIED/COMPLETE. Resolve causal uncertainty before COMPLETE; tests alone do not prove resolution.

COMPLETE requires established cause, integrated fix, faithful original-failure success, applicable regression checks/review and handled docs. Report bug, cause/confidence, fix, skills/tasks/agents, changed areas, reproduction, checks/review, docs, not-run commands, risks, final state and next action.

Stop affected work for ambiguous behavior, insufficient evidence/reproduction, unresolved cause, missing source, instruction conflicts, false assumptions, unauthorized scope or gated command/data access. Continue only independent authorized work. Investigation is read-only unless artifact writes are authorized. No commit/push/tag/publish, remote issue/PR/comment/formal review, destructive Git or deployment authority is granted.
''', encoding='utf-8')
(root / 'workflows/new-feature.md').write_text('''# New Feature Workflow

Explicit orchestrator: choose stages, gates, skills and evidence handoffs. Projects specialize through configured feature rules (default `.ai/workflows/feature.md`). Skills own methods; load only current-stage context/references.

## Entry and stopping point

| User scope / existing evidence | Start | Stop |
|---|---|---|
| Plan a feature | Requirements / discovery | PLANNED; no automatic implementation. |
| Implement an approved plan | Validate current approval and dependencies | Authorized execution; do not plan again by rote. |
| Already implemented; review | Integrated change / verification / review | Findings; no fixes or documentation writes. |
| Implement end to end | Earliest missing stage | COMPLETE only after required gates pass. |

Evidence milestones:
`IDEA -> REQUIREMENTS_READY -> PLANNED -> APPROVED -> IMPLEMENTING -> IMPLEMENTED -> TESTED -> REVIEWED -> COMPLETE`.
Resume completed work; record gaps and justified skips. Requested-stage completion is not whole-feature COMPLETE. Bounded work may use a compact approved definition with scope, contracts, checks and gates retained.

## Gates and handoffs

| Stage | Owner | Required result / gate |
|---|---|---|
| Context | Parent; [shared context](../docs/PROJECT-CONTEXT.md) | Effective host/project rules, paths, permissions and approvals for each repository. |
| Requirements | Parent | Behavior, acceptance criteria, roles, inputs/outputs, preserved behavior, non-goals and constraints. Surface material product decisions before substantial exploration. |
| Discovery | `find-project-process`; [retrieval rules](../docs/PROCESS-RETRIEVAL.md) | Closest validated processes; targeted discovery for unresolved boundaries. |
| Planning | `create-implementation-plan` | Non-trivial work: ready STEP-* / TEST-* plan, contracts, targets, dependencies, risks and gates. |
| Optional proposed review | `feature-regression-review` (PROPOSED) | Cross-cutting/high-risk plans only; risks/checks return to planning. Skip for ordinary bounded work. |
| Approval | Parent | Current plan/scope authorized and project gates satisfied. Existing authorization counts; proposed review is not approval. |
| Implementation | `execute-implementation-task`; [shared orchestration](../docs/IMPLEMENTATION-ORCHESTRATION.md) | Approved groups and structured results; parent integration establishes IMPLEMENTED. |
| Verification | Available testing skill, otherwise project testing policy | Integrated revision satisfies acceptance criteria, TEST-* and changed-contract/affected-process checks. |
| Integrated review | `feature-regression-review` (IMPLEMENTED) | Behavioral/shared-contract changes: scoped verdict and follow-ups. Isolated non-behavioral copy/styling may skip with reason unless policy requires it. |
| Documentation | `refresh-process-documentation`; `document-current-process` for new process | Refresh changed existing behavior; document important new processes when policy/scope requires. No duplicate or rewrite for unchanged behavior. |

Proposed-review candidates: shared/public contracts, identity/scoping, schema/data, security, shared state/services, events/queues/webhooks, concurrency/scheduling, multiple repositories and fragile processes. Material findings return to planning/re-approval; review is not implementation permission.

Use [minimal task packets](../docs/IMPLEMENTATION-TASK-CONTRACT.md). Shared orchestration owns grouping, dependencies/write sets, cost-aware agents and integration. Material plan mismatch returns BLOCKED to parent planning/re-approval, not silent redesign.

## Evidence, completion and safety

Separate inspected tests, actual local execution, observed CI, runtime checks and not-run checks. Evidence must apply to integrated revision. Inspection alone does not establish TESTED. Required changes/checks prevent REVIEWED/COMPLETE; later fixes invalidate affected evidence until rechecked. Review-only returns findings without fixes.

COMPLETE requires applicable checks, review follow-ups and docs gates satisfied. Report states, skills/tasks/agents, changed areas, verification, scoped review/skip, docs, blockers/risks, not-run commands and next action. Limited clean review does not imply whole-project safety.

Stop affected work for material unclear requirements, unready/unapproved plans, failed assumptions, missing evidence/source, unresolved instruction conflicts or unauthorized command/test/data operations. Continue only independent authorized work. No commit/push/tag/publish, deployment, destructive Git or remote mutation authority is granted. Project workflows add checks, approval/data/deployment restrictions and documentation rules without copying this lifecycle.
''', encoding='utf-8')
