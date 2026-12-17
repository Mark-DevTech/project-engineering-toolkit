---
name: brainstorm-solution
description: Explore a solution when the user requests brainstorming or material requirements or architecture decisions remain unresolved. Skip clear changes, approved plans, isolated debugging and code exploration unless brainstorming is explicitly requested.
---

# Brainstorm Solution

Resolve material decisions before planning. An explicit brainstorming request may stop at recommendations.

1. Follow [project context](references/project-context.md). Retrieve relevant process documentation and inspect the existing architecture and conventions. Ask only questions that repository evidence cannot resolve.
2. Define the outcome, constraints, assumptions and unknowns. Reuse an existing pattern when it fits.
3. Compare materially different viable approaches when needed. Consider simplicity, compatibility, security, data integrity, user experience, performance, testing and rollback as relevant. Do not invent alternatives to meet a quota.
4. Recommend an approach with trade-offs and risks. Batch related blocking questions where possible and resolve decisions that materially affect implementation.
5. Pass decisions, relevant evidence and remaining uncertainties to planning when requested. Continue only within the user's scope and applicable approval gates.

Use a concise response by default. Create a design document only when requested or required by project policy and authorized. Do not commit or implement during brainstorming.

## Choose depth

For a quick decision, inspect the relevant evidence and recommend a direction with its meaningful trade-off. For standard brainstorming, establish objectives, compare viable approaches and resolve material unknowns. For architectural decisions, also examine system boundaries, failure modes, migration, compatibility and rollback. Choose depth during ordinary reasoning.

Evaluate the underlying problem independently. Consider existing functionality, configuration-only changes and no change where appropriate. Compare options against correctness, simplicity, maintainability, business needs, security, data integrity, operational cost, performance, regression risk, testing effort and reversibility as relevant. Challenge unsupported assumptions respectfully with evidence. Reopen an approved decision only when material new evidence invalidates it.
