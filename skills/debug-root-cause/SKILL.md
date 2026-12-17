---
name: debug-root-cause
description: Investigate a reported software bug, regression, test failure, unexpected behavior, performance failure, build failure, or integration issue to establish the root cause before proposing or implementing a fix. Do not use for general feature planning or routine code review.
---

# Debug Root Cause

Core rule: **no fix without root-cause investigation first**.

Keep symptoms, mechanisms, hypotheses, and confirmed causes separate. A suspicious code path, exception, or passing unit test is not by itself proof of root cause.


## Project context

Follow [shared project context](references/project-context.md) before substantial work. Load only current-stage rules and relevant skill overrides.

## Process retrieval

Follow [shared process retrieval](references/process-retrieval.md). Reuse validated evidence; scan only unresolved boundaries.

## Execute the skill

1. Frame expected/actual behavior, environment and the original failure boundary.
2. Resolve shared context; retrieve relevant processes and prior investigations.
3. Load [investigation method](references/investigation-method.md) for causal hypotheses and confirmation criteria. Use [verification guidance](references/verification.md) for proportional checks.
4. Report evidence, first failing boundary, cause/confidence, alternatives, proposed fix direction and original-failure verification.
5. Investigation is read-only by default. Implement only when authorized and required approval gates are satisfied; workflow callers may delegate implementation to `execute-implementation-task`.

No fix without root-cause evidence. Suspicious code or mocked success is not confirmation. If a fix fails the original reproduction, stop, mark the cause/fix incomplete or disproved, and return to investigation rather than stacking speculative patches.
