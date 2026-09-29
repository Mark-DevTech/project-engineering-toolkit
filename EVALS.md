# Activation and Workflow Test Cases

Use these prompts in clean Work/Codex sessions after installing the plugin. The purpose is to verify skill activation boundaries as well as output quality.

## feature-regression-review

Should activate:
- "Review this feature plan for regressions to existing checkout and refund flows."
- "Assess whether this API change could break other processes that consume the same data."
- "Review the implementation diff for cross-feature regressions before merge."
- "Review this PR against its target branch and identify downstream contract risks."

Should not activate:
- "Create an implementation plan for this feature." (unless cross-feature regression review is requested)
- "The new checkout flow is failing; find the root cause."
- "Document how the current refund process works."

Expected behavior:
- Selects PROPOSED or IMPLEMENTED mode and treats proposed-mode concerns as risks/requirements/checks unless implementation evidence supports a defect claim.
- In implemented PR/branch reviews, uses the authoritative base-to-head change set when available and reads changed hunks to extract concrete contracts before blast-radius discovery.
- Queries the configured process index with changed-contract terms, reads a small relevant set first, and validates material references against source.
- Classifies impacts DIRECT, CONTRACT, PROPAGATED, or SPECULATIVE; excludes speculative candidates from findings and normally limits propagation to two evidenced hops.
- Requires a complete change-to-contract-to-consumer-to-invariant-to-scenario chain for confirmed regression findings.
- Separates test code inspected, local execution, CI observed, runtime behavior verified, and missing verification.
- Uses prior bug records as hypotheses only; reports severity, confidence/evidence, and one of the four scoped verdicts.
- Uses a shared project-context resolver if available; until then follows current profile/instruction handling. Does not implement fixes or rewrite process documentation.
- Continues targeted source discovery when process documentation is missing and reports that gap.

## create-implementation-plan

Should activate:
- "Create an implementation plan for issue #332. Do not change code."
- "Plan how to migrate this endpoint without breaking existing consumers."

Should not activate:
- "Implement the fix now."
- "Why is this API returning 500? Investigate the root cause."
- "What does this function do?"

Expected behavior:
- Resolves the project profile.
- Loads only applicable workflows.
- Checks the process index before broad repository discovery.
- Produces exact paths/symbols, requirements, steps, tests, commands, risks, and approval/deviation gates.
- Does not implement the change.

## debug-root-cause

Should activate:
- "Investigate why saving orders became slow in staging."
- "Find the root cause of this failing integration test."
- "This prop is arriving as the wrong type. Debug it."

Should not activate:
- "Add a new endpoint for order history."
- "Review this PR for style issues."

Expected behavior:
- Retrieves related documented processes before broad scanning.
- Separates observed evidence, hypotheses, and confirmed cause.
- Uses faithful boundary evidence.
- Does not propose a code fix before root-cause investigation.

## find-project-process

Should activate:
- "Which documented process handles ER-to-admission transitions?"
- "Find the workflow related to this route and table."

Should not activate:
- "Fix the ER-to-admission bug."

Expected behavior:
- Searches the process index and reads the smallest relevant document set.

## document-current-process

Should activate:
- "Document the current diet-order creation process for future AI sessions."
- "Map and catalog how this scheduled reconciliation flow currently works."

Should not activate:
- "I found a bug in diet-order creation."
- "Read the existing process docs before planning this change."

Expected behavior:
- Checks for an existing process entry first.
- Documents factual current behavior only.
- Uses path + symbol references.
- Creates metadata suitable for deterministic indexing.

## refresh-process-documentation

Should activate:
- "Refresh the Diet History process documentation against the current branch."

Expected behavior:
- Starts from existing metadata/docs.
- Targets changed or unresolved source surfaces.
- Does not re-document the entire feature unless topology changed.

## initialize-project-profile

Should activate:
- "Set this repository up to use my Project Engineering Toolkit."

Should not activate:
- Ordinary project work in a repository that lacks `.ai/project.json`.

Expected behavior:
- Proposes a profile from evidence.
- Does not invent organizational guardrails.
- Does not write files without required approval.

## validate-project-profile

Should activate:
- "Validate the .ai profile and process index."

Expected behavior:
- Performs structural checks only.
- Does not claim structural validation proves semantic correctness.

## add-toolkit-skill

Should activate:
- "Add a regression-impact-review skill to my Project Engineering Toolkit."
- "Create a new toolkit skill for architecture reviews."

Should not activate:
- "Add a validation workflow to this application."
- "Create a project-specific database workflow under `.ai/workflows/`."
- "Add a skill to a different plugin."

Expected behavior:
- Resolves the maintained toolkit source before editing.
- Checks existing skills for overlap before creating a new directory.
- Defines narrow activation and non-activation boundaries.
- Adds should-activate and should-not-activate eval cases.
- Updates README, CHANGELOG, and synchronized manifest versions.
- Does not publish, commit, push, or update an installed copy unless explicitly requested.

## update-toolkit-skill

Should activate:
- "Update the debug-root-cause skill so hypotheses are explicitly recorded."
- "Change the activation rules of create-implementation-plan in the toolkit."

Should not activate:
- "Update `.ai/workflows/bug.md` for this project."
- "Fix a bug in the application."
- "Update another plugin's skill."

Expected behavior:
- Requires an unambiguous existing toolkit skill.
- Reads the complete target skill surface and searches cross-toolkit references.
- Preserves non-requested workflow and should-not-activate behavior.
- Handles schema/contract compatibility when relevant.
- Updates evals, changelog, documentation, and manifest versions proportionally.

## remove-toolkit-skill

Should activate:
- "Remove find-project-process from my Project Engineering Toolkit."
- "Retire the old toolkit skill named legacy-review."

Should not activate:
- "Which toolkit skills do you think I should remove?"
- "Disable the debugger only for this project."
- "Delete this application's feature."

Expected behavior:
- Requires the user to explicitly identify the skill to remove.
- Scans dependencies and exact references before deletion.
- Stops when another skill depends on the target and no replacement/break decision exists.
- Removes obsolete README/EVAL entries and updates migration notes when needed.
- Updates version metadata and validates that no unintended live references remain.
