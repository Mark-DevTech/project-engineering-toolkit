# Bug Fix Workflow

An explicitly selected, state-aware orchestrator. Workflow owns lifecycle; skills own methodology; evidence controls progression. Open/reference this file directly or specialize it through the project's configured bug workflow (default `.ai/workflows/bug.md`). Keep project diagnostics, business rules, commands and environment restrictions there; do not copy this lifecycle wholesale.

## Entry and lifecycle

Determine requested scope, current state, existing investigation/fix artifacts, evidence validity and authorization before selecting stages. Resume established work; revalidate only relevant assumptions when source/environment changes or contradictory evidence requires it.

`REPORTED -> TRIAGED -> REPRODUCED -> ROOT_CAUSE_CONFIRMED -> FIX_PLANNED -> FIX_APPROVED -> IMPLEMENTING -> IMPLEMENTED -> VERIFIED -> REGRESSION_REVIEWED -> COMPLETE`

| State | Required evidence / gate |
|---|---|
| REPORTED | Symptom recorded; defect status not yet assumed. |
| TRIAGED | Expected/actual behavior, affected process, environment, impact and reproducibility are understood enough to investigate. |
| REPRODUCED | Original failure observed or faithfully reproduced at its failing boundary, with provenance. If unavailable, record the gap rather than claiming reproduction. |
| ROOT_CAUSE_CONFIRMED | Debugging confirmation criteria satisfied; distinguish this state from an approved STRONGLY_SUPPORTED exception. |
| FIX_PLANNED | Ready full plan or compact bounded fix definition, with original-failure and regression verification. |
| FIX_APPROVED | Current fix scope authorized and required project approvals satisfied. |
| IMPLEMENTING | Approved bounded groups executing. |
| IMPLEMENTED | Parent has reconciled integrated outputs and required tasks. |
| VERIFIED | Original failure boundary now behaves correctly, with faithful evidence for the integrated fix. |
| REGRESSION_REVIEWED | Required targeted checks and applicable integrated review satisfied, or justified review skip recorded. |
| COMPLETE | Root cause established, implementation and original-failure verification complete, required regression checks/review and documentation handled; no mandatory gate remains open. |

An investigation request is read-only by default: invoke debugging and stop with findings, even if the cause remains unresolved. "Fix this bug" authorizes the applicable lifecycle within project gates. Supplied confirmed cause evidence starts at fix readiness when still valid; do not investigate again by rote. "I already fixed it. Verify it" starts at original-failure verification. Review-before-merge establishes the integrated change and performs applicable verification/review without edits. Planning-only stops at FIX_PLANNED. Finished requested scope does not mean the whole bug is COMPLETE. Record skipped stages, reasons, confidence exceptions and missing evidence; do not invent historical artifacts.

## Skill handoffs

| Stage | Skill / owner | When / output |
|---|---|---|
| Context and triage | Parent | Every entry; effective rules and failure boundary. |
| Process retrieval | `find-project-process` | Relevant library knowledge; validated references/gaps. |
| Root-cause investigation | `debug-root-cause` | Cause not established; evidence record and confidence gate. |
| Fix planning | `create-implementation-plan` | Non-trivial/cross-cutting fix; STEP-* and TEST-* plan. |
| Implementation | `execute-implementation-task`, applicable project skills | Approved fix group; bounded execution result. |
| Integration | Parent, shared orchestration reference | Integrated implementation evidence. |
| Verification | Available testing/verification skill, otherwise project testing policy | Original failure first, then targeted regression evidence. |
| Regression review | `feature-regression-review` (IMPLEMENTED) | Shared/behavioral/cross-process impact; integrated scoped verdict. |
| Process documentation | `refresh-process-documentation` | Documented application behavior genuinely changed. |

### 1. Resolve context and triage

Use a shared toolkit context/instruction resolver when available. Until then preserve [existing precedence](../README.md#project-resolution-precedence) and `debug-root-cause` project discovery; introduce no competing resolver. Resolve host/global instructions, repository AGENTS/overrides/nested rules, `.ai/project.json` paths, guardrails, relevant bug/debugging/testing workflows, data/command permissions, approvals, documentation policy, process-library location and active skill overrides. Resolve each repository independently; missing profiles use current generic fallback, not invented policy or automatic scaffolding.

Establish symptom, expected/actual behavior, affected users/process, reproducibility, environment, logs/errors and approximate scope. Distinguish proven defects from expected behavior, unclear requirements, configuration/environment problems or unsupported use. Gather independent evidence and ask only for missing information that blocks the next stage; do not spend broad exploration on an ambiguous expected behavior.

### 2. Retrieve and investigate

Retrieve before rediscovering; validate before trusting; scan only unresolved areas. Query configured process knowledge using symptom/UI terms, routes, symbols, tables/data, roles, errors, domains and workflows. Read closest documents first, validate important source references and retrieve relevant previous investigations under documentation policy. Prior records are hypotheses/navigation, not current proof. Follow related links only for crossed boundaries or evidence needs. Reuse validated context unless relevant changes require revalidation; avoid full repository/history/library scans.

Invoke `debug-root-cause` for actual investigation, passing only relevant context and gaps. Limit this handoff to investigation/findings; its optional implementation stage does not bypass this workflow's fix gate. Expect evidence identifying what fails, first failing boundary, causal mechanism, violated contract/invariant, distinction from downstream symptoms, alternatives ruled out or unresolved, and predicted correct behavior. Use the skill's confirmation criteria; a suspicious line, mocked success or static tracing across transforming boundaries is not confirmation.

Classify the returned cause as CONFIRMED, STRONGLY_SUPPORTED or UNRESOLVED. CONFIRMED normally permits fix readiness. STRONGLY_SUPPORTED may proceed only under an explicit documented project-policy/user-approved exception, with remaining uncertainty and discriminating verification recorded; do not label it ROOT_CAUSE_CONFIRMED. UNRESOLVED returns to investigation and prohibits speculative implementation. A general "fix this" request does not itself approve this confidence exception. If faithful reproduction is unavailable, state the limit; don't infer it from unrelated checks.

### 3. Scope, plan and approve the fix

Classify TRIVIAL / BOUNDED, NON_TRIVIAL or CROSS_CUTTING / HIGH_RISK from established cause and changed contracts. One local conditional/mapping/null transformation without shared impact may use a compact bounded fix definition: targets, cause, correct/preserved behavior, permitted changes, verification and stop conditions. This satisfies execution readiness without forcing a full plan or multiple agents.

Invoke `create-implementation-plan` for multi-layer/repository work, shared/public contracts, schema/data, authorization, concurrency/scheduling, events/queues/webhooks, historical/current-state behavior, shared state/services or multiple affected processes. Pass the cause evidence and original reproduction as inputs; retain its planning method and approval contract. Optional PROPOSED regression review may be used for material high-risk plan decisions under `feature-regression-review`, without making it mandatory for small fixes.

Before implementation, present established cause, proposed scope, required plan and expected verification where approval is required. Honor existing authorization for the current scope; do not ask again merely for a stage transition. Investigation/review requests authorize no fixes. Unready plans and unsatisfied command/data gates stop affected work.

### 4. Execute and integrate

Follow [shared implementation orchestration](../docs/IMPLEMENTATION-ORCHESTRATION.md) and the [task handoff contract](../docs/IMPLEMENTATION-TASK-CONTRACT.md). The parent owns fix interpretation, grouping, dependency scheduling, selected skills, agents and integration. Use one executor for a small fix; parallelism requires ready independent groups and nonconflicting write sets, not merely available agents.

Add only bug-relevant packet context: ROOT CAUSE/confidence/evidence, BROKEN CONTRACT / INVARIANT, REQUIRED CORRECT BEHAVIOR, preserved behavior, and original reproduction/verification. A compact approved fix definition is sufficient for bounded work; exact targets and permissions remain required. Do not send the entire investigation or process library to every executor.

If implementation contradicts the established cause or approved fix assumptions, return BLOCKED with expected vs observed evidence and partial changes; stop dependent tasks. The parent returns to debugging or planning/re-approval as appropriate. Do not silently redesign or stack speculative patches. IMPLEMENTED requires parent integration, not just executor completion.

### 5. Verify the original failure first

Before broad regression checks, ask: does the exact condition that originally failed now behave correctly? Re-run the most faithful available scenario at the same boundary, accounting for environment/input/identity differences and confirming equivalence. Record separately: original scenario reproduced before fix; original scenario now passes; equivalent automated regression test added/executed; runtime check performed; verification unavailable. Existing fixes need not be destructively reverted to manufacture before-fix evidence; report unavailable historical reproduction.

Compilation, unrelated tests, a different path or only a new mocked test do not establish VERIFIED. An equivalent automated test must preserve the original failure-producing boundary. If access/check execution is unavailable, report the precise gap and remain below VERIFIED/COMPLETE.

If the original failure still occurs, mark the cause/fix disproved or incomplete, preserve new evidence, invalidate affected verification/review status and return to `debug-root-cause`. Repeat its confirmation gate before another fix; do not add speculative corrections. Authorization for a failed fix does not automatically approve a redesigned scope.

### 6. Targeted regression checks and review

After original-failure verification, derive nearby negative/boundary and consumer checks from changed contracts, root cause, affected processes, callers, shared state/services, prior regression tests and acceptance criteria. Prefer targeted checks; broader suites run when justified or required by policy. Use an applicable testing skill if available; currently the toolkit has no dedicated testing skill.

Label evidence TEST_CODE_INSPECTED, LOCAL_TEST_EXECUTED, CI_RESULT_OBSERVED, RUNTIME_VERIFIED or NOT_VERIFIED, with targets, commands/results, environment and integrated change identity. Inspection does not imply execution. Respect operation gates.

Invoke IMPLEMENTED `feature-regression-review` over the integrated fix when shared contracts/services/state, persisted data, identity/scoping, transitions, authorization, schema/query semantics, integrations, events/queues, scheduling or multiple processes are affected or at concrete risk. Isolated low-risk corrections normally skip heavyweight review unless policy requires it; record why. Use the skill's scoped verdicts. Required changes/checks or incomplete evidence prevent REGRESSION_REVIEWED/COMPLETE. Review-only returns findings; fixes require authorization and affected verification must be repeated.

### 7. Documentation and completion

Distinguish investigation records from application process knowledge. Create/update an investigation artifact only under project documentation policy and authorized write scope; investigation-only requests remain read-only unless artifact writes are authorized. Record causal evidence, outcome and unresolved checks without secrets.

Use configured process-index/reverse references when available. Invoke `refresh-process-documentation` only if documented application behavior genuinely changed or the existing description is inaccurate. Restoring an existing correctly documented invariant does not require rewriting it. Report new undocumented processes as opportunities rather than automatically creating them. Review-only reports documentation needs without writes.

COMPLETE requires established cause, integrated fix, faithful original-failure success, required targeted regression evidence/review, and handled documentation impact. For a confidence exception, confirm the causal model through resulting evidence before claiming COMPLETE; uncertainty remains explicit otherwise. Passing tests alone does not establish resolution unless they cover the original failure and relevant regression boundaries.

Report: Bug; Root cause; Root-cause confidence; Fix; Skills used; Files/areas changed; Tasks/groups and agents; Original reproduction; Verification; Regression checks; Regression-review result; Documentation updates; Tests/commands not run; Remaining risks/blockers; Final workflow state; Required next action. Scope conclusions to inspected evidence.

## Stop conditions and safety

Return control for ambiguous expected behavior, insufficient reproduction/evidence, unresolved cause, gated runtime/data access, unauthorized scope expansion, false fix assumptions, failed original reproduction after a fix, unresolved instruction conflicts, missing repositories/evidence, or destructive/remote operations needing authorization. Preserve state/evidence and continue only independent authorized work.

Investigation is read-only by default. This workflow grants no commit/push/tag/publish, issue/PR creation or updates, comments/formal review submission, or destructive branch/reset/rebase/stash/clean authorization. Load only active-stage rules and references; no blanket preload of debugging/testing documents or repository history. Project bug workflows specialize diagnostics, incident procedures, required checks and environment/data restrictions.
