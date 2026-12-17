# Shared Implementation Orchestration

Default to one executor. Reuse relevant context and verification evidence across groups while their scope and assumptions remain valid. Delegate only when the host and project permit it, independent work has meaningful benefit, and the parent can integrate the results.

Used by [New Feature Workflow](../workflows/new-feature.md) and [Bug Fix Workflow](../workflows/bug-fix.md). Enter only with an approved, ready plan or compact bounded task definition and satisfied project operation gates. This reference owns shared parent scheduling and integration rules; `execute-implementation-task` owns task execution. It introduces no task runner or plan schema.

## Parent ownership and grouping

The parent owns approved scope interpretation, task graph, grouping, dependency ordering, skill selection, assignment, cross-task decisions, integration, and final implementation verification. Derive groups from STEP-* dependencies, consumed/produced contracts, exact targets and expected write sets. Group tightly coupled steps into the smallest independently implementable and reviewable unit; do not create one agent per STEP automatically.

Prefer one executor for small/coupled work, shared files, or setup costs greater than parallel benefit. Multiple executors are useful only for materially independent groups with clear contracts and meaningful benefit. Separate layers/repositories alone do not establish independence.

Parallel safety requires all three: dependencies satisfied, write sets nonconflicting, and no consumption of unfinished output. Do not run overlapping writers concurrently without a deliberate conflict-management mechanism. Use permitted isolated workspaces when beneficial; isolation still requires deliberate integration/reconciliation. Otherwise execute sequentially. If agents are unavailable, the parent executes bounded groups through the selected execution skill.

## Dispatch and results

Use the [implementation task handoff contract](IMPLEMENTATION-TASK-CONTRACT.md) for minimal packets and structured results. Select `execute-implementation-task` for every group and load applicable project implementation skills where available. Pass only relevant plan sections, rules, permissions and validated process references, not the full conversation, plan or library. Executors must not expand scope, re-plan, change other assignments/guardrails, refactor unrelated work, merge/release or spawn nested agents.

For BLOCKED/FAILED results, stop dependent groups, collect evidence and return control to the parent. Material plan mismatches require reconsideration and re-approval; do not silently redesign. Follow the calling workflow's evidence gate: bug root-cause contradictions return to investigation, not merely another implementation attempt. Preserve partial changes and unrelated user work.

## Parent integration gate

Inspect the integrated diff and reconcile task outputs. Check produced/consumed contract alignment, conflicting/unexpected edits, scope, end-to-end data/control flow, plan conformance and coverage of every required step. All executor results marked COMPLETED alone do not establish IMPLEMENTED. Feature-level verification follows integration, and evidence must identify the integrated revision. Later fixes invalidate affected verification/review evidence until rechecked.
