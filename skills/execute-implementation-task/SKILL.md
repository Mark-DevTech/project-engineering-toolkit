---
name: execute-implementation-task
description: Execute an explicitly assigned bounded implementation task or task group from an approved implementation plan. Do not use for feature design, creating plans, debugging-only investigations, regression review, unapproved coding requests, or coordinating an entire feature lifecycle.
---

# Execute Implementation Task

Own execution of one assigned task/group, with task-local verification and a structured result. The parent owns graph scheduling, cross-task decisions and integration. Follow [implementation task handoff](../../docs/IMPLEMENTATION-TASK-CONTRACT.md); do not load the entire plan/library by default.

For small bounded work, the approved plan may be a compact task definition containing targets, contracts/invariants, permitted scope, verification and stop conditions. This does not authorize unapproved or unbounded coding. For bug tasks, validate supplied cause assumptions and original-failure checks; contradictions return BLOCKED to the parent for investigation.

## Context and readiness

Use the shared toolkit context resolver when available. Until then, preserve the project discovery and precedence in [README](../../README.md#project-resolution-precedence): applicable host instructions, repository/override/nested instructions, `.ai/project.json` configured paths, guardrails, applicable workflows, documentation policy and this skill's overrides. Honor each participating repository's permissions; do not invent policy or scaffold a missing profile. Use the packet's resolved context as a starting point and verify applicable target instructions and operation gates locally.

Before editing, confirm the assigned plan revision/scope is approved, dependencies are ready, targets/write ownership are clear, and required consumed contracts exist. Confirm the actual workspace/branch and preserve pre-existing changes. If the packet lacks required information, return BLOCKED with the exact gap. Load applicable project implementation skills for assigned technology/responsibility; generic execution rules do not replace them.

## Execution

1. Inspect only assigned plan sections, relevant validated process references, targets and necessary dependencies. Compare actual interfaces/behavior to plan assumptions before edits.
2. Perform assigned actions in dependency order within the declared write set. Preserve consumed/produced contracts, invariants, architecture and out-of-scope behavior. Make focused changes; do not alter another executor's work, approved plan, project guardrails or assignment.
3. Follow project command/test/data approval gates. Authorization to implement does not automatically authorize restricted operations. Do not commit, push, tag, release, merge, or spawn subagents as part of this assignment; return such needs to the parent.
4. Perform assigned task-local verification from TEST-* and project rules. Distinguish inspected test code, actual execution, static checks, observed CI and runtime evidence. Report exact command/results and checks not run; never substitute inspection for required execution.
5. Inspect the task diff for scope, contract and invariant conformance. Return the structured result from the handoff contract with partial changes and evidence. Leave integration and feature-level verification to the parent.

## Stop conditions

Return BLOCKED immediately when a material approved-plan assumption differs from source, a prerequisite/source is unavailable, scope must expand, instructions conflict, write ownership conflicts, or a required operation lacks authorization. State expected vs observed behavior with paths/symbols and the required parent decision. Do not silently re-plan, redesign, decide another task unnecessary, or fix unrelated failures. Return FAILED for execution/verification failure, including exact evidence and partial changes. COMPLETED requires all assigned work and mandatory task-local checks to be satisfied.
