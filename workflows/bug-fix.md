# Bug Fix Workflow

Use the smallest investigation and verification scope that establishes the cause and checks affected behavior. Reuse valid reproduction and review evidence. Escalate when shared contracts or uncertain boundaries increase risk.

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
| Retrieval | `find-project-process` when needed; [retrieval rules](../docs/PROCESS-RETRIEVAL.md) | Reuse valid evidence, query the index and use focused discovery for gaps. Validate relevant prior investigations. |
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
