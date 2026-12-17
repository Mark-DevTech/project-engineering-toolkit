---
name: feature-regression-review
description: Review a proposed or implemented change for cross-feature regression risks, or evaluate received code review feedback against current source. Do not use for ordinary feature planning, debugging a reported failure or documenting a process.
---

# Feature Regression Review

Identify existing project behavior that a proposed or implemented feature could unintentionally break. Use implementation evidence for code claims and reserve runtime evidence for observed execution.

## Project context

1. Follow [shared project context](references/project-context.md) for each participating repository; load only relevant rules.
2. Follow resolved repository policy for commands, tests, data access, artifacts, and approvals. Preserve existing user changes.
3. Use [verification guidance](references/verification.md) when assessing evidence. For received feedback, follow the decision steps in [review method](references/review-method.md).

## Review workflow

For a request limited to received feedback, use the receiving-feedback steps in [review method](references/review-method.md). A straightforward claim can be assessed directly from the current guard and call path. Activate this skill when the review method adds value, and explain that choice. Expand into cross-feature tracing only for a demonstrated dependency or explicit review scope. Feedback assessment alone does not authorize fixes.

1. **Select mode.** `PROPOSED` reviews an issue, specification, design, or plan before code exists. `IMPLEMENTED` reviews a diff, branch, commit range, or PR. If a request spans both, keep conclusions separated by mode.
2. **Establish the change set.** In `IMPLEMENTED` mode, inspect the authoritative base-to-head change set when available, using merge-base/base-to-head semantics. Read changed hunks and resulting contracts; filenames alone are not impact evidence. If unavailable, state the basis and limitation. In `PROPOSED` mode, extract only explicit planned changes and mark unknown implementation details.
3. **Extract changed contracts before expanding impact.** Identify concrete changed interfaces, shapes, semantics, state, identity/scope, transitions, permissions, events, timing, cache/sync, shared components/services, and configuration, as applicable. Unknown or merely suspected changes do not drive broad searches. Use `references/review-method.md` for the contract inventory and evidence rules.
4. **Retrieve processes first.** Reuse valid evidence and query the configured process index (default `.ai/knowledge/processes/index.json`) using changed paths, symbols and contracts. Read the most relevant sections first, normally 1-3 documents. Inspect a relevant map or use focused legacy discovery when needed. Validate material references against current source and report gaps.
5. **Trace bounded impact.** Classify candidate processes `DIRECT`, `CONTRACT`, `PROPAGATED`, or `SPECULATIVE`. Expand only for demonstrated dependencies, normally no more than two dependency hops; wider tracing needs a justified cross-cutting contract. Speculative items are not findings. Never assume uninspected paths are safe.
6. **Analyze tests and history.** Locate tests for changed contracts and materially affected processes; inspect relevant prior bug investigations/issues/PRs for high-risk or fragile contracts when available. Report separately what test code was inspected, what ran locally, what CI result was observed, what runtime behavior was verified, and what remains unverified. Past bugs inform hypotheses, never prove a current defect.
7. **Report findings and verdict.** Every confirmed regression must show `change → changed contract → consumer/process → existing invariant → regression scenario` with source evidence. If the chain is incomplete, report a risk or verification gap, not a defect. Use the verdicts and compact report shape in `references/review-method.md`. Do not implement fixes or update process documentation unless separately requested.

## Review principles

- Keep the review generic. Project-specific rules belong in the project profile, guardrails, workflows, and process documentation.
- Keep source inspection targeted to changed contracts and demonstrated dependencies. A clean result is bounded to the inspected scope.

## Stop conditions

- If the change boundary or expected behavior is materially ambiguous, ask for the missing proposal/acceptance criteria while continuing any independent context discovery.
- If a required repository command or data access is approval-gated, follow that gate; do not bypass it.
- If key code or process evidence is unavailable, mark the review incomplete and name the exact missing evidence.
