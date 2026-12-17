---
name: create-implementation-plan
description: Create a repository-grounded implementation plan when the user explicitly requests a plan, implementation specification, executor plan, or change plan for an existing issue, feature, bug, refactor, migration, or integration. Do not use for ordinary coding, brainstorming, debugging-only investigations, or immediate implementation.
---

# Create Implementation Plan

Produce a plan another coding model or engineer can execute without re-planning architecture, guessing paths, silently expanding scope, or bypassing repository rules.

## Operating mode

- Work in planning-only mode until the user explicitly authorizes implementation.
- Prefer non-mutating repository discovery.
- Follow project guardrails for commands, database access, tests, builds, generated files, documentation, branches, and approvals.
- Preserve uncommitted work.
- Repository evidence is the source of truth. Never invent paths, symbols, commands, schemas, conventions, or capabilities.
- A plan is not implementation approval.


## Project context

Follow [shared project context](references/project-context.md) before substantial work. Load only current-stage rules and relevant skill overrides.

## Process retrieval

Follow [shared process retrieval](references/process-retrieval.md). Reuse validated evidence; scan only unresolved boundaries.

## Execute the skill

1. Normalize the request and confirm planning-only scope.
2. Resolve shared context and retrieve relevant process evidence.
3. Load [planning method](references/plan-method.md). Use a concise plan for bounded work and detailed STEP-* / TEST-* contracts for material cross-cutting work. Reuse established design decisions. Consult [verification guidance](references/verification.md) when selecting checks.
4. Check requirement-to-step-to-verification coverage and material unresolved decisions.
5. Follow project documentation policy for plan artifacts. Use chat for concise plans when no file is required. For formal plans, the fallback is `docs/ai/plans/YYYY-MM-DD-<task-name>.md` when writes are authorized. Present readiness, approval status and limits; stop unless implementation is authorized.

A plan is not implementation approval. Optional dependency/write-set fields support scheduling without imposing a new schema. Never run approval-gated commands merely to write a plan.
