# Fictional Investigation: Task Visibility

Bug: Alice sees her archived task and Bob's active task. Expected: only Alice's active task. Environment: deterministic in-memory Python fixture; no production incident is claimed.

First failing boundary: the historical predicate in `list_tasks` used `owner_id == user_id OR not archived`. The violated invariant requires BOTH owner equality and active state. `tests/test_tasks.py::TaskVisibilityTests.test_original_failure_boundary_before_and_after` evaluates the faulty predicate on the exact three-task input and compares the corrected real function.

Cause confidence: CONFIRMED for this fixture. The OR admits Alice's archived record through ownership and Bob's active record through archive state. Input identities/archive flags are explicit; no serializer, cache, authentication or database hop exists to explain the mismatch. Correct prediction: AND returns task `one` only.

Fix: restore conjunction. Nearby checks: Bob's scope, empty/unknown users, order and non-mutation. Process docs already describe the correct invariant and need no rewrite. Verification command and execution result must be recorded from an actual run; this artifact does not predeclare a passing run or deployed runtime result.
