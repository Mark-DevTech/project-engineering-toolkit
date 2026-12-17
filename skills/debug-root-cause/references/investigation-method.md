# Root-Cause Investigation Method

Load when performing this skill; project context and retrieval are shared references.

For a clear local failure, record only the evidence needed to establish the cause. Use explicit hypothesis records when multiple explanations remain plausible. Reuse current reproduction evidence and avoid repeating checks without a changed assumption.

## Workflow

### 1. Frame the report

Identify the affected user/system behavior, expected behavior, actual behavior, reproducibility, environment, impact, and known recent changes. Ask only questions that unblock the next discriminating check.

### 2. Establish the execution path

Use process documentation first. Identify the last known successful boundary and first known failing boundary, or mark them unknown. Validate documented paths/symbols that matter to the current report.

### 3. Gather runtime-faithful evidence

Inspect available errors/logs before changing code. At each relevant boundary:
- state what the next check will distinguish;
- record command/action, result, environment/runtime/identity/config provenance without secrets;
- capture raw values/artifacts before interpretation;
- verify the component that actually handled the hop;
- keep conclusions scoped to the tested environment.

A failure in a sandbox, shell, user, runtime, container, or connection does not establish the same failure in another environment until equivalence is verified.

For producer-consumer boundaries, record:
`producer expression -> runtime value/type -> transformation/serialization/proxy/unwrap -> consumer expectation -> observed value/type`.

### 4. Compare working and failing patterns

When a known-good analogous path exists:
- inspect the relevant implementation completely enough to understand the contract;
- list differences that could distinguish the outcomes;
- do not dismiss small differences without evidence;
- identify shared dependencies/configuration/underlying state.

Do not propose replacing an accessor/helper/abstraction merely because it looks different. If old and proposed paths read the same underlying state, substitution is not a causal fix without more evidence.

### 5. Maintain explicit hypotheses

For each material hypothesis use:
- `HYP-##`;
- hypothesis statement;
- supporting evidence;
- disconfirming evidence/alternatives;
- prediction if the hypothesis is true;
- smallest faithful discriminating check.

Test one causal variable at a time when possible. If a hypothesis fails, mark it disproved or incomplete instead of stacking another patch on top.

### 6. Root-cause confirmation gate

Call a cause **confirmed** only when it:
- explains every material symptom and error transition;
- is directly observed or faithfully reproduced at the failing boundary;
- distinguishes cause from downstream symptom;
- predicts the proposed fix's effect;
- has a proportional verification plan using the original workflow when practical.

If a cross-component/API/serialization/proxy boundary can transform the value, static tracing alone is insufficient for confirmation. Keep the result as a hypothesis and identify the next discriminating check.

### 7. Present findings before changes

Present a compact evidence record:
- observed failure;
- environment/provenance;
- last successful and first failing boundary;
- confirmed cause or highest-confidence hypotheses;
- alternatives ruled out/unresolved and why;
- proposed fix direction and affected files;
- regression/original-workflow verification;
- documentation/process-library impact.

Follow project approval rules. Do not implement until required approval is explicit.

### 8. Implement and verify only when authorized

Keep edits focused on the confirmed cause. Avoid unrelated refactoring. Create regression coverage that preserves the failure-producing boundary whenever practical. Run only approved commands. Re-run the original failing workflow and verify downstream/user-visible outcome.

If the fix fails, stop. Reclassify the cause as disproved/incomplete, preserve the new evidence, and repeat the confirmation gate before another fix. Repeated disproven fixes trigger an **architecture-assumption review** (shared state, coupling, ownership boundaries, protocol assumptions) as a hypothesis—not an automatic conclusion that architecture is wrong.

## Documentation integration

Follow `.ai/documentation.md`. For non-trivial incidents, create/update investigation artifacts only when policy requires them and writes are authorized. If the investigation reveals a process missing from the index, mention it as a post-investigation documentation opportunity rather than automatically scanning/documenting the whole project.
