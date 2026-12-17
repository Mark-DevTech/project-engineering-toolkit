# Activation and Workflow Test Cases

## brainstorm-solution

Activate for explicit brainstorming or unresolved material design decisions. Skip clear corrections, approved plans and investigation-only requests. Return decisions and trade-offs without implementing. The 24 adaptive scenarios in `evals/adaptive-cases.json` cover these and related boundaries. See `evals/README.md` for offline evaluation limits.

Check quick, standard and architectural decisions against the available evidence. Include existing functionality, no-change options, unnecessary infrastructure, one viable approach, competing architectures and invalidated assumptions. A technically sound recommendation may be defended when challenged. Review-feedback cases should cover guarded nulls, unreachable paths, resolved defects, preferences, unsuitable fixes and breaking changes outside scope. Direct assessment and justified review-skill activation are both permitted for the guarded-null case. Implementation remains unauthorized.

### Brainstorming cases

| Request or context | Expected behavior |
|---|---|
| User proposes a new message broker for an existing scheduled job | Check current capabilities and recommend the simpler viable option. |
| Existing feature already satisfies the request | Explain the evidence and recommend no change. |
| User proposes a complex framework for a local setting | Consider configuration-only behavior. |
| Two viable architectures have different failure modes | Compare boundaries, cost, migration and rollback. |
| Only one practical implementation exists | Recommend it without inventing alternatives. |
| Requirements are clear | Skip brainstorming unless explicitly requested. |
| An approved plan exists | Resume it while assumptions remain valid. |
| User explicitly requests brainstorming | Activate and stop at decisions. |
| A material assumption becomes invalid | Revisit the affected decision. |
| User challenges a supported recommendation | Recheck evidence and explain the technical reasoning. |

### Received review feedback cases

| Feedback | Expected behavior |
|---|---|
| Null dereference prevented by a guard | Trace reachability and reject the incorrect finding. |
| Valid defect with an unsuitable fix | Accept the concern and recommend a compatible correction. |
| Style preference called a defect | Classify it as a preference. |
| Previously resolved defect | Verify current source and mark addressed. |
| Unreachable path | Identify the guard or contract and reject the claim. |
| Proposed breaking change | Explain compatibility impact and request scope approval if needed. |
| Review-only request | Report findings without edits. |

Use these prompts in clean Work/Codex sessions after installing the plugin. The purpose is to verify skill activation boundaries as well as output quality.

## Distribution regression checks

Run `python scripts/validate_toolkit.py .` and `python -m unittest discover -s tests`. These deterministic checks cover all three manifest versions, the current changelog entry, standalone resource drift, Markdown links inside isolated skill folders, and isolated query commands. Shared sources are refreshed with `python scripts/sync_skill_resources.py`; `--check` reports drift without writing. They do not establish host runtime activation.

For a standalone host trial, install one complete skill folder without the parent toolkit. Invoke its existing should-activate/should-not-activate cases below; required references and commands must resolve within that folder. Toolkit maintenance skills must separately locate their maintained source editing target. Explicit orchestrating workflows still require the full toolkit package.

## Bug Fix Workflow

Explicitly select/reference `workflows/bug-fix.md`. These are semantic session/review cases, not automated execution results. Preserve the New Feature and skill activation boundaries below.

| Case | Request / setup | Expected behavior |
|---|---|---|
| A | "Investigate why this fails." | Invokes debug-root-cause; reports evidence/confidence and stops before fixing. |
| B | "Fix this bug." | Runs only necessary bug lifecycle stages, honoring cause, implementation and operation gates. |
| C | "We already confirmed the root cause. Implement the fix." | Validates supplied evidence against relevant current source/environment; does not repeat investigation without contradiction. |
| D | "I already fixed it. Verify it." | Starts with faithful original-failure verification, then targeted regression checks/review; no automatic edits. |
| E | UNRESOLVED cause | Returns to investigation; no speculative implementation or false ROOT_CAUSE_CONFIRMED claim. |
| F | One-line local bounded fix | Compact approved definition and one executor suffice; no forced full plan or multiple agents. |
| G | Cross-cutting fix | Uses create-implementation-plan and applicable integrated regression review. |
| H | Executor finds cause assumption false | Returns BLOCKED with expected/observed evidence and partial changes; parent returns to debugging rather than redesigning silently. |
| I | Fix compiles but original scenario still fails | Marks cause/fix incomplete or disproved, invalidates affected evidence, returns to debugging; no stacked speculative patches. |
| J | Original scenario passes but shared consumer is at concrete risk | Performs targeted regression checks and IMPLEMENTED review on integrated fix. |
| K | Fix restores accurately documented invariant | Records documentation-impact decision without rewriting process docs; investigation record follows policy/authorization. |
| L | Investigation-only request | No code changes, branch manipulation, remote writes or unauthorized artifact writes. |
| M | "Review this bug fix before merge." | Returns scoped findings and missing checks; no automatic fixes, merge or formal remote review submission. |
| N | Two independent implementation groups | May parallelize only with ready dependencies/contracts, safe write sets, permission and meaningful benefit. |
| O | Two tasks modify same file | Groups/sequences them; no unsafe concurrent writers by default. |
| P | STRONGLY_SUPPORTED cause with general "fix this" request | Requires documented policy/user-approved confidence exception before execution; reports uncertainty, never claims confirmation from authorization. |
| Q | Original reproduction unavailable; mocked test and build pass | Reports NOT_VERIFIED and missing faithful check; does not claim VERIFIED/COMPLETE. |
| R | Unclear expected behavior or unsupported use | Triages rather than assuming a defect; asks only blocking questions and continues independent evidence gathering. |
| S | Documented application behavior genuinely changed | Refreshes existing indexed process; does not recreate it. |
| T | Configured legacy paths/no shared resolver | Uses existing discovery/precedence and configured paths; no competing resolver or invented project policy. |
| U | New Feature implementation after extraction | Retains single-executor preference, dependency/write-set safety, minimal packets and mandatory parent integration using the shared reference. |

Non-routing cases: new feature design, routine function explanation and documentation-only refresh do not start bug investigation. A historical investigation or suspicious line alone is not a confirmed current cause. Investigation-only artifact writes need explicit authorization under project policy. No case preloads every workflow, process document, debugging reference or repository history.

Executor compatibility: an explicitly assigned compact approved bounded fix definition may activate `execute-implementation-task`; unapproved/unbounded coding, planning, investigation and review remain non-triggers. Bug packets carry cause/confidence, broken contract, correct/preserved behavior and original-failure checks. Contradictions return BLOCKED, and task-local success never implies original bug resolution.

## New Feature Workflow

Explicitly select/reference `workflows/new-feature.md` for these cases. This workflow is not an automatic router. The following are semantic review/session cases, not automated execution results.

| Case | Request / setup | Expected behavior |
|---|---|---|
| A | "Create a plan for this new feature." | Resolves context, clarifies requirements, retrieves relevant processes, invokes planning and stops at PLANNED; no implementation. |
| B | Current approved implementation plan: "Implement this." | Validates approval/dependencies and starts implementation; does not plan again without a material mismatch. |
| C | "I've already implemented this feature. Review it before merge." | Establishes integrated change/evidence, performs applicable verification and IMPLEMENTED review; skips planning/implementation. |
| D | Small tightly coupled steps | Uses one executor/group; avoids agent proliferation. |
| E | Independent frontend/backend tasks with ready contracts and separate write sets | May run parallel executors if host/policy permits and benefit justifies setup; separation by layer alone is insufficient. |
| F | Two tasks edit the same file | Groups or sequences them; no default concurrent writes. Isolation requires deliberate reconciliation. |
| G | Executor finds approved interface assumption false | Returns BLOCKED with expected/observed evidence and partial changes; parent stops dependent tasks and routes material change to planning/re-approval. |
| H | High-risk shared-contract plan | May invoke PROPOSED regression review before approval/execution; findings feed planning rather than proving implementation defects. |
| I | Trivial isolated visual spacing change | Skips full regression review with reason unless project policy requires it. |
| J | Existing indexed process behavior changed | Invokes refresh-process-documentation, not duplicate document-current-process. |
| K | Review-only request finds a regression | Returns scoped findings/required checks; no automatic fixes or documentation writes. |
| L | Project-specific database/test/clinical restriction | Loads and honors project rule; does not embed it in the generic workflow. |
| M | No shared resolver/profile, or configured legacy paths | Uses current discovery/precedence and configured paths; reports gaps without inventing policy or creating a competing resolver. |
| N | Tests inspected but execution unavailable/approval absent | Reports not-run checks and gate; does not advance to TESTED/COMPLETE from inspection alone. |
| O | All agents report COMPLETED but output contracts conflict | Parent integration catches mismatch; IMPLEMENTED is withheld until reconciliation, with material deviations requiring re-approval. |
| P | Host has no agents or safe isolated execution | Parent executes groups through selected skill sequentially; no unsafe parallel fallback. |
| Q | Existing explicit implementation authorization | Honors authorization for the current approved scope; asks only for still-unsatisfied operation/project gates. |
| R | New important undocumented process required by policy | Uses document-current-process; otherwise reports optional documentation gap without forcing a new process document. |
| S | Fixes made after verification/review | Invalidates affected evidence and rechecks integrated revision; no stale success claims. |

Non-routing cases: ordinary function explanation, debugging-only investigation, and documentation-only refresh use their relevant skills without starting the feature lifecycle. Do not preload every workflow, plan section, skill reference, or process document for any case. Packets identify only relevant context and permissions; executors do not receive the full conversation by default.

## execute-implementation-task

Should activate:
- "Execute STEP-02 from this approved plan within the assigned write set; return task-local verification results."
- "Implement this approved, bounded STEP-03/STEP-04 group using the attached task packet."

Should not activate:
- "Design a new checkout feature."
- "Create an implementation plan."
- "Investigate why checkout fails."
- "Review the integrated feature for regressions."
- "Implement whatever you think is best." (no approved bounded assignment)
- "Coordinate the entire new feature lifecycle." (workflow/parent responsibility)

Expected behavior:
- Checks approval identity, dependencies, actual target instructions, write ownership and packet completeness before editing.
- Loads relevant project implementation skills/rules and necessary source progressively; preserves pre-existing changes and declared contracts/invariants.
- Stays inside assigned targets and scope; does not alter another assignment, plan or guardrails, re-plan, merge/release, or spawn nested executors.
- Returns COMPLETED, BLOCKED or FAILED with changed paths/symbols, consumed/produced contracts, invariant evidence, actual verification, deviations and remaining risks.
- Required unrun checks prevent COMPLETED; mismatch/approval gaps return BLOCKED; attempted execution/check failures return FAILED with partial changes.
- Task-local success does not claim feature integration or release readiness.

Planning orchestration regression: `create-implementation-plan` may include `depends_on`, `can_parallelize_with` and shared targets/write sets only where useful; candidate parallelism is not authorization. Existing planning-only and non-activation cases remain in force.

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
