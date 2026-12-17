# New Feature Workflow

Choose Light, Standard or Full scope from actual risk. Use `brainstorm-solution` for material unresolved decisions or an explicit brainstorming request. Skip it when requirements and an existing pattern settle the design. Pass resolved decisions to planning and resume approved work without repeating it.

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
| Discovery | `find-project-process` when needed; [retrieval rules](../docs/PROCESS-RETRIEVAL.md) | Reuse valid evidence, query the index, then use focused discovery for unresolved boundaries. |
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
