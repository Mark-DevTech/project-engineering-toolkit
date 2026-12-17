# Implementation Task Handoff

Pass relevant decisions and evidence by accessible reference. Include scope, approval status and unresolved assumptions. Avoid copying the entire conversation or requiring a persistent handoff for routine work.

Used by [shared implementation orchestration](IMPLEMENTATION-ORCHESTRATION.md), [New Feature Workflow](../workflows/new-feature.md), [Bug Fix Workflow](../workflows/bug-fix.md) and `execute-implementation-task`. This is a compact handoff contract, not a new plan/profile schema or a persisted task runner. Store artifacts only where project documentation policy calls for them.

## Parent task packet

Include values or precise references to the relevant plan sections; load additional context progressively.

```text
TASK ID / GROUP: assigned STEP-* entries and approved plan identity/revision
GOAL: required result and relevant requirement IDs
SELECTED SKILL: execute-implementation-task; applicable project skill(s)
AUTHORIZATION: evidence of current plan approval and operation permissions
DEPENDENCIES: depends_on; satisfied results; can_parallelize_with if useful
ALLOWED SCOPE: repository/workspace and permitted changes
EXACT TARGETS: paths/symbols; expected write set/shared_targets
INPUT / CONSUMED CONTRACTS: interfaces and relevant completed outputs
OUTPUT / PRODUCED CONTRACTS: interfaces and expected result
INVARIANTS: behavior that must remain unchanged
OUT OF SCOPE: explicit exclusions
VERIFICATION: assigned TEST-* cases, valid commands, gates and expected results
STOP CONDITIONS: material mismatch, missing dependency/evidence, approval gate
RELEVANT PROJECT GUARDRAILS: effective rules/provenance and instruction paths
RELEVANT PROCESS DOCUMENTATION: only validated applicable references and gaps
```

Omit irrelevant optional fields. A reference must be accessible in the executor's workspace. Do not pass secrets or unrelated conversation/documentation. The parent confirms dependency readiness and write ownership before dispatch; parallel hints alone do not grant safety. Executors may read necessary dependencies but must not edit outside the assigned write set. Necessary write-set expansion returns to the parent.

For bounded work, TASK ID may reference a compact approved task definition instead of a full STEP-* plan. For bug fixes, add ROOT CAUSE (confidence, evidence and validity), BROKEN CONTRACT / INVARIANT, REQUIRED CORRECT BEHAVIOR and original-failure reproduction/checks. Preserve relevant unchanged behavior in INVARIANTS. A material contradiction of the cause returns BLOCKED to the parent for investigation; passing task-local checks does not establish that the original bug is resolved.

## Executor result

```text
Task: group / STEP-* IDs; plan revision and workspace/change identity
Status: COMPLETED | BLOCKED | FAILED
Changed: paths/symbols and purpose
Contracts: consumed / produced
Invariants preserved: evidence and any unverified invariants
Verification performed:
  Test code inspected:
  Tests executed: exact command, working directory, result
  Static checks:
  CI observed: run/change identity
  Runtime checks:
  Not run: checks and reasons
Deviations from approved plan: none / details
Remaining risks:
Blocker or failure: expected vs observed, violated assumption, evidence,
  partial changes, required parent decision
```

COMPLETED means the assigned scope and required task-local verification are satisfied; it does not mean feature integration or release is complete. BLOCKED identifies a missing prerequisite, approval, or material plan mismatch. FAILED records attempted execution/check failure. Preserve partial changes and report them; do not erase others' work or claim completion when required checks remain unavailable.
