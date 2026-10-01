# List Tasks

## Purpose and boundary

Given an in-memory task collection and user identity, return that user's non-archived tasks. Actor: signed-in task owner; caller is responsible for supplying the authenticated identity. Authentication itself is outside this example.

## Flow and contracts

1. Caller passes `list[Task]` and `user_id` to `src/tasks.py::list_tasks`.
2. Filter requires both owner equality and `archived == False`.
3. Return a new list in input order. Do not mutate tasks or input collection.

| Source | Symbol | Responsibility |
|---|---|---|
| `src/tasks.py` | `Task` | Task identity, ownership, title and archive state. |
| `src/tasks.py` | `list_tasks` | Combined visibility invariant. |
| `tests/test_tasks.py` | `TaskVisibilityTests` | Original boundary and nearby consumer checks. |

## Invariants and failure cases

- Other users' tasks and archived tasks are excluded, even when the other condition matches.
- Empty input or unknown user returns an empty list.
- Output ordering matches source ordering; no persistence, cache, retries or background work exists.

## Evidence and limits

Source references resolve in this fictional example. Tests exercise the real function, including the historical failure predicate. No UI/API/database or deployed runtime is claimed. `last_verified.commit` is null because this fixture is not independently versioned; verification date records source inspection. Restoring the combined predicate does not change this documented invariant, so the bug does not require a process rewrite.
