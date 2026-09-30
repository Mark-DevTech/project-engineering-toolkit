# New Feature Workflow

An explicitly selected orchestrator for a new feature lifecycle. This file chooses stages, gates, owners, and handoffs; the selected skills own their methodology. It is not an always-on skill or automatic router. Open/reference this file to use it; a project may specialize it from its configured feature workflow (default `.ai/workflows/feature.md`) without copying it.

## Entry and lifecycle

Determine requested scope, existing artifacts, implementation/verification evidence, and current state before selecting stages. Record the target stopping point and authorization. Resume completed work; do not manufacture missing historical plans or rerun earlier stages merely to populate the sequence.

`IDEA -> REQUIREMENTS_READY -> PLANNED -> APPROVED -> IMPLEMENTING -> IMPLEMENTED -> TESTED -> REVIEWED -> COMPLETE`

| State | Evidence required |
|---|---|
| IDEA | Feature intent captured; material decisions may remain open. |
| REQUIREMENTS_READY | Behavior, acceptance criteria, roles, inputs/outputs, preserved behavior, non-goals, and constraints are clear enough for planning. |
| PLANNED | Ready plan produced; approval status recorded separately. |
| APPROVED | Implementation authorization applies to the current plan and scope; required project approvals are satisfied. |
| IMPLEMENTING | Approved task groups are being executed. |
| IMPLEMENTED | Parent has reconciled integrated outputs and accounted for required steps. |
| TESTED | Required feature checks have satisfactory evidence under project policy; inspected tests alone do not qualify. |
| REVIEWED | Applicable integrated regression review and its required follow-ups are satisfied, or a justified skip is recorded. |
| COMPLETE | Authorized lifecycle scope is fulfilled, required documentation is handled, and no mandatory gate/check remains unresolved. |

Planning-only requests stop at PLANNED. An approved-plan implementation request starts at APPROVED. Already implemented review requests start from implementation evidence and perform applicable verification/review; they do not authorize edits or fixes. Report a requested stage as finished without labeling the whole feature COMPLETE. Missing evidence is a gap, not proof of completion; skipped stages need a reason. For a bounded feature, a compact approved task definition may replace a large plan, but must still supply execution scope, contracts, verification, and gates.

## Stage routing

| Stage | Owner | Activation / handoff |
|---|---|---|
| Context and requirements | Parent orchestrator | Every entry; resolved rules and clear feature boundary. |
| Process discovery | `find-project-process` | Relevant indexed knowledge; validated references and unresolved boundaries. |
| Planning | `create-implementation-plan` | Non-trivial feature; requirements/context to STEP-* and TEST-* plan. |
| Proposed regression review | `feature-regression-review` (PROPOSED) | Optional cross-cutting/high-risk plan; risks/checks returned to planning. |
| Implementation | `execute-implementation-task`, with applicable project implementation skill | Approved bounded task/group; task packet to structured result. |
| Integration | Parent orchestrator | Executor results and integrated diff to implementation evidence. |
| Verification | Available applicable testing skill, otherwise project testing policy | Integrated change, acceptance criteria, TEST-* and affected contracts to evidence. |
| Implemented regression review | `feature-regression-review` (IMPLEMENTED) | Behavioral/shared-contract changes; integrated change set to scoped verdict. |
| Process documentation | `refresh-process-documentation`; `document-current-process` for a new process | Material documented behavior changed, or a new important process requires documentation by policy. |

### 1. Resolve effective context

Use the toolkit shared context/instruction resolver if available. Until one exists, preserve the context discovery and precedence documented in [README](../README.md#project-resolution-precedence) and `create-implementation-plan`; do not introduce another precedence model.

Resolve host/global instructions, repository roots and applicable `AGENTS.md`/overrides/nested instructions, `.ai/project.json` configured paths, guardrails, relevant project workflows, documentation policy, applicable skill overrides, command/test/data permissions, process-library paths, and approval requirements. Resolve each participating repository separately. Without a profile, use existing generic fallback behavior and report missing policy; do not scaffold a profile automatically. Recheck nested instructions for newly selected targets.

Load only current-stage rules and skill references. Pass resolved context between stages, with provenance, permissions and unresolved conflicts; re-resolve when repository, targets, or governing instructions change.

### 2. Understand and discover

Capture the REQUIREMENTS_READY information before substantial exploration. Surface material product decisions promptly; continue only independent discovery while awaiting answers.

Retrieve before rediscovering; validate before trusting; scan only unresolved boundaries. Use `find-project-process` and the configured index with feature names, roles, domains, routes, symbols, tables/data, workflows and visible UI terms. Read the closest documents first, validate important paths/symbols against source, and follow related processes only when the feature crosses that boundary or evidence requires it. Missing/stale docs permit targeted source discovery with the gap recorded. Reuse validated evidence unless relevant changes require revalidation.

### 3. Plan and gate

Invoke `create-implementation-plan` for non-trivial work, passing requirements, resolved context, validated process references, and gaps. Use its execution contract rather than restating its planning method. Expect scoped STEP-* tasks, TEST-* requirements, dependencies, consumed/produced contracts, exact targets, invariants, scope, verification and stop conditions; derive orchestration fields where evidence suffices.

Optionally invoke PROPOSED `feature-regression-review` for shared contracts, identity/scoping, schema/data, security, shared state, events/queues/webhooks, concurrency/scheduling, multiple repositories, widely shared helpers, or historically fragile processes. Skip it for ordinary bounded work. Route material findings to the plan owner; changed scope/contracts require updated approval. A proposed review is not implementation approval.

Stop at PLANNED when planning was requested. Begin implementation only when the plan is ready and implementation authorization and project gates are satisfied. Existing explicit authorization counts; do not ask again merely because a stage boundary was reached.

### 4. Orchestrate implementation

Follow [shared implementation orchestration](../docs/IMPLEMENTATION-ORCHESTRATION.md) for parent task graphs, cost-aware grouping/agents, dependency/write-set safety and integration. Use the [implementation handoff contract](../docs/IMPLEMENTATION-TASK-CONTRACT.md) for minimal packets and structured results. Select `execute-implementation-task` for each approved group with applicable project implementation skills.

A material feature-plan mismatch returns to planning/re-approval; do not silently redesign. IMPLEMENTED requires the shared parent integration gate, not merely COMPLETED executor results.

### 5. Verify and review the integrated change

Derive feature verification from acceptance criteria, TEST-* entries, changed contracts, affected processes, negative/boundary cases and the project testing workflow. Use an applicable existing testing skill if available; the toolkit currently has no dedicated testing skill. Respect command/data gates and record exact evidence: test code inspected, tests executed/results, CI observed with change identity, runtime observed, and checks not run with reasons. Evidence must apply to the integrated revision.

For applicable behavioral/shared-contract changes, invoke IMPLEMENTED `feature-regression-review` on the integrated authoritative change set and process library. Clearly isolated non-behavioral copy/styling/spacing changes normally skip full regression review unless policy requires it. Record the reason. Preserve the review skill's scoped verdicts and evidence limits. Required changes or missing regression checks prevent REVIEWED/COMPLETE. Review-only scope returns findings without fixes; authorized fixes return to bounded execution and invalidate affected test/review evidence until rechecked.

### 6. Assess documentation and close

Use process-index/reverse references when available to identify material behavior changes. Refresh existing indexed processes with `refresh-process-documentation`; do not recreate them. For an important new undocumented process, use `document-current-process` when project policy and authorized scope call for it. Apply documentation policy for other required artifacts. Do not update process docs for behavior that did not materially change. Review-only scope reports documentation needs without writing them.

Finish with completed states, skills, task groups and agents used, material files/areas, verification evidence, scoped review verdict/skip, documentation updates, unresolved risks/blockers, checks/commands not run and required next action. COMPLETE requires required checks and documentation gates to be satisfied; a limited clean review does not imply whole-project safety.

## Stop / return-control gates

Stop affected work for material unresolved requirements, an unready/unapproved plan, failed plan assumptions, unresolved instruction conflicts, missing required source/evidence, approval-gated commands/tests/data access without authorization, or unauthorized destructive Git/remote operations. Preserve current state and exact blocking evidence; continue only independent authorized work. Planning never authorizes implementation, review never authorizes fixes, and this workflow never authorizes commit, push, tag, publish, deployment, or remote mutation by itself.

Project feature workflows specialize lifecycle gates, checks, sensitive processes, deployment/database restrictions and documentation requirements. Keep those rules in the project profile/workflows; do not copy project facts into this generic workflow.
