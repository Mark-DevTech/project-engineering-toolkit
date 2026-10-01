# Testing Workflow

From example root run `python -m unittest discover -s tests -v`. The original three-record scenario must return Alice's active record only; also check Bob, unknown users, empty input, stable order and no mutation. Inspecting tests is not execution. No deployed runtime, CI run or database result is implied by local unittest success.
