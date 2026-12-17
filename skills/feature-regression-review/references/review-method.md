# Feature Regression Review Method

## Receiving feedback

Understand the concern and check it against current source. Reproduce or substantiate material findings where practical. Separate correctness issues from preferences, evaluate the proposed remedy independently and explain disagreements with technical evidence. Review-only scope permits findings. Apply fixes only with authorization, and return material scope changes for a decision.

1. Identify the concern, affected code and reachable execution path.
2. Check guards, validation and contracts. Reproduce material findings when practical and authorized.
3. Assess the proposed correction for compatibility and regression risk. Consider a smaller correction when appropriate.
4. Classify the feedback as a confirmed defect, valid concern with a different remedy, already addressed, incorrect, preference, insufficient evidence or outside approved scope. State the evidence and scope decision.
5. Implement only authorized corrections. Handle routine disagreement directly without extra reviewers.

Use these rules to keep cross-feature claims causal, scoped, and verifiable. Apply only relevant contract categories; this is not a requirement to inspect every category in every review.

## Changed-contract inventory

Extract concrete changes from the proposal or changed hunks before searching for downstream impact. Record contract, old/current behavior, proposed/new behavior, evidence source, and unknowns. Relevant categories include:

- API request/response shapes, routes, function signatures, shared types, and serialization.
- Database/query semantics, persisted state, identity or scoping keys, and status/state transitions.
- Authorization and role/permission boundaries.
- Events, queues, webhooks, integrations, scheduler and time behavior.
- Cache keys/invalidation, offline queues, synchronization, and conflict behavior.
- Shared services, helpers, components, and runtime/configuration contracts.

Only concrete changed contracts drive blast-radius discovery. In `PROPOSED` mode, distinguish specified changes from design questions and implementation unknowns. In `IMPLEMENTED` mode, derive contracts from changed hunks and validate resulting behavior against surrounding code. For branch/PR work, prefer the authoritative target/base-to-head diff, based on the merge base where appropriate; state the comparison used if authoritative refs are unavailable.

## Process retrieval and impact classes

Query the configured process index with changed paths/symbols and contract terms, then routes, tables, states, roles, domains, and relevant feature terms. Start with the highest-confidence process matches, normally 1-3. Treat process documents as navigation and validate material paths, symbols, and invariants against current source. Expand related-process links only to resolve a demonstrated dependency or concrete uncertainty.

Classify each candidate process:

- `DIRECT`: the process/feature itself is modified.
- `CONTRACT`: it directly consumes a changed contract.
- `PROPAGATED`: impact reaches it through a demonstrated downstream dependency; state the dependency chain.
- `SPECULATIVE`: it seems related, but no concrete dependency is established. Do not report it as a regression finding or use it to justify broad scans.

Default to at most two dependency hops from a changed contract. Go wider only when the contract is genuinely cross-cutting and each additional hop is evidenced. Stop expanding when the dependency is unproven.

## Finding proof and evidence terms

A confirmed regression requires this chain:

`change → changed contract → consumer/process → existing invariant → regression scenario`

Support each link with precise implementation evidence (`path::symbol` or changed hunk), relevant process documentation, and test/runtime evidence where available. State the affected process and impact severity (`Critical`, `High`, `Medium`, or `Low`) based on concrete consequence. State confidence/evidence state (`Confirmed`, `Strongly supported`, or `Unresolved`) and why. Do not estimate probability unless credible project-specific data supports it.

Use evidence terms accurately:

- **Implementation evidence**: source code, configuration, schema, and static data/control-flow analysis.
- **Test code inspected**: a test exists and its assertions/setup were read; this does not mean it ran.
- **Test executed locally**: the exact command/target ran in the current environment; report result and relevant limitations.
- **CI result observed**: an actual CI run/result was inspected, with run or commit identity when available.
- **Runtime behavior verified**: behavior was observed during execution, such as reproduction, logs, or actual values at a boundary.
- **Verification missing**: name the test, CI, runtime observation, or evidence needed but unavailable.

Never describe source code as runtime evidence or imply execution from test inspection. If the proof chain is incomplete, report an unresolved risk or verification gap, not a confirmed regression. `PROPOSED` findings normally describe regression risks, compatibility requirements, or required checks because code evidence for a defect does not yet exist.

## Tests and prior regressions

Search for tests covering the changed contract and materially affected processes, including relevant integration/contract tests when they cross the changed boundary. Inspect prior bug investigations, issues, PRs, or regression tests when the contract is high-risk, historically fragile, or unresolved and those records are available. Use prior failures to formulate hypotheses, invariants, and targeted scenarios; independently verify every claim about the current change.

Report test coverage in separate buckets:

- Test code inspected: targets and what behavior they assert.
- Executed locally: exact target/command and outcome, or `Not run` with reason.
- CI observed: run/commit and outcome, or `Not observed`.
- Runtime behavior verified: observed scenario/boundary, or `Not verified`.
- Missing verification: specific evidence still needed.

## Verdicts

Choose one:

- `CHANGES_REQUIRED` — a confirmed material incompatibility or regression has a complete causal proof chain.
- `REGRESSION_CHECK_REQUIRED` — a real high-impact dependency exists, but evidence or verification is insufficient to clear it. State the exact check required.
- `NO_MATERIAL_REGRESSION_FOUND` — no material regression was found within the explicitly inspected scope and evidence limits.
- `REVIEW_INCOMPLETE` — key evidence needed for a meaningful review is unavailable. Name the blocker and narrow what can still be concluded.

Do not use broad `PASS` wording or imply whole-application safety.

## Compact report format

1. **Mode and change set**: `PROPOSED` or `IMPLEMENTED`; proposal basis or exact base/head comparison.
2. **Verdict**: one required verdict and a one-sentence rationale.
3. **Changed contracts**: only concrete contracts that drove review; list material unknowns separately.
4. **Impact scope**: process, impact class, dependency path (for `PROPAGATED`), and inspected source boundaries.
5. **Findings**: severity, confidence/evidence state, affected process, trigger, causal mechanism/proof chain, and required verification. Do not list `SPECULATIVE` candidates as findings.
6. **Verification**: separate test code inspected, local execution, CI observed, runtime verified, and missing checks.
7. **Limits**: stale/missing process docs, unavailable refs/evidence, uninspected paths, and any justified expansion beyond two hops.
