# Fictional Approved Bounded Fix Definition

Approval: supplied fixture exercise only, not authorization in any real project.

REQ-01: task visibility requires matching owner and non-archived state.

STEP-01: correct `src/tasks.py::list_tasks` from OR to AND; expected write set `src/tasks.py`. Consumes Task fields; produces ordered filtered list. Preserve signature, ordering, immutable records and non-mutation. Dependencies: none. One executor is sufficient; no parallel group is needed. Stop if actual source/data boundary contradicts this predicate or a public interface change is necessary.

TEST-01: faithful original three-record scenario excludes Alice's archived and Bob's active tasks; historical predicate fails and corrected function returns `one`.
TEST-02: Bob sees `three`; unknown/empty users return empty; input order and collection remain unchanged.

Verification: from example root, `python -m unittest discover -s tests -v`; local fixture execution is allowed by example guardrails. No external/deployed data access.

Review: inspect integrated predicate and actual tests. Full shared-process regression review is not required for this isolated fixture, but the ownership boundary must be covered. Documentation: investigation outcome may be recorded; accurately stated process invariant is unchanged. The current example source already contains the correction; this plan demonstrates bounded task inputs, not an invitation to manufacture another edit.
